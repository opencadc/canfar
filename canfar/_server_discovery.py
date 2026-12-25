"""Find the Servers of an Identity Provider, and ask each of them for its details."""

from __future__ import annotations

import asyncio
import logging
from enum import Enum, auto
from typing import TYPE_CHECKING, Any
from xml.etree.ElementTree import ParseError

from defusedxml.common import DefusedXmlException
from httpx2 import HTTPError, TimeoutException, TransportError
from pydantic import AnyHttpUrl, AnyUrl, ValidationError

from canfar.auth.x509 import CertificateError
from canfar.client import HTTPClient
from canfar.context import Context
from canfar.errors import ErrorCode
from canfar.exceptions.context import AuthContextError, AuthExpiredError
from canfar.hooks.httpx.auth import AuthenticationError as HTTPAuthenticationError
from canfar.idp import get_idp
from canfar.models.auth import RuntimeCredential
from canfar.models.config import Configuration
from canfar.models.http import Server, ServerResources, VOSpaceService
from canfar.models.registry import ProbeStatus, ServerProbe
from canfar.models.registry import Server as RegistryResource
from canfar.utils import registry, vosi
from canfar.utils.discover import check
from canfar.utils.discover import client as discovery_client
from canfar.utils.registry import RegistryEvidenceError

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from httpx2 import AsyncClient

log = logging.getLogger(__name__)

_REQUEST_ERRORS = (
    HTTPError,
    OSError,
    AuthContextError,
    AuthExpiredError,
    CertificateError,
    HTTPAuthenticationError,
    ParseError,
    DefusedXmlException,
)
"""Errors that a request to a Server can raise. Any other error is a bug."""


class _Unset(Enum):
    """Type of the default of an argument for which ``None`` has a meaning."""

    UNSET = auto()


class ServerDiscoveryError(RuntimeError):
    """The discovery found no Server for an Identity Provider.

    Attributes:
        code (str): ``"server.none_available"`` when there is no Server that
            answers, or ``"server.discovery_failed"`` when no registry answered.
    """

    def __init__(
        self,
        message: str,
        *,
        code: ErrorCode = ErrorCode.SERVER_DISCOVERY_FAILED,
    ) -> None:
        super().__init__(message)
        self.code = code


class ServerFetchError(RuntimeError):
    """A Server did not answer, or its answer was not as expected.

    Attributes:
        code (str): Always ``"transport.failure"``.
    """

    code = ErrorCode.TRANSPORT_FAILURE


def _merge_storage(
    known: dict[str, VOSpaceService],
    found: dict[str, VOSpaceService],
) -> dict[str, VOSpaceService]:
    """Add the found VOSpace Services to the known ones.

    Discovery names a Service after its Server. A known Service with the same IVOA URI
    keeps its own name, such as ``arc``, so that discovery does not add it a second
    time.
    """
    merged = dict(known)
    names = {str(service.uri): name for name, service in known.items()}
    for name, service in found.items():
        merged[names.get(str(service.uri), name)] = service
    return merged


async def _discover_for_idp(
    idp: str,
    *,
    config: Configuration,
    dev: bool = False,
    timeout: int = 2,
    on_probe: Callable[[ServerProbe], None] | None = None,
) -> list[Server]:
    """Return the Servers of one Identity Provider that answer.

    This checks all Servers at the same time, so a slow one does not delay the others.
    """

    def report(probe: ServerProbe) -> None:
        if probe.status not in {"pending", "connected"}:
            log.debug("Server %s %s: %s", probe.name, probe.status, probe.detail)
        if on_probe is not None:
            on_probe(probe)

    evidence = await registry.evidence(idp, dev=dev, timeout=timeout)
    if not evidence.available:
        errors = "; ".join(evidence.errors)
        msg = f"Failed to discover servers for IDP '{idp}': {errors}"
        raise ServerDiscoveryError(msg)

    platforms = [
        resource for resource in evidence.resources if resource.uri.endswith("/skaha")
    ]
    if not platforms:
        return []
    for platform in platforms:
        report(_probe(platform, "pending"))

    storage_resources = [
        resource
        for resource in evidence.resources
        if resource.uri.endswith(f"/{evidence.leaf}")
    ]
    saved = await registry.worker_credential(config, idp)
    # A new client assigns to its configuration. The threads must not change yours.
    shared = config.model_copy()

    async def inspect(http: AsyncClient, endpoint: RegistryResource) -> Server | None:
        await check(http, endpoint)
        if endpoint.status != 200:
            report(_failed_probe(endpoint))
            return None
        client = registry.connect(
            HTTPClient, url=endpoint.url, config=shared, authentication_idp=idp
        )
        # Each request checks its own address, because the storage can be elsewhere.
        credential = RuntimeCredential() if client.uses_runtime_credentials else saved
        if credential is None:
            detail = "No usable credentials to inspect session capabilities."
            report(_probe(endpoint, "error", detail))
            return _registry_resource_to_server(endpoint, idp)
        server, probe = await asyncio.to_thread(
            _discovered_to_server,
            endpoint,
            idp,
            config=shared,
            token=credential.token,
            certificate=credential.certificate,
            timeout=timeout,
            storage_resource=registry.select_storage(
                endpoint, storage_resources, strict=False
            ),
        )
        report(probe)
        return server

    async with discovery_client(timeout) as http:
        servers = await asyncio.gather(
            *(inspect(http, platform) for platform in platforms)
        )
    return [server for server in servers if server is not None]


