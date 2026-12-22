"""Grid that shows the progress of a Server discovery in the terminal."""

from __future__ import annotations

import threading
import time
from collections import Counter
from typing import TYPE_CHECKING

from rich.columns import Columns
from rich.text import Text

if TYPE_CHECKING:
    from collections.abc import Iterator

    from rich.console import Console, ConsoleOptions, RenderableType, RenderResult

    from canfar.models.registry import ProbeStatus, ServerProbe

REFRESH_PER_SECOND = 1
"""How often the live grid redraws."""

_STYLES: dict[ProbeStatus, tuple[str, str, str, str]] = {
    "connected": ("■", "+", "green", "discovered"),
    "timeout": ("■", "~", "yellow", "timeout"),
    "unreachable": ("■", "x", "grey42", "unreachable"),
    "error": ("■", "!", "red", "failed"),
    "pending": ("□", ".", "dim", "pending"),
}
"""Square, character without color, color, and label of each state."""

_RANK: dict[ProbeStatus, int] = {
    "pending": 0,
    "timeout": 1,
    "unreachable": 1,
    "error": 1,
    "connected": 2,
}
"""Order of the states. A Server that several registries list shows its best one."""


class DiscoveryGrid:
    """Grid that shows the state of each Server while the discovery runs.

    Pass ``update`` to ``discover`` as ``on_probe``, and render the grid with
    ``rich.live.Live``. The Servers stay in the order of their names while their states
    change. ``finish`` stops the clock, and replaces the progress line with a summary.
    With one Server, the grid has only that line. A console without color, such as a
    pipe or one with ``NO_COLOR``, shows a different character for each state.

    Args:
        idp: Identity Provider whose Servers the discovery looks for.
        timeout: Seconds that each request may wait for the Server.
        names: Show the Server Name next to each square.
        retry: Command that runs the discovery with a longer timeout. The summary
            suggests it when a Server did not answer in time.
    """

    def __init__(
        self,
        idp: str,
        *,
        timeout: int,
        names: bool = False,
        retry: str | None = None,
    ) -> None:
        self._idp = idp
        self._timeout = timeout
        self._names = names
        self._retry = retry
        self._lock = threading.Lock()
        self._probes: dict[str, ServerProbe] = {}
        self._started = time.perf_counter()
        self._elapsed: float | None = None

    def update(self, probe: ServerProbe) -> None:
        """Set the state of a Server.

        When several registries list a Server, its best state stays. ``pending`` never
        replaces a final state.
        """
        with self._lock:
            current = self._probes.get(probe.name)
            if current is None or _RANK[probe.status] >= _RANK[current.status]:
                self._probes[probe.name] = probe

    def finish(self) -> None:
        """Stop the clock, and show the summary instead of the progress line."""
        with self._lock:
            if self._elapsed is None:
                self._elapsed = time.perf_counter() - self._started

    def __rich_console__(
        self,
        console: Console,
        options: ConsoleOptions,
    ) -> RenderResult:
        """Render the grid, with a blank line above and below it."""
        lines = list(self._lines(console))
        if lines:
            yield Text()
            yield from lines
            yield Text()

    def _lines(self, console: Console) -> Iterator[RenderableType]:
        """Yield squares and legend for several Servers, then progress or summary."""
        with self._lock:
            probes = sorted(
                self._probes.values(),
                key=lambda probe: (probe.name.casefold(), probe.name),
            )
            elapsed = self._elapsed
            running = time.perf_counter() - self._started
        if not probes:
            if elapsed is None:
                yield Text(f"Discovering {self._idp} servers... {running:.0f}s", "dim")
            return

        counts = Counter(probe.status for probe in probes)
        if len(probes) > 1:
            mono = console.no_color or console.color_system is None
            yield self._grid(probes, mono=mono)
            yield Text("   ").join(
                Text.assemble(
                    self._glyph(status, mono=mono), f" {counts[status]} {label}"
                )
                for status, (*_, label) in _STYLES.items()
                if status != "pending" or counts[status]
            )
        total = f"{len(probes)} {'server' if len(probes) == 1 else 'servers'}"
        if elapsed is None:
            yield Text(f"Checking {total}... {running:.0f}s", "dim")
        elif counts["pending"]:
            yield Text(
                f"Stopped after {elapsed:.1f}s; {counts['pending']} of {total} "
                "not checked.",
                "dim",
            )
        else:
            yield Text(
                f"Checked {total} in {elapsed:.1f}s with a {self._timeout}s "
                "request timeout.",
                "dim",
            )
            if counts["timeout"] and self._retry is not None:
                yield Text(
                    f"{counts['timeout']} timed out. To wait longer, run {self._retry}",
                    "italic grey50",
                )

    def _grid(self, probes: list[ServerProbe], *, mono: bool) -> RenderableType:
        """Return one square for each Server, with its name if ``names`` is set."""
        if not self._names:
            return Text(" ").join(
                self._glyph(probe.status, mono=mono) for probe in probes
            )
        return Columns(
            [
                Text.assemble(
                    self._glyph(probe.status, mono=mono),
                    " ",
                    (probe.name, "" if probe.status == "connected" else "dim"),
                )
                for probe in probes
            ],
            padding=(0, 3),
        )

    @staticmethod
    def _glyph(status: ProbeStatus, *, mono: bool) -> Text:
        """Return the colored square of a state, or its character without color."""
        square, glyph, color, _ = _STYLES[status]
        return Text(glyph) if mono else Text(square, color)
