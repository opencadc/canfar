"""CLI command to delete canfar sessions."""

from __future__ import annotations

import asyncio
from typing import Annotated

import typer
from rich.prompt import Confirm

from canfar.cli import output
from canfar.sessions import AsyncSession
from canfar.utils.console import emit_cli_active_server_banner, get_console


def delete_sessions(
    session_ids: Annotated[
        list[str], typer.Argument(help="One or more session IDs to delete.")
    ],
    force: Annotated[
        bool, typer.Option("--force", "-f", help="Force deletion without confirmation.")
    ] = False,
) -> None:
    """Delete sessions by ID."""
    emit_cli_active_server_banner()
    if not force and not Confirm.ask(
        f"Confirm deletion of {len(session_ids)} session(s)?",
        console=get_console(),
        default=False,
    ):
        return

    async def _delete() -> dict[str, bool]:
        """Delete the requested sessions from the science platform server."""
        async with AsyncSession(errors="ignore") as session:
            try:
                return await session.destroy(ids=session_ids)
            except Exception as err:  # noqa: BLE001
                output.abort(f"Error during deletion: {err}")

    deletions = asyncio.run(_delete())
    if deleted := sum(deletions.values()):
        get_console().print(
            f"[bold green]Successfully deleted {deleted} session(s).[/bold green]"
        )
    output.abort_if_kept(deletions)