def _probe(
    endpoint: RegistryResource,
    status: ProbeStatus,
    detail: str | None = None,
) -> ServerProbe:
    """Return the probe of one endpoint, with the name that its Server gets."""
    try:
        name = endpoint.name or _host_slug(AnyUrl(endpoint.uri)) or endpoint.uri
    except ValidationError:
        name = endpoint.uri
    return ServerProbe(
        name=name, uri=endpoint.uri, url=endpoint.url, status=status, detail=detail
    )


def _failed_probe(endpoint: RegistryResource) -> ServerProbe:
    """Return the probe of an endpoint that did not answer with HTTP status 200."""
    if endpoint.status is not None:
        return _probe(endpoint, "error", f"HTTP {endpoint.status} from {endpoint.url}")
    if endpoint.failure == "timeout":
        return _probe(endpoint, "timeout", f"{endpoint.url} did not respond in time")
    return _probe(endpoint, "unreachable", f"{endpoint.url} could not be reached")


def _probe_status(error: BaseException | None) -> ProbeStatus:
    """Return the probe status for an error in reading the capabilities."""
    if isinstance(error, TimeoutException):
        return "timeout"
    return "unreachable" if isinstance(error, TransportError) else "error"


def _host_slug(uri: AnyUrl) -> str | None:
    """Return a Server Name made from the host of ``uri``, with hyphens for dots."""
    return uri.host.replace(".", "-") if uri.host is not None else None


def _storage_resource(
    server: Server, idp: str, *, dev: bool, timeout: int
) -> RegistryResource | None:
    """Return the saved storage of the Server, or else its record in the registry."""
    service = server.storage.get(server.name) if server.name is not None else None
    if service is not None:
        return RegistryResource(
            registry="configuration", uri=str(service.uri), url=str(service.url)
        )
    try:
        return asyncio.run(
            registry.discover_storage(
                str(server.uri) if server.uri is not None else None,
                str(server.url) if server.url is not None else None,
                server.name,
                idp,
                dev=dev,
                timeout=timeout,
            )
        )
    except RegistryEvidenceError as exc:
        raise ServerFetchError(str(exc)) from exc


def _registry_resource_to_server(endpoint: RegistryResource, idp: str) -> Server:
    """Return a Server with what its registry record says, without a request."""
    uri = AnyUrl(endpoint.uri)
    return Server(
        idp=idp,
        name=endpoint.name or _host_slug(uri),
        uri=uri,
        url=AnyHttpUrl(endpoint.url),
    )


def _discovered_to_server(
    endpoint: RegistryResource,
    idp: str,
    *,
    config: Configuration | None = None,
    token: str | None = None,
    certificate: str | None = None,
    timeout: int = 2,
    storage_resource: RegistryResource | None = None,
) -> tuple[Server, ServerProbe]:
    """Ask one Server for its details, and return it with its final probe.

    When the request for the storage or the limits fails, you can still use the Server.
    When the request for the capabilities fails, the Server has no version and no
    Authentication Modes, and the probe tells why.
    """
    access: dict[str, Any] = {
        "config": config or Configuration(),
        "authentication_idp": idp,
        "token": token,
        "certificate": certificate,
        "timeout": timeout,
    }
    server = _enrich_storage(
        _registry_resource_to_server(endpoint, idp),
        storage_resource=storage_resource,
        strict=False,
        **access,
    )
    try:
        server = enrich(server, **access)
    except ServerFetchError as exc:
        return server, _probe(endpoint, _probe_status(exc.__cause__), str(exc))
    return _fetch_resources(server, **access), _probe(endpoint, "connected")


