"""Private registry, transport, and VOSI implementation for Server discovery."""

from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING, Any
from xml.etree.ElementTree import ParseError

from defusedxml.common import DefusedXmlException
from httpx2 import HTTPError, TimeoutException, TransportError
from pydantic import AnyHttpUrl, AnyUrl, ValidationError

from canfar.auth.x509 import CertificateError
from canfar.errors import ErrorCode
from canfar.exceptions.context import AuthContextError, AuthExpiredError
from canfar.hooks.httpx.auth import AuthenticationError as HTTPAuthenticationError
from canfar.idp import get_idp
from canfar.models.config import Configuration
from canfar.models.http import Server, ServerResources, VOSpaceService
from canfar.models.registry import ProbeStatus, ServerProbe
from canfar.models.registry import Server as RegistryResource
from canfar.utils import registry, vosi
from canfar.utils.registry import RegistryEvidenceError

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable
    from pathlib import Path

log = logging.getLogger(__name__)

_STORAGE_RESOURCE_UNSET = object()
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
"""Expected failures of one inspection request; anything else is a defect."""


class ServerDiscoveryError(RuntimeError):
    """No Server was found for an Identity Provider.

    Attributes:
        code (str): ``"server.none_available"`` when no Server answered, or
            ``"server.discovery_failed"`` when the registry could not be read.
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
    """A Server could not be reached, or did not describe itself as expected.

    Attributes:
        code (str): Always ``"transport.failure"``.
    """

    code = ErrorCode.TRANSPORT_FAILURE


def _merge_storage(
    known: dict[str, VOSpaceService],
    found: dict[str, VOSpaceService],
) -> dict[str, VOSpaceService]:
    """Merge discovered VOSpace Services into known ones, keyed by IVOA URI.

    Discovery names a new Service after its Server Name, so an existing Service
    configured under its registry leaf (``arc``) is refreshed in place instead
    of being duplicated under the Server Name on every rediscovery.
    """
    merged = dict(known)
    names = {str(service.uri): name for name, service in known.items()}
    for name, service in found.items():
        merged[names.get(str(service.uri), name)] = service
    return merged


async def _discover_for_idp(
    idp: str,
    *,
    config: Configuration | None = None,
    dev: bool = False,
    timeout: int = 2,
    on_probe: Callable[[ServerProbe], None] | None = None,
) -> list[Server]:
    """Discover active servers for a single Identity Provider.

    Every endpoint is checked and inspected on its own, so one slow endpoint
    does not hold back the others.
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
    workers = await registry.workers(
        config,
        idp,
        endpoint=platforms[0],
        count=len(platforms),
    )

    async def inspect(
        check: Callable[[RegistryResource], Awaitable[RegistryResource]],
        endpoint: RegistryResource,
        index: int,
    ) -> Server | None:
        endpoint = await check(endpoint)
        if endpoint.status != 200:
            report(_failed_probe(endpoint))
            return None
        if workers is None:
            detail = "No usable credentials to inspect session capabilities."
            report(_probe(endpoint, "error", detail))
            return _registry_resource_to_server(endpoint, idp)
        server, probe = await asyncio.to_thread(
            _discovered_to_server,
            endpoint,
            idp,
            config=workers.configs[index],
            token=workers.token,
            certificate=workers.certificate,
            timeout=timeout,
            storage_resource=registry.select_storage(
                endpoint, storage_resources, strict=False
            ),
        )
        report(probe)
        return server

    async with registry.reachability(timeout) as check:
        servers = await asyncio.gather(
            *(inspect(check, platform, i) for i, platform in enumerate(platforms))
        )
    return [server for server in servers if server is not None]


def _probe(
    endpoint: RegistryResource,
    status: ProbeStatus,
    detail: str | None = None,
) -> ServerProbe:
    """Describe one endpoint's discovery outcome, naming it like its Server."""
    try:
        name = endpoint.name or _host_slug(AnyUrl(endpoint.uri)) or endpoint.uri
    except ValidationError:
        name = endpoint.uri
    return ServerProbe(
        name=name, uri=endpoint.uri, url=endpoint.url, status=status, detail=detail
    )


def _failed_probe(endpoint: RegistryResource) -> ServerProbe:
    """Describe an endpoint whose reachability check did not return HTTP 200."""
    if endpoint.status is not None:
        return _probe(endpoint, "error", f"HTTP {endpoint.status} from {endpoint.url}")
    if endpoint.failure == "timeout":
        return _probe(endpoint, "timeout", f"{endpoint.url} did not respond in time")
    return _probe(endpoint, "unreachable", f"{endpoint.url} could not be reached")


