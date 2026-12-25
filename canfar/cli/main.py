"""The ``canfar`` command."""

from __future__ import annotations

import logging
import re
import sys
from dataclasses import dataclass, field
from importlib import import_module
from importlib.metadata import EntryPoint, entry_points
from itertools import pairwise
from json import JSONDecodeError
from pathlib import Path  # noqa: TC003 - Typer resolves callback annotations at runtime
from typing import TYPE_CHECKING, Annotated, Any

import typer
from pydantic import ValidationError
from pydantic_settings import SettingsError
from typer.core import TyperCommand, TyperGroup
from typer.main import get_group

import canfar.models.config as config_model
from canfar.cli import output
from canfar.config.migration import ConfigResetRequiredError
from canfar.errors import ErrorCode, StructuredError
from canfar.exceptions.auth import AuthenticationError
from canfar.exceptions.context import AuthContextError, AuthExpiredError
from canfar.exceptions.server import ServerSelectorError
from canfar.utils.console import activate_cli_root, get_console
from canfar.utils.logging import (
    InvalidLogFilePathError,
    InvalidLoggingEnvironmentError,
    LoggingLevel,
    configure_logging,
)

if TYPE_CHECKING:
    from typer._click import HelpFormatter
    from typer._click.core import Command
    from typer._click.core import Context as ClickContext
    from typer._click.shell_completion import CompletionItem


log = logging.getLogger(__name__)

_ROOT_CHILD_ARGS_META_KEY = "canfar.root_child_args"
_MACHINE_OUTPUT = re.compile(r"(?:-\w*o\n?|--output[\n=])(json|yaml)")


def _leaf_output_mode(args: list[str]) -> output.OutputMode:
    """Return the output mode from the raw arguments, before Typer parses them."""
    for arg, following in pairwise([*args, ""]):
        if arg == "--":
            break
        for option in (arg, f"{arg}\n{following}"):
            if match := _MACHINE_OUTPUT.fullmatch(option):
                return output.OutputMode(match[1])
    return output.OutputMode.HUMAN


class _RootTyperGroup(TyperGroup):
    """Group that imports the module of a command only when you run or complete it.

    The help and the completion of ``canfar`` itself show the texts of ``_LazyCommand``.
    The group also keeps the arguments after the command name for ``callback``.
    """

    _listing = False

    def parse_args(self, ctx: ClickContext, args: list[str]) -> list[str]:
        """Keep the arguments of the command for ``callback``."""
        child_args = super().parse_args(ctx, args)
        if ctx.parent is None:
            ctx.meta[_ROOT_CHILD_ARGS_META_KEY] = list(child_args)
        return child_args

    def list_commands(self, ctx: ClickContext) -> list[str]:
        """List the commands in the order of ``_COMMANDS``, and then the plugins."""
        names = [*_COMMANDS, *_plugin_commands(), *super().list_commands(ctx)]
        return list(dict.fromkeys(names))

    def get_command(self, ctx: ClickContext, cmd_name: str) -> Command | None:
        """Return a command, and import its module on first use."""
        lazy = _COMMANDS.get(cmd_name)
        if lazy is None and cmd_name not in self.commands:
            lazy = _plugin_commands().get(cmd_name)
        if lazy is not None and cmd_name not in self.commands:
            if self._listing:
                return lazy.summary(cmd_name)
            self.add_command(lazy.load(cmd_name), cmd_name)
        return super().get_command(ctx, cmd_name)

    def format_help(self, ctx: ClickContext, formatter: HelpFormatter) -> None:
        """Write the help without importing the commands."""
        self._listing = True
        try:
            super().format_help(ctx, formatter)
        finally:
            self._listing = False

    def shell_complete(
        self, ctx: ClickContext, incomplete: str
    ) -> list[CompletionItem]:
        """Complete command names without importing the commands."""
        self._listing = True
        try:
            return super().shell_complete(ctx, incomplete)
        finally:
            self._listing = False


def _attribute(target: str) -> Any:
    """Import a module, and return the attribute that ``module:attribute`` names."""
    module, _, name = target.partition(":")
    return getattr(import_module(module), name)