def enrich(
    server: Server,
    *,
    config: Configuration | None = None,
    authentication_idp: str | None = None,
    token: str | None = None,
    certificate: Path | None = None,
    strict: bool = True,
    timeout: int = 2,
    storage_resource: RegistryResource | _Unset | None = _Unset.UNSET,
) -> Server:
    """Ask one Server for its version and its ways to log in.

    This saves nothing. [`use`][canfar.server.use] and
    [`activate`][canfar.server.activate] call it for you.

    Args:
        server: The Server to ask. It needs a ``url``.
        config: Saved Authentication Records for the request. ``None`` reads your
            configuration file.
        authentication_idp: Identity Provider whose record the request uses. ``None``
            uses the one of the Server, or else the active one.
        token: Bearer token to use instead of a saved record.
        certificate: PEM file to use instead of a saved record.
        strict: ``False`` raises no error when the Server does not answer as
            expected. The result then keeps what ``server`` already holds.
        timeout: Seconds that each request may wait for the Server.
        storage_resource: Registry record of the Server's VOSpace Service, to check
            and add as well. Without it, ``storage`` stays as it is.

    Returns:
        A copy of ``server`` with ``version`` and ``auths`` filled in.

    Raises:
        canfar.server.ServerFetchError: ``server`` has no ``url``. Or ``strict`` is
            ``True``, and the Server does not answer as expected.
    """
    base_config = config or Configuration()
    access: dict[str, Any] = {
        "config": base_config,
        "authentication_idp": (
            authentication_idp or server.idp or base_config.active.authentication
        ),
        "token": token,
        "certificate": certificate,
        "timeout": timeout,
    }
    if storage_resource is not _Unset.UNSET:
        server = _enrich_storage(
            server, storage_resource=storage_resource, strict=strict, **access
        )
    if server.url is None:
        msg = "Server URL is required to inspect capabilities."
        raise ServerFetchError(msg)
    try:
        return _with_capabilities(server, server.url, **access)
    except ServerFetchError as exc:
        if strict:
            raise
        log.debug("Keeping known metadata: %s", exc)
        return server.model_copy(deep=True)


def _with_capabilities(server: Server, url: AnyHttpUrl, **access: Any) -> Server:
    """Return ``server`` with the version and Authentication Modes from ``url``."""
    try:
        capabilities = vosi.capabilities(_fetch_capabilities(url, **access))
    except _REQUEST_ERRORS as exc:
        msg = f"Failed to fetch capabilities for {url}: {exc}"
        raise ServerFetchError(msg) from exc
    for primary in capabilities:
        if primary["version"] and primary["auth_modes"]:
            break
    else:
        msg = f"No complete session capabilities found for {url}."
        raise ServerFetchError(msg)
    try:
        return Server.model_validate(
            {
                **server.model_dump(mode="python"),
                "url": primary["baseurl"],
                "version": primary["version"],
                "auths": primary["auth_modes"],
            }
        )
    except ValidationError as exc:
        msg = f"Invalid capabilities for {url}: {exc}"
        raise ServerFetchError(msg) from exc


def _enrich_storage(
    server: Server,
    *,
    storage_resource: RegistryResource | None,
    strict: bool,
    **access: Any,
) -> Server:
    """Check that the registry record is a VOSpace Service, and add it."""
    error: Exception
    if storage_resource is None:
        leaf = get_idp(access["authentication_idp"]).leaf
        subject = f"same-namespace '{leaf}' registry record"
        error = ValueError(
            f"No {subject} found for Science Platform Server '{server.name}'."
        )
    else:
        subject = storage_resource.uri
        try:
            valid = vosi.is_vospace_service(
                _fetch_capabilities(AnyHttpUrl(storage_resource.url), **access)
            )
        except (*_REQUEST_ERRORS, ValueError) as exc:
            error = exc
        else:
            if valid and server.name is not None:
                service = VOSpaceService.model_validate(
                    {"uri": storage_resource.uri, "url": storage_resource.url}
                )
                storage = {**server.storage, server.name: service}
                return server.model_copy(update={"storage": storage}, deep=True)
            error = ValueError(
                "Science Platform Server has no Server Name"
                if valid
                else "required VOSpace node capability is missing or malformed"
            )
    message = (
        f"Failed to inspect VOSpace Service '{subject}' for Science "
        f"Platform Server '{server.name}': {error}"
    )
    if strict:
        raise ServerFetchError(message) from error
    log.debug(message)
    return server.model_copy(deep=True)


