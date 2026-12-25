"""Tests for ``canfar login``, from the first prompt to the saved selection."""

from __future__ import annotations

import asyncio
import logging
import re
import webbrowser
from io import StringIO
from types import SimpleNamespace
from unittest.mock import patch

import httpx2
import pytest
from rich.console import Console
from rich.logging import RichHandler
from rich.text import Text

from canfar.auth import x509
from canfar.cli.discovery import DiscoveryGrid
from canfar.cli.login import _live_output
from canfar.cli.login_auth import authenticate_for_cli
from canfar.idp import get_idp
from canfar.models.config import Configuration
from canfar.models.registry import ServerProbe
from tests.helpers.cli import run
from tests.helpers.config import generate_cert, oidc_config
from tests.helpers.platform import (
    CHALLENGE,
    DEVICE_LOGIN,
    ISSUER,
    REGISTRY_URL,
    SRC_REGISTRY_URL,
    platform,
)

pytestmark = pytest.mark.usefixtures("config_path")


@pytest.fixture(autouse=True)
def browser():
    """Keep the web browser closed."""
    with patch("webbrowser.get") as mock_get:
        yield mock_get


def _lines(text: str) -> list[str]:
    """Return output lines with the elapsed time replaced."""
    return re.sub(r"\d+\.\ds", "N.Ns", Text.from_ansi(text).plain).strip().splitlines()


@pytest.mark.parametrize("complete", [True, False], ids=["complete-uri", "plain-uri"])
def test_srcnet_login_asks_presents_and_saves(serve, browser, monkeypatch, complete):
    monkeypatch.setenv("CANFAR_TOKEN", "cadc-token")
    monkeypatch.setenv("CANFAR_URL", "https://ws-uv.canfar.net/skaha/v1")
    challenge = (
        CHALLENGE if complete else {**CHALLENGE, "verification_uri_complete": None}
    )
    link = f"{ISSUER}/approve" + ("?code=ABC123" if complete else "")
    requests = serve(
        {
            **DEVICE_LOGIN,
            f"{ISSUER}/device": challenge,
            **platform(SRC_REGISTRY_URL, "alpha.example", "beta.example"),
        }
    )

    with patch("segno.make") as make_qr:
        result = run("login", "--timeout", "17", input="2\n3\n2\n")

    assert result.exit_code == 0, result.output
    browser.return_value.open.assert_called_once_with(link, new=2)
    make_qr.assert_called_once_with(link, error="H")
    make_qr.return_value.terminal.assert_called_once_with(compact=True)
    for expected in (
        (
            "Select an Identity Provider\n"
            "  1. Canadian Astronomy Data Centre (cadc)\n"
            "  2. SKA Regional Centre Network (srcnet)\n"
        ),
        f"\n  {link}\n",
        "Code: ABC123\n",
        "✓ Successfully authenticated as astronomer\n",
        (
            "\nSelect a Science Platform Server\n"
            "  1. alpha-example (ivo://alpha.example/skaha)\n"
            "  2. beta-example (ivo://beta.example/skaha)\n"
        ),
        "✓ Login completed successfully\n",
    ):
        assert expected in result.stdout
    assert "Please select one of the available options" in result.stdout
    assert {item.extensions["timeout"]["read"] for item in requests} == {17}
    sent = {
        item.headers.get("Authorization")
        for item in requests
        if item.url.host in {"alpha.example", "beta.example"}
    }
    assert sent == {None, "Bearer access-token"}

    saved = Configuration()
    assert (saved.active.authentication, saved.active.server) == (
        "srcnet",
        "beta-example",
    )
    assert set(saved.servers) >= {"alpha-example", "beta-example"}
    token = saved.authentication["srcnet"].token
    assert token.access.get_secret_value() == "access-token"
    assert token.refresh.get_secret_value() == "refresh-token"


