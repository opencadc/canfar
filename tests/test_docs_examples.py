"""Run the Python examples of the docs against a mock Science Platform."""

from __future__ import annotations

import ast
import asyncio
import re
import time
import traceback
from typing import TYPE_CHECKING, Any

import pytest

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
            assert not error.name.startswith("canfar"), source  # noqa: PT017
        except Exception:  # noqa: BLE001
            pytest.fail(f"{source}\n{traceback.format_exc(limit=-2)}")
