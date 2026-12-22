"""Tests for ``canfar data``, which adapts the ``fss_cli`` commands."""

from __future__ import annotations

import subprocess
import sys

import pytest
import typer

from canfar import storage
from canfar.cli.data import group
from canfar.models.config import Configuration
from canfar.storage import _local
from tests.helpers.cli import plain, run

ARC = {"uri": "ivo://a.example/arc", "url": "https://a.example/arc"}


pytestmark = pytest.mark.usefixtures("config_path", "arc")


@pytest.fixture
def arc(monkeypatch):
    """Configure only the Storage Identifier ``arc``, kept on this computer."""
    editor = Configuration().editor
    editor.set("servers.canfar.storage", {"arc": ARC})
    editor.save()
    monkeypatch.setattr(storage, "_vospace", lambda _name: _local)


def test_data_commands_run_upstream_without_a_banner(tmp_path):
    source, target = tmp_path / "source", tmp_path / "target"
    source.mkdir()
    (source / "payload.txt").write_text("upstream output\n")

    cat = run("data", "cat", f"local:{source}/payload.txt")
    assert (cat.exit_code, cat.stdout, cat.stderr) == (0, "upstream output\n", "")
    assert run("data", "cp", "-R", f"local:{source}", f"arc:{target}").exit_code == 0
    assert (target / "payload.txt").read_text() == "upstream output\n"
    listing = run("data", "ls", "-lh", f"arc:{target}")
    assert listing.exit_code == 0
    assert "payload.txt" in listing.stdout


def test_recursive_removal_is_unavailable(tmp_path):
    commands = group()
    context = typer.Context(commands)
    options = {
        name: {
            option
            for parameter in commands.get_command(context, name).params
            for option in parameter.opts
        }
        for name in ("rm", "cp")
    }

    assert not options["rm"] & {"-R", "-r"}
    assert {"-R", "-r"} <= options["cp"]
    for flag in ("-R", "-r"):
        result = run("data", "rm", flag, f"local:{tmp_path}")
        assert (result.exit_code, result.stdout) == (2, "")
    assert tmp_path.is_dir()


def test_move_between_sources_is_unsupported():
    result = run("data", "mv", "arc:/a", "local:/b")

    assert (result.exit_code, result.stdout) == (2, "")
    assert result.stderr == "mv: cross-source move unsupported\n"


def test_data_help_explains_operands_and_lists_identifiers():
    command, *groups = (
        run("data", *arguments, env={"COLUMNS": "200"})
        for arguments in (("cp", "--help"), ("--help",), ())
    )

    assert command.exit_code == groups[0].exit_code == 0
    assert "Identifiers: arc, local." in plain(command.stdout)
    for result in (command, *groups):
        text = plain(result.output)
        assert "Write every path as IDENTIFIER:/PATH" in text
        assert "For files on this computer, write local:/PATH" in text
        assert "CANFAR Data is in beta." in text
        assert "canfar feedback" in text


@pytest.mark.parametrize("operand", ["/tmp/", "./out.fits", "~/a", "results/out.fits"])
def test_bare_local_path_gets_a_hint(operand):
    result = run("data", "cp", "arc:/home/user/a.fits", operand)

    assert result.exit_code == 2
    upstream, hint = result.stderr.splitlines()
    assert upstream.endswith("invalid mapped filesystem operand")
    assert hint.startswith("Hint: name files on this computer local:/PATH")


def test_other_usage_errors_get_no_hint():
    result = run("data", "ls", "arc:/a", "--", "missing:/b")

    assert result.exit_code == 2
    assert "Hint" not in result.stderr


def test_importing_the_adapter_reads_no_configuration(config_path):
    config_path.write_text("version: 0\n")

    code = (
        "import canfar.cli.data, sys; sys.exit('canfar.models.config' in sys.modules)"
    )
    subprocess.run([sys.executable, "-c", code], check=True)  # noqa: S603
