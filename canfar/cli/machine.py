"""Options that several CLI commands share."""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING, Annotated, Literal, TypeVar

import typer

from canfar.cli import output
from canfar.utils.console import emit_cli_active_server_banner

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from pydantic import BaseModel

    from canfar.sessions import AsyncSession

T = TypeVar("T")

OutputOption = Annotated[
    Literal["json", "yaml"] | None,
    typer.Option(
        "-o",
        "--output",
        metavar="json|yaml",
        help="Print the result as JSON or YAML.",
    ),
]

SessionIds = Annotated[list[str], typer.Argument(help="IDs of the Sessions.")]


def resolve_mode(output_format: str | None) -> output.OutputMode:
    """Return the output mode for the value of ``--output``."""
    return output.OutputMode(output_format or output.OutputMode.HUMAN)


def begin(output_format: str | None) -> output.OutputMode:
    """Return the output mode. In human mode, print the active Server too."""
    mode = resolve_mode(output_format)
    if mode is output.OutputMode.HUMAN:
        emit_cli_active_server_banner()
    return mode


def call(method: Callable[[AsyncSession], Awaitable[T]]) -> T:
    """Call one method of a new Session client. This leaves out failed requests."""
    from canfar.sessions import AsyncSession  # noqa: PLC0415 - Loads the HTTP stack.

    async def run() -> T:
        async with AsyncSession(errors="ignore") as session:
            return await method(session)

    return asyncio.run(run())


def maximum(model: type[BaseModel], field: str) -> int:
    """Return the largest value that ``model`` accepts for ``field``."""
    metadata = model.model_fields[field].metadata
    return next(rule.le for rule in metadata if hasattr(rule, "le"))


WarningsOption = Annotated[
    bool,
    typer.Option(
        "--debug", help="Warn about missing and unreadable values in the reply."
    ),
]
