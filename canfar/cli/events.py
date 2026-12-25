"""CLI command to get events for canfar sessions."""

import re

from rich import box
from rich.markup import escape
from rich.table import Table

from canfar.cli.machine import SessionIds, call
from canfar.utils.console import emit_cli_active_server_banner, get_console


def get_events(session_ids: SessionIds) -> None:
    """Show the events of Sessions."""
    emit_cli_active_server_banner()

    all_events = call(lambda session: session.events(session_ids))
    if not all_events:
        get_console(stderr=True).print(
            "[yellow]No events found for the specified session(s).[/yellow]"
        )
        return

    for session_id, text in (item for event in all_events for item in event.items()):
        table = Table(
            *("Type", "Reason", "Message", "First-Seen", "Last-Seen"),
            title=f"[blue]Server events for [bold]{session_id}[/bold] [/blue]",
            header_style="bold magenta",
            box=box.SIMPLE,
        )
        for line in text.strip().split("\n")[1:]:
            parts = re.split(r"\s{2,}", line)
            if len(parts) == 5:
                table.add_row(*map(escape, parts))
        get_console().print(table)
