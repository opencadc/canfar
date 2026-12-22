"""Tests for the configuration file: sources, edits, saves, and upgrades."""

from __future__ import annotations

import json
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

import pytest
import yaml
from pydantic import ValidationError
from pydantic_settings import YamlConfigSettingsSource
from pydantic_settings.sources import EnvSettingsSource

from canfar.config.migration import UPGRADES, ConfigResetRequiredError, upgrade
from canfar.models.active import ActiveConfig
from canfar.models.auth import X509Credential
from canfar.models.config import Configuration, default_authentication
from canfar.models.http import Server
from canfar.models.registry import RegistryCredential
from tests.helpers.cli import machine_output, plain, run
from tests.helpers.config import oidc_credential

pytestmark = pytest.mark.usefixtures("config_path")

# Read before any test starts, because ``config_path`` replaces it.
DEFAULT_CERTIFICATE = default_authentication["cadc"].path

SAVED = """\
version: 3
active: {authentication: cadc, server: canfar}
authentication:
  cadc: {mode: x509, path: /saved/cert.pem, expiry: 9.0}
  srcnet:
    mode: oidc
    client: {identity: client-id, secret: raw-secret}
    token: {access: raw-access, refresh: raw-refresh}
servers:
  canfar:
    idp: cadc
    uri: ivo://cadc.nrc.ca/skaha
    url: https://ws-uv.canfar.net/skaha
    version: v1
    auths: [x509]
  sweSRC:
    idp: srcnet
    uri: ivo://swesrc.chalmers.se/skaha
    url: https://services.swesrc.chalmers.se/skaha
registries:
  images.canfar.net: {username: ada, secret: saved-s3cret}
"""
SECRETS = ("raw-secret", "raw-access", "raw-refresh", "saved-s3cret", "env-s3cret")


@pytest.fixture
def saved(config_path):
    """Load a configuration file with two identities."""
    config_path.write_text(SAVED)
    return Configuration()


# Defaults and sources


def test_defaults_describe_the_canfar_server(config_path, capsys):
    """Reading the defaults creates no file. Saving writes exactly these."""
    assert Path.home() / ".ssl" / "cadcproxy.pem" == DEFAULT_CERTIFICATE
    config = Configuration()

    document = {
        "version": 3,
        "active": {"authentication": "cadc", "server": "canfar", "servers": {}},
        "authentication": {
            "cadc": {
                "idp": "cadc",
                "mode": "x509",
                "path": str(config_path.with_name("cadcproxy.pem")),
                "expiry": 0.0,
            }
        },
        "servers": {
            "canfar": {
                "name": "canfar",
                "idp": "cadc",
                "uri": "ivo://cadc.nrc.ca/skaha",
                "url": "https://ws-uv.canfar.net/skaha",
                "version": "v1",
                "auths": ["x509"],
                "storage": {
                    "arc": {
                        "uri": "ivo://cadc.nrc.ca/arc",
                        "url": "https://ws-uv.canfar.net/arc",
                    },
                    "vault": {
                        "uri": "ivo://cadc.nrc.ca/vault",
                        "url": "https://cadc-west-01.canfar.net/vault",
                    },
                },
            }
        },
        "registries": {},
        "console": {"width": 120, "banner": True},
    }
    assert config.model_dump(mode="json", exclude_none=True) == document
    assert Configuration.model_validate_json(config.model_dump_json()) == config
    assert not config_path.exists()
    assert capsys.readouterr().err == ""
    config.editor.save()
    assert yaml.safe_load(config_path.read_text()) == document


def test_default_records_are_not_shared():
    """Changing one configuration does not change the next one."""
    first = Configuration()
    first.active.servers["cadc"] = "canfar"
    first.authentication["cadc"].expiry = 42.0
    first.servers["canfar"].storage.clear()

    second = Configuration()

    assert second.active.servers == {}
    assert second.authentication["cadc"].expiry == 0.0
    assert set(second.servers["canfar"].storage) == {"arc", "vault"}