def _fetch_capabilities(url: AnyHttpUrl, **access: Any) -> str:
    """Fetch the capabilities document of one service."""
    with registry.connect(
        HTTPClient, url=url, raise_http_errors=False, **access
    ) as client:
        http = client.client
        http.headers["Accept"] = "application/xml"
        http.headers.pop("Content-Type", None)
        return http.get("capabilities").raise_for_status().text


def _validate_server(
    server: Server,
    *,
    config: Configuration,
    idp: str | None = None,
    dev: bool = False,
    timeout: int = 2,
) -> Server:
    """Ask a Server for its details before it becomes the active one."""
    idp = idp or server.idp or config.active.authentication
    access: dict[str, Any] = {
        "config": config,
        "authentication_idp": idp,
        "timeout": timeout,
    }
    storage = _storage_resource(server, idp, dev=dev, timeout=timeout)
    return _fetch_resources(
        enrich(server, storage_resource=storage, **access), **access
    )


def _fetch_resources(server: Server, **access: Any) -> Server:
    """Return ``server`` with the Session limits from its context endpoint.

    When the request fails or the reply has no known limit, the Server keeps the limits
    that it has.
    """
    try:
        url = AnyHttpUrl(f"{server.url}/{server.version}")
        with registry.connect(
            Context, url=url, raise_http_errors=False, **access
        ) as context:
            resources = ServerResources.from_context(context.resources())
    except (*_REQUEST_ERRORS, ValueError, TypeError) as exc:
        log.debug("Keeping known resources for %s: %s", server.url, exc)
        return server
    return server.model_copy(update={"resources": resources}, deep=True)


def discover(
    idp: str,
    *,
    config: Configuration | None = None,
    dev: bool = False,
    timeout: int = 2,
    save: bool = True,
    on_probe: Callable[[ServerProbe], None] | None = None,
) -> list[Server]:
    """Look for the Servers of an Identity Provider, and add them to the saved ones.

    The registry of the Identity Provider lists the Servers. This asks each of them for
    its version, its ways to log in and its Session limits. It updates saved Servers,
    and never removes one.

    Args:
        idp: Identity Provider, ``"cadc"`` or ``"srcnet"``.
        config: Configuration to change. ``None`` reads your configuration file.
        dev: Look for development Servers too.
        timeout: Seconds that each request may wait for a registry or Server.
        save: Write the configuration file afterwards.
        on_probe: Function to call with a
            [`ServerProbe`][canfar.models.registry.ServerProbe] when the registry lists
            a Server, and again when the answer of the Server is known.

    Returns:
        The new and updated Servers, sorted by name.

    Raises:
        canfar.server.ServerDiscoveryError: No registry answered, or none of the
            Servers did.
        KeyError: ``idp`` is not a known Identity Provider.
        pydantic.ValidationError: A ``CANFAR_*`` variable has an invalid value.
        FileNotFoundError: ``CANFAR_CERTIFICATE`` names a file that does not exist, and
            one of the Servers is at ``CANFAR_URL``.

    Examples:
        >>> from canfar import server
        >>> [found.name for found in server.discover("cadc")]
        ['canfar']
    """
    target_config = config or Configuration()
    discovered = asyncio.run(
        _discover_for_idp(
            idp,
            config=target_config,
            dev=dev,
            timeout=timeout,
            on_probe=on_probe,
        )
    )
    canonical: dict[str, Server] = {}
    for server in sorted(
        discovered,
        key=lambda item: (
            (item.name or "").casefold(),
            item.name or "",
            str(item.uri or ""),
            str(item.url or ""),
        ),
    ):
        name = server.name
        if name is None:
            continue
        known = canonical.get(name, target_config.servers.get(name))
        inspected = server.version is not None and bool(server.auths)
        if known is None:
            if inspected:
                canonical[name] = server
            continue
        if not inspected and (known.version is None or not known.auths):
            continue
        updates = {
            field: value
            for field in ("idp", "uri", "url", "version", "auths", "resources")
            if inspected and (value := getattr(server, field)) is not None
        }
        if server.storage:
            updates["storage"] = _merge_storage(known.storage, server.storage)
        canonical[name] = known.model_copy(update=updates, deep=True)

    if not canonical:
        msg = f"No servers discovered for IDP '{idp}'."
        raise ServerDiscoveryError(msg, code=ErrorCode.SERVER_NONE_AVAILABLE)
    target_config.editor.update(servers={**target_config.servers, **canonical})
    if save:
        target_config.editor.save()
    return list(canonical.values())
