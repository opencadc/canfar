"""Tests for the root command: help, plugins, logging options, and failures."""

from __future__ import annotations

import json
import logging
import sys
from itertools import product
from pathlib import Path
from typing import get_args
from unittest.mock import Mock, patch

import pytest
import yaml

from canfar import __version__
from canfar.cli.main import main
from canfar.config.migration import ConfigResetRequiredError
from canfar.errors import LoggingEnvironmentError
from canfar.exceptions.context import (
    AuthContextError,
    AuthExpiredError,
    AuthRequiredError,
)
from canfar.hooks.httpx.auth import AuthenticationError
from canfar.models.types import Pruneable
from canfar.utils.console import get_console
from tests.helpers.cli import machine_output, plain, run

GET_WIDTH = ("config", "get", "console.width")

pytestmark = pytest.mark.usefixtures("config_path")


COMMANDS = [
    *("login", "auth", "auth show", "auth ls", "auth use", "auth rm", "auth purge"),
    *("server", "server ls", "server use", "create", "ps", "events", "info", "open"),
    *("logs", "renew", "delete", "prune", "stats", "image", "image ls", "registry"),
    *("registry login", "registry logout", "registry ls", "config", "config show"),
    *("config get", "config set", "config path", "data", "version", "feedback"),
]
DEBUG = {
    "version": "Show more details, for bug reports.",
    "info": "Warn about missing and unreadable values in the reply.",
    "ps": "Warn about missing and unreadable values in the reply.",
    "create": "Print the request before sending it.",
}


@pytest.mark.parametrize("command", COMMANDS)
def test_every_command_has_help_without_a_banner(command):
    """Only the commands in ``DEBUG`` offer ``--debug``."""
    result = run(*command.split(), "--help")

    text = plain(result.stdout)
    assert result.exit_code == 0
    assert text.startswith(f"Usage: canfar {command} [OPTIONS]")
    assert ("--debug" in text) is (command in DEBUG)
    assert DEBUG.get(command, "") in text


def test_root_help_lists_the_root_commands():
    """``canfar`` alone prints the same help as ``canfar --help``."""
    bare, asked = run(), run("--help")

    assert (bare.exit_code, asked.exit_code) == (0, 0)
    for text in (plain(bare.stdout), plain(asked.stdout)):
        assert text.startswith("Usage: canfar [OPTIONS] COMMAND [ARGS]...")
        assert all(f" {name} " in text for name in COMMANDS if " " not in name)


def test_usage_of_commands_with_trailing_arguments(monkeypatch):
    """Usage names the ``--`` separator and the accepted Session kinds."""
    monkeypatch.setattr("typer.rich_utils.MAX_WIDTH", 220)
    create, prune = (plain(run(name, "-h").stdout) for name in ("create", "prune"))

    usage = "Usage: canfar create [OPTIONS] KIND IMAGE [-- CMD [ARGS]...]"
    assert create.startswith(usage)
    assert f"kind <{'|'.join(get_args(Pruneable))}>" in create
    usage = "Usage: canfar prune [OPTIONS] PREFIX [KIND] [STATUS]"
    assert prune.startswith(usage)
    assert "The default is Pending and Running." in plain(run("ps", "--help").stdout)


def test_groups_without_a_subcommand_show_usage():
    """A bare group is a usage error and shows no Server banner."""
    result = run("config")

    assert result.exit_code == 2
    assert "@" not in result.stdout


def test_version_can_describe_the_installation():
    """``--debug`` adds the details that a bug report needs."""
    short, debug = run("version"), run("version", "--debug")
    full = plain(debug.stdout)

    assert debug.exit_code == 0
    assert short.stdout == f"@canfar\nCANFAR Python Client {__version__}\n"
    assert "CANFAR Python Client Debug Information" in full
    assert "Source development/editable" in full
    wheel = Mock(read_text=Mock(return_value=None), version="1.0")
    with patch("importlib.metadata.distribution", return_value=wheel):
        assert "Source pip/wheel" in plain(run("version", "--debug").stdout)
    unknown = run("nope")
    assert (unknown.exit_code, unknown.stdout) == (2, "")
    assert "No such command 'nope'." in plain(unknown.stderr)
    assert f"Client Version {__version__}" in full
    for label in (
        *("Python Version", "Python Executable", "Python Impl", "Operating System"),
        *("OS Version", "Architecture", "Platform", "Key Dependencies"),
    ):
        assert label in full


@pytest.mark.parametrize("contents", [None, "[invalid yaml", "version: 1\n"])
def test_feedback_neither_reads_nor_changes_a_configuration(config_path, contents):
    """The link works even when the configuration file is broken."""
    if contents is not None:
        config_path.write_text(contents)

    result = run("feedback")

    assert (result.exit_code, result.stderr) == (0, "")
    assert result.stdout == "https://github.com/opencadc/canfar/issues/new/choose\n"
    assert (config_path.read_text() if config_path.exists() else None) == contents