@pytest.mark.usefixtures("saved")
def test_arguments_beat_environment_beats_file(monkeypatch):
    """The configuration ignores a ``CANFAR_ACTIVE`` variable from an old release."""
    monkeypatch.setenv("CANFAR_ACTIVE", "legacy-context-name")
    assert Configuration().active.authentication == "cadc"

    monkeypatch.delenv("CANFAR_ACTIVE")
    monkeypatch.setenv("CANFAR_ACTIVE__AUTHENTICATION", "srcnet")
    monkeypatch.setenv("CANFAR_ACTIVE__SERVER", "sweSRC")
    active = Configuration().active
    assert (active.authentication, active.server) == ("srcnet", "sweSRC")

    active = ActiveConfig(authentication="cadc", server="canfar")
    assert Configuration(active=active).active == active


def test_sources_are_ranked():
    """Arguments come first, then the environment, the file, and secrets."""
    first, environment, file, last = Configuration.settings_customise_sources(
        Configuration, "arguments", "environment", "dotenv", "secrets"
    )

    assert (first, last) == ("arguments", "secrets")
    assert isinstance(environment, EnvSettingsSource)
    assert isinstance(file, YamlConfigSettingsSource)


@pytest.mark.parametrize("key", ["1bad", "bad.name", ""])
def test_keys_must_work_in_dotted_paths(key):
    """``canfar config get servers.NAME.url`` needs names without dots."""
    with pytest.raises(ValidationError, match="Invalid server name"):
        Configuration(servers={key: Server(idp="cadc")})
    with pytest.raises(ValidationError, match="Invalid IDP key"):
        Configuration(authentication={key: X509Credential(idp="cadc")})


@pytest.mark.parametrize(
    ("active", "error"),
    [
        ({"authentication": "gone"}, "Active authentication 'gone' not found"),
        ({"server": "gone"}, "Active server 'gone' not found"),
        ({"servers": {"cadc": "gone"}}, "Remembered server 'gone' not found"),
        ({"servers": {"gone": "canfar"}}, "authentication 'gone' not found"),
        ({"servers": {"cadc": "sweSRC"}}, "'sweSRC' does not belong to IDP 'cadc'"),
    ],
)
def test_selection_must_name_saved_records(active, error):
    """The error names the record that is missing."""
    document = yaml.safe_load(SAVED)
    document["active"] |= active

    with pytest.raises(ValidationError, match=error):
        Configuration.model_validate(document)


def test_unknown_settings_are_rejected():
    """A misspelled setting raises an error."""
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        Configuration(invalid_field="value")


def test_saved_registry_credential_wins_over_the_environment(
    saved, config_path, monkeypatch
):
    """A save never writes credentials from the environment to the file."""
    monkeypatch.setenv("CANFAR_REGISTRY__URL", "https://images.canfar.net/v2")
    monkeypatch.setenv("canfar_registry__username", "robot-ci")
    assert saved.registry_credential("ghcr.io") is None

    monkeypatch.setenv("canfar_registry__secret", "env-s3cret")
    registries = '{"ghcr.io": {"username": "x", "secret": "from-env-map"}}'
    monkeypatch.setenv("CANFAR_REGISTRIES", registries)
    config = Configuration()
    config.editor.save()

    assert config.registry_credential("images.canfar.net").username == "ada"
    assert config.registry_credential("ghcr.io").username == "robot-ci"
    written = config_path.read_text()
    assert "saved-s3cret" in written
    for value in ("robot-ci", "env-s3cret", "from-env-map"):
        assert value not in written


# Edits


def test_configuration_is_edited_through_its_editor(saved):
    """The model itself has no other public operations."""
    public = {name for name in vars(Configuration) if not name.startswith("_")}

    assert public == {
        *("editor", "from_document", "model_config", "registry_credential"),
        "settings_customise_sources",
    }
    assert "editor" not in saved.model_dump()


