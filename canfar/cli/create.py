"""CLI command to create canfar sessions."""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING, Annotated, Any, NoReturn

import typer
from httpx2 import HTTPError
from rich.markup import escape
from typer.core import TyperCommand, TyperOption

from canfar.cli import output
from canfar.cli.machine import OutputOption, begin, maximum
from canfar.config.migration import ConfigResetRequiredError
from canfar.errors import ErrorCode, StructuredError
from canfar.exceptions.context import AuthContextError, AuthExpiredError
from canfar.exceptions.session import RegistryCredentialsRequired
from canfar.helpers.session import registry_headers
from canfar.hooks.httpx.auth import AuthenticationError
from canfar.models.config import Configuration
from canfar.models.http import ServerResources
from canfar.models.session import CreateRequest
from canfar.models.types import Pruneable
from canfar.sessions import AsyncSession
from canfar.utils import funny
from canfar.utils.console import get_console

if TYPE_CHECKING:
    from typer._click.core import Context, Parameter

    from canfar.models.http import ResourceRange

Creatable = Pruneable
"""Kinds of Session that the CLI creates. Only a desktop starts a ``desktop-app``."""


def _parse_environment(env: list[str] | None) -> dict[str, Any]:
    """Return the ``KEY=VALUE`` options as a dictionary."""
    environment: dict[str, Any] = {}
    for item in env or []:
        if "=" not in item:
            message = f"Invalid env variable: {item}"
            raise ValueError(message)
        key, value = item.split("=", 1)
        environment[key] = value
    return environment


_MAX_CORES = maximum(CreateRequest, "cores")
_MAX_RAM_GB = maximum(CreateRequest, "ram")
_MAX_GPUS = maximum(CreateRequest, "gpus")
_MAX_REPLICAS = maximum(CreateRequest, "replicas")

_CPU_HELP = "Number of CPU cores."
_MEMORY_HELP = "Amount of RAM in GB."


def _active_resources() -> ServerResources:
    """Return the saved limits of the active Server, with ``None`` for unknown ones."""
    try:
        config = Configuration()
    except (ConfigResetRequiredError, ValueError):
        return ServerResources()
    server = config.servers.get(config.active.server or "")
    if server is None or server.resources is None:
        return ServerResources()
    return server.resources


def apply_server_limits(params: list[Parameter]) -> None:
    """Limit ``--cpu``, ``--memory`` and ``--gpu`` to what the active Server offers.

    This runs before ``create`` parses its arguments. Typer therefore checks the values
    against the limits of the Server, and shows them in the help. Without a known limit,
    the limit of the client stays.
    """
    resources = _active_resources()
    options = {param.name: param for param in params if isinstance(param, TyperOption)}
    _narrow(options["cpu"], resources.fixed.cores, _MAX_CORES)
    _narrow(options["memory"], resources.fixed.ram, _MAX_RAM_GB)
    _narrow(options["gpu"], resources.gpus, _MAX_GPUS)
    options["cpu"].help = _with_default(_CPU_HELP, resources.flexible.cores)
    options["memory"].help = _with_default(_MEMORY_HELP, resources.flexible.ram)


class CreateCommand(TyperCommand):
    """The ``create`` command, with the limits of the active Server in its options."""

    def get_usage(self, ctx: Context) -> str:
        """Return a usage line that shows the ``--`` before the command."""
        return f"Usage: {ctx.command_path} [OPTIONS] KIND IMAGE [-- CMD [ARGS]...]"

    def parse_args(self, ctx: Context, args: list[str]) -> list[str]:
        """Apply the saved limits before Typer checks the options or prints the help."""
        apply_server_limits(self.params)
        return super().parse_args(ctx, args)


def _narrow(option: TyperOption, bounds: ResourceRange | None, maximum: int) -> None:
    """Limit ``option`` to the values that the client and the Server both allow.

    When the Server offers nothing, such as no GPUs, this allows only ``0``.
    """
    low, high = 1, maximum
    if bounds is not None:
        low, high = max(low, bounds.min), min(high, bounds.max)
        if low > high:
            low = high = 0
    # Typer validates against parameter_info; help reads option.min/max.
    info = option.type_descriptor.parameter_info
    info.min = option.min = low
    info.max = option.max = high


