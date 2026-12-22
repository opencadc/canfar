"""The ``canfar data`` commands, which come from the ``fss_cli`` package."""

from __future__ import annotations

from itertools import takewhile
from typing import TYPE_CHECKING, Any

import typer
from typer.core import TyperGroup
from typer.main import get_group

if TYPE_CHECKING:
    from typer._click.core import Command, Context

_DATA_GROUP_META_KEY = "canfar.data_group"
_DATA_ARGS_META_KEY = "canfar.data_args"

_BETA = "CANFAR Data is in beta. Share feedback with `canfar feedback`."

_OPERANDS = (
    "Write every path as IDENTIFIER:/PATH, such as vault:/USER/data.fits. "
    "For files on this computer, write local:/PATH, such as local:/tmp/."
)
"""How to write a path. The help of ``fss_cli`` does not explain it."""

_LOCAL_HINT = (
    "Hint: name files on this computer local:/PATH, for example local:/tmp/. "
    "Run `canfar data COMMAND --help` for the configured identifiers."
)


def group() -> TyperGroup:
    """Return the ``fss_cli`` commands with the storage and the help text of CANFAR."""
    from fss_cli import App  # noqa: PLC0415

    from canfar.storage import _sources  # noqa: PLC0415

    sources = _sources()
    commands = get_group(
        App(
            sources,
            capabilities={"recursion": {"copy": True, "remove": False}},
        ).typer_app
    )
    epilog = f"{_BETA} {_OPERANDS} Identifiers: {', '.join(sources)}."
    for command in commands.commands.values():
        command.epilog = epilog
    return commands


def _looks_local(argument: str) -> bool:
    """Return whether an operand looks like a bare path on this computer."""
    if argument.startswith(("/", "~", ".")):
        return True
    head, slash, _ = argument.partition("/")
    return bool(slash) and ":" not in head


class _DataGroup(TyperGroup):
    """Load the ``fss_cli`` commands on first use, so that an import reads no file."""

    @staticmethod
    def _delegate(ctx: Context) -> TyperGroup:
        resolved = ctx.meta.get(_DATA_GROUP_META_KEY)
        if resolved is None:
            resolved = group()
            ctx.meta[_DATA_GROUP_META_KEY] = resolved
        assert isinstance(resolved, TyperGroup)
        return resolved

    def list_commands(self, ctx: Context) -> list[str]:
        """List the ``fss_cli`` commands."""
        return self._delegate(ctx).list_commands(ctx)

    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:
        """Return one ``fss_cli`` command."""
        return self._delegate(ctx).get_command(ctx, cmd_name)

    def parse_args(self, ctx: Context, args: list[str]) -> list[str]:
        """Keep the arguments, so that ``invoke`` can look for a local path."""
        ctx.meta[_DATA_ARGS_META_KEY] = list(args)
        return super().parse_args(ctx, args)

    def invoke(self, ctx: Context) -> Any:
        """Run the command, and add a hint when it rejects a bare local path."""
        try:
            return super().invoke(ctx)
        except typer.Exit as exit_:
            arguments = ctx.meta.get(_DATA_ARGS_META_KEY, [])
            operands = takewhile(lambda argument: argument != "--", arguments)
            if exit_.exit_code == 2 and any(map(_looks_local, operands)):
                typer.echo(_LOCAL_HINT, err=True)
            raise


data = typer.Typer(
    cls=_DataGroup,
    help="Work with files in remote storage. This command is in beta.",
    epilog=f"{_BETA} {_OPERANDS}",
    add_completion=False,
    no_args_is_help=True,
)
