"""CLI command to log in."""

from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import TYPE_CHECKING, Annotated

import typer
from httpx2 import HTTPError
from rich.console import Console
from rich.live import Live

from canfar.cli import output
from canfar.cli.discovery import REFRESH_PER_SECOND, DiscoveryGrid
from canfar.cli.login_auth import authenticate_for_cli
from canfar.cli.machine import maximum
from canfar.cli.prompts import select_idp, select_server
from canfar.client import HTTPClient
from canfar.errors import ErrorCode
from canfar.idp import get_idp, list_idps
from canfar.models.config import Configuration
from canfar.server import (
    ServerDiscoveryError,
    ServerFetchError,
    ServerSelectorError,
    activate,
    discover,
)
from canfar.utils.console import emit_cli_active_server_banner, get_console
from canfar.utils.logging import get_logger, logs_through

if TYPE_CHECKING:
    from collections.abc import Generator

    from canfar.models.http import Server

_MAX_TIMEOUT = maximum(HTTPClient, "timeout")
"""Largest HTTP timeout in seconds that ``HTTPClient`` accepts."""


def _retry_command(idp: str, *, dev: bool, timeout: int) -> str | None:
    """Return the login command with twice the timeout, or ``None`` at the maximum."""
    longer = min(timeout * 2, _MAX_TIMEOUT)
    if longer <= timeout:
        return None
    return f"canfar login {idp}{' --dev' if dev else ''} --timeout {longer}"


@contextmanager
def _live_output(console: Console) -> Generator[None, None, None]:
    """Fit ``console`` to the terminal, and print log messages through it.

    A live view moves the cursor up by its own lines to redraw them. It must therefore
    not be wider than the terminal.
    """
    width, height = console.size
    if console.is_terminal:
        terminal_width = Console(stderr=True).size.width
        console.size = (min(width, terminal_width), height)
    try:
        with logs_through(console):
            yield
    finally:
        console.size = (width, height)


def _discover_live(
    idp: str,
    *,
    config: Configuration,
    dev: bool,
    timeout: int,
) -> list[Server]:
    """Discover Servers, and show the state of each one in a grid on stderr.

    The grid shows Server Names when the logging level is ``info`` or ``debug``.
    """
    grid = DiscoveryGrid(
        idp,
        timeout=timeout,
        names=get_logger().isEnabledFor(logging.INFO),
        retry=_retry_command(idp, dev=dev, timeout=timeout),
    )
    console = get_console(stderr=True)
    with _live_output(console):
        try:
            # The transient view redraws on terminals only; the result prints once.
            with Live(
                grid,
                console=console,
                refresh_per_second=REFRESH_PER_SECOND,
                transient=True,
            ):
                return discover(
                    idp,
                    config=config,
                    dev=dev,
                    timeout=timeout,
                    save=False,
                    on_probe=grid.update,
                )
        finally:
            grid.finish()
            console.print(grid)


def _login_flow(
    idp: str,
    *,
    force: bool = False,
    dev: bool = False,
    timeout: int = 10,
) -> None:
    """Log in, discover the Servers, let the user select one, and save both."""
    idp_info = get_idp(idp)
    try:
        credential = authenticate_for_cli(idp_info, timeout=timeout, force=force)
    except (
        PermissionError,
        TimeoutError,
        ValueError,
        RuntimeError,
        HTTPError,
    ) as exc:
        output.abort(exc)

    config = Configuration()
    config.editor.set(f"authentication.{credential.idp}", credential)

    try:
        servers = _discover_live(idp, config=config, dev=dev, timeout=timeout)
    except ServerDiscoveryError as exc:
        retry = _retry_command(idp, dev=dev, timeout=timeout)
        advice = (
            "Check your network connection, or if the registry is slow, run "
            f"[bold]{retry}[/bold]"
        )
        slow = exc.code is ErrorCode.SERVER_DISCOVERY_FAILED and retry is not None
        output.abort(exc, advice if slow else None)

    selector = str(select_server(servers).uri)
    try:
        activate(idp, selector, config=config, dev=dev, timeout=timeout)
    except (ServerFetchError, ServerSelectorError) as exc:
        output.abort(exc)

    get_console().print("[green]✓[/green] Login completed successfully")


def login_command(
    idp: Annotated[
        str | None,
        typer.Argument(
            help="Identity Provider, such as cadc. Leave it out to choose from a list."
        ),
    ] = None,
    force: Annotated[
        bool,
        typer.Option(
            "-f",
            "--force",
            help="Get a new CADC certificate even when the current one is valid.",
        ),
    ] = False,
    dev: Annotated[
        bool,
        typer.Option("--dev", help="Also discover development Servers."),
    ] = False,
    timeout: Annotated[
        int,
        typer.Option(
            "-t",
            "--timeout",
            help="HTTP timeout in seconds.",
            min=1,
            max=_MAX_TIMEOUT,
        ),
    ] = 10,
) -> None:
    """Log in to an Identity Provider and select a Server."""
    emit_cli_active_server_banner()
    selected_idp = idp or select_idp(list_idps())
    try:
        get_idp(selected_idp)
    except KeyError as exc:
        output.abort(exc)

    _login_flow(selected_idp, force=force, dev=dev, timeout=timeout)