DEMO = "tests.cli_plugin_demo"


@pytest.fixture
def install(tmp_path, monkeypatch):
    """Install a distribution that adds one command."""
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, DEMO, raising=False)

    def install(name: str, value: str, summary: str = "Demo extension.") -> None:
        dist = tmp_path / f"{name}_demo-1.0.dist-info"
        dist.mkdir()
        (dist / "METADATA").write_text(
            f"Metadata-Version: 2.1\nName: {name}-demo\nVersion: 1.0\n"
            f"Summary: {summary}\n"
        )
        (dist / "entry_points.txt").write_text(f"[canfar.commands]\n{name} = {value}\n")

    return install


def _complete(words: str) -> str:
    """Return what the shell offers after ``words``."""
    environment = {"_CANFAR_COMPLETE": "complete_bash", "COMP_WORDS": words}
    environment["COMP_CWORD"] = str(words.count(" "))
    result = run(prog_name="canfar", env=environment)
    assert result.exit_code == 0, result.output
    return result.stdout


def test_plugins_are_listed_without_importing_them(install):
    """Help and completion read package metadata. No plugin replaces a command."""
    install("plug", f"{DEMO}:app")
    install("bare", "missing_plugin:app", summary="")
    install("version", "missing_plugin:app")

    text, offered = plain(run("--help").stdout), _complete("canfar ").split()

    assert "Extensions" in text
    assert "plug Demo extension." in text
    assert "bare Installed extension." in text
    assert "version Show the version of the client." in text
    assert {"plug", "bare", "version"} <= set(offered)
    assert run("version").exit_code == 0
    assert not {DEMO, "missing_plugin"} & set(sys.modules)

    assert "hello" in _complete("canfar plug h")
    assert DEMO in sys.modules


@pytest.mark.parametrize("target", ["app", "commands.app", "app [extra]", " app "])
def test_plugins_load_when_invoked(install, target):
    """An entry point may name a nested attribute, an extra, or have spaces."""
    install("plug", f"{DEMO}:{target}")

    assert run("plug").stdout == "plugin-ok\n"


@pytest.mark.parametrize(
    ("options", "variable", "shown"),
    [
        ("", None, 1),
        ("-v", None, 4),
        ("-vv", None, 5),
        ("-vvv", None, 5),
        ("", "info", 4),
        ("-v", "chatty", 4),
        ("--log-level warning -vvvv", "chatty", 3),
    ],
)
def test_logging_level_comes_from_options_then_environment(
    monkeypatch, capsys, options, variable, shown
):
    """An option replaces the variable, even when the variable is not valid."""
    if variable:
        monkeypatch.setenv("CANFAR_LOGLEVEL", variable)

    assert run(*options.split(), "feedback").exit_code == 0

    levels = ["critical", "error", "warning", "info", "debug"]
    for level in levels:
        getattr(logging.getLogger("canfar.contract"), level)("probe-%s", level)
    out, err = capsys.readouterr()
    assert out == ""
    assert [level for level in levels if f"probe-{level}" in err] == levels[:shown]


@pytest.mark.parametrize(
    "command",
    [
        "config get console.width",
        "auth ls",
        "create --dry-run headless example.invalid/image -- echo --output json",
    ],
)
def test_invalid_logging_variable_is_a_usage_error(monkeypatch, command):
    """The command stops before it prints anything to stdout."""
    monkeypatch.setenv("CANFAR_LOGLEVEL", "chatty")

    result = run(*command.split())

    assert (result.exit_code, result.stdout) == (2, "")
    assert result.stderr == (
        "logging.invalid_env_value env_var=CANFAR_LOGLEVEL provided_value=chatty "
        "expected=critical,error,warning,info,debug\n"
    )


@pytest.mark.parametrize(
    ("option", "load"),
    [
        ("-o json", json.loads),
        ("--output yaml", yaml.safe_load),
        ("-oyaml", yaml.safe_load),
        ("--output=json", json.loads),
    ],
)
def test_setup_errors_use_the_output_format_of_the_command(monkeypatch, option, load):
    """An error before the command starts also uses its ``-o``."""
    monkeypatch.setenv("CANFAR_LOGLEVEL", "chatty")

    result = run(*GET_WIDTH, *option.split())

    assert (result.exit_code, result.stdout) == (2, "")
    assert result.stderr.startswith("{" if load is json.loads else "code:")
    error = LoggingEnvironmentError.model_validate(load(result.stderr))
    assert (error.code, error.env_var, error.provided_value, error.expected) == (
        "logging.invalid_env_value",
        "CANFAR_LOGLEVEL",
        "chatty",
        ["critical", "error", "warning", "info", "debug"],
    )


