"""CLI command to prune canfar sessions."""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING, Annotated, get_args

import typer
from typer.core import TyperCommand

from canfar.cli import output
from canfar.models.types import Pruneable, Status
from canfar.sessions import AsyncSession
from canfar.utils.console import emit_cli_active_server_banner, get_console

if TYPE_CHECKING:
    from typer._click.core import Context


class PruneCommand(TyperCommand):
    """The ``prune`` command, with its own usage line."""

    def get_usage(self, ctx: Context) -> str:
        """Return the usage line."""
        syntax = "[OPTIONS] PREFIX KIND STATUS COMMAND [ARGS]..."
        return f"Usage: {ctx.command_path} {syntax}"


def prune_sessions(
    prefix: Annotated[
        str,
        typer.Argument(
            ...,
            help=(
                "Start of the Session names, or a regular expression. Put quotes "
                "around * and other characters that your shell expands."
            ),
            metavar="PREFIX",
        ),
    ],
    kind: Annotated[
        Pruneable,
        typer.Argument(
            metavar="|".join(get_args(Pruneable)),
            help="Delete only Sessions of this kind.",
        ),
    ] = "headless",
    status: Annotated[
        Status,
        typer.Argument(
            metavar="|".join(get_args(Status)),
            help="Delete only Sessions with this status.",
        ),
    ] = "Completed",
) -> None:
    """Delete Sessions by name, kind, and status."""
    emit_cli_active_server_banner()

    async def _prune() -> dict[str, bool]:
        """Delete matching sessions from the science platform server."""
        async with AsyncSession(errors="ignore") as session:
            return await session.destroy_with(prefix=prefix, kind=kind, status=status)

    deletions = asyncio.run(_prune())
    get_console().print(
        f"[bold green] Deleted {sum(deletions.values())} sessions.[/bold green]"
    )
    output.abort_if_kept(deletions)