def test_edits_reach_the_file_and_leave_other_records_alone(saved, config_path):
    """Only the owner can read the saved file."""
    before = saved.model_copy(deep=True)

    assert saved.editor.set("console.width", 132) is saved
    saved.editor.set("servers.canfar.auths", ["x509", "oidc"])
    saved.editor.set("servers.second", Server(idp="second", url="https://second.test"))
    record = {"mode": "x509", "path": "/second.pem", "expiry": 0}
    saved.editor.set("authentication.second", record)
    saved.editor.save()

    loaded = Configuration()
    assert loaded == saved
    assert loaded.console.width == loaded.editor.get("console.width") == 132
    assert loaded.editor.get("servers.canfar.auths") == ["x509", "oidc"]
    assert loaded.editor.get("servers.second")["name"] == "second"
    assert loaded.authentication["second"].idp == "second"
    assert loaded.active == before.active
    assert loaded.servers["sweSRC"] == before.servers["sweSRC"]
    for idp in ("cadc", "srcnet"):
        assert loaded.authentication[idp] == before.authentication[idp]
    assert config_path.stat().st_mode & 0o777 == 0o600

    saved.editor.set("authentication", {"cadc": saved.authentication["cadc"]})
    assert set(saved.authentication) == {"cadc"}


@pytest.mark.parametrize(
    ("key", "value", "error"),
    [
        ("console.width", "not-an-int", "valid integer"),
        ("console.width.deep", 1, "Expected mapping below key 'width'"),
        ("console..width", 1, "empty segment"),
        ("servers.canfar.auths.0", "oidc", "List indices are not supported"),
        ("servers.canfar.cores", 4, "Extra inputs are not permitted"),
        ("servers", {"invalid.name": Server()}, "Invalid server name"),
        ("authentication", {}, "Active authentication 'cadc' not found"),
    ],
)
def test_rejected_edits_change_nothing(saved, config_path, key, value, error):
    """The object and the file both stay as they were."""
    with pytest.raises((TypeError, ValueError), match=error):
        saved.editor.set(key, value)

    assert saved == Configuration()
    assert config_path.read_text() == SAVED


@pytest.mark.parametrize(
    ("key", "error"),
    [
        ("missing", "missing"),
        ("console.width.deep", "Expected mapping for key 'deep'"),
        ("servers.canfar.auths.0", "List indices are not supported"),
    ],
)
def test_unknown_keys_cannot_be_read(key, error):
    """The error says which part of the path failed."""
    with pytest.raises((KeyError, ValueError), match=error):
        Configuration().editor.get(key)


# Saves


def test_saved_configuration_loads_unchanged(monkeypatch, tmp_path):
    """A save creates missing folders, and writes registry hosts in lower case."""
    monkeypatch.setattr("canfar.models.config.CONFIG_PATH", tmp_path / "a/b/c.yaml")
    token = {"token_type": "Bearer", "scope": "openid profile", "refresh_expiry": None}
    credential = RegistryCredential(username="ada", secret="s3cret")
    config = Configuration(
        active=ActiveConfig(authentication="srcnet", server=None),
        authentication={
            "srcnet": oidc_credential("srcnet", **token),
            "cadc": X509Credential(idp="cadc", path=Path("/c.pem"), expiry=9.5),
        },
        registries={"Harbor.Example:5000": credential},
    )

    config.editor.save()

    assert Configuration() == config
    assert config.registries == {"harbor.example:5000": credential}


