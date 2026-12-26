"""CLI command to display the load of the platform."""

from __future__ import annotations

import asyncio
from typing import Any

from rich import box
from rich.table import Table

from canfar.models.config import Configuration
from canfar.sessions import AsyncSession
from canfar.utils.console import emit_cli_active_server_banner, get_console


def _gauge(usage: object, total: object) -> Table:
    """Return a table with the used and the total amount of one resource."""
    table = Table("Metric", "Value", box=box.MINIMAL, show_header=False)
    table.add_row("Usage", str(usage))
    table.add_row("Total", str(total))
    return table


def get_stats() -> None:
    """Show the load of the platform and its resource limits."""
    emit_cli_active_server_banner()

    async def fetch() -> dict[str, Any]:
        async with AsyncSession() as session:
            return await session.stats()

    data = asyncio.run(fetch())
    cores, ram, gpu = (data.get(key, {}) for key in ("cores", "ram", "gpu"))
    gauges = {
        "CPU": _gauge(
            int(cores.get("requestedCPUCores", -1)),
            int(cores.get("cpuCoresAvailable", -1)),
        ),
        "RAM": _gauge(ram.get("requestedRAM", "N/A"), ram.get("ramAvailable", "N/A")),
    }
    if "gpu" in data:
        gauges["GPU"] = _gauge(
            gpu.get("requestedGPU", "N/A"), gpu.get("gpuAvailable", "N/A")
        )
    table = Table(
        title="CANFAR Platform Load", box=box.SIMPLE, header_style="bold blue"
    )
    for name in gauges:
        table.add_column(name, justify="center")
    table.add_row(*gauges.values())

    console = get_console()
    console.print(table)
    console.print("\n[bold]Maximum Resource Requests[/bold]\n")
    config = Configuration()
    server = config.servers.get(config.active.server or "")
    limits = server.resources if server is not None else None
    if limits is None:
        console.print("Fixed: unknown\nFlexible: unknown")
        return
    for label, mode in (("Fixed", limits.fixed), ("Flexible", limits.flexible)):
        max_cores = mode.cores.max if mode.cores is not None else "unknown"
        max_ram = mode.ram.max if mode.ram is not None else "unknown"
        console.print(f"{label}: {max_cores} Cores & {max_ram} GB")