def test_login_continues_without_a_browser(serve, browser):
    browser.side_effect = webbrowser.Error
    serve({**DEVICE_LOGIN, **platform(SRC_REGISTRY_URL, "alpha.example")})

    result = run("login", "srcnet")

    assert result.exit_code == 0, result.output
    assert "Please visit the URL manually." in result.stderr


@pytest.mark.parametrize(
    ("found", "options", "renews"),
    [
        ("valid", (), False),
        ("valid", ("--force",), True),
        ("expired", (), True),
        ("missing", (), True),
    ],
)
def test_cadc_login_reuses_only_a_valid_certificate(
    serve, certificate, found, options, renews
):
    if found != "missing":
        generate_cert(certificate, expired=found == "expired")

    def gather() -> dict[str, object]:
        generate_cert(certificate)
        return x509.inspect()

    requests = serve(platform(REGISTRY_URL, "cadc.nrc.ca"))

    with patch("canfar.auth.x509.gather", side_effect=gather) as mock_gather:
        result = run("login", "cadc", *options)

    assert result.exit_code == 0, result.output
    assert mock_gather.called is renews
    notice = "x509 certificate expired a month ago"
    assert (notice in result.stdout.splitlines()) is (found == "expired")
    assert {item.extensions["timeout"]["read"] for item in requests} == {10}
    saved = Configuration()
    assert (saved.active.authentication, saved.active.server) == ("cadc", "canfar")
    record = saved.authentication["cadc"]
    assert (record.path, record.expiry) == (certificate, x509.expiry(certificate))
    assert authenticate_for_cli(get_idp("cadc")) == record


_ADVICE = (
    "Check your network connection, or if the registry is slow, run "
    "canfar login srcnet --timeout 20"
)


def _refused(error: str):
    return lambda _: httpx2.Response(400, json={"error": error})


@pytest.mark.parametrize("existing", [False, True])
@pytest.mark.parametrize(
    ("replies", "message"),
    [
        (
            {f"{ISSUER}/token": _refused("access_denied")},
            ["OIDC device authorization was denied"],
        ),
        ({f"{ISSUER}/token": _refused("expired_token")}, ["Device flow timed out"]),
        (
            {SRC_REGISTRY_URL: httpx2.ConnectError("no route")},
            [
                "Failed to discover servers for IDP 'srcnet': SRCNet: no route",
                _ADVICE,
            ],
        ),
        ({SRC_REGISTRY_URL: ""}, ["No servers discovered for IDP 'srcnet'."]),
        (
            {
                SRC_REGISTRY_URL: "ivo://a.example/skaha="
                "https://alpha.example/skaha/capabilities"
            },
            [
                "Failed to inspect VOSpace Service 'same-namespace 'cavern' registry",
                "record' for Science Platform Server 'a-example': No same-namespace",
                "'cavern' registry record found for Science Platform Server",
                "'a-example'.",
            ],
        ),
    ],
    ids=["denied", "expired", "no-registry", "no-servers", "unusable-server"],
)
def test_failed_srcnet_login_saves_nothing(
    serve, config_path, existing, replies, message
):
    if existing:
        oidc_config(idp="srcnet").editor.save()
    before = config_path.read_bytes() if existing else None
    serve({**DEVICE_LOGIN, **platform(SRC_REGISTRY_URL, "alpha.example"), **replies})

    result = run("login", "srcnet")

    assert result.exit_code == 1
    assert " ".join(result.stderr.split()).endswith(" ".join(message))
    assert (config_path.read_bytes() if config_path.exists() else None) == before


@pytest.mark.parametrize(
    "gathered",
    [RuntimeError("certificate service unavailable"), [{"expiry": 1893456000.0}]],
    ids=["service-failure", "malformed"],
)
@pytest.mark.usefixtures("certificate")
def test_failed_certificate_request_is_reported(config_path, gathered):
    with patch("canfar.auth.x509.gather", side_effect=gathered):
        result = run("login", "cadc")

    assert result.exit_code == 1
    assert result.stderr.startswith("Failed to authenticate with X509 certificate: ")
    assert not config_path.exists()