@pytest.mark.parametrize("original", [SAVED, None], ids=["replace", "create"])
@pytest.mark.parametrize(
    ("step", "error"),
    [
        ("canfar.config.editor.yaml.dump", TypeError("cannot serialize")),
        ("canfar.config.editor.os.fsync", OSError("disk full")),
        ("canfar.config.editor.Path.replace", OSError("cannot replace")),
        ("active.authentication", "Active authentication 'missing' not found"),
    ],
    ids=["serialize", "write", "replace", "validate"],
)
def test_failed_save_keeps_the_previous_file(config_path, original, step, error):
    """No step leaves a temporary file behind when it fails."""
    if original:
        config_path.write_text(original)
    config = Configuration()
    if step == "active.authentication":
        config.active.authentication = "missing"
        failing = nullcontext()
    else:
        failing = patch(step, side_effect=error)

    failure = f"(?s)Failed to save configuration to {config_path}: .*{error}"
    with failing, pytest.raises(OSError, match=failure):
        config.editor.save()

    files = [path.read_text() for path in config_path.parent.iterdir()]
    assert files == ([original] if original else [])


def test_unusable_config_path_is_reported(monkeypatch, tmp_path):
    """The path is a folder, or it lies below a file."""
    config = Configuration()

    monkeypatch.setattr("canfar.models.config.CONFIG_PATH", tmp_path)
    with pytest.raises(OSError, match=f"Failed to save configuration to {tmp_path}"):
        config.editor.save()
    (tmp_path / "file").touch()
    blocked = tmp_path / "file" / "config.yaml"
    monkeypatch.setattr("canfar.models.config.CONFIG_PATH", blocked)
    with pytest.raises(OSError, match="File exists"):
        config.editor.save()


# Upgrades

VERSION_1 = """\
version: 1
active: {authentication: srcnet, server: sweSRC}
authentication:
  srcnet:
    mode: oidc
    client: {secret: raw-secret}
    token: {access: raw-access, refresh: raw-refresh}
servers:
  canfar:
    idp: cadc
    uri: ivo://cadc.nrc.ca/skaha
    url: https://ws-uv.canfar.net/skaha
    cores: 8
    ram: 32
    gpus: 1
    status: reachable
    storage:
      arc: {uri: 'ivo://cadc.nrc.ca/arc', url: 'https://example.test/arc'}
  sweSRC:
    idp: srcnet
    url: https://services.swesrc.chalmers.se/skaha
console: {width: 100, file: /tmp/out.txt}
"""


@pytest.mark.parametrize("version", ["1", "'1'"])
def test_version_1_file_is_upgraded_once(config_path, monkeypatch, capsys, version):
    """The upgrade does not write values from the environment to the file."""
    config_path.write_text(VERSION_1.replace("1", version, 1))
    monkeypatch.setenv("CANFAR_CONSOLE__WIDTH", "80")

    config, upgraded = Configuration(), config_path.read_text()

    assert capsys.readouterr().err == "Migrating canfar client config v1 → v3\n"
    assert Configuration() == config
    assert config_path.read_text() == upgraded
    assert capsys.readouterr().err == ""

    document = yaml.safe_load(upgraded)
    assert (document["version"], document["active"]["server"]) == (3, "sweSRC")
    assert config.console.width == 80
    assert document["console"] == {"width": 100, "banner": True}
    assert set(document["authentication"]) == {"cadc", "srcnet"}
    credential = document["authentication"]["srcnet"]
    assert credential["client"]["secret"] == "raw-secret"
    assert credential["token"] == {"access": "raw-access", "refresh": "raw-refresh"}
    assert document["servers"]["sweSRC"]["name"] == "sweSRC"
    canfar = document["servers"]["canfar"]
    assert set(canfar) == {
        *("name", "idp", "uri", "url", "version", "auths"),
        "storage",
    }
    assert {name: service["url"] for name, service in canfar["storage"].items()} == {
        "arc": "https://example.test/arc",
        "vault": "https://cadc-west-01.canfar.net/vault",
    }


