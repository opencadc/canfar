"""Shared option declarations for CLI commands."""

from __future__ import annotations

from typing import TYPE_CHECKING, Annotated, Literal

import typer

from canfar.cli import output
from canfar.utils.console import emit_cli_active_server_banner

if TYPE_CHECKING:
    from pydantic import BaseModel

OutputOption = Annotated[
    Literal["json", "yaml"] | None,
    typer.Option(
        "-o",
        "--output",
        metavar="json|yaml",
        help="Emit machine-readable JSON or YAML on stdout.",
    ),
]
"""Leaf command option for selecting machine output format."""

SessionIds = Annotated[list[str], typer.Argument(help="One or more session IDs.")]
"""Session IDs that a command reads."""


def resolve_mode(output_format: str | None) -> output.OutputMode:
    """Resolve machine output mode from the leaf output option."""
    return output.OutputMode(output_format or output.OutputMode.HUMAN)


def begin(output_format: str | None) -> output.OutputMode:
    """Resolve the output mode, showing the active Server above human output."""
    mode = resolve_mode(output_format)
    if mode is output.OutputMode.HUMAN:
        emit_cli_active_server_banner()
    return mode


def maximum(model: type[BaseModel], field: str) -> int:
    """Return the largest value ``model`` accepts for ``field``, for option ranges."""
    metadata = model.model_fields[field].metadata
    return next(rule.le for rule in metadata if hasattr(rule, "le"))


WarningsOption = Annotated[
    bool, typer.Option("--debug", help="Show Session response warnings.")
]
"""Option that lists what a Session response omitted or malformed."""