@dataclass(frozen=True)
class _LazyCommand:
    """A command whose module loads only when you use the command.

    Attributes:
        target: ``module:attribute`` of a built-in command, or the entry point of a
            plugin.
        help: Short help, which ``canfar --help`` shows without loading the module.
        panel: Panel of ``canfar --help`` that lists the command.
        group: Whether ``target`` is a Typer application with subcommands.
        cls: ``module:attribute`` of the class of the command, if it has its own.
        options: More arguments for ``Typer.command`` or ``Typer.add_typer``.
    """

    target: str | EntryPoint
    help: str
    panel: str
    group: bool = False
    cls: str | None = None
    options: dict[str, Any] = field(default_factory=dict)

    def summary(self, name: str) -> TyperCommand:
        """Return a placeholder for the help, without importing the command."""
        return TyperCommand(name, help=self.help, rich_help_panel=self.panel)

    def load(self, name: str) -> Command:
        """Import the command, and build it as Typer builds a registered one."""
        if isinstance(self.target, EntryPoint):
            target = self.target.load()
        else:
            target = _attribute(self.target)
        host = typer.Typer()
        settings: dict[str, Any] = {
            "help": self.help,
            "rich_help_panel": self.panel,
            **self.options,
        }
        if self.cls is not None:
            settings["cls"] = _attribute(self.cls)
        if self.group:
            host.add_typer(target, name=name, **settings)
        else:
            host.command(name, **settings)(target)
        return get_group(host).commands[name]


_HELP_OPTIONS = {"help_option_names": ["-h", "--help"]}

_COMMANDS: dict[str, _LazyCommand] = {
    "login": _LazyCommand(
        "canfar.cli.login:login_command",
        "Log in to an Identity Provider and select a Server.",
        "Authentication and Servers",
    ),
    "auth": _LazyCommand(
        "canfar.cli.auth:auth",
        "Manage your Authentication Records.",
        "Authentication and Servers",
        group=True,
    ),
    "server": _LazyCommand(
        "canfar.cli.server:server",
        "List Servers and select the active one.",
        "Authentication and Servers",
        group=True,
        options={"no_args_is_help": True},
    ),
    "data": _LazyCommand(
        "canfar.cli.data:data",
        "Work with files in remote storage. This command is in beta.",
        "Data",
        group=True,
    ),
    "create": _LazyCommand(
        "canfar.cli.create:creation",
        "Create a Session.",
        "Sessions",
        cls="canfar.cli.create:CreateCommand",
        options={"context_settings": _HELP_OPTIONS, "no_args_is_help": True},
    ),
    "ps": _LazyCommand("canfar.cli.ps:show", "List your Sessions.", "Sessions"),
    "events": _LazyCommand(
        "canfar.cli.events:get_events",
        "Show the events of Sessions.",
        "Sessions",
    ),
    "info": _LazyCommand(
        "canfar.cli.info:get_info", "Show the details of Sessions.", "Sessions"
    ),
    "open": _LazyCommand(
        "canfar.cli.open:open_sessions",
        "Open Sessions in your web browser.",
        "Sessions",
        options={"context_settings": _HELP_OPTIONS, "no_args_is_help": True},
    ),
    "logs": _LazyCommand(
        "canfar.cli.logs:get_logs", "Show the logs of Sessions.", "Sessions"
    ),
    "renew": _LazyCommand(
        "canfar.cli.renew:renew_sessions",
        "Renew Sessions before they expire.",
        "Sessions",
        options={"no_args_is_help": True},
    ),
    "delete": _LazyCommand(
        "canfar.cli.delete:delete_sessions",
        "Delete Sessions by ID.",
        "Sessions",
        options={"no_args_is_help": True},
    ),
    "prune": _LazyCommand(
        "canfar.cli.prune:prune_sessions",
        "Delete Sessions by name, kind, and status.",
        "Sessions",
        cls="canfar.cli.prune:PruneCommand",
        options={"context_settings": _HELP_OPTIONS, "no_args_is_help": True},
    ),
    "stats": _LazyCommand(
        "canfar.cli.stats:get_stats",
        "Show the load of the platform and its resource limits.",
        "Platform",
    ),
    "image": _LazyCommand(
        "canfar.cli.image:image",
        "List Container Images.",
        "Container Images",
        group=True,
        options={"no_args_is_help": True},
    ),
    "registry": _LazyCommand(
        "canfar.cli.registry:registry",
        "Manage your credentials for Container Registries.",
        "Container Images",
        group=True,
        options={"no_args_is_help": True},
    ),
    "config": _LazyCommand(
        "canfar.cli.config:config",
        "Show or change the client configuration.",
        "Client",
        group=True,
        options={"no_args_is_help": True},
    ),
    "version": _LazyCommand(
        "canfar.cli.version:callback", "Show the version of the client.", "Client"
    ),
    "feedback": _LazyCommand(
        "canfar.cli.feedback:callback",
        "Print the link for help, feedback, and bug reports.",
        "Client",
    ),
}
"""Commands of ``canfar``, in the order of its help. Each loads on first use."""


