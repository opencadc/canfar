"""CLI command to list canfar sessions."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from typing import Annotated, get_args

import humanize
import typer
from httpx2 import HTTPError
from pydantic import ValidationError
from rich import box
from rich.table import Table

from canfar.cli import output
from canfar.cli.machine import OutputOption, WarningsOption, begin
from canfar.config.migration import ConfigResetRequiredError
from canfar.exceptions.context import AuthContextError, AuthExpiredError
from canfar.hooks.httpx.auth import AuthenticationError
from canfar.models.session import FetchResponse
from canfar.models.types import Kind, Status
from canfar.sessions import AsyncSession
from canfar.utils.console import get_console


async def _fetch_sessions(
    kind: Kind | None,
    status: Status | None,
) -> list[dict[str, str]]:
    """Fetch the Sessions from the Science Platform."""
    async with AsyncSession() as session:
        return await session.fetch(kind=kind, status=status)


def _sanitize_sessions(
    payloads: list[dict[str, str]],
) -> tuple[list[FetchResponse], list[str]]:
    """Return the valid Sessions by start time, and notes about bad values."""
    sessions: list[FetchResponse] = []
    anomalies: list[str] = []
    for payload in payloads:
        try:
            session = FetchResponse.model_validate(payload)
        except ValidationError as err:
            typer.echo(f"Error: {err}", err=True)
            continue
        sessions.append(session)
        anomalies.extend(session.anomalies)

    sessions.sort(key=lambda item: item.startTime or datetime.max.replace(tzinfo=UTC))
    return sessions, anomalies


def _session_table(sessions: list[FetchResponse]) -> Table:
    """Return the Sessions as a table."""
    table = Table(title="CANFAR Sessions", box=box.SIMPLE)
    table.add_column("SESSION ID", style="cyan")
    table.add_column("NAME", style="magenta")
    table.add_column("KIND", style="green")
    table.add_column("STATUS", style="green")
    table.add_column("IMAGE", style="blue")
    table.add_column("CREATED", style="yellow")

    for session in sessions:
        created = "unknown"
        if session.startTime:
            created = humanize.naturaldelta(datetime.now(UTC) - session.startTime)
        table.add_row(
            session.id,
            session.name or session.id,
            session.type,
            session.status,
            session.image,
            created,
        )
    return table


def show(
    everything: Annotated[
        bool,
        typer.Option(
            "--all",
            "-a",
            help="Include every status. The default is Pending and Running.",
        ),
    ] = False,
    quiet: Annotated[
        bool, typer.Option("--quiet", "-q", help="Print only the Session IDs.")
    ] = False,
    kind: Annotated[
        Kind | None,
        typer.Option(
            "--kind",
            "-k",
            metavar="|".join(get_args(Kind)),
            help="List only Sessions of this kind.",
        ),
    ] = None,
    status: Annotated[
        Status | None,
        typer.Option(
            "--status",
            "-s",
            metavar="|".join(get_args(Status)),
            help=(
                "List only Sessions with this status. Any other than Pending and "
                "Running also needs --all."
            ),
        ),
    ] = None,
    debug: WarningsOption = False,
    output_format: OutputOption = None,
) -> None:
    """List your Sessions."""
    mode = begin(output_format)
    if quiet and mode is not output.OutputMode.HUMAN:
        typer.echo(
            "Incompatible flags: --quiet is human-only and cannot be used with "
            "--output json or --output yaml.",
            err=True,
        )
        raise typer.Exit(output.OUTPUT_CONFLICT_EXIT_CODE)

    try:
        payloads = asyncio.run(_fetch_sessions(kind, status))
    except (
        ConfigResetRequiredError,
        AuthExpiredError,
        AuthContextError,
        AuthenticationError,
        HTTPError,
    ) as err:
        output.fail(
            output.boundary_failure(err, transport_message="Unable to list sessions."),
            mode,
        )
    sessions, anomalies = _sanitize_sessions(payloads)
    visible = [
        session
        for session in sessions
        if everything or session.status in {"Pending", "Running"}
    ]

    if mode is not output.OutputMode.HUMAN:
        output.to_stdout(visible, mode)
        return
    if quiet:
        for session in visible:
            get_console().print(session.id)
        return
    if visible or everything:
        get_console().print(_session_table(visible))
    else:
        get_console(stderr=True).print(
            "[yellow]No pending or running sessions found.[/yellow]\n"
            "[dim]Use [italic]--all[/italic] to show all sessions.[/dim]"
        )
    if anomalies and debug:
        output.warnings(anomalies)