def _with_default(text: str, bounds: ResourceRange | None) -> str:
    """Add the limit of a flexible Session to the help text, as the default.

    Typer puts a text in ``show_default`` into parentheses, so the default is part of
    the help text instead.
    """
    flexible = (
        f"flexible ≤ {bounds.max}"
        if bounds is not None
        else "flexible, set by the Server"
    )
    return f"{text} [dim]{escape(f'[default: {flexible}]')}[/dim]"


async def _create_sessions(request: CreateRequest) -> list[str]:
    """Create the requested Sessions on the selected Science Platform Server."""
    async with AsyncSession(errors="ignore") as session:
        return await session.create(request)


def _reject(
    err: Exception, message: str, hint: str, mode: output.OutputMode
) -> NoReturn:
    """Report invalid launch options, and exit. People see the text of ``err``."""
    output.fail(
        StructuredError(
            code=ErrorCode.COMMAND_VALIDATION_FAILED, message=message, hint=hint
        ),
        mode,
        f"[bold red]Error: {escape(output.explain(err))}[/bold red]",
    )


def _require_registry_credential(
    request: CreateRequest, mode: output.OutputMode
) -> None:
    """Stop a private launch without a credential, saved or in the environment."""
    variables = "CANFAR_REGISTRY__USERNAME and CANFAR_REGISTRY__SECRET."
    try:
        registry_headers(Configuration(), request)
    except ConfigResetRequiredError as err:
        output.fail(output.boundary_failure(err), mode)
    except RegistryCredentialsRequired as err:
        hint = f"Run `canfar registry login {err.host}`, or set {variables}"
        _reject(err, str(err), hint, mode)
    except ValueError as err:
        _reject(err, str(err), f"Check {variables}", mode)


def _render_create_result(
    session_ids: list[str],
    request: CreateRequest,
    mode: output.OutputMode,
) -> None:
    """Print the result of a launch."""
    if session_ids and mode is not output.OutputMode.HUMAN:
        output.to_stdout(session_ids, mode)
        return
    if session_ids:
        text = f"session '{request.name}' (ID: {session_ids[0]})[/bold green]"
        if len(session_ids) > 1:
            text = (
                f"{len(session_ids)} sessions named '{request.name}':[/bold green]\n"
                + "\n".join(f"  - {session_id}" for session_id in session_ids)
            )
        get_console().print(f"[bold green]Successfully created {text}")
        return

    host = request.registry_host
    registry = (
        "The registry may have rejected the credential. Check `canfar registry "
        f"ls`, and run `canfar registry login {host}` to replace it."
        if request.private
        else f"If the image is private, run `canfar registry login {host}` and "
        "rerun with --private."
    )
    failure = StructuredError(
        code=ErrorCode.TRANSPORT_FAILURE,
        message="Failed to create session(s).",
        hint=(
            "No session IDs were returned. Run `canfar --log-level debug create` "
            "for library logs, or set a longer client timeout (environment "
            "variable CANFAR_TIMEOUT, in seconds) for slow HTTP responses. "
            "Check `canfar ps --all` before retrying: a request may have been "
            "accepted even if its response was lost. For accepted IDs, use "
            "`canfar events SESSION_ID` to inspect image pulls or admission. "
            f"{registry}"
        ),
    )
    output.fail(failure, mode)


