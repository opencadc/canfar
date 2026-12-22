"""Tests for the ``canfar auth`` and ``canfar server`` commands."""

from __future__ import annotations

import json
import time

import httpx2
import pytest
from typer.testing import CliRunner

from canfar.cli.auth import auth
from canfar.errors import StructuredError
from canfar.models.active import ActiveConfig
from canfar.models.config import Configuration
from canfar.models.http import (
    ResourceRange,
    Server,
    ServerResources,
    SessionResources,
)
from canfar.utils.console import emit_cli_active_server_banner
from tests.helpers.cli import machine_output, plain, run
from tests.helpers.config import (
    generate_cert,
    oidc_credential,
    x509_credential,
)
from tests.helpers.platform import REGISTRY_URL, SRC_REGISTRY_URL, platform

ONLINE = platform(REGISTRY_URL, "home.example") | platform(
    SRC_REGISTRY_URL, "alpha.example", "beta.example"
)


def _server(idp: str, name: str, **updates: object) -> Server:
    """Build a Server at a host that is named after it."""
    place = f"{name}.example/skaha"
    return Server(
        idp=idp,
        name=name,
        uri=f"ivo://{place}",
        url=f"https://{place}",
        version="v1",
        auths=["x509"],
        **updates,
    )


ALPHA, BETA = _server("srcnet", "alpha"), _server("srcnet", "beta")


@pytest.fixture(autouse=True)
def save(config_path, certificate):
    """Save an active CADC record and an SRCNet record, and return the function."""
    generate_cert(certificate)
    expiry = time.time() + 10.5 * 86400

    def save(*servers: Server, active: str | None = "home") -> None:
        config_path.unlink(missing_ok=True)
        Configuration(
            active=ActiveConfig(authentication="cadc", server=active),
            authentication={
                "cadc": x509_credential("cadc", path=certificate, expiry=expiry),
                "srcnet": oidc_credential("srcnet"),
            },
            servers={server.name: server for server in servers},
        ).editor.save()

    save(_server("cadc", "home"), ALPHA, BETA)
    return save


# canfar auth


def test_auth_shows_the_active_and_all_saved_records():
    """``canfar auth`` alone is ``canfar auth show``."""
    shown, listed = run("auth", "show"), run("auth", "ls")

    assert plain(shown.stdout) == (
        "@home Active Authentication Field Value IDP cadc "
        "Name Canadian Astronomy Data Centre Mode x509 "
        "Expiry 10 days from now Server home"
    )
    assert run("auth").stdout == shown.stdout
    assert CliRunner().invoke(auth).stdout == shown.stdout.removeprefix("@home\n")
    assert plain(listed.stdout) == (
        "@home Saved Authentication Records Active IDP Mode Server "
        "✅ cadc x509 home srcnet oidc N/A"
    )


@machine_output
def test_auth_machine_output_is_data_only(flags, load):
    """``show`` prints the same record that ``ls`` marks as active."""
    shown, listed = run("auth", "show", *flags), run("auth", "ls", *flags)

    assert (shown.stderr, listed.stderr) == ("", "")
    assert run("auth", *flags).stdout == shown.stdout
    active, other = load(listed.stdout)
    assert load(shown.stdout) == active
    assert active == {
        "idp": "cadc",
        "name": "Canadian Astronomy Data Centre",
        "mode": "x509",
        "expiry": pytest.approx(time.time() + 10.5 * 86400, abs=60),
        "active": True,
        "server": "home",
    }
    assert (other["idp"], other["active"], other["server"]) == ("srcnet", False, None)


def test_banner_is_optional(save, capsys):
    """``console.banner`` hides the line that names the active Server."""
    emit_cli_active_server_banner()
    assert capsys.readouterr().out == ""
    for value, first in (("false", "Saved Authentication Records"), ("true", "@home")):
        assert run("config", "set", "console.banner", value).exit_code == 0
        assert run("auth", "ls").stdout.lstrip().startswith(first)
    save(active=None)
    assert run("auth", "ls").stdout.startswith("@unknown\n")


