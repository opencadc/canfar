"""CLI command to get information for canfar sessions."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from typing import Any

import humanize
from pydantic import ValidationError
from rich import box
from rich.table import Table

from canfar.cli import output
from canfar.cli.machine import (  # noqa: TC001 - Typer reads them at runtime
    SessionIds,
    WarningsOption,
)
from canfar.models.session import FetchResponse
from canfar.sessions import AsyncSession
from canfar.utils.console import emit_cli_active_server_banner, get_console

ALL_FIELDS: dict[str, str] = {
    "id": "Session ID",
    "name": "Name",
    "status": "Status",
    "type": "Type",
    "image": "Image",
    "userid": "User ID",
    "startTime": "Start Time",
    "expiryTime": "Expiry Time",
    "connectURL": "Connect URL",
    "runAsUID": "UID",
    "runAsGID": "GID",
    "supplementalGroups": "Groups",
    "appid": "App ID",
}


def _format(field: str, value: Any) -> str:
    """Format the value for display."""
    if value in (None, "", []):
        return "[italic]Unknown[/italic]"
    if field == "startTime" and isinstance(value, datetime):
        return humanize.naturaltime(value)
    if field == "expiryTime" and isinstance(value, datetime):
        now = datetime.now(UTC)
        return humanize.precisedelta(value - now, minimum_unit="hours")
    return str(value)


_SCALES = {
    "Mi": 1 / 1024,
    "mi": 1 / 1024,
    "M": 1 / 1024,
    "m": 1 / 1000,
    "Gi": 1.0,
    "gi": 1.0,
    "G": 1.0,
}
"""Factors that turn memory into gibibytes and CPU millicores into cores."""


def _number(value: object) -> float:
    """Return a quantity such as ``512Mi`` as a number, or 0 when it is not one."""
    text = str(value).strip()
    unit = next(filter(text.endswith, _SCALES), "")
    try:
        return float(text.removesuffix(unit)) * _SCALES.get(unit, 1.0)
    except ValueError:
        return 0.0


def _utilization(
    data: FetchResponse, used_field: str, requested_field: str, unit: str
) -> str:
    """Calculate and format resource utilization."""
    used, requested = getattr(data, used_field), getattr(data, requested_field)
    if not data.isFixedResources:
        if used in (None, "<none>", "", []):
            return "[italic]Unknown[/italic]"
        return f"{used} {unit}"
    limit = _number(requested)
    if limit == 0:
        return "[italic]Not Requested[/italic]"
    return f"{_number(used) / limit * 100:.0f}% [italic]of {requested} {unit}[/italic]"


def _display(session_info: dict[str, Any], debug: bool = False) -> None:
    """Display information for a single session."""
    try:
        data = FetchResponse.model_validate(session_info)
    except ValidationError as err:
        session_id = str(session_info.get("id", "<unknown>"))
        details = err.errors()[0]["msg"] if err.errors() else str(err)
        fallback = {
            "id": session_id,
            "type": str(session_info.get("type", "Unknown") or "Unknown"),
            "status": str(session_info.get("status", "Unknown") or "Unknown"),
            "name": session_info.get("name") or session_id,
            "isFixedResources": session_info.get("isFixedResources", True),
        }
        data = FetchResponse.model_validate(fallback)
        data.anomalies.append(
            f"{session_id}: encountered validation issues ({details})"
        )

    table = Table(
        title=f"CANFAR Session Info for {data.id}", box=box.SIMPLE, show_header=False
    )
    table.add_column("Field", style="bold magenta")
    table.add_column("Value", overflow="fold")
    for field, header in ALL_FIELDS.items():
        table.add_row(header, _format(field, getattr(data, field)))
    for header, *usage in (
        ("CPU Usage", "cpuCoresInUse", "requestedCPUCores", "core(s)"),
        ("RAM Usage", "ramInUse", "requestedRAM", "GB"),
        ("GPU Usage", "gpuRAMInUse", "requestedGPUCores", "core(s)"),
    ):
        table.add_row(header, _utilization(data, *usage))
    get_console().print(table)

    if debug and data.anomalies:
        output.warnings(data.anomalies)


def get_info(session_ids: SessionIds, debug: WarningsOption = False) -> None:
    """Get detailed information about one or more sessions."""
    emit_cli_active_server_banner()

    async def fetch() -> list[dict[str, Any]]:
        async with AsyncSession(errors="ignore") as session:
            return await session.info(ids=session_ids)

    sessions = asyncio.run(fetch())
    if not sessions:
        get_console(stderr=True).print(
            "[yellow]No information found for the specified session(s).[/yellow]"
        )
    for session in sessions:
        _display(session, debug=debug)
