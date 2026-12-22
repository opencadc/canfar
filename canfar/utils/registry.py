"""Read the records of IVOA registries, and prepare the requests to the Servers."""

from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from pydantic import AnyHttpUrl, BaseModel, ConfigDict

from canfar.exceptions.context import AuthContextError, AuthExpiredError
from canfar.idp import get_idp, registry_sources
from canfar.models.config import Configuration
from canfar.models.registry import (
    Server as RegistryResource,  # noqa: TC001 - Pydantic resolves field annotations at runtime
)
from canfar.utils import discover

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator, Awaitable, Callable

log = logging.getLogger(__name__)


class RegistryEvidenceError(RuntimeError):
    """The registry has no record for a Server, or several that fit."""


class RegistryEvidence(BaseModel):
    """The records that the registries of one Identity Provider returned.

    Attributes:
        leaf: Last part of the IVOA URI of its VOSpace Services, such as ``arc``.
        resources: Records of all registries that answered.
        errors: One line of text for each registry that failed.
        available: Whether at least one registry answered.
    """

    model_config = ConfigDict(frozen=True)

    leaf: str | None
    resources: tuple[RegistryResource, ...]
    errors: tuple[str, ...]
    available: bool


class Workers(BaseModel):
    """One copy of the configuration for each worker, and the credential they share.

    Attributes:
        configs: One ``Configuration`` for each worker.
        token: Bearer token, if the record has one.
        certificate: Path of the X.509 certificate, if the record has one.
    """

    model_config = ConfigDict(frozen=True)

    configs: tuple[Configuration, ...]
    token: str | None = None
    certificate: Path | None = None


async def evidence(
    idp: str,
    *,
    dev: bool,
    timeout: int,
) -> RegistryEvidence:
    """Read the registries of an Identity Provider, and return their records."""
    idp_info = get_idp(idp)
    sources = registry_sources(idp, include_dev=dev)
    async with discover.client(timeout) as http:
        registries = await asyncio.gather(
            *(
                discover.fetch(
                    http, url, name, development=url in idp_info.dev_registries
                )
                for url, name in sources.items()
            )
        )
    successful = [registry for registry in registries if registry.success]
    return RegistryEvidence(
        leaf=idp_info.leaf,
        resources=tuple(
            resource
            for registry in successful
            for resource in discover.extract(registry, leaf=idp_info.leaf, dev=dev)
        ),
        errors=tuple(
            f"{registry.name}: {registry.error}"
            for registry in registries
            if not registry.success
        ),
        available=bool(successful),
    )


@asynccontextmanager
async def reachability(
    timeout: int,
) -> AsyncGenerator[Callable[[RegistryResource], Awaitable[RegistryResource]], None]:
    """Yield a function that checks whether a Server answers.

    It sends ``HEAD`` to the address in a record, and stores the HTTP status there.
    Without a response, it stores ``timeout`` or ``unreachable`` as the ``failure``. All
    checks share one HTTP client.
    """
    async with discover.client(timeout) as http:
        yield partial(discover.check, http)


def select_storage(
    endpoint: RegistryResource,
    resources: list[RegistryResource],
    *,
    strict: bool,
) -> RegistryResource | None:
    """Return the VOSpace record that belongs to a Server, if only one fits.

    Both records must have the same namespace, and both or neither must be for
    development. Records from the same registry come first.

    Raises:
        RegistryEvidenceError: ``strict`` is ``True``, and several records fit.
    """
    namespace = endpoint.uri.rpartition("/")[0]
    candidates = [
        resource
        for resource in resources
        if resource.uri.rpartition("/")[0] == namespace
        and resource.development == endpoint.development
    ]
    same_registry = [
        resource for resource in candidates if resource.registry == endpoint.registry
    ]
    preferred = same_registry or candidates
    if len(preferred) == 1:
        return preferred[0]
    if len(preferred) > 1:
        message = (
            "Multiple preferred VOSpace registry records found for Science "
            f"Platform Server '{endpoint.name or endpoint.uri}' in namespace "
            f"'{namespace}'."
        )
        if strict:
            raise RegistryEvidenceError(message)
        log.debug("%s Omitting generated storage configuration.", message)
    return None


async def discover_storage(
    uri: str | None,
    url: str | None,
    name: str | None,
    idp: str,
    *,
    dev: bool,
    timeout: int,
) -> RegistryResource | None:
    """Look up the VOSpace record of a Server in the registries.

    ``url`` chooses between records with the same ``uri``. Only error messages use
    ``name``.

    Raises:
        RegistryEvidenceError: ``uri`` is ``None``, no registry answered, the Server has
            no record, or several records fit.
    """
    if uri is None:
        message = "Server URI is required to inspect its VOSpace Service."
        raise RegistryEvidenceError(message)

    found = await evidence(idp, dev=dev, timeout=timeout)
    if not found.available:
        errors = "; ".join(found.errors)
        message = (
            f"Failed to inspect VOSpace registry records for IDP '{idp}': {errors}"
        )
        raise RegistryEvidenceError(message)

    endpoints = [
        resource
        for resource in found.resources
        if resource.uri == uri and resource.uri.endswith("/skaha")
    ]
    matching_urls = [endpoint for endpoint in endpoints if endpoint.url == url]
    if len(matching_urls) == 1:
        endpoints = matching_urls
    if len(endpoints) != 1:
        records = "Multiple" if endpoints else "No"
        noun = "records" if endpoints else "record"
        message = (
            f"{records} Science Platform registry {noun} found for Server "
            f"'{name}' with URI '{uri}'."
        )
        raise RegistryEvidenceError(message)

    storage_resources = [
        resource
        for resource in found.resources
        if resource.uri.endswith(f"/{found.leaf}")
    ]
    return select_storage(endpoints[0], storage_resources, strict=True)


async def workers(
    config: Configuration | None,
    idp: str,
    *,
    endpoint: RegistryResource,
    count: int,
) -> Workers | None:
    """Read the credential once, and copy the configuration for each worker.

    The result is ``None`` when the saved credential does not work.
    """
    from canfar.client import HTTPClient  # noqa: PLC0415

    base_config = config or Configuration()
    client = HTTPClient.build(
        config=base_config,
        authentication_idp=idp,
        url=AnyHttpUrl(endpoint.url),
    )
    token: str | None = None
    certificate: Path | None = None
    if client.uses_runtime_credentials or client.authentication_record is not None:
        try:
            credential = await client._materialize_credentials()  # noqa: SLF001
        except (
            AuthContextError,
            AuthExpiredError,
            KeyError,
            OSError,
            TypeError,
            ValueError,
        ) as exc:
            log.debug("Skipping capability enrichment for IDP %s: %s", idp, exc)
            return None
        token = credential.token
        if credential.certificate is not None:
            certificate = Path(credential.certificate)

    values = base_config.model_dump(mode="python")
    configs = tuple(Configuration.model_validate(values) for _ in range(count))
    return Workers(configs=configs, token=token, certificate=certificate)