def test_auth_use_validates_first_and_remembers_each_server(serve):
    """The old selection stays saved until the new login has reached its Server."""
    seen = []

    def context(request: httpx2.Request) -> dict[str, int]:
        token = request.headers.get("Authorization")
        seen.append((Configuration().active.authentication, request.url.host, token))
        return {"maxInteractiveSessions": 3}

    hosts = ("home", "alpha", "beta")
    contexts = {f"https://{host}.example/skaha/v1/context": context for host in hosts}
    serve(ONLINE | contexts)

    chosen = run("auth", "use", "srcnet", input="2\n")
    home, again = run("auth", "use", "cadc"), run("auth", "use", "srcnet")

    assert "\n  2. beta (ivo://beta.example/skaha)\n" in chosen.stdout
    assert "Auto-selected" not in chosen.stdout
    assert "✓ Switched active authentication to srcnet\n" in chosen.stdout
    assert "✓ Auto-selected server home\n" in home.stdout
    assert plain(again.stdout) == (
        "@home ✓ Auto-selected server beta ✓ Switched active authentication to srcnet"
    )
    assert seen == [
        ("cadc", "beta.example", "Bearer access-token"),
        ("srcnet", "home.example", None),
        ("cadc", "beta.example", "Bearer access-token"),
    ]
    active = Configuration().active
    assert (active.authentication, active.server) == ("srcnet", "beta")
    assert active.servers == {"cadc": "home", "srcnet": "beta"}

    assert run("auth", "rm", "cadc").exit_code == 0
    assert Configuration().active.servers == {"srcnet": "beta"}


def test_auth_use_selects_an_only_server(save, serve):
    """There is no question when the provider has one Server."""
    save(_server("cadc", "home"), ALPHA)
    serve(ONLINE)

    result = run("auth", "use", "srcnet")

    assert "✓ Auto-selected server alpha\n" in result.stdout
    assert Configuration().active.server == "alpha"


def test_auth_rm_confirms_only_the_active_record():
    """This also removes the Servers of the record."""
    kept = run("auth", "rm", "cadc", input="n\n")
    assert (kept.exit_code, kept.stderr) == (0, "Removal cancelled\n")
    assert "Remove active authentication 'cadc'? [y/n] (n):" in kept.stdout
    assert "cadc" in Configuration().authentication

    removed = run("auth", "rm", "cadc", "--force")
    assert removed.stdout == "@home\n✓ Removed authentication for cadc\n"
    saved = Configuration()
    assert (set(saved.authentication), set(saved.servers)) == (
        {"srcnet"},
        {"alpha", "beta"},
    )


def test_auth_purge_keeps_console_settings():
    """This removes records and Servers, but keeps the display settings."""
    run("config", "set", "console.width", "99")

    assert run("auth", "purge", "--force").exit_code == 0

    saved = Configuration()
    assert saved.console.width == 99
    assert not {"home", "alpha", "beta"} & set(saved.servers)


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        ("auth use nope", "Unknown IDP: nope"),
        ("auth use srcnet", "No servers discovered for IDP 'srcnet'."),
        ("auth rm nope", "Unknown IDP: nope"),
        ("auth purge", "Authentication purge requires --force."),
        (
            "server use nope",
            (
                "Server 'nope' not found for IDP 'cadc'. "
                "Use a server URI or run discovery with `canfar server ls`."
            ),
        ),
    ],
)
def test_refused_changes_leave_the_configuration(
    config_path, save, serve, arguments, message
):
    """The error goes to stderr, and the file stays as it was."""
    save(_server("cadc", "home"))
    serve(ONLINE | {SRC_REGISTRY_URL: ""})
    before = config_path.read_bytes()

    result = run(*arguments.split())

    assert (result.exit_code, result.stdout) == (1, "@home\n")
    assert message in plain(result.stderr)
    assert config_path.read_bytes() == before


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        ("auth ls --output toml", "Invalid value"),
        ("-o json auth ls", "No such option: -o"),
        ("auth -o json ls", "Place --output json or --output yaml after the"),
        ("auth --output yaml show", "Place --output json or --output yaml after the"),
        ("auth purge --json --force", "No such option: --json"),
        ("auth purge -o json --force", "No such option: -o"),
    ],
)
def test_misplaced_output_options_are_usage_errors(arguments, message):
    """``--output`` belongs after the last subcommand."""
    result = run(*arguments.split())

    assert (result.exit_code, result.stdout) == (2, "")
    assert message in plain(result.stderr)


