"""CLI commands for Authentication Records."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING, Annotated

import humanize
import typer
from rich import box
from rich.prompt import Confirm
from rich.table import Table

from canfar import authentication, server
from canfar.authentication import show as auth_show
from canfar.cli import output
from canfar.cli.machine import OutputOption, begin
from canfar.cli.prompts import select_server
from canfar.config.migration import ConfigResetRequiredError
from canfar.idp import get_idp
from canfar.models.config import Configuration
from canfar.utils.console import emit_cli_active_server_banner, get_console

if TYPE_CHECKING:
    from canfar.models.auth import Authentication
    from canfar.models.http import Server

IdpArgument = Annotated[str, typer.Argument(help="Identity Provider, such as cadc.")]

auth = typer.Typer(
    name="auth",
    help="Manage your Authentication Records.",
    no_args_is_help=False,
    invoke_without_command=True,
    rich_markup_mode="rich",
)


def _format_expiry(expiry: float | None) -> str:
    """Return the time until the expiry as text, or ``N/A`` when it is unknown."""
    if expiry is None:
        return "N/A"
    when = datetime.fromtimestamp(expiry, tz=UTC)
    return humanize.naturaltime(when)


def _prompt_server_selector(servers: list[Server]) -> str:
    """Return the URI of the server the user selects."""
    selectable = [server for server in servers if server.uri is not None]
    selected = select_server(selectable)
    if len(selectable) == 1:
        get_console().print(
            f"[green]✓[/green] Auto-selected server {selected.name or selected.uri}",
        )
    return str(selected.uri)


def _render_auth_show_table(summary: Authentication) -> None:
    """Print the active Authentication Record as a table."""
    table = Table(title="Active Authentication", show_lines=True, box=box.SIMPLE)
    table.add_column("Field", style="cyan")
    table.add_column("Value", style="magenta")
    table.add_row("IDP", summary.idp)
    table.add_row("Name", summary.name)
    table.add_row("Mode", summary.mode)
    table.add_row("Expiry", _format_expiry(summary.expiry))
    table.add_row("Server", summary.server or "N/A")
    get_console().print(table)


def _render_auth_list_table(summaries: list[Authentication]) -> None:
    """Print the saved Authentication Records as a table."""
    table = Table(
        title="Saved Authentication Records",
        show_lines=True,
        box=box.SIMPLE,
    )
    table.add_column("Active", justify="center", style="cyan")
    table.add_column("IDP", style="magenta")
    table.add_column("Mode", justify="center", style="green")
    table.add_column("Server", style="blue")

    for summary in summaries:
        table.add_row(
            "✅" if summary.active else "",
            summary.idp,
            summary.mode,
            summary.server or "N/A",
        )
    get_console().print(table)


@auth.callback(invoke_without_command=True)
def auth_default(
    ctx: typer.Context,
    output_format: OutputOption = None,
) -> None:
    """Show the active Authentication Record and its Server."""
    if ctx.invoked_subcommand is None:
        auth_show_command(output_format)
    elif output_format is not None:
        typer.echo(
            "Place --output json or --output yaml after the subcommand.",
            err=True,
        )
        raise typer.Exit(output.OUTPUT_CONFLICT_EXIT_CODE)


@auth.command("show")
def auth_show_command(
    output_format: OutputOption = None,
) -> None:
    """Show the active Authentication Record and its Server."""
    mode = begin(output_format)
    try:
        summary = auth_show()
    except ConfigResetRequiredError as exc:
        output.fail(output.boundary_failure(exc), mode)
    except authentication.AuthenticationError as exc:
        output.fail(exc.error, mode)
    if mode is output.OutputMode.HUMAN:
        _render_auth_show_table(summary)
    else:
        output.to_stdout(summary, mode)


@auth.command("ls")
def auth_list_command(
    output_format: OutputOption = None,
) -> None:
    """List your Authentication Records."""
    mode = begin(output_format)
    try:
        summaries = authentication.list()
    except ConfigResetRequiredError as exc:
        output.fail(output.boundary_failure(exc), mode)
    if mode is output.OutputMode.HUMAN:
        _render_auth_list_table(summaries)
    else:
        output.to_stdout(summaries, mode)


@auth.command("use")
def auth_use_command(
    idp: IdpArgument,
) -> None:
    """Make another Authentication Record the active one."""
    emit_cli_active_server_banner()
    config = Configuration()

    try:
        get_idp(idp)
    except KeyError as exc:
        output.abort(exc)
    if idp not in config.authentication:
        output.abort(f"Authentication record for IDP '{idp}' not found.")

    try:
        try:
            activation = server.activate(idp, config=config)
        except server.ServerSelectionRequiredError as exc:
            selector = _prompt_server_selector(exc.servers)
            activation = server.activate(idp, selector, config=config)
    except (
        server.ServerDiscoveryError,
        server.ServerFetchError,
        server.ServerSelectorError,
    ) as exc:
        output.abort(exc)

    console = get_console()
    if activation.reason in {"remembered", "single"}:
        selected = activation.server
        console.print(
            f"[green]✓[/green] Auto-selected server "
            f"{selected.name or selected.uri or ''}",
        )
    console.print(
        f"[green]✓[/green] Switched active authentication to [bold]{idp}[/bold]",
    )


@auth.command("rm")
def auth_remove_command(
    idp: IdpArgument,
    force: Annotated[
        bool,
        typer.Option("-f", "--force", help="Delete the active record without asking."),
    ] = False,
) -> None:
    """Delete an Authentication Record and its Servers."""
    emit_cli_active_server_banner()
    config = Configuration()
    if config.active.authentication == idp and not force:
        should_remove = Confirm.ask(
            f"Remove active authentication '{idp}'?",
            default=False,
        )
        if not should_remove:
            get_console(stderr=True).print("[yellow]Removal cancelled[/yellow]")
            raise typer.Exit(0)
        force = True

    try:
        authentication.remove(idp, force=force)
    except authentication.AuthenticationError as exc:
        output.fail(exc.error, output.OutputMode.HUMAN)
    except KeyError as exc:
        output.abort(exc)

    get_console().print(
        f"[green]✓[/green] Removed authentication for [bold]{idp}[/bold]"
    )


@auth.command("purge")
def auth_purge_command(
    force: Annotated[
        bool,
        typer.Option(
            "--force", help="Required, so that you cannot do this by accident."
        ),
    ] = False,
) -> None:
    """Delete all Authentication Records and their Servers."""
    emit_cli_active_server_banner()
    if not force:
        output.abort("Authentication purge requires --force.")
    authentication.purge(force=True)
    get_console().print("[green]✓[/green] Authentication and server state reset")
