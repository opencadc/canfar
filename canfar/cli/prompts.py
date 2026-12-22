"""Interactive CLI prompts for CANFAR login and selection flows."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from rich.markup import escape
from rich.prompt import IntPrompt

from canfar.utils.console import get_console

if TYPE_CHECKING:
    from canfar.idp import IdpInfo
    from canfar.models.http import Server


def choose(title: str, labels: list[str]) -> int:
    """Return the index of the numbered choice the user picks, or exit on cancel."""
    console = get_console()
    console.print(f"[bold]{escape(title)}[/bold]")
    for number, label in enumerate(labels, start=1):
        console.print(f"  {number}. {escape(label)}")
    numbers = [str(number) for number in range(1, len(labels) + 1)]
    try:
        return IntPrompt.ask("Number", choices=numbers, console=console) - 1
    except (KeyboardInterrupt, EOFError):
        sys.exit(0)


def select_idp(idps: list[IdpInfo]) -> str:
    """Return the key of the built-in Identity Provider that the user picks."""
    labels = [f"{idp.name} ({idp.key})" for idp in idps]
    return idps[choose("Select an Identity Provider", labels)].key


def select_server(servers: list[Server]) -> Server:
    """Return the only Server, or the one the user picks; exit when none exist."""
    servers = [server for server in servers if server.uri is not None]
    if not servers:
        sys.exit(1)
    if len(servers) == 1:
        return servers[0]

    labels = [f"{server.name or server.uri} ({server.uri})" for server in servers]
    return servers[choose("Select a Science Platform Server", labels)]
