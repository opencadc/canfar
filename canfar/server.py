"""Find Science Platform Servers, and choose the one that new clients use.

A Server belongs to one Identity Provider. It has a Server Name, such as ``canfar``,
and an IVOA URI, such as ``ivo://cadc.nrc.ca/skaha``. The URI is its name in the
registry of the International Virtual Observatory Alliance (IVOA). For everyday use,
[`list_servers`][canfar.server.list_servers] and [`use`][canfar.server.use] are enough.

[`discover`][canfar.server.discover], [`activate`][canfar.server.activate] and
[`use`][canfar.server.use] start an event loop, and so does ``list_servers`` when no
Server is saved. That fails where one runs already, as in a notebook. There, use
``await asyncio.to_thread(server.use, "canfar")``.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from canfar._server_discovery import (
    ServerDiscoveryError,
    ServerFetchError,
    _validate_server,
    discover,
    enrich,
)
from canfar.models.config import Configuration
from canfar.models.http import Server  # noqa: TC001

__all__ = [
    "ServerActivation",
    "ServerDiscoveryError",
    "ServerFetchError",
    "ServerSelectionRequiredError",
    "ServerSelectorError",
    "activate",
    "activate_authentication",
    "discover",
    "enrich",
    "list_servers",
    "use",
]


class ServerSelectorError(ValueError):
    """No Server has this name or URI, or no Server is selected.

    Attributes:
        hint (str | None): What to do about it.
    """

    def __init__(self, message: str, *, hint: str | None = None) -> None:
        super().__init__(message)
        self.hint = hint


class ServerSelectionRequiredError(RuntimeError):
    """There are several Servers, so you have to name one.

    Attributes:
        idp (str): Identity Provider of the Servers.
        servers (list[Server]): The Servers to choose from.
    """

    def __init__(self, idp: str, servers: list[Server]) -> None:
        super().__init__(f"Select a server for IDP '{idp}'.")
        self.idp = idp
        self.servers = servers


class ServerActivation(BaseModel):
    """The Server that [`activate`][canfar.server.activate] chose, and why."""

    model_config = ConfigDict(frozen=True)

    server: Server = Field(description="The Server that is active now.")
    reason: Literal["active", "remembered", "single", "selected"] = Field(
        description=(
            "Why this Server is active. `active` means that it was active before, and "
            "`remembered` that you used it last with this Identity Provider. `single` "
            "means that there is no other one, and `selected` that you named it."
        )
    )


def activate(
    idp: str,
    selector: str | None = None,
    *,
    config: Configuration | None = None,
    dev: bool = False,
    timeout: int = 2,
) -> ServerActivation:
    """Make an Identity Provider and one of its Servers active, and save that.

    Without ``selector``, this takes the active Server if it belongs to ``idp``, or else
    the one that you last used with ``idp``, or else the only one.

    This asks the Server for its version and limits before it saves anything. It does
    not ask when it keeps the active Server because ``selector`` is ``None``.

    Args:
        idp: Identity Provider, ``"cadc"`` or ``"srcnet"``.
        selector: Server Name or IVOA URI. ``None`` chooses as described above.
        config: Configuration to change and save. ``None`` reads your configuration
            file.
        dev: Look for development Servers too.
        timeout: Seconds that each request may wait for the Server.

    Returns:
        The Server that is active now, and the reason for this choice.

    Raises:
        canfar.server.ServerSelectionRequiredError: ``selector`` is ``None``, and
            there are several Servers. ``servers`` lists them.
        canfar.server.ServerSelectorError: No Server matches ``selector``, even after
            a new discovery.
        canfar.server.ServerDiscoveryError: No Server matches, and the discovery
            failed.
        canfar.server.ServerFetchError: The Server did not answer as expected. The
            selection stays as it was.
        KeyError: ``idp`` is not a known Identity Provider.

    Examples:
        >>> from canfar import server
        >>> activation = server.activate("cadc")
        >>> print(activation.server.name, activation.reason)
        canfar active
    """
    target_config = config or Configuration()
    reason: Literal["active", "remembered", "single", "selected"]
    if selector is None:
        active_server = _active_server_for_idp(target_config, idp)
        if active_server is not None:
            _store_active_selection(target_config, idp, active_server)
            target_config.editor.save()
            return ServerActivation(server=active_server, reason="active")

        servers = _servers_for_idp(target_config, idp) or discover(
            idp, config=target_config, dev=dev, timeout=timeout, save=False
        )
        remembered = _remembered_server_for_idp(target_config, idp, servers)
        if remembered is not None and remembered.name is not None:
            selector = remembered.name
            reason = "remembered"
        elif len(servers) == 1 and servers[0].name is not None:
            selector = servers[0].name
            reason = "single"
        else:
            raise ServerSelectionRequiredError(idp, servers)
    else:
        reason = "selected"

    resolved = _resolve_selector(target_config, selector, idp)
    if resolved is None:
        discover(idp, config=target_config, dev=dev, timeout=timeout, save=False)
        resolved = _resolve_selector(target_config, selector, idp)
    if resolved is None:
        msg = f"Server '{selector}' not found for IDP '{idp}'."
        raise ServerSelectorError(
            msg,
            hint="Use a server URI or run discovery with `canfar server ls`.",
        )

    validated = _validate_server(
        resolved, config=target_config, idp=idp, dev=dev, timeout=timeout
    )
    _store_active_selection(target_config, idp, validated)
    target_config.editor.save()
    return ServerActivation(server=validated, reason=reason)


def activate_authentication(
    idp: str,
    *,
    config: Configuration | None = None,
) -> None:
    """Make an Authentication Record and its last used Server active.

    [`canfar.authentication.use`][canfar.authentication.use] does the same, but raises
    an ``AuthenticationError`` that tells what to do.

    Args:
        idp: Identity Provider, ``"cadc"`` or ``"srcnet"``.
        config: Configuration to change and save. ``None`` reads your configuration
            file.

    Raises:
        KeyError: There is no Authentication Record for ``idp``.
    """
    target_config = config or Configuration()
    if idp not in target_config.authentication:
        msg = f"Authentication record for IDP '{idp}' not found."
        raise KeyError(msg)
    servers = _servers_for_idp(target_config, idp)
    remembered = _remembered_server_for_idp(target_config, idp, servers)
    if remembered is not None:
        _store_active_selection(target_config, idp, remembered)
    else:
        active_server = _active_server_for_idp(target_config, idp)
        active = target_config.active.model_copy(
            update={
                "authentication": idp,
                "server": active_server.name if active_server is not None else None,
                "servers": _server_selection_history(target_config),
            },
        )
        target_config.editor.set("active", active)
    target_config.editor.save()


def list_servers(
    *,
    discover_if_empty: bool = True,
    dev: bool = False,
    timeout: int = 2,
) -> list[Server]:
    """List the saved Servers of the active Identity Provider.

    This does not contact them. Use [`discover`][canfar.server.discover] to look for
    new ones.

    Args:
        discover_if_empty: Discover and save Servers when none are saved.
        dev: Look for development Servers too.
        timeout: Seconds that each request may wait for the Server.

    Returns:
        One [`Server`][canfar.models.http.Server] for each, or an empty list.

    Raises:
        canfar.server.ServerDiscoveryError: No Servers are saved, and the discovery
            failed or found none.

    Examples:
        >>> from canfar import server
        >>> [known.name for known in server.list_servers()]
        ['canfar']
    """
    config = Configuration()
    active_idp = config.active.authentication
    if discover_if_empty and not _servers_for_idp(config, active_idp):
        discover(active_idp, config=config, dev=dev, timeout=timeout)
    return _servers_for_idp(config, active_idp)


def use(selector: str, *, dev: bool = False, timeout: int = 2) -> None:
    """Make one Server of the active Identity Provider the active one.

    This asks the Server for its version and limits, and saves them. If no saved Server
    matches, it runs one discovery first. When it raises an error, the selection stays
    as it was.

    Args:
        selector: Server Name, such as ``"canfar"``, or IVOA URI.
        dev: Look for development Servers too.
        timeout: Seconds that each request may wait for the Server.

    Raises:
        canfar.server.ServerSelectorError: No Server matches ``selector``.
        canfar.server.ServerDiscoveryError: No saved Server matches, and the
            discovery failed.
        canfar.server.ServerFetchError: The Server did not answer as expected.

    Examples:
        >>> from canfar import server
        >>> server.use("canfar")
    """
    config = Configuration()
    idp = config.active.authentication
    activate(idp, selector, config=config, dev=dev, timeout=timeout)


def _servers_for_idp(config: Configuration, idp: str) -> list[Server]:
    """Return the saved Servers of ``idp``."""
    return [server for server in config.servers.values() if server.idp == idp]


def _active_server_for_idp(config: Configuration, idp: str) -> Server | None:
    """Return the active Server if it belongs to ``idp``."""
    server = config.servers.get(config.active.server or "")
    return server if server is not None and server.idp == idp else None


def _remembered_server_for_idp(
    config: Configuration,
    idp: str,
    servers: list[Server],
) -> Server | None:
    """Return the Server last used with ``idp`` if ``servers`` still lists it."""
    name = _server_selection_history(config).get(idp)
    remembered = config.servers.get(name or "")
    if remembered is None or remembered.idp != idp:
        return None
    return remembered if any(server.name == name for server in servers) else None


def _server_selection_history(config: Configuration) -> dict[str, str]:
    """Return the Server Name last used with each Identity Provider."""
    selections = dict(config.active.servers)
    active_idp = config.active.authentication
    active_server = _active_server_for_idp(config, active_idp)
    if active_server is not None and active_server.name is not None:
        selections[active_idp] = active_server.name
    return selections


def _store_active_selection(
    config: Configuration,
    idp: str,
    server: Server,
) -> None:
    """Make ``server`` active for ``idp``, and remember it. This saves no file."""
    if server.name is None:
        msg = "Server name is required for active selection."
        raise ValueError(msg)

    selected = server.model_copy(update={"idp": idp}, deep=True)
    servers = {**config.servers, server.name: selected}
    selections = _server_selection_history(config)
    selections[idp] = server.name
    active = config.active.model_copy(
        update={
            "authentication": idp,
            "server": server.name,
            "servers": selections,
        },
    )
    config.editor._set_top_level(  # noqa: SLF001
        servers=servers,
        active=active,
    )


def _resolve_selector(
    config: Configuration,
    selector: str,
    idp: str,
) -> Server | None:
    """Return the saved Server of ``idp`` with this name, or else this IVOA URI."""
    servers = _servers_for_idp(config, idp)
    by_name = [server for server in servers if server.name == selector]
    by_uri = [
        server for server in servers if server.uri and str(server.uri) == selector
    ]
    return next(iter(by_name + by_uri), None)
