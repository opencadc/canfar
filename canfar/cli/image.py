"""CLI command to list CANFAR images."""

from __future__ import annotations

from typing import TYPE_CHECKING, Annotated, get_args

import typer
from rich import box
from rich.table import Table
from rich.text import Text

from canfar.images import Images
from canfar.models.types import Kind
from canfar.utils.console import emit_cli_active_server_banner, get_console

if TYPE_CHECKING:
    from canfar.models.containers import Image

image = typer.Typer(
    name="image",
    no_args_is_help=True,
)

KIND_ORDER: list[str] = list(get_args(Kind))
KIND_STYLES: dict[str, str] = {
    "desktop": "#2aa198",
    "notebook": "#859900",
    "carta": "#6c71c4",
    "headless": "#268bd2",
    "firefly": "#6c71c4",
    "desktop-app": "#6c71c4",
    "contributed": "#b58900",
}


def _short_digest(digest: str) -> str:
    return (digest.partition(":")[2] or digest)[:12] or "unknown"


def _sort_kinds(kinds: list[str]) -> list[str]:
    rank = {kind: index for index, kind in enumerate(KIND_ORDER)}
    return sorted(set(kinds), key=lambda kind: (rank.get(kind, len(rank)), kind))


def _format_kinds(kinds: list[str]) -> Text:
    if not kinds:
        return Text("unknown")
    text = Text()
    for kind in _sort_kinds(kinds):
        text.append(f" {kind} ", style=KIND_STYLES.get(kind, "white on #dc322f"))
        text.append(" ")
    return text


@image.command("ls")
def ls(
    kind: Annotated[
        Kind | None,
        typer.Option(
            "--kind",
            "-k",
            metavar="|".join(get_args(Kind)),
            help="List only images for this kind of Session.",
        ),
    ] = None,
) -> None:
    """List the Container Images of the active Server."""
    emit_cli_active_server_banner()
    payload: list[Image] = Images().details()
    images = [image for image in payload if not kind or kind in image.types]
    if not images:
        get_console(stderr=True).print("[yellow]No images found.[/yellow]")
        return

    server, _, name = images[0].id.partition("/")
    table = Table(
        title=f"CANFAR Registry Server: {server if name else 'unknown'}",
        box=box.SIMPLE,
        header_style="bold cyan",
    )
    table.add_column("IMAGE", style="cyan")
    table.add_column("ID", style="magenta")
    table.add_column("KIND", style="green")
    for image in images:
        name = image.id.partition("/")[2] or image.id
        table.add_row(name, _short_digest(image.digest), _format_kinds(image.types))
    get_console().print(table)