def _plugin_commands() -> dict[str, _LazyCommand]:
    """Return the commands that other packages add under ``canfar.commands``.

    Their names and help texts come from the metadata of those packages. The module of a
    command loads only when you run or complete it. A name that ``canfar`` uses itself
    has no effect.
    """
    selected: dict[str, _LazyCommand] = {}
    for ep in entry_points(group="canfar.commands"):
        if ep.name in _COMMANDS or ep.name in selected or not ep.value:
            continue
        summary = ep.dist.metadata["Summary"] if ep.dist is not None else None
        selected[ep.name] = _LazyCommand(
            ep, summary or "Installed extension.", "Extensions", group=True
        )
    return selected


def callback(
    ctx: typer.Context,
    log_level: Annotated[
        LoggingLevel | None,
        typer.Option(
            "--log-level",
            case_sensitive=False,
            help="Show log messages of this level and above.",
        ),
    ] = None,
    verbose: Annotated[
        int,
        typer.Option(
            "-v",
            count=True,
            help="Show progress. Use -vv for debugging details.",
        ),
    ] = 0,
    log_file: Annotated[
        Path | None,
        typer.Option(
            "--log-file", help="Also write the log to this file, as JSON Lines."
        ),
    ] = None,
) -> None:
    """Set up logging, and print the help when there is no command."""
    activate_cli_root(ctx)
    child_args: list[str] = ctx.meta.get(_ROOT_CHILD_ARGS_META_KEY, [])
    setup_mode = _leaf_output_mode(child_args)

    def report(error: StructuredError, text: str) -> None:
        if setup_mode is output.OutputMode.HUMAN:
            typer.echo(text, err=True)
        else:
            output.to_stderr(error, setup_mode)

    try:
        configure_logging(
            loglevel=log_level,
            verbosity=verbose,
            log_file=log_file,
            warning_writer=lambda error: report(
                error, f"{error.code}: {error.message}"
            ),
        )
    except (InvalidLoggingEnvironmentError, InvalidLogFilePathError) as err:
        report(err.error, str(err))
        raise typer.Exit(2) from err

    if ctx.invoked_subcommand is None:
        get_console().print(ctx.get_help())
        raise typer.Exit(0)


cli: typer.Typer = typer.Typer(
    name="canfar",
    help="Run Sessions and manage files on the CANFAR Science Platform.",
    epilog="For more information, visit https://opencadc.github.io/canfar/latest/",
    callback=callback,
    invoke_without_command=True,
    cls=_RootTyperGroup,
)


def main() -> None:
    """Run the ``canfar`` command.

    Raises:
        SystemExit: With exit code 1, for an error that the command did not report
            itself, such as an expired credential or an invalid setting.
    """
    try:
        cli()
    except Exception as err:
        mode = _leaf_output_mode(sys.argv[1:])
        if isinstance(err, ValidationError) and err.title in {
            _attribute("canfar.client:CLIENT_TITLE"),
            config_model.CONFIG_TITLE,
        }:
            path = config_model.CONFIG_PATH
            if err.title != config_model.CONFIG_TITLE or not path.exists():
                failure = StructuredError(
                    code=ErrorCode.COMMAND_VALIDATION_FAILED,
                    message=output.explain(err),
                    hint="Check the CANFAR_* environment variables and retry.",
                )
                output.fail(failure, mode)
            err = ConfigResetRequiredError.from_validation(path, err)
            err.hint = f"If a CANFAR_* variable sets this value, correct it. {err.hint}"
        if isinstance(err, (OSError, SettingsError)):
            log.debug("The command failed.", exc_info=err)
            failure = StructuredError(
                code=ErrorCode.CONFIG_INVALID,
                message=str(err) or type(err).__name__,
                hint="Check the file or the CANFAR_* variable, then retry.",
            )
            output.fail(failure, mode)
        boundary = (
            AuthExpiredError,
            AuthContextError,
            ConfigResetRequiredError,
            AuthenticationError,
            ServerSelectorError,
            JSONDecodeError,
            _attribute("httpx2:HTTPError"),
        )
        if not isinstance(err, boundary):
            raise
        output.fail(output.boundary_failure(err), mode)


if __name__ == "__main__":
    main()
