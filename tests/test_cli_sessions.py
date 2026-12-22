"""Tests for the commands that read and change Sessions and images."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock

import httpx2
import pytest

from canfar.errors import StructuredError
from tests.helpers.cli import machine_output, plain, run
from tests.helpers.config import save_active_server
from tests.helpers.platform import API

SESSION_KEYS = {
    *("id", "userid", "runAsUID", "runAsGID", "supplementalGroups", "appid"),
    *("image", "type", "status", "name", "startTime", "expiryTime", "connectURL"),
    *("requestedRAM", "requestedCPUCores", "requestedGPUCores", "ramInUse"),
    *("gpuRAMInUse", "cpuCoresInUse", "gpuUtilization", "isFixedResources"),
}


pytestmark = pytest.mark.usefixtures("api")


def _session(name: str, status: str = "Running", **fields: object) -> dict:
    """Build one Session as the Science Platform returns it."""
    return {"id": name, "name": name, "type": "headless", "status": status, **fields}


SESSIONS = [
    _session("second", startTime="2025-01-03T00:00:00Z"),
    _session("done", "Completed", startTime="2025-01-02T00:00:00Z"),
    _session("first", startTime="2025-01-01T00:00:00Z", supplementalGroups=["bad"]),
    _session("queued", "Pending"),
]


# canfar ps


def test_ps_lists_pending_and_running_sessions_by_age(serve):
    """``--debug`` names bad fields. ``--all`` adds finished Sessions."""
    serve({f"{API}/session": SESSIONS})

    human, every = run("ps", "--debug"), run("ps", "--all")

    rows = [line.split() for line in human.stdout.splitlines()]
    assert rows[0] == ["@canfar"]
    names = {"first", "second", "queued", "done"}
    assert [row[0] for row in rows if row and row[0] in names] == [
        "first",
        "second",
        "queued",
    ]
    assert "Session Response Warnings:" in human.stderr
    assert "missing or invalid startTime" in human.stderr
    assert "done" in every.stdout
    assert every.stderr == ""


def test_ps_quiet_prints_the_banner_then_ids(serve):
    """``--quiet`` applies the same filter and order as the table."""
    serve({f"{API}/session": SESSIONS})

    running, every = run("ps", "--quiet"), run("ps", "-q", "-a")

    assert running.stdout.splitlines() == ["@canfar", "first", "second", "queued"]
    assert every.stdout.splitlines()[1:] == ["first", "done", "second", "queued"]


@machine_output
def test_ps_machine_output_skips_malformed_sessions(serve, flags, load):
    """Bad records and logs go to stderr, so that scripts can parse stdout."""
    requests = serve({f"{API}/session": [*SESSIONS, "garbage"]})

    result = run("-vvvv", "ps", "--kind", "headless", "--status", "Running", *flags)

    assert result.exit_code == 0
    sessions = load(result.stdout)
    assert [item["id"] for item in sessions] == ["first", "second", "queued"]
    assert all(set(item) == SESSION_KEYS for item in sessions)
    assert "validation error" in result.stderr
    assert "Asynchronous HTTPX2 client created" in result.stderr
    assert dict(requests[0].url.params) == {"type": "headless", "status": "Running"}


def test_ps_rejects_quiet_machine_output():
    """``--quiet`` and ``--output`` ask for different formats."""
    result = run("ps", "--quiet", "--output", "json")

    assert (result.exit_code, result.stdout) == (2, "")
    assert "--quiet is human-only" in result.stderr


@machine_output
def test_ps_transport_failure_is_one_structured_error(serve, flags, load):
    """Scripts get one error object and an empty stdout."""
    serve({f"{API}/session": httpx2.ConnectError("connection refused")})

    result = run("ps", *flags)

    assert (result.exit_code, result.stdout) == (1, "")
    error = StructuredError.model_validate(load(result.stderr))
    assert (error.code, error.message) == (
        "transport.failure",
        "Unable to list sessions.",
    )


# canfar stats


@pytest.mark.parametrize("requested", [15, 0])
def test_stats_shows_optional_gpu_usage(serve, requested):
    """The output has a GPU column even when no GPU is in use."""
    serve(
        {
            f"{API}/session": {
                "instances": {"desktopApp": 2, "notebook": 3, "total": 5},
                "cores": {"requestedCPUCores": 873.25, "cpuCoresAvailable": 3000},
                "ram": {"requestedRAM": "9432.822G", "ramAvailable": "15032.386G"},
                "gpu": {"requestedGPU": requested, "gpuAvailable": 112, "maxGPU": 7},
            }
        }
    )

    result = run("stats")

    assert result.exit_code == 0, result.output
    assert plain(result.stdout) == (
        "@canfar CANFAR Platform Load CPU RAM GPU "
        f"Usage 873 Usage 9432.822G Usage {requested} "
        "Total 3000 Total 15032.386G Total 112 "
        "Maximum Resource Requests Fixed: unknown Flexible: unknown"
    )


def _limits(**ranges: int) -> dict:
    """Build resource limits that start at one."""
    return {name: {"min": 1, "max": largest} for name, largest in ranges.items()}


@pytest.mark.parametrize(
    ("resources", "expected"),
    [
        (
            {
                "fixed": _limits(cores=16, ram=192),
                "flexible": _limits(cores=12, ram=32),
            },
            "Fixed: 16 Cores & 192 GB Flexible: 12 Cores & 32 GB",
        ),
        (
            {"fixed": _limits(cores=48), "flexible": _limits(ram=64)},
            "Fixed: 48 Cores & unknown GB Flexible: unknown Cores & 64 GB",
        ),
        (None, "Fixed: unknown Flexible: unknown"),
    ],
)
def test_stats_shows_limits_of_the_selected_server(serve, resources, expected):
    """The limits come from the saved Server, not from the usage reply."""
    serve(
        {
            f"{API}/session": {
                "cores": {
                    "requestedCPUCores": 4,
                    "cpuCoresAvailable": 64,
                    "maxCPUCores": {"cpuCores": 99, "withRam": "999G"},
                },
                "ram": {"requestedRAM": "8G", "ramAvailable": "128G"},
            }
        }
    )
    save_active_server("other", resources)

    result = run("stats")

    assert plain(result.stdout) == (
        "@other CANFAR Platform Load CPU RAM Usage 4 Usage 8G Total 64 Total 128G "
        f"Maximum Resource Requests {expected}"
    )


# canfar info, events, logs, and open


def test_info_shows_use_of_fixed_and_flexible_resources(serve):
    """Fixed resources show a percentage. Flexible ones show the amount."""
    now = datetime.now(UTC)
    fixed = _session(
        "fixed",
        userid="",
        startTime=(now - timedelta(hours=3)).isoformat(),
        expiryTime=(now + timedelta(hours=2)).isoformat(),
        isFixedResources=True,
        cpuCoresInUse="500m",
        requestedCPUCores="2",
        ramInUse="512Mi",
        requestedRAM="1Gi",
        gpuRAMInUse="0",
        requestedGPUCores="<none>",
    )
    flexible = _session("flexible", cpuCoresInUse="0.1", isFixedResources=False)
    serve({f"{API}/session/fixed": fixed, f"{API}/session/flexible": flexible})

    result = run("info", "fixed", "flexible", "--debug")

    assert result.exit_code == 0
    first, second = plain(result.stdout).split("CANFAR Session Info for ")[1:]
    assert first == (
        "fixed Session ID fixed Name fixed Status Running Type headless Image Unknown "
        "User ID Unknown Start Time 3 hours ago Expiry Time 2 hours "
        "Connect URL Unknown UID Unknown GID Unknown Groups Unknown App ID Unknown "
        "CPU Usage 25% of 2 core(s) RAM Usage 50% of 1Gi GB GPU Usage Not Requested "
    )
    assert second.endswith("CPU Usage 0.1 core(s) RAM Usage Unknown GPU Usage Unknown")
    assert "Session Response Warnings:" in result.stderr
    assert "- missing or invalid startTime in response\n" in result.stderr
    assert run("info", "flexible").stderr == ""


def test_events_shows_one_table_for_each_session(serve):
    """The table leaves out lines that are not events."""
    serve(
        {
            f"{API}/session/abc": (
                "Type    Reason   Message            First-Seen  Last-Seen\n"
                "Normal  Created  Created container  1m          2m\n"
                "an unrelated line\n"
            )
        }
    )

    result = run("events", "abc")

    assert plain(result.stdout) == (
        "@canfar Server events for abc Type Reason Message First-Seen Last-Seen "
        "Normal Created Created container 1m 2m"
    )


@pytest.mark.parametrize(
    ("text", "shown"),
    [
        ("[bold]progress[/bold]\nhello world", "progress\nhello world"),
        ("[bold]progress[/bold]\nImage for [/arc/projects/foo/bar]", None),
    ],
    ids=["markup", "literal-casa-path"],
)
def test_logs_renders_markup_or_the_literal_text(serve, text, shown):
    """A path in brackets looks like markup, but has to stay."""
    requests = serve({f"{API}/session/abc": text})

    result = run("logs", "abc")

    assert result.exit_code == 0
    assert result.stdout == f"@canfar\n\n Logs for session abc \n\n{shown or text}\n"
    assert dict(requests[0].url.params) == {"view": "logs"}


def test_open_opens_running_sessions_and_explains_the_rest(serve, monkeypatch):
    """Only a running Session with a URL opens in the browser."""
    opened = []
    monkeypatch.setattr("webbrowser.open_new_tab", opened.append)
    url = "https://example.test/session"
    serve(
        {
            f"{API}/session/abc": _session("abc", connectURL=f"{url}/abc"),
            f"{API}/session/old": _session("old", "Stopped", connectURL=f"{url}/old"),
            f"{API}/session/bare": {"id": "bare"},
        }
    )

    result = run("open", "abc", "old", "bare")

    assert opened == [f"{url}/abc"]
    assert result.stdout == "@canfar\nOpening session abc in a new tab.\n"
    assert result.stderr == (
        "Session old is not ready to connect (status: Stopped).\n"
        "No connectURL found for session bare.\n"
    )


# canfar delete, renew, and prune


def test_delete_asks_first_unless_forced(serve):
    """Answering no sends nothing."""
    requests = serve({f"{API}/session/abc": 200})

    kept = run("delete", "abc", input="n\n")
    assert (kept.exit_code, requests) == (0, [])
    assert "Confirm deletion of 1 session(s)? [y/n] (n):" in kept.stdout

    deleted = run("delete", "--force", "abc")
    assert deleted.exit_code == 0
    assert deleted.stdout == "@canfar\nSuccessfully deleted 1 session(s).\n"
    assert run("delete", "abc", input="y\n").exit_code == 0
    assert [request.method for request in requests] == ["DELETE", "DELETE"]


def test_renew_counts_successes_and_names_failures(serve, monkeypatch):
    """The summary does not depend on ``CANFAR_ERRORS``."""
    monkeypatch.setenv("CANFAR_ERRORS", "raise")
    serve({f"{API}/session/abc": 200, f"{API}/session/def": 500})

    result = run("renew", "abc", "def")

    assert result.exit_code == 0
    assert result.stdout == "@canfar\nSuccessfully renewed 1 session(s).\n"
    assert result.stderr == "Failed to renew 1 session(s): def\n"
    assert run("renew").exit_code != 0


def test_failed_deletions_are_named_and_not_counted(serve):
    """Scripts learn from the exit code that a Session still exists."""
    requests = serve(
        {
            f"{API}/session": [_session("batch-1"), _session("batch-2"), SESSIONS[1]],
            f"{API}/session/batch-1": 200,
            f"{API}/session/batch-2": 500,
        }
    )

    for command, summary in {
        "prune batch notebook Failed": " Deleted 1 sessions.\n",
        "delete --force batch-1 batch-2": "Successfully deleted 1 session(s).\n",
        "delete --force batch-2": "",
    }.items():
        result = run(*command.split())
        assert (result.exit_code, result.stdout) == (1, f"@canfar\n{summary}")
        assert result.stderr == "Failed to delete 1 session(s): batch-2\n"
    assert dict(requests[0].url.params) == {"type": "notebook", "status": "Failed"}
    matched = run("prune", "batch-1")
    assert (matched.exit_code, matched.stderr) == (0, "")
    assert dict(requests[-2].url.params) == {"type": "headless", "status": "Completed"}


@pytest.mark.parametrize(
    ("command", "method", "code", "message"),
    [
        ("delete --force", "destroy", 1, "Error during deletion: boom\n"),
        ("renew", "renew", 0, "Error during renewal: boom\n"),
        ("logs", "logs", 1, "Error: Could not fetch logs. boom\n"),
    ],
)
def test_unexpected_errors_are_reported(monkeypatch, command, method, code, message):
    """``renew`` reports the error but still exits 0."""
    monkeypatch.setattr(
        f"canfar.sessions.AsyncSession.{method}",
        AsyncMock(side_effect=RuntimeError("boom")),
    )

    result = run(*command.split(), "abc")

    assert (result.exit_code, result.stdout) == (code, "@canfar\n")
    assert result.stderr == message


# canfar image


def test_image_ls_shows_and_filters_images(serve):
    """The table shortens digests, and ``--kind`` hides the other images."""
    digest = "sha256:936e8798f9d4f2c6bc2e0fc410711bdf9add23c9cb5b5d515c5aedbf4c235aee"
    registry = "images.canfar.net"
    serve(
        {
            f"{API}/image": [
                {
                    "id": f"{registry}/skaha/terminal:1.1.1",
                    "types": ["headless", "notebook"],
                    "digest": digest,
                },
                {"id": f"{registry}/skaha/other:2.0", "types": [], "digest": "beef"},
            ]
        }
    )

    title = f"@canfar CANFAR Registry Server: {registry} IMAGE ID KIND"
    terminal = "skaha/terminal:1.1.1 936e8798f9d4 notebook headless"
    assert plain(run("image", "ls").stdout) == (
        f"{title} {terminal} skaha/other:2.0 beef unknown"
    )
    assert plain(run("image", "ls", "-k", "notebook").stdout) == f"{title} {terminal}"
    assert run("image", "ls", "--kind", "unsupported").exit_code == 2


@pytest.mark.parametrize(
    ("command", "message"),
    [
        ("ps", "No pending or running sessions found."),
        ("events abc", "No events found for the specified session(s)."),
        ("info abc", "No information found for the specified session(s)."),
        ("logs abc", "No logs found for the specified session(s)."),
        ("open abc", "No information found for the specified session(s)."),
        ("image ls", "No images found."),
    ],
)
def test_nothing_found_is_a_notice(serve, command, message):
    """The note goes to stderr, and the exit code stays 0."""
    serve(lambda request: 404 if request.url.path.endswith("abc") else [])

    result = run(*command.split())

    assert (result.exit_code, result.stdout) == (0, "@canfar\n")
    assert result.stderr.startswith(message)