def _probe_status(error: BaseException | None) -> ProbeStatus:
    """Classify why a Server's session capabilities could not be read."""
    if isinstance(error, TimeoutException):
        return "timeout"
    return "unreachable" if isinstance(error, TransportError) else "error"


def _host_slug(uri: AnyUrl) -> str | None:
    """Return a Server Name slug derived from a URI host (dots -> hyphens)."""
    return uri.host.replace(".", "-") if uri.host is not None else None


def _storage_resource(
    server: Server, idp: str, *, dev: bool, timeout: int
) -> RegistryResource | None:
    """Return the saved primary VOSpace Service, or else fresh registry evidence."""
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
    """Convert registry endpoint identity without performing capability I/O."""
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
    certificate: Path | None = None,
    timeout: int = 2,
    storage_resource: RegistryResource | None = None,
) -> tuple[Server, ServerProbe]:
    """Inspect one reachable registry endpoint, and return its Server and outcome.

    Storage and resource failures keep the Server usable. A session
    capabilities failure keeps registry metadata only and classifies the
    endpoint as timed out, unreachable, or in error.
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
    storage_resource: RegistryResource | None | object = _STORAGE_RESOURCE_UNSET,  # noqa: RUF036
) -> Server:
    """Ask one Server for its version and its ways to log in.

    Nothing is saved. [`use`][canfar.server.use] and
    [`activate`][canfar.server.activate] call this for you.

    Args:
        server: The Server to ask. It needs a ``url``.
        config: Saved logins to use for the request. ``None`` reads your
            configuration file.
        authentication_idp: Identity Provider whose login is used. ``None`` uses the
            one of the Server, or else the active one.
        token: Bearer token to use instead of a saved login.
        certificate: PEM file to use instead of a saved login.
        strict: ``False`` returns what is known already when the Server cannot be
            asked or does not answer as expected.
        timeout: Seconds that each request may wait for the Server.
        storage_resource: Registry record of the Server's VOSpace Service, to check
            and add as well. Without it, ``storage`` stays as it is.

    Returns:
        A copy of ``server`` with ``version`` and ``auths`` filled in.

    Raises:
        canfar.server.ServerFetchError: ``server`` has no ``url``. Or ``strict`` is
            ``True``, and the Server cannot be reached or does not answer as
            expected.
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
    if storage_resource is not _STORAGE_RESOURCE_UNSET:
        server = _enrich_storage(
            server,
            storage_resource=(
                storage_resource
                if isinstance(storage_resource, RegistryResource)
                else None
            ),
            strict=strict,
            **access,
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
    """Return ``server`` with the version and auth modes that ``url`` advertises."""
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
    """Validate and attach one retained primary VOSpace registry resource."""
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
    """Fetch one VOSI capabilities document through the existing HTTP seam."""
    from canfar.client import HTTPClient  # noqa: PLC0415

    with HTTPClient.build(url=url, raise_http_errors=False, **access) as client:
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
    """Fetch and validate a server before persisting it as active."""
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
    """Return a Server with resources read from its context endpoint.

    A failing or unrecognizable context endpoint keeps the Server's current
    resources, which stay ``None`` until a usable payload has been read.
    """
    from canfar.context import Context  # noqa: PLC0415

    try:
        url = AnyHttpUrl(f"{server.url}/{server.version}")
        with Context.build(url=url, raise_http_errors=False, **access) as context:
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

    The registry of the Identity Provider lists the Servers. Each of them is asked for
    its version, its ways to log in and its Session limits. Saved Servers are updated,
    and never removed.

    Args:
        idp: Identity Provider, ``"cadc"`` or ``"srcnet"``.
        config: Configuration to change. ``None`` reads your configuration file.
        dev: Look for development Servers too.
        timeout: Seconds that each request may wait for a registry or Server.
        save: Write the configuration file afterwards.
        on_probe: Function that is called with a
            [`ServerProbe`][canfar.models.registry.ServerProbe] when a Server is
            listed, and again when its answer is known.

    Returns:
        The Servers that were found or updated, sorted by name.

    Raises:
        canfar.server.ServerDiscoveryError: The registry cannot be reached, or no
            Server answered.
        KeyError: ``idp`` is not a known Identity Provider.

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
    canonical = dict(
        sorted(canonical.items(), key=lambda item: (item[0].casefold(), item[0]))
    )
    target_config.editor._set_top_level(  # noqa: SLF001
        servers={**target_config.servers, **canonical}
    )
    if save:
        target_config.editor.save()
    return list(canonical.values())