def creation(  # noqa: PLR0917
    kind: Annotated[Creatable, typer.Argument(help="Kind of the Session.")],
    image: Annotated[
        str, typer.Argument(help="Container Image, such as skaha/astroml:latest.")
    ],
    command: Annotated[
        list[str] | None,
        typer.Argument(
            help="Command to run in the Session, with its arguments.",
            metavar="CMD [ARGS]...",
        ),
    ] = None,
    name: Annotated[
        str, typer.Option("--name", "-n", help="Name of the Session.")
    ] = funny.name(),
    cpu: Annotated[
        int | None,
        typer.Option(
            "--cpu",
            "-c",
            help=_with_default(_CPU_HELP, None),
            min=1,
            max=_MAX_CORES,
        ),
    ] = None,
    memory: Annotated[
        int | None,
        typer.Option(
            "--memory",
            "-m",
            help=_with_default(_MEMORY_HELP, None),
            min=1,
            max=_MAX_RAM_GB,
        ),
    ] = None,
    gpu: Annotated[
        int | None,
        typer.Option("--gpu", "-g", help="Number of GPUs.", min=1, max=_MAX_GPUS),
    ] = None,
    env: Annotated[
        list[str] | None,
        typer.Option(
            "--env",
            "-e",
            help="Set an environment variable. Repeat the option for more.",
            metavar="KEY=VALUE",
        ),
    ] = None,
    replicas: Annotated[
        int,
        typer.Option(
            "--replicas",
            "-r",
            help="Number of Sessions to create.",
            min=1,
            max=_MAX_REPLICAS,
        ),
    ] = 1,
    debug: Annotated[
        bool, typer.Option("--debug", help="Print the request before sending it.")
    ] = False,
    private: Annotated[
        bool,
        typer.Option(
            "--private",
            help=(
                "Use your registry credential, for a private image. Save it with "
                "`canfar registry login`, or set CANFAR_REGISTRY__USERNAME and "
                "CANFAR_REGISTRY__SECRET. Name the image as HOST/PROJECT/IMAGE."
            ),
        ),
    ] = False,
    dry: Annotated[
        bool,
        typer.Option(
            "--dry-run", help="Check and print the request without sending it."
        ),
    ] = False,
    output_format: OutputOption = None,
) -> None:
    """Create a Session."""
    mode = begin(output_format)
    if dry and mode is not output.OutputMode.HUMAN:
        typer.echo(
            "Incompatible flags: --dry-run cannot be used with --output json or "
            "--output yaml.",
            err=True,
        )
        raise typer.Exit(output.OUTPUT_CONFLICT_EXIT_CODE)

    cmd, args = (command[0], " ".join(command[1:])) if command else (None, "")

    try:
        environment = _parse_environment(env)
        request = CreateRequest(
            name=name,
            image=image,
            cores=cpu,
            ram=memory,
            kind=kind,
            gpus=gpu or None,
            cmd=cmd or None,
            args=args or None,
            env=environment or None,
            replicas=replicas,
            private=private,
        )
    except ValueError as err:
        _reject(
            err,
            "Session request validation failed.",
            "Check the create arguments and retry.",
            mode,
        )

    if request.private:
        _require_registry_credential(request, mode)

    if dry or debug:
        (get_console() if dry else get_console(stderr=True)).print(
            "[dim]Debug: Parsed parameters:[/dim]\n"
            f"[dim]  Kind: {kind}[/dim]\n"
            f"[dim]  Image: {image}[/dim]\n"
            f"[dim]  Resolved image: {request.image}[/dim]\n"
            f"[dim]  Private: {private}[/dim]\n"
            f"[dim]  Name: {name}[/dim]\n"
            f"[dim]  CPUs: {cpu}[/dim]\n"
            f"[dim]  Memory: {memory}GB[/dim]\n"
            f"[dim]  GPU: {gpu}[/dim]\n"
            f"[dim]  Env: {environment}[/dim]\n"
            f"[dim]  Replicas: {replicas}[/dim]\n"
            f"[dim]  Command: {cmd}[/dim]\n"
            f"[dim]  Arguments: {args}[/dim]"
            + ("\n[yellow]Dry run complete.[/yellow]" if dry else "")
        )
    if dry:
        return

    try:
        session_ids = asyncio.run(_create_sessions(request))
    except KeyboardInterrupt:
        output.fail(
            StructuredError(
                code=ErrorCode.COMMAND_CANCELLED,
                message="Operation cancelled by user.",
                hint="Retry the command when ready.",
            ),
            mode,
            "\n[bold yellow]Operation cancelled by user.[/bold yellow]",
            code=130,
        )
    except (
        ConfigResetRequiredError,
        AuthExpiredError,
        AuthContextError,
        AuthenticationError,
        HTTPError,
    ) as err:
        output.fail(
            output.boundary_failure(
                err, transport_message="Unable to create session(s)."
            ),
            mode,
            f"[bold red]Error: {escape(str(err))}[/bold red]",
        )

    _render_create_result(session_ids, request, mode)
