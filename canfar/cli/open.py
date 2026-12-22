"""CLI command to open canfar sessions in a web browser."""

from __future__ import annotations

import asyncio
import webbrowser
from typing import Any

import typer

from canfar.cli.machine import SessionIds  # noqa: TC001 - Typer reads it at runtime
from canfar.sessions import AsyncSession, connection_url
from canfar.utils.console import emit_cli_active_server_banner


def open_sessions(session_ids: SessionIds) -> None:
    """Open one or more sessions in a web browser."""
    emit_cli_active_server_banner()

    async def fetch() -> list[dict[str, Any]]:
        async with AsyncSession(errors="ignore") as session:
            return await session.info(ids=session_ids)

    sessions = asyncio.run(fetch())
    if not sessions:
        typer.echo("No information found for the specified session(s).", err=True)
        return

    for info in sessions:
        session_id, url = info.get("id"), connection_url(info)
        if url:
            webbrowser.open_new_tab(url)
            typer.echo(f"Opening session {session_id} in a new tab.")
        elif info.get("connectURL"):
            typer.echo(
                f"Session {session_id} is not ready to connect "
                f"(status: {info.get('status', 'unknown')}).",
                err=True,
            )
        else:
            typer.echo(f"No connectURL found for session {session_id}.", err=True)
