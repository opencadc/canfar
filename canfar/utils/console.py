"""Consoles that print the output of the CLI."""

from __future__ import annotations

from contextvars import ContextVar
from functools import lru_cache
from typing import TYPE_CHECKING

from rich.console import Console

from canfar.config.migration import ConfigResetRequiredError
from canfar.models.config import Configuration

if TYPE_CHECKING:
    from typer.models import Context

_CLI_ROOT_ACTIVE: ContextVar[bool] = ContextVar("canfar_cli_root_active", default=False)


@lru_cache(maxsize=2)
def get_console(*, stderr: bool = False) -> Console:
    """Return a Rich console with the width from the configuration."""
    try:
        width = Configuration().console.width
    except (ConfigResetRequiredError, OSError, ValueError):
        # The error for an unreadable config file prints through this console.
        width = None
    return Console(width=width, stderr=stderr)


def activate_cli_root(ctx: Context) -> None:
    """Remember that the ``canfar`` command is running, until ``ctx`` closes."""
    token = _CLI_ROOT_ACTIVE.set(True)
    ctx.call_on_close(lambda: _CLI_ROOT_ACTIVE.reset(token))


def emit_cli_active_server_banner() -> None:
    """Print the name of the active Server if the ``canfar`` command is running."""
    if not _CLI_ROOT_ACTIVE.get():
        return
    cfg = Configuration()
    if cfg.console.banner:
        get_console().print(f"@{cfg.active.server or 'unknown'}", style="dim underline")
