"""CLI command to print version information."""

from __future__ import annotations

import platform
import sys
from importlib import metadata
from typing import Annotated

import typer
from rich.table import Table

from canfar import __version__
from canfar.utils.console import emit_cli_active_server_banner, get_console


def callback(
    debug: Annotated[
        bool, typer.Option("--debug", help="Show detailed information for bug reports.")
    ] = False,
) -> None:
    """CANFAR Python Client version information."""
    emit_cli_active_server_banner()
    if not debug:
        get_console().print(f"CANFAR Python Client {__version__}")
        return

    console = get_console()
    console.print("\n[bold blue]CANFAR Python Client Debug Information[/bold blue]")
    table = Table(show_header=False, box=None, padding=(0, 1))
    table.add_column("Field", style="bold green", width=22)
    table.add_column("Value", style="white")
    for row in (
        ("Client Version", __version__),
        ("Source", _get_installation_info()),
        ("", ""),
        ("Python Version", platform.python_version()),
        ("Python Executable", sys.executable),
        ("Python Impl", platform.python_implementation()),
        ("", ""),
        ("Operating System", platform.system()),
        ("OS Version:", platform.release()),
        ("Architecture", platform.machine()),
        ("Platform", platform.platform()),
    ):
        table.add_row(*row)
    console.print(table)

    console.print("\n[bold blue]Key Dependencies[/bold blue]")
    table = Table(box=None)
    table.add_column("Package", style="bold green", width=22)
    table.add_column("Version", style="white")
    for name in ("httpx2", "typer", "rich", "pydantic"):
        table.add_row(name, _get_package_version(name))
    console.print(table)

    console.print(
        "\n[bold blue]Additional Information[/bold blue]\n"
        "• Repository: https://github.com/opencadc/canfar\n"
        "• Issues: https://github.com/opencadc/canfar/issues\n"
        "• Documentation: https://opencadc.github.io/canfar/\n"
        "\n[dim]Please include this information when reporting bugs.[/dim]"
    )


def _get_package_version(name: str) -> str:
    """Return the version of an installed package, or ``not installed``."""
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return "not installed"


def _get_installation_info() -> str:
    """Describe how canfar was installed."""
    try:
        dist = metadata.distribution("canfar")
    except metadata.PackageNotFoundError:
        return "development (not installed)"
    if not dist.files:
        return "unknown"
    development = any(
        str(file).endswith(".egg-link") or "site-packages" not in str(file)
        for file in dist.files
    )
    return "development/editable" if development else "pip/wheel"