# canfar server


def test_server_ls_shows_limits_of_the_active_provider(save):
    """Limits that are not known show as unknown, never as a default."""
    limits = ServerResources(
        flexible=SessionResources(
            cores=ResourceRange(min=1, max=2), ram=ResourceRange(min=2, max=4)
        ),
        fixed=SessionResources(
            cores=ResourceRange(min=1, max=34), ram=ResourceRange(min=1, max=384)
        ),
        gpus=ResourceRange(min=0, max=0),
        sessions=5,
    )
    save(_server("cadc", "home", resources=limits), _server("cadc", "legacy"), ALPHA)

    result = run("server", "ls")

    rows = [" ".join(line.split()) for line in result.stdout.splitlines()]
    assert rows[0] == "@home"
    home = rows.index("home ivo://home.example/skaha v1 1-2 cores 1-34 cores none 5")
    assert rows[home + 1] == "https://home.example/skaha 2-4 GB 1-384 GB"
    unknown = " ".join(["unknown"] * 4)
    assert f"legacy ivo://legacy.example/skaha v1 {unknown}" in rows
    assert "alpha" not in result.stdout


@machine_output
def test_server_ls_machine_output_is_data_only(flags, load):
    """The output keeps null fields, so that scripts can rely on every key."""
    result = run("server", "ls", *flags)

    assert (result.exit_code, result.stderr) == (0, "")
    assert load(result.stdout) == [
        {
            "name": "home",
            "uri": "ivo://home.example/skaha",
            "url": "https://home.example/skaha",
            "version": "v1",
            "auths": ["x509"],
            "idp": "cadc",
            "storage": {},
            "resources": None,
        }
    ]


@pytest.mark.parametrize("selector", ["ivo://other.example/skaha", "other"])
def test_server_use_selects_by_uri_or_name(save, serve, selector):
    """The confirmation repeats what the user typed."""
    save(_server("cadc", "home"), _server("cadc", "other"))
    serve(platform(REGISTRY_URL, "other.example"))

    result = run("server", "use", selector)

    assert result.stdout == f"@home\n✓ Active server set to {selector}\n"
    active = Configuration().active
    assert (active.server, active.servers["cadc"]) == ("other", "other")


@machine_output
def test_first_server_ls_logs_discovery_on_stderr(save, serve, flags, load):
    """Only the list reaches stdout, even with INFO logging."""
    save(active=None)
    serve(platform(REGISTRY_URL, "cadc.nrc.ca"))

    result = run("--log-level", "info", "server", "ls", *flags)

    assert result.exit_code == 0, result.stderr
    assert [server["name"] for server in load(result.stdout)] == ["canfar"]
    assert "Fetched CADC" in result.stderr


@pytest.mark.parametrize(
    ("registry", "code", "message"),
    [
        (
            httpx2.ConnectError("registry unavailable"),
            "server.discovery_failed",
            "Failed to discover servers for IDP 'cadc': CADC: registry unavailable",
        ),
        ("", "server.none_available", "No servers discovered for IDP 'cadc'."),
    ],
)
def test_failed_discovery_is_one_error(save, serve, registry, code, message):
    """An unreachable registry and an empty one have their own codes."""
    save(active=None)
    serve({REGISTRY_URL: registry})

    human = run("server", "ls")
    machine = run("server", "ls", "-o", "json")

    assert (human.exit_code, human.stdout) == (machine.exit_code, machine.stdout)
    assert (machine.exit_code, machine.stdout) == (1, "")
    error = StructuredError.model_validate(json.loads(machine.stderr))
    assert (error.code, error.message) == (code, message)
    assert plain(human.stderr) == f"{message} {error.hint}"
