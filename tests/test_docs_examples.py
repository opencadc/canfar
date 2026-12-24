"""Run the Python examples of the docs against a mock Science Platform."""

from __future__ import annotations

import ast
import asyncio
import os
import re
import subprocess
import sys
import time
import traceback
from typing import TYPE_CHECKING, Any

import pytest

from canfar.helpers import distributed
from tests.helpers.platform import Platform
from tests.test_skills import DOCS, ROOT, _blocks

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    import httpx2

PAGES = [
    path
    for path in sorted([*DOCS.rglob("*.md"), ROOT / "README.md"])
    if "```python" in path.read_text(encoding="utf-8")
    and not {"agents", "releases"} & {*path.relative_to(ROOT).parts}
    and path.name != "migration.md"  # It shows removed code on purpose.
]
# These need an account, a VOSpace, or files of the reader.
NOT_RUN = re.compile(
    r"login\(|filesystem\(|authentication\.|server\.|config\.|argparse"
)
NOT_INSTALLED = {"astropy", "cadcdata", "cadcutils", "numpy"}
"""Packages that examples import, and that the tests may run without."""
VARIABLES = {
    "CANFAR_REGISTRY__USERNAME": "USERNAME",
    "CANFAR_REGISTRY__SECRET": "SECRET",
    "MY_TOKEN": "TOKEN",
    "REPLICA_COUNT": "2",
    "REPLICA_ID": "1",
}


@pytest.mark.parametrize(
    "page", PAGES, ids=lambda page: page.relative_to(ROOT).as_posix()
)
def test_python_examples_run(
    page: Path,
    api: str,  # noqa: ARG001
    serve: Callable[[Any], list[httpx2.Request]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    """Each example runs after the examples above it on the same page."""

    async def no_wait(*_: Any) -> None:
        """Return at once."""

    monkeypatch.setattr(time, "sleep", lambda _: None)
    monkeypatch.setattr(asyncio, "sleep", no_wait)
    monkeypatch.setattr("canfar.sessions.open_new_tab", lambda _: True)
    for name, value in {**VARIABLES, "RUN_DIR": str(tmp_path)}.items():
        monkeypatch.setenv(name, value)
    monkeypatch.chdir(tmp_path)
    serve(Platform("SESSION_ID"))
    names: dict[str, Any] = {"__name__": "__main__"}
    for source in _blocks(page.read_text(encoding="utf-8"), "python"):
        if NOT_RUN.search(source):
            continue
        code = compile(source, page.name, "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
        try:
            result = eval(code, names)  # noqa: S307
            if asyncio.iscoroutine(result):
                asyncio.run(result)
        except ModuleNotFoundError as error:
            if error.name not in NOT_INSTALLED:
                raise
        except Exception:  # noqa: BLE001
            pytest.fail(f"{source}\n{traceback.format_exc(limit=-2)}")


def test_headless_practice_script_prints_what_the_page_shows(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The first cell makes the data, and the second one is the script."""
    page = (DOCS / "platform/sessions/batch.md").read_text(encoding="utf-8")
    for cell in _blocks(page, "python")[:2]:
        exec(cell, {})  # noqa: S102
    assert capsys.readouterr().out == _blocks(page, "text")[0]


def test_headless_shell_scripts_keep_the_error_of_a_failed_run(tmp_path: Path) -> None:
    """Each ``run.sh`` saves the output, and fails when the script in it fails."""
    page = (DOCS / "platform/sessions/batch.md").read_text(encoding="utf-8")
    scripts = [block for block in _blocks(page, "bash") if block.startswith("#!")]
    assert len(scripts) == 3
    path = os.pathsep.join([f"{sys.prefix}/bin", os.defpath])
    for script in scripts:
        command = script.replace("/arc/projects/PROJECT", str(tmp_path))
        first, *others = re.findall(r"\w+\.py", script)
        for name in others:
            (tmp_path / name).touch()
        for code, last_line in enumerate(["Done", "ValueError: bad file"]):
            source = ["print('Done')", "raise ValueError('bad file')"][code]
            (tmp_path / first).write_text(source)
            run = subprocess.run(  # noqa: S603
                ["bash", "-c", command],  # noqa: S607
                env={"PATH": path},
                capture_output=True,
                text=True,
                check=False,
                timeout=60,
            )
            [saved] = tmp_path.glob("run*.log")
            log = saved.read_text()
            saved.unlink()
            assert (run.returncode, run.stdout) == (code, log)
            assert log.splitlines()[-1] == last_line


def test_helpers_pictures_show_what_stripe_and_chunk_return() -> None:
    """The tiles of ten files and three replicas agree with the functions."""
    page = (DOCS / "client/helpers.md").read_text(encoding="utf-8")
    printed = ["1", "2", "3"]
    for name in ("stripe", "chunk"):
        shares = [
            list(getattr(distributed, name)(range(1, 11), replica=replica, total=3))
            for replica in (1, 2, 3)
        ]
        printed = [
            f"{line} {share}" for line, share in zip(printed, shares, strict=True)
        ]
        files = page.split(f"{{ #{name} }}")[1].split("\n## ")[0]
        minutes = page.split(f"<code>{name}</code>: the run ends after ")[1]
        minutes = minutes.split("</table>")[0]
        totals = [sum(share) for share in shares]
        assert [
            [int(n) for n in re.findall(r"\d+", row)]
            for row in re.findall(r"^\| Replica \d (.*)$", files, re.MULTILINE)
        ] == shares
        assert [
            [int(n) for n in re.findall(r">(\d+)<", row)]
            for row in re.findall(r"<th>Replica \d</th>(.*)", minutes)
        ] == shares
        assert [int(n) for n in re.findall(r"(\d+) min\b", minutes)] == totals
        assert minutes.startswith(f"{max(totals)} minutes")
    assert "\n".join(printed) in page
