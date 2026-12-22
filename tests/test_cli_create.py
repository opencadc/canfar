"""Tests for the ``canfar create`` command."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock

import httpx2
import pytest

from canfar.errors import StructuredError
from tests.helpers.cli import machine_output, plain, run
from tests.helpers.config import save_active_server
from tests.helpers.platform import API

LAUNCH = ("create", "headless", "skaha/worker:v1")
LIMITS = {
    "flexible": {"cores": {"min": 1, "max": 2}, "ram": {"min": 2, "max": 4}},
    "fixed": {"cores": {"min": 1, "max": 34}, "ram": {"min": 1, "max": 384}},
    "gpus": {"min": 0, "max": 0},
}

pytestmark = pytest.mark.usefixtures("api")


def test_create_sends_every_option_for_each_replica(serve):
    """Each replica is one POST with all options and its own number."""
    requests = serve({f"{API}/session": lambda r: f"id-of-{r.url.params['name']}\r\n"})

    result = run(
        *(*LAUNCH, "--name", "batch", "--cpu", "2", "--memory", "4", "--gpu", "1"),
        *("--env", "A=1", "--env", "B=two=parts", "--replicas", "2"),
        *("--", "python", "-m", "worker"),
    )

    assert (result.exit_code, result.stderr) == (0, "")
    assert result.stdout == (
        "@canfar\nSuccessfully created 2 sessions named 'batch':\n"
        "  - id-of-batch-1\n  - id-of-batch-2\n"
    )
    first = min(requests, key=lambda request: request.url.params["name"])
    assert first.method == "POST"
    assert dict(first.url.params.multi_items()[:-4]) == {
        "name": "batch-1",
        "image": "images.canfar.net/skaha/worker:v1",
        "cores": "2",
        "ram": "4",
        "type": "headless",
        "gpus": "1",
        "cmd": "python",
        "args": "-m worker",
    }
    assert first.url.params.get_list("env") == [
        *("A=1", "B=two=parts", "REPLICA_ID=1", "REPLICA_COUNT=2")
    ]


def test_create_names_a_single_session(serve):
    """The summary names the Session and its ID."""
    serve({f"{API}/session": "session-id"})

    result = run(*LAUNCH, "--name", "single")

    created = "Successfully created session 'single' (ID: session-id)"
    assert result.stdout == f"@canfar\n{created}\n"


@machine_output
def test_create_machine_output_lists_the_created_ids(serve, flags, load):
    """Options after ``--`` belong to the container command."""
    replies = {"batch-1": "id-1", "batch-2": 500}
    requests = serve({f"{API}/session": lambda r: replies[r.url.params["name"]]})
    launch = (*LAUNCH, "-n", "batch", "-r", "2", *flags)
    command = ("--", "echo", "-o", "yaml", "--output", "json")

    quiet, debug = run(*launch), run(*launch, "--debug", *command)

    assert load(quiet.stdout) == load(debug.stdout) == ["id-1"]
    assert quiet.stderr == ""
    assert "Debug: Parsed parameters:\n  Kind: headless\n" in debug.stderr
    assert "\n  Image: skaha/worker:v1\n" in debug.stderr
    sent = requests[-1].url.params
    assert (sent["cmd"], sent["args"]) == ("echo", "-o yaml --output json")


def test_create_explains_when_nothing_was_created(serve):
    """Both output modes exit 1 with the same hint."""
    serve({f"{API}/session": 500})

    human, machine = run(*LAUNCH), run(*LAUNCH, "-o", "json")

    assert (human.exit_code, human.stdout) == (1, "@canfar\n")
    assert (machine.exit_code, machine.stdout) == (1, "")
    error = StructuredError.model_validate(json.loads(machine.stderr))
    assert error.code == "transport.failure"
    assert plain(human.stderr) == f"Failed to create session(s). {error.hint}"
    assert "CANFAR_TIMEOUT" in error.hint
    assert "canfar --log-level debug create" in error.hint


@pytest.mark.parametrize(
    ("arguments", "problem"),
    [
        ((*LAUNCH, "--env", "BROKEN"), "Invalid env variable: BROKEN"),
        (
            ("create", "headless", "worker"),
            (
                "invalid image container reference: must follow the format "
                "[registry/]repository/image[:tag]"
            ),
        ),
        (
            ("create", "notebook", "skaha/worker:v1", "--env", "A=1"),
            "cmd, args, env only allowed for headless sessions.",
        ),
    ],
)
def test_create_rejects_invalid_requests(arguments, problem):
    """People see each problem on one line. Scripts get one structured error."""
    human, machine = run(*arguments), run(*arguments, "-o", "json")

    assert (human.exit_code, machine.exit_code, machine.stdout) == (1, 1, "")
    assert plain(human.stderr) == (
        f"Error: {problem} Check the create arguments and retry."
    )
    assert json.loads(machine.stderr)["code"] == "command.validation_failed"


@pytest.mark.parametrize("name", ["--output", "--json"])
def test_create_dry_run_shows_the_request(name):
    """Words after ``--`` stay arguments, even when they look like options."""
    result = run(
        *(*LAUNCH, "--dry-run", "--name", name),
        *("--", "echo", "-o", "yaml", "--output", "json"),
    )

    assert (result.exit_code, result.stderr) == (0, "")
    assert result.stdout.splitlines() == [
        "@canfar",
        "Debug: Parsed parameters:",
        "  Kind: headless",
        "  Image: skaha/worker:v1",
        "  Resolved image: images.canfar.net/skaha/worker:v1",
        "  Private: False",
        f"  Name: {name}",
        "  CPUs: None",
        "  Memory: NoneGB",
        "  GPU: None",
        "  Env: {}",
        "  Replicas: 1",
        "  Command: echo",
        "  Arguments: -o yaml --output json",
        "Dry run complete.",
    ]


def test_create_dry_run_has_no_machine_output():
    """``--dry-run`` with ``--output`` is a usage error."""
    result = run(*LAUNCH, "--dry-run", "--output", "json")

    assert (result.exit_code, result.stdout) == (2, "")
    assert "--dry-run cannot be used with --output" in result.stderr


@pytest.mark.parametrize(
    ("error", "exit_code", "code", "message"),
    [
        (httpx2.HTTPError("a secret"), 1, "transport.failure", "Error: a secret\n"),
        (
            *(KeyboardInterrupt("a secret"), 130, "command.cancelled"),
            "\nOperation cancelled by user.\n",
        ),
    ],
    ids=["transport", "interrupt"],
)
def test_create_failures_keep_secrets_out_of_machine_output(
    monkeypatch, error, exit_code, code, message
):
    """People see the text of the error. Scripts get only its code."""
    monkeypatch.setattr(
        "canfar.sessions.AsyncSession.create", AsyncMock(side_effect=error)
    )

    human, machine = run(*LAUNCH), run(*LAUNCH, "-o", "json")

    assert (human.exit_code, human.stdout) == (exit_code, "@canfar\n")
    assert human.stderr.startswith(message)
    assert (machine.exit_code, machine.stdout) == (exit_code, "")
    assert json.loads(machine.stderr)["code"] == code
    assert "secret" not in machine.stderr


@pytest.mark.parametrize(
    ("limits", "option", "bound"),
    [
        (LIMITS, "'--cpu' / '-c' 64", "less than or equal to 34"),
        (LIMITS, "'--memory' / '-m' 512", "less than or equal to 384"),
        (LIMITS, "'--gpu' / '-g' 1", "less than or equal to 0"),
        ({"fixed": {"cores": {"min": 1, "max": 300}}}, "'--cpu' / '-c' 300", "256"),
        (None, "'--cpu' / '-c' 257", "less than or equal to 256"),
        (None, "'--memory' / '-m' 0", "greater than or equal to 1"),
        (None, "'--gpu' / '-g' 29", "less than or equal to 28"),
        (None, "'--replicas' / '-r' 257", "less than or equal to 256"),
    ],
)
@pytest.mark.parametrize("flags", [(), ("-o", "json")], ids=["human", "json"])
def test_create_rejects_values_outside_the_active_limits(limits, option, bound, flags):
    """A Server narrows the ranges of the client but never widens them."""
    if limits:
        save_active_server("canSRC", limits)
    names, _, value = option.rpartition(" ")

    result = run(*LAUNCH, names[1:].partition("'")[0], value, *flags)

    assert (result.exit_code, result.stdout) == (2, "")
    error = plain(result.stderr)
    assert f"Invalid value for {names}: Input should be " in error
    assert bound in error


def test_create_accepts_values_within_the_active_limits(serve):
    """The request has the largest allowed values, and leaves out zero GPUs."""
    save_active_server("canSRC", LIMITS)
    requests = serve({f"{API}/session": "id"})

    result = run(*LAUNCH, "--cpu", "34", "--memory", "384", "--gpu", "0")

    assert result.exit_code == 0, result.stderr
    sent = requests[0].url.params
    assert (sent["cores"], sent["ram"], "gpus" in sent) == ("34", "384", False)


@pytest.mark.parametrize(
    ("limits", "expected"),
    [
        (
            LIMITS,
            [
                "<int range> [1<=x<=34] Number of CPU cores. [default: flexible ≤ 2]",
                "<int range> [1<=x<=384] Amount of RAM in GB. [default: flexible ≤ 4]",
                "<int range> [0<=x<=0] Number of GPUs.",
            ],
        ),
        (
            None,
            [
                (
                    "<int range> [1<=x<=256] Number of CPU cores. "
                    "[default: flexible, set by the Server]"
                ),
                (
                    "<int range> [1<=x<=512] Amount of RAM in GB. "
                    "[default: flexible, set by the Server]"
                ),
                "<int range> [1<=x<=28] Number of GPUs.",
            ],
        ),
    ],
    ids=["active-server-limits", "unknown-limits"],
)
def test_create_help_shows_the_active_ranges(limits, expected):
    """Help shows the saved limits, or those of the client if unknown."""
    if limits:
        save_active_server("canSRC", limits)

    text = plain(run("create", "--help", env={"COLUMNS": "200"}).stdout)

    for shown in expected:
        assert shown in text
    assert "canSRC" not in text
