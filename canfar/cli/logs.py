"""CLI command to get logs for canfar sessions."""

from __future__ import annotations

import asyncio

import typer
from rich.errors import MarkupError

from canfar.cli.machine import SessionIds  # noqa: TC001 - Typer reads it at runtime
from canfar.sessions import AsyncSession
from canfar.utils.console import emit_cli_active_server_banner, get_console


def get_logs(session_ids: SessionIds) -> None:
    """Get logs from the science platform server."""
    emit_cli_active_server_banner()

    async def fetch() -> dict[str, str] | None:
        async with AsyncSession(errors="ignore") as session:
            try:
                return await session.logs(ids=session_ids)
            except Exception as e:
                get_console(stderr=True).print(
                    f"[bold red]Error:[/bold red] Could not fetch logs. {e}"
                )
                raise typer.Exit(1) from e

    all_logs = asyncio.run(fetch())
    if not all_logs:
        get_console(stderr=True).print(
            "[yellow]No logs found for the specified session(s).[/yellow]"
        )
        return

    console = get_console()
    for session_id, text in all_logs.items():
        console.print(
            f"\n[bold magenta] Logs for session {session_id} [/bold magenta]\n"
        )
        try:
            console.print(console.render_str(text))
        except MarkupError:
            console.print(console.render_str(text, markup=False))
