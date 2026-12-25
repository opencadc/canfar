"""Tests that CLI startup loads only what the invoked command needs."""

from __future__ import annotations

import json
import subprocess
import sys

import pytest
import typer
from typer.main import get_command

from canfar.cli.main import _COMMANDS, cli

DEFERRED = (
    "authlib",
    "canfar.authentication",
    "canfar.client",
    "canfar.server",
    "fsspec",
    "fss_cli",
    "httpx2",
    "segno",
)


def _loaded_after(code: str) -> dict[str, list[str]]:
    """Run ``code`` in a fresh interpreter and report what it imported."""
    probe = (
        "import json, sys\n"
        f"{code}\n"
        "print(json.dumps({"
        f"'deferred': [name for name in {list(DEFERRED)!r} if name in sys.modules],"
        "'commands': sorted(name for name in sys.modules"
        " if name.startswith('canfar.cli.') and name not in"
        " {'canfar.cli.main', 'canfar.cli.output'})"
        "}), file=sys.stderr)"
    )
    result = subprocess.run(
        [sys.executable, "-c", probe],
        capture_output=True,
        check=True,
        text=True,
    )
    return json.loads(result.stderr.strip().splitlines()[-1])


@pytest.mark.parametrize(
    "code",
    [
        "import canfar.cli.main",
        (
            "sys.argv = ['canfar', '--help']\n"
            "from canfar.cli.main import main\n"
            "try:\n    main()\nexcept SystemExit:\n    pass"
        ),
        (
            "from typer.testing import CliRunner\n"
            "from canfar.cli.main import cli\n"
            "result = CliRunner().invoke(cli, [], prog_name='canfar', env={"
            "'_CANFAR_COMPLETE': 'complete_bash',"
            "'COMP_WORDS': 'canfar ', 'COMP_CWORD': '1'})\n"
            "assert result.exit_code == 0, result.output"
        ),
    ],
    ids=["import", "root-help", "root-completion"],
)
def test_cli_startup_loads_no_command_dependencies(code: str) -> None:
    """Startup, root help, and root completion import no command dependencies."""
    assert _loaded_after(code) == {"deferred": [], "commands": []}


@pytest.mark.parametrize("command", ["version", "feedback"])
def test_a_command_loads_only_its_own_module(command: str) -> None:
    """Client information commands import only their own modules."""
    loaded = _loaded_after(
        f"sys.argv = ['canfar', {command!r}]\n"
        "from canfar.cli.main import main\n"
        "try:\n    main()\nexcept SystemExit:\n    pass"
    )

    assert loaded["commands"] == [f"canfar.cli.{command}"]
    if command == "feedback":
        assert loaded["deferred"] == []


def test_local_commands_do_not_load_the_http_stack() -> None:
    """``config`` and ``registry`` send no request."""
    loaded = _loaded_after("import canfar.cli.config, canfar.cli.registry")
    assert loaded["deferred"] == []


def test_every_root_command_loads_as_root_help_lists_it() -> None:
    """Each target in ``_COMMANDS`` is the command that the root help describes."""
    root = get_command(cli)
    ctx = typer.Context(root)

    assert root.list_commands(ctx) == list(_COMMANDS)
    for name, registration in _COMMANDS.items():
        command = root.get_command(ctx, name)
        assert command is not None, name
        assert (command.name, command.help) == (name, registration.help)
        assert getattr(command, "rich_help_panel", None) == registration.panel