@pytest.mark.parametrize(
    "block",
    [
        "{}",
        "{url: 'https://images.canfar.net'}",
        "{url: 'https://Harbor.Example/', username: ada, secret: file-s3cret}",
    ],
    ids=["empty", "url-only", "credential"],
)
def test_version_2_registry_block_is_dropped(config_path, monkeypatch, block):
    """The upgrade drops the secret. ``canfar registry login`` saves a new one."""
    active = "active: {authentication: cadc, server: canfar}"
    config_path.write_text(f"version: 2\n{active}\nregistry: {block}\n")
    monkeypatch.setenv("CANFAR_REGISTRY__USERNAME", "robot-ci")
    monkeypatch.setenv("CANFAR_REGISTRY__SECRET", "env-s3cret")

    config, document = Configuration(), yaml.safe_load(config_path.read_text())

    assert (document["version"], document["registries"]) == (3, {})
    assert "registry" not in document
    assert set(document["servers"]) == {"canfar"}
    assert "s3cret" not in config_path.read_text()
    assert config.registry_credential("harbor.example").username == "robot-ci"


@pytest.mark.parametrize("version", ["3", "'3'"])
def test_current_file_is_not_rewritten(config_path, capsys, version):
    """Loading leaves the file alone, even when its version is quoted."""
    content = SAVED.replace("3", version, 1)
    config_path.write_text(content)

    config = Configuration()

    assert config.version == 3
    assert config.authentication["cadc"].path == Path("/saved/cert.pem")
    assert config.servers["canfar"].storage == {}
    assert config_path.read_text() == content
    assert capsys.readouterr().err == ""


@pytest.mark.parametrize(
    ("content", "problem"),
    [
        ("active: default\ncontexts: {}\n", "version = <missing> (expected 3)"),
        ("version: 99\n", "version = 99 (expected 3)"),
        ("- a\n", "['a'] (expected a mapping of settings)"),
        (
            "version: 1\nfuture_key: true\n",
            "future_key = True (Extra inputs are not permitted)",
        ),
        ("version: [1\n", "invalid YAML: while parsing a flow sequence"),
    ],
    ids=["legacy", "newer", "list", "unknown-field", "malformed"],
)
def test_unreadable_file_is_left_for_the_user(config_path, capsys, content, problem):
    """The error says what is wrong and how to reset the file."""
    config_path.write_text(content)

    with pytest.raises(ConfigResetRequiredError) as caught:
        Configuration()

    assert caught.value.code == "config.invalid"
    message = str(caught.value).partition(f' in "{config_path}"')[0]
    assert message == f"CANFAR config error:\n  {problem}"
    assert caught.value.hint == (
        "If you recently updated canfar, reset the configuration with "
        f"`rm {config_path}`, then run `canfar login` and try again."
    )
    assert [path.read_text() for path in config_path.parent.iterdir()] == [content]
    assert capsys.readouterr().err == ""


def test_upgrade_steps_run_in_order(monkeypatch):
    """Each older version has one step, and defaults fill in the rest."""
    current = Configuration.model_fields["version"].default
    assert list(UPGRADES) == list(range(1, current))
    for version in UPGRADES:
        monkeypatch.setitem(
            UPGRADES,
            version,
            lambda data, version=version: {"steps": [*data["steps"], version]},
        )
    defaults = {"version": current, "console": {"width": 120}}

    upgraded = upgrade({"version": 1, "steps": []}, 1, defaults)

    assert upgraded == {**defaults, "steps": list(UPGRADES)}


# canfar config