def test_login_rejects_an_unknown_provider_and_allows_cancelling(config_path):
    result = run("login", "nope")
    assert (result.exit_code, "Unknown IDP: nope" in result.stderr) == (1, True)

    assert run("login", input="").exit_code == 0
    assert not config_path.exists()


@pytest.mark.parametrize(
    ("root", "options", "timeout", "retry"),
    [
        ((), (), 10, "--timeout 20"),
        (("--log-level", "warning"), ("--dev", "-t", "9"), 9, "--dev --timeout 18"),
        (("--log-level", "info"), ("--timeout", "200"), 200, "--timeout 300"),
        (("-vvv",), ("--timeout", "300"), 300, None),
    ],
    ids=["default", "keeps-dev", "caps-at-300", "at-limit"],
)
def test_login_shows_discovery_outcomes(serve, root, options, timeout, retry):
    """The grid names Servers from INFO on. The hint keeps ``--dev``."""
    names = ("ok", "slow", "down", "broken", "dev")
    dev = "--dev" in options
    serve(
        {
            **DEVICE_LOGIN,
            **platform(SRC_REGISTRY_URL, *(f"{name}.example" for name in names)),
            "https://slow.example/skaha": httpx2.ConnectTimeout("timed out"),
            "https://down.example/skaha": httpx2.ConnectError("not resolved"),
            "https://broken.example/skaha": 503,
            "https://dev.example/skaha": 503,
        }
    )

    result = run(*root, "login", "srcnet", *options)

    assert result.exit_code == 0, result.output
    lines = _lines(result.stderr)
    legend = f"+ 1 discovered   ~ 1 timeout   x 1 unreachable   ! {1 + dev} failed"
    grid = lines[lines.index(legend) - 1]
    named = "--log-level" not in root or "info" in root
    if named and root:
        assert grid.split() == [
            *("!", "broken-example", "x", "down-example"),
            *("+", "ok-example", "~", "slow-example"),
        ]
    else:
        assert grid == "! " * dev + "! x + ~"
        assert "ok-example" not in result.stderr
    after = lines[lines.index(legend) + 1 :]
    checked = f"Checked {4 + dev} servers in N.Ns with a {timeout}s request timeout."
    assert after[0] == checked
    hint = f"1 timed out. To wait longer, run canfar login srcnet {retry}"
    assert [line for line in after if "To wait longer" in line] == [hint] * bool(retry)


def test_device_flow_waits_for_the_poll_after_the_progress_ends(serve, monkeypatch):
    sleep = asyncio.sleep

    async def approve_late(_: httpx2.Request) -> httpx2.Response:
        for _ in range(20):
            await sleep(0)
        return httpx2.Response(200, json=DEVICE_LOGIN[f"{ISSUER}/token"])

    monkeypatch.setattr(asyncio, "sleep", lambda _: sleep(0))
    serve(
        {
            **DEVICE_LOGIN,
            f"{ISSUER}/device": {**CHALLENGE, "expires_in": 1},
            f"{ISSUER}/token": approve_late,
        }
    )

    record = authenticate_for_cli(get_idp("srcnet"))

    assert record.token.access.get_secret_value() == "access-token"


def test_live_output_routes_logs_and_restores_console(monkeypatch):
    live = Console(file=StringIO(), force_terminal=True)
    live.size = (120, live.size.height)
    original = Console(file=StringIO())
    handler = RichHandler(console=original)
    monkeypatch.setattr(logging.getLogger("canfar"), "handlers", [handler])
    terminal = SimpleNamespace(size=SimpleNamespace(width=72))
    monkeypatch.setattr("canfar.cli.login.Console", lambda **_: terminal)

    with _live_output(live):
        assert handler.console is live
        assert live.size.width == 72

    assert handler.console is original
    assert live.size.width == 120