@machine_output
def test_log_file_problems_keep_the_payload_clean(monkeypatch, tmp_path, flags, load):
    """A wrong target stops the command. A missing folder or failing file does not."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "taken").touch()
    fine, *wrong, failing = (
        [run("--log-file", target, *GET_WIDTH, *options) for options in ((), flags)]
        for target in ("nested/logs/canfar.jsonl", "-", ".", "taken/log.jsonl")
    )

    assert (tmp_path / "nested/logs/canfar.jsonl").is_file()
    for human, machine in (fine, failing):
        assert (human.exit_code, machine.exit_code) == (0, 0)
        assert human.stdout.endswith("\n120\n")
        assert load(machine.stdout) == 120
    assert (fine[0].stderr, fine[1].stderr) == ("", "")
    code = "logging.file_sink_unavailable"
    assert failing[0].stderr == f"{code}: File logging is unavailable.\n"
    assert load(failing[1].stderr)["code"] == code

    for human, machine in wrong:
        assert (human.exit_code, human.stdout) == (2, "")
        assert (machine.exit_code, machine.stdout) == (2, "")
        code = "logging.invalid_file_path"
        assert human.stderr.startswith(f"{code}: Invalid log file path. Choose a")
        assert load(machine.stderr)["code"] == code


@pytest.fixture
def entry(monkeypatch, capsys):
    """Run the installed ``canfar`` program, which must stop with status 1."""
    monkeypatch.setenv("COLUMNS", "500")
    get_console.cache_clear()

    def entry(command: str) -> tuple[str, str]:
        monkeypatch.setattr(sys, "argv", ["canfar", *command.split()])
        with pytest.raises(SystemExit) as stopped:
            main()
        out, err = capsys.readouterr()
        assert stopped.value.code == 1
        assert "Traceback" not in err
        return out, err

    yield entry
    get_console.cache_clear()


def test_commands_need_a_login(entry):
    """Without an Authentication Record, commands stop and say how to log in."""
    _, human = entry("image ls")
    out, machine = entry("ps -o json")

    assert "Not authenticated" in human
    assert "canfar login" in human
    assert out == ""
    assert json.loads(machine)["code"] == "authentication.required"


@pytest.mark.parametrize(
    "command",
    ["ps", "create headless skaha/worker:v1", "delete -f abc", "logs abc", "image ls"],
)
def test_invalid_client_settings_take_one_line(entry, monkeypatch, command):
    """The message never shows a value, because it may be a token."""
    hint = "Check the CANFAR_* environment variables and retry."
    monkeypatch.setenv("CANFAR_TOKEN", "hunter2")

    _, human = entry(command)
    assert human == (
        f"Server URL must be provided when using runtime credentials.\n{hint}\n"
    )

    monkeypatch.setenv("CANFAR_TIMEOUT", "hunter2")
    out, machine = entry("ps -o json")
    assert (out, json.loads(machine)) == (
        "",
        {
            "code": "command.validation_failed",
            "message": (
                "timeout: Input should be a valid integer, "
                "unable to parse string as an integer"
            ),
            "hint": hint,
        },
    )


@pytest.mark.parametrize(
    "command",
    [
        "ps",
        "info abc",
        "events abc",
        "open abc",
        "logs abc",
        "delete -f abc",
        "renew abc",
        "create headless skaha/worker:v1",
    ],
)
def test_a_missing_server_takes_one_line(entry, config_path, command):
    """The message says how to select a server."""
    active = {"authentication": "cadc", "server": None}
    config_path.write_text(yaml.safe_dump({"version": 3, "active": active}))

    assert entry(command)[1] == (
        "Server not found for Authentication Record: cadc\n"
        "Run `canfar server ls`, then `canfar server use NAME`.\n"
    )
    assert json.loads(entry("ps -ao json")[1])["code"] == "server.none_available"


@pytest.mark.usefixtures("api")
@pytest.mark.parametrize(
    ("command", "reply"),
    [
        *product(["ps", "info abc", "open abc"], ["<html>Service moved</html>"]),
        *product(["stats", "prune x", "image ls"], ["<html>Service moved</html>", 503]),
    ],
)
def test_a_reply_without_data_takes_one_line(entry, serve, command, reply):
    """A proxy or a broken server can answer with a page or an error."""
    serve(lambda _: reply)

    assert entry(command)[1] == (
        "Request to the Science Platform failed.\n"
        "Check authentication and Science Platform connectivity, then retry.\n"
    )


@pytest.mark.parametrize(
    ("command", "raised_by"),
    [
        ("ps", "canfar.cli.ps._fetch_sessions"),
        ("create headless skaha/worker:v1", "canfar.cli.create._create_sessions"),
        ("server ls", "canfar.cli.main.cli"),
    ],
    ids=["ps", "create", "entry-point"],
)
@pytest.mark.parametrize(
    ("error", "code", "hint"),
    [
        (
            *(AuthExpiredError("cadc", "expired"), "authentication.expired"),
            "Run `canfar login cadc` to authenticate again, then retry.",
        ),
        (
            *(AuthRequiredError("srcnet", "expired"), "authentication.required"),
            "Run `canfar login srcnet` and retry.",
        ),
        (
            AuthContextError("cadc", "X.509 certificate cannot be used."),
            "authentication.credential_invalid",
            "Check the active Authentication Record and retry.",
        ),
        (
            *(AuthenticationError("Failed to refresh"), "transport.failure"),
            "Retry the command. If it still fails, check the Identity Provider.",
        ),
        (
            ConfigResetRequiredError(Path("/home/me/.canfar/config.yaml"), []),
            *("config.invalid", "canfar login"),
        ),
    ],
)
def test_account_failures_say_how_to_recover(
    entry, monkeypatch, command, raised_by, error, code, hint
):
    """Every command prints the same message and hint, in both output modes."""
    monkeypatch.setattr(raised_by, Mock(side_effect=error))

    _, human = entry(command)
    out, machine = entry(f"{command} -o json")

    message = error.message if hasattr(error, "message") else str(error)
    assert message in human
    assert hint in human
    assert out == ""
    failure = json.loads(machine)
    assert (failure["code"], failure["message"]) == (code, message)
    assert hint in failure["hint"]


def test_unreadable_config_is_explained(entry, config_path):
    """Every command names the bad setting and how to reset the file."""
    config_path.write_text("version: 99\n")
    problem = "version = 99 (expected 3)"

    out, human = entry("version")

    assert out == ""
    assert "CANFAR config error:" in human
    assert problem in human
    assert f"`rm {config_path}`" in human
    assert "canfar login" in human
    assert "ValidationError" not in human

    for command in (" ".join(GET_WIDTH), "auth show", "auth ls", "server ls", "ps"):
        out, machine = entry(f"{command} --output json")
        assert out == ""
        failure = json.loads(machine)
        assert failure["code"] == "config.invalid"
        assert problem in failure["message"]
        assert f"rm {config_path}" in failure["hint"]


@pytest.mark.parametrize("command", ["ps", "config show", "config get console.width"])
def test_a_bad_variable_is_not_blamed_on_the_file(
    entry, config_path, monkeypatch, command
):
    """The first advice is to correct the variable, because the file is fine."""
    monkeypatch.setenv("CANFAR_CONSOLE__WIDTH", "wide")
    assert entry(command)[1] == (
        "console: width: Input should be a valid integer, "
        "unable to parse string as an integer\n"
        "Check the CANFAR_* environment variables and retry.\n"
    )

    config_path.write_text("version: 3\n")
    failure = json.loads(entry(f"{command} -o json")[1])
    assert failure["code"] == "config.invalid"
    assert failure["hint"].startswith("If a CANFAR_* variable sets this value, correct")

    monkeypatch.setenv("CANFAR_CONSOLE", "{wide")
    failure = json.loads(entry(f"{command} -o json")[1])
    assert 'error parsing value for field "console"' in failure["message"]
    assert "CANFAR_* variable" in failure["hint"]


def test_a_file_that_nobody_may_read_or_write_is_explained(entry, config_path):
    """An error of the file system names the file, without a traceback."""
    config_path.write_text("version: 3\n")
    config_path.chmod(0)

    assert str(config_path) in entry("config show")[1]
    out, machine = entry("ps -o json")
    assert (out, json.loads(machine)["code"]) == ("", "config.invalid")


@pytest.mark.usefixtures("api")
def test_prune_explains_an_invalid_regular_expression(entry, serve):
    """The command sends nothing."""
    requests = serve({})

    assert entry("prune [")[1].startswith("Invalid regex pattern '[': unterminated")
    assert requests == []


def test_config_errors_hide_credential_values(entry, config_path, monkeypatch):
    """The error names the field of a bad secret, never its value."""
    config_path.write_text(
        "version: 3\nregistries:\n  images.canfar.net:\n"
        "    username: me\n    secret: [hunter2]\n"
    )

    field, _, value = plain(entry("version")[1]).partition(" = ")

    assert field.endswith(".secret")
    assert "hidden" in value
    assert "hunter2" not in value

    config_path.write_text(
        "version: 3\nactive: {authentication: cadc, server: canfar}\n"
        "registries: {images.canfar.net: {username: me, secret: hunter2}}\n"
    )
    monkeypatch.setenv("CANFAR_ACTIVE__SERVER", "typo")
    for command in ("version", "config show -o json", "ps -o yaml"):
        error = entry(command)[1]
        assert "Active server 'typo' not found" in error
        assert "hunter2" not in error
