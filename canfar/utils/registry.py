"""Read the records of IVOA registries, and prepare the requests to the Servers."""

from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING, Any, TypeVar

from pydantic import BaseModel, ConfigDict

from canfar.client import HTTPClient, runtime_credential
from canfar.exceptions.auth import AuthenticationError
from canfar.exceptions.context import AuthContextError, AuthExpiredError
from canfar.idp import get_idp, registry_sources
from canfar.models.auth import RuntimeCredential
from canfar.models.registry import (
    Server as RegistryResource,  # noqa: TC001 - Pydantic resolves field annotations at runtime
)
from canfar.utils import discover

if TYPE_CHECKING:
    from canfar.models.config import Configuration

log = logging.getLogger(__name__)

C = TypeVar("C", bound=HTTPClient)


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


def connect(kind: type[C], *, url: Any, **access: Any) -> C:
    """Create a client for an address that a registry or a Server names.

    ``CANFAR_TOKEN`` and ``CANFAR_CERTIFICATE`` belong to the Server at ``CANFAR_URL``.
    A client for any other address ignores them.
    """
    access = {"token": None, "certificate": None, **access}
    client = kind(url=url, **access)
    if client.uses_runtime_credentials or _origin(client) != _origin(kind(**access)):
        return client
    return kind.build(url=url, **access)


def _origin(client: HTTPClient) -> tuple[str, str | None, int | None] | None:
    """Return the scheme, the host and the port of ``url``."""
    url = client.url
    return None if url is None else (url.scheme, url.host, url.port)


async def worker_credential(
    config: Configuration, idp: str
) -> RuntimeCredential | None:
    """Return the saved credential, for all Servers that are not at ``CANFAR_URL``.

    It is empty when there is no saved credential. The result is ``None`` when the
    credential does not work.
    """
    client = HTTPClient(
        config=config, authentication_idp=idp, token=None, certificate=None
    )
    if client.authentication_record is None:
        return RuntimeCredential()
    try:
        return await runtime_credential(client)
    except (
        AuthContextError,
        AuthenticationError,
        AuthExpiredError,
        KeyError,
        OSError,
        TypeError,
        ValueError,
    ) as exc:
        log.warning("Cannot log in to the Servers of %s: %s", idp, exc)
        return None
