"""CLI command to get events for canfar sessions."""

from __future__ import annotations

import asyncio
import re

from rich import box
from rich.table import Table

from canfar.cli.machine import SessionIds  # noqa: TC001 - Typer reads it at runtime
from canfar.sessions import AsyncSession
from canfar.utils.console import emit_cli_active_server_banner, get_console


def get_events(session_ids: SessionIds) -> None:
    """Get events from the science platform server."""
    emit_cli_active_server_banner()

    async def fetch() -> list[dict[str, str]] | None:
        async with AsyncSession(errors="ignore") as session:
            return await session.events(ids=session_ids)

    all_events = asyncio.run(fetch())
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
                table.add_row(*parts)
        get_console().print(table)