@machine_output
def test_config_values_are_printed(config_path, flags, load):
    """People see plain values. Scripts get JSON or YAML."""
    show, width = run("config", "show"), run("config", "get", "console.width")
    warning = f"{config_path} does not exist, showing defaults."
    assert "'version': 3" in show.stdout
    assert width.stdout.endswith("\n120\n")
    assert warning.replace(" ", "") in plain(show.stderr).replace(" ", "")
    machine = run("config", "show", *flags)
    assert load(machine.stdout) == Configuration().model_dump(mode="json")
    assert machine.stderr == show.stderr

    for key, text in (
        ("console", '{\n  "width": 130,\n  "banner": true\n}'),
        ("servers.canfar.auths", '[\n  "x509"\n]'),
        ("servers.canfar.resources", "null"),
        ("servers.canfar.url", "https://example.test/skaha"),
        ("servers.canfar.name", "canfar"),
        ("authentication.cadc.idp", "cadc"),
    ):
        if key == "console":
            assert run("config", "set", "console.width", "130").exit_code == 0
        elif key == "servers.canfar.url":
            assert run("config", "set", key, text).exit_code == 0
        human, machine = run("config", "get", key), run("config", "get", key, *flags)
        assert human.stdout == f"@canfar\n{text}\n"
        assert load(machine.stdout) == Configuration().editor.get(key)
    assert "discovered" in run("config", "show").stdout


def test_config_output_hides_secrets(config_path, monkeypatch):
    """An unset secret shows as null, not as a hidden value."""
    config_path.write_text(SAVED)
    monkeypatch.setenv("CANFAR_REGISTRY__USERNAME", "robot-ci")
    monkeypatch.setenv("CANFAR_REGISTRY__SECRET", "env-s3cret")
    hidden = "**********"

    for command in (
        "show",
        "show -o json",
        "get registries",
        "get authentication.srcnet.client.secret",
        "get authentication.srcnet -o json",
        "get authentication.srcnet.token -o json",
    ):
        result = run("config", *command.split())
        assert result.exit_code == 0
        assert hidden in result.output
        assert not [secret for secret in SECRETS if secret in result.output]

    record = json.loads(run("config", "get", "authentication.srcnet", "-ojson").stdout)
    assert record["client"]["identity"] == "client-id"
    assert [record["client"]["secret"], *record["token"].values()][:3] == [hidden] * 3

    record = "{mode: oidc, client: {identity: me}}"
    assert run("config", "set", "authentication.empty", record).exit_code == 0
    shown = json.loads(run("config", "show", "-ojson").stdout)["authentication"]
    assert shown["empty"]["client"]["secret"] is None
    assert {shown["empty"]["token"][name] for name in ("access", "refresh")} == {None}


@machine_output
def test_config_errors_are_reported(config_path, monkeypatch, flags, load):
    """A refused value writes no file, and scripts get an error code."""
    for key, value, error in (
        ("console.width", "not_an_int", "valid integer"),
        ("console.banner", "sometimes", "valid boolean"),
        ("console.width.deep", "1", "Expected mapping below key 'width'"),
    ):
        result = run("config", "set", key, value)
        assert result.exit_code == 1
        assert error in plain(result.stderr)
    assert not config_path.exists()

    human = run("config", "get", "missing.key")
    machine = run("config", "get", "missing.key", *flags)
    assert (human.exit_code, machine.exit_code, machine.stdout) == (1, 1, "")
    failure = load(machine.stderr)
    assert failure["code"] == "command.validation_failed"
    assert "missing.key" in failure["message"]
    assert failure["message"] in human.stderr

    monkeypatch.setenv("CANFAR_CONSOLE__WIDTH", "wide")
    for command in ("show", "get console.width"):
        result = run("config", *command.split(), *flags)
        assert (result.exit_code, result.stdout) == (1, "")
        failure = load(result.stderr)
        assert failure["code"] == "config.invalid"
        assert "Configuration could not be loaded" in failure["message"]


def test_config_group_names_its_commands(config_path):
    """``path`` prints where the file is."""
    text = plain(run("config", "--help").stdout)
    for description in (
        "show Show the configuration.",
        "get Show one setting.",
        "set Change one setting.",
        "path Show the path of the configuration file.",
    ):
        assert description in text
    assert "No such command 'ls'" in run("config", "ls").stderr
    printed = plain(run("config", "path").stdout)
    assert printed.replace(" ", "") == f"@canfar{config_path}"
