"""Compare the reference pages of the docs with the code that they describe."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

import pytest
import typer

from canfar.cli.main import cli
from canfar.errors import ErrorCode
from canfar.models.config import ConsoleConfig
from canfar.sessions import Session
from tests.test_skills import DOCS

if TYPE_CHECKING:
    from collections.abc import Iterator


def _commands(command: Any, *path: str) -> Iterator[tuple[str, Any]]:
    """Yield every command below ``command`` with its words, such as ``auth use``."""
    if command.hidden:
        return
    if not hasattr(command, "list_commands"):
        yield " ".join(path), command
        return
    context = typer.Context(command)
    for name in command.list_commands(context):
        yield from _commands(command.get_command(context, name), *path, name)


ROOT = typer.main.get_command(cli)
COMMANDS = dict(_commands(ROOT))
DATA = {name[5:]: each for name, each in COMMANDS.items() if name.startswith("data ")}
CANFAR = [name for name in COMMANDS if not name.startswith("data ")]


def _rows(page: str, anchor: str = "") -> dict[str, str]:
    """Return table rows by the first name in code font.

    ``anchor`` is the fixed id of a section. Without it, the whole page counts.
    """
    text = (DOCS / page).read_text(encoding="utf-8")
    if anchor:
        assert f"{{ #{anchor} }}" in text, f"{page} has no heading {{ #{anchor} }}"
        text = re.split(r"\n##", text.partition(f"{{ #{anchor} }}")[2])[0]
    rows = [line for line in text.splitlines() if line.lstrip().startswith("| `")]
    return {row.split("`")[1]: row for row in rows}


def _options(command: Any) -> list[Any]:
    """Return the options of a command, without those that Typer adds itself."""
    own = {"--help", "--install-completion", "--show-completion"}
    options = [each for each in command.params if each.opts[0].startswith("-")]
    return [each for each in options if not own & {*each.opts}]


def _names(text: str) -> set[str]:
    return set(re.findall(r"`(--?\w[\w-]*)", text))


@pytest.mark.parametrize("name", ["", *CANFAR])
def test_cli_page_has_every_option(name: str) -> None:
    """The table of a command has its options, with their ranges and defaults."""
    anchor = f"canfar-{name.replace(' ', '-')}" if name else "root-options"
    rows = _rows("cli/cli-help.md", anchor)
    options = _options(COMMANDS[name] if name else ROOT)
    documented = {frozenset(_names(row.split("|")[1])) for row in rows.values()}
    assert documented - {frozenset()} == {frozenset(each.opts) for each in options}
    for each in options:
        row = next(row for first, row in rows.items() if first in each.opts)
        if getattr(each, "max", None) is not None:
            assert f"{each.min} to {each.max}" in row
        # The default name of a Session is a new random name each time.
        if each.default not in {None, False, "", ()} and each.name != "name":
            assert f"`{each.default}`" in row


def test_cli_page_has_every_error_code() -> None:
    """The table of error codes has the codes that the commands print."""
    rows = _rows("cli/cli-help.md", "error-codes")
    assert set(rows) == {code.value for code in ErrorCode}


def test_data_page_has_every_command_and_option() -> None:
    """The table of data commands has the commands and the options of the code."""
    rows = _rows("cli/data.md", "commands")
    code = {
        name: {o for each in _options(DATA[name]) for o in each.opts} for name in DATA
    }
    assert {name: _names(row) for name, row in rows.items()} == code


def test_settings_page_has_every_variable() -> None:
    """The settings page has the variables of the clients, with their defaults."""
    rows = _rows("client/configuration.md")
    known = {f"CANFAR_{n.upper()}": f for n, f in Session.model_fields.items()}
    del known["CANFAR_CONFIG"]
    for name, field in ConsoleConfig.model_fields.items():
        known |= {f"console.{name}": field, f"CANFAR_CONSOLE__{name.upper()}": field}
    for name, field in known.items():
        assert name in rows
        if field.default is not None:
            assert f"`{str(field.default).lower()}`" in rows[name], name
    others = {"CANFAR_LOGLEVEL", "CANFAR_REGISTRY__USERNAME", "CANFAR_REGISTRY__SECRET"}
    assert {name for name in rows if name.startswith("CANFAR_")} <= {*known, *others}
    assert others <= set(rows)
