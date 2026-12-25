"""Tests for ``canfar registry`` and private launches from the command line."""

from __future__ import annotations

import json
from base64 import b64encode

import pytest
import yaml

from tests.helpers.cli import machine_output, plain, run

SECRET = "harbor-s3cret"
IMAGE = "images.canfar.net/lisa-ddpc/protolab:latest"
HEADER = b64encode(f"ada:{SECRET}".encode()).decode()

pytestmark = pytest.mark.usefixtures("api")


def _login(*arguments: str, secret: str = SECRET, options: tuple[str, ...] = ()):
    command = (*options, "registry", "login", *arguments, "--secret-stdin")
    return run(*command, "-u", "ada", input=f"{secret}\n")


def _saved(config_path) -> dict[str, object]:
    return yaml.safe_load(config_path.read_text())["registries"]


def test_login_saves_by_host_and_never_shows_the_secret(config_path, tmp_path):
    log_file = tmp_path / "canfar.jsonl"

    logging = ("-vv", "--log-file", str(log_file))
    result = _login("https://Images.Canfar.Net/", options=logging)

    assert result.exit_code == 0
    assert "Saved credential for images.canfar.net as ada." in plain(result.stdout)
    assert SECRET not in result.output
    assert not log_file.exists() or SECRET not in log_file.read_text()
    credential = {"username": "ada", "secret": SECRET}
    assert _saved(config_path) == {"images.canfar.net": credential}
    assert config_path.stat().st_mode & 0o777 == 0o600


def test_login_needs_a_host_a_username_and_a_secret(config_path):
    for result, advice in (
        (run("registry", "login", "-u", "ada"), "--secret-stdin"),
        (run("registry", "login", "--secret-stdin", input=SECRET), "--username"),
        (_login(secret=""), "--secret-stdin"),
        (_login(secret="s" * 256), "1 to 255 characters"),
        (_login("https://a.example/project"), "Pass a host such as"),
    ):
        assert result.exit_code == 1
        assert advice in result.stderr
    assert not config_path.exists()


def test_login_asks_for_a_username_and_a_hidden_secret(config_path, monkeypatch):
    terminal = "typer.testing._NamedTextIOWrapper.isatty"
    monkeypatch.setattr(terminal, lambda _: True, raising=False)
    monkeypatch.setattr("getpass.getpass", lambda *_, **__: SECRET)

    result = run("registry", "login", input="ada\n")

    assert result.exit_code == 0, result.output
    credential = {"username": "ada", "secret": SECRET}
    assert _saved(config_path) == {"images.canfar.net": credential}


@machine_output
def test_ls_shows_where_a_credential_comes_from(config_path, monkeypatch, flags, load):
    assert "No registry credentials." in run("registry", "ls").stdout
    assert _login("harbor.example:5000").exit_code == 0
    monkeypatch.setenv("CANFAR_REGISTRY__USERNAME", "robot-ci")
    monkeypatch.setenv("CANFAR_REGISTRY__SECRET", "env-s3cret")

    human, machine = run("registry", "ls"), run("registry", "ls", *flags)

    assert load(machine.stdout) == [
        {"host": "harbor.example:5000", "username": "ada", "source": "saved"},
        {"host": "*", "username": "robot-ci", "source": "env"},
    ]
    assert "harbor.example:5000 ada saved * robot-ci env" in plain(human.stdout)
    for text in (human.output, machine.output, config_path.read_text()):
        assert "env-s3cret" not in text
    assert SECRET not in human.output + machine.output


def test_logout_removes_one_host_and_repeats_cleanly(config_path, monkeypatch):
    assert _login().exit_code == _login("harbor.example").exit_code == 0

    first = run("registry", "logout")
    monkeypatch.setenv("CANFAR_REGISTRY__USERNAME", "robot-ci")
    monkeypatch.setenv("CANFAR_REGISTRY__SECRET", "env-s3cret")
    again = run("registry", "logout")

    assert (first.exit_code, again.exit_code) == (0, 0)
    assert "Removed credential for images.canfar.net." in first.stdout
    assert "Not logged in to images.canfar.net." in again.stdout
    assert first.stderr == ""
    assert "still supply a credential" in plain(again.stderr)
    assert list(_saved(config_path)) == ["harbor.example"]


@pytest.mark.parametrize("private", [True, False])
def test_create_sends_the_credential_only_with_private(serve, private):
    requests = serve(lambda request: f"{request.url.params['name']}-id\n")
    assert _login().exit_code == 0
    flags = ["--private"] if private else []

    result = run("create", "headless", IMAGE, "-r", "3", "-o", "json", *flags)

    assert result.exit_code == 0
    assert len(json.loads(result.stdout)) == 3
    sent = [request.headers.get("X-Skaha-Registry-Auth") for request in requests]
    assert sent == [HEADER if private else None] * 3
    assert SECRET not in result.output
    assert HEADER not in result.output


@pytest.mark.parametrize("flags", ["", "-o json", "-o yaml", "--dry-run"])
def test_private_create_needs_a_credential(serve, config_path, flags):
    requests = serve({})

    result = run("create", "headless", IMAGE, "--private", *flags.split())

    assert result.exit_code == 1
    assert requests == []
    assert "canfar registry login images.canfar.net" in result.stderr
    assert "CANFAR_REGISTRY__USERNAME" in result.stderr
    assert not config_path.exists()


def test_private_dry_run_checks_the_image_and_hides_the_credential():
    assert _login().exit_code == 0
    dry_run = ("--private", "--dry-run")

    result = run("create", "headless", IMAGE, *dry_run)
    assert result.exit_code == 0
    assert f"Resolved image: {IMAGE}" in result.stdout
    assert "Private: True" in result.stdout
    assert SECRET not in result.output
    assert HEADER not in result.output

    result = run("create", "headless", "skaha/astroml", *dry_run)
    assert result.exit_code == 1
    assert "HOST/PROJECT/IMAGE" in result.stderr
    assert "images.canfar.net/skaha/astroml:latest" in result.stderr
    assert "Resolved image" not in result.stdout


@pytest.mark.parametrize(
    ("flags", "hint"),
    [([], "rerun with --private"), (["--private"], "canfar registry ls")],
)
def test_failed_create_hint_mentions_private(serve, flags, hint):
    serve(lambda _: 503)
    assert _login().exit_code == 0

    result = run("create", "headless", IMAGE, "-o", "json", *flags)

    assert result.exit_code == 1
    error = json.loads(result.stderr)
    assert error["code"] == "transport.failure"
    assert hint in error["hint"]
