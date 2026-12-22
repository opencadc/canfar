"""Configuration Management."""

from __future__ import annotations

import json

import typer
import yaml
from pydantic_settings.exceptions import SettingsError

from canfar import CONFIG_PATH
from canfar.cli import output
from canfar.cli.machine import OutputOption, begin
from canfar.config.migration import ConfigResetRequiredError
from canfar.errors import ErrorCode, StructuredError
from canfar.models.config import Configuration
from canfar.utils.console import emit_cli_active_server_banner, get_console

config: typer.Typer = typer.Typer()


def _load(mode: output.OutputMode) -> Configuration:
    """Load the persisted configuration, or report why it cannot be read."""
    try:
        return Configuration()
    except ConfigResetRequiredError as error:
        output.fail(output.boundary_failure(error), mode)
    except (OSError, SettingsError, ValueError, yaml.YAMLError) as error:
        output.fail(
            StructuredError(
                code=ErrorCode.CONFIG_INVALID,
                message=f"Configuration could not be loaded: {error}",
                hint="Check the configuration file and retry.",
            ),
            mode,
        )


@config.command("show", help="Display client configuration")
def show(output_format: OutputOption = None) -> None:
    """Display client configuration."""
    mode = begin(output_format)
    cfg = _load(mode)
    if not CONFIG_PATH.exists():
        get_console(stderr=True).print(
            f"[yellow]{CONFIG_PATH} does not exist, showing defaults.[/yellow]"
        )
    if mode is not output.OutputMode.HUMAN:
        output.to_stdout(cfg.model_dump(mode="json", exclude_none=False), mode)
        return

    if CONFIG_PATH.exists():
        get_console().print(f"[dim]{CONFIG_PATH} discovered[/dim]")
    get_console().print(cfg.model_dump(mode="python", exclude_none=True))


def _format_value(value: object) -> str:
    """Format a JSON-safe config value for human display."""
    if isinstance(value, (dict, list)):
        return json.dumps(value, indent=2)
    if value is None:
        return "null"
    return str(value)


@config.command("get")
def get(
    key: str = typer.Argument(..., help="Config key to get in dot notation."),
    output_format: OutputOption = None,
) -> None:
    """Retrieve a config value.

    canfar config get console.width
    canfar config get active.server
    canfar config get servers.canfar.url
    """
    mode = begin(output_format)
    cfg = _load(mode)
    try:
        value = cfg.editor.get(key)
    except (AttributeError, KeyError, IndexError, TypeError, ValueError) as err:
        output.fail(
            StructuredError(
                code=ErrorCode.COMMAND_VALIDATION_FAILED,
                message=f"Configuration key '{key}' could not be read.",
                hint=str(err),
            ),
            mode,
        )

    if mode is output.OutputMode.HUMAN:
        typer.echo(_format_value(value))
    else:
        output.to_stdout(value, mode)


@config.command("set")
def set_value(
    key: str = typer.Argument(..., help="Config key to set in dot notation."),
    value: str = typer.Argument(..., help="Value to set."),
) -> None:
    """Set a config value.

    canfar config set console.width 130
    canfar config set active.authentication cadc
    canfar config set servers.canfar.url https://ws-uv.canfar.net/skaha
    """
    emit_cli_active_server_banner()
    cfg = Configuration()
    try:
        cfg.editor.set(key, yaml.safe_load(value))
        cfg.editor.save()
    except (AttributeError, KeyError, IndexError, TypeError, ValueError) as err:
        get_console(stderr=True).print(f"[bold red]Error:[/bold red] {err}")
        raise typer.Exit(1) from err


@config.command("path", help="Local path of config")
def path() -> None:
    """Local path of config."""
    emit_cli_active_server_banner()
    get_console().print(f"[green]{CONFIG_PATH}[/green]")