def _grid(*reports: str, finished: bool = False, **options: object) -> DiscoveryGrid:
    """Build a grid from ``name status`` reports, in the order they arrive."""
    values = {"timeout": 10, "retry": "canfar login srcnet --timeout 20", **options}
    grid = DiscoveryGrid("srcnet", **values)
    for report in reports:
        name, status = report.split()
        grid.update(
            ServerProbe(
                name=name,
                uri=f"ivo://{name}.example/skaha",
                url=f"https://{name}.example/skaha",
                status=status,
            )
        )
    if finished:
        grid.finish()
    return grid


def _render(grid: DiscoveryGrid, color: str | None = None) -> str:
    file = StringIO()
    Console(file=file, width=80, color_system=color, force_terminal=bool(color)).print(
        grid
    )
    return file.getvalue()


_CHECKED = "Checked {} in N.Ns with a 10s request timeout."
_HINT = "1 timed out. To wait longer, run canfar login srcnet --timeout 20"


@pytest.mark.parametrize(
    ("reports", "finished", "lines"),
    [
        ([], False, ["Discovering srcnet servers... 0s"]),
        ([], True, []),
        (["a pending"], False, ["Checking 1 server... 0s"]),
        (["a pending", "a timeout"], True, [_CHECKED.format("1 server"), _HINT]),
        (["a unreachable"], True, [_CHECKED.format("1 server")]),
        (
            ["a connected", "b timeout", "c unreachable", "d error", "e pending"],
            False,
            [
                "+ ~ x ! .",
                (
                    "+ 1 discovered   ~ 1 timeout   x 1 unreachable   ! 1 failed   "
                    ". 1 pending"
                ),
                "Checking 5 servers... 0s",
            ],
        ),
        (
            ["a pending", "b pending", "c pending", "a timeout"],
            True,
            [
                "~ . .",
                (
                    "+ 0 discovered   ~ 1 timeout   x 0 unreachable   ! 0 failed   "
                    ". 2 pending"
                ),
                "Stopped after N.Ns; 2 of 3 servers not checked.",
            ],
        ),
        (
            ["z unreachable", "a pending", "a connected", "a pending", "a error"],
            True,
            [
                "+ x",
                "+ 1 discovered   ~ 0 timeout   x 1 unreachable   ! 0 failed",
                _CHECKED.format("2 servers"),
            ],
        ),
        (
            ["z unreachable", "a error", "a timeout"],
            True,
            [
                "~ x",
                "+ 0 discovered   ~ 1 timeout   x 1 unreachable   ! 0 failed",
                _CHECKED.format("2 servers"),
                _HINT,
            ],
        ),
    ],
    ids=[
        "waiting",
        "nothing-listed",
        "one-server",
        "one-timeout",
        "no-hint-without-timeout",
        "one-glyph-per-state",
        "stopped",
        "connected-wins",
        "latest-failure-wins",
    ],
)
def test_grid_lines(reports, finished, lines):
    text = _render(_grid(*reports, finished=finished))

    assert _lines(text) == lines
    assert not lines or (text.startswith("\n") and text.endswith("\n\n"))


def test_grid_omits_a_hint_that_cannot_help():
    text = _render(_grid("a timeout", finished=True, retry=None))

    assert _lines(text) == [_CHECKED.format("1 server")]


def test_named_grid_ignores_case_when_ordering():
    text = _render(_grid("Zeta connected", "alpha timeout", names=True))

    assert _lines(text)[0].split() == ["~", "alpha", "+", "Zeta"]


def test_color_grid_uses_squares_and_a_quiet_hint():
    ansi = _render(
        _grid("a connected", "b timeout", "c error", "d unreachable", finished=True),
        "standard",
    )

    assert _lines(ansi)[0] == "■ ■ ■ ■"
    for square in ("\x1b[32m■", "\x1b[33m■", "\x1b[31m■", "\x1b[90m■"):
        assert square in ansi
    hint = next(line for line in ansi.splitlines() if "timed out" in line)
    assert hint.startswith("\x1b[3;")
    pending = _render(_grid("a connected", "b pending"), "truecolor")
    assert _lines(pending)[0] == "■ □"
