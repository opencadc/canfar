"""Tests for the public functions of ``canfar.authentication``."""

from __future__ import annotations

import asyncio
import importlib
from pathlib import Path
from unittest.mock import patch

import httpx2
import pytest

import canfar
from canfar import authentication
from canfar.auth import x509
from canfar.errors import ErrorCode
from canfar.models.active import ActiveConfig
from canfar.models.auth import Authentication, X509Credential
from canfar.models.config import Configuration
from canfar.models.http import Server
from canfar.server import ServerDiscoveryError
from tests.helpers.config import generate_cert, oidc_credential
from tests.helpers.platform import (
    DEVICE_LOGIN,
    ISSUER,
    REGISTRY_URL,
    SRC_REGISTRY_URL,
    platform,
)

CADC = X509Credential(idp="cadc", path=Path("/saved/cadc.pem"), expiry=1234567890.0)


@pytest.fixture(autouse=True)
def saved(config_path):
    """Save one Authentication Record and Server for each Identity Provider."""
    servers = {
        name: Server(idp=idp, name=name, uri=f"ivo://{idp}/skaha", url=f"https://{idp}")
        for name, idp in (("canfar", "cadc"), ("SRCNet", "srcnet"))
    }
    config = Configuration(
        active=ActiveConfig(authentication="cadc", server="canfar"),
        authentication={"cadc": CADC, "srcnet": oidc_credential("srcnet")},
        servers=servers,
    )
    config.editor.save()
    return config_path


@pytest.fixture(params=["login", "alogin"])
def login(request):
    """Log in with the sync function, or with the async one in an event loop."""

    def call(idp: str, **force: bool) -> bool:
        if request.param == "login":
            return authentication.login(idp, **force)
        with patch(
            "canfar.auth.oidc.sync_authenticate_credential",
            side_effect=AssertionError("alogin used synchronous I/O"),
        ):
            return asyncio.run(authentication.alogin(idp, **force))

    return call


def _selection() -> tuple[str, str | None]:
    """Return the saved active Identity Provider and Server."""
    active = Configuration().active
    return active.authentication, active.server


def test_list_and_show_summarize_saved_records():
    """Only the active record names its Server."""
    cadc = Authentication(
        idp="cadc",
        name="Canadian Astronomy Data Centre",
        mode="x509",
        expiry=1234567890.0,
        active=True,
        server="canfar",
    )

    assert authentication.show() == cadc
    assert authentication.list() == [
        cadc,
        Authentication(
            idp="srcnet",
            name="SKA Regional Centre Network",
            mode="oidc",
            expiry=9_999_999_999.0,
            active=False,
        ),
    ]


def test_use_keeps_only_a_server_of_the_selected_provider():
    """Switching back restores the Server that was used before."""
    authentication.use("cadc")
    assert _selection() == ("cadc", "canfar")

    authentication.use("srcnet")
    assert _selection() == ("srcnet", None)

    authentication.use("cadc")
    assert _selection() == ("cadc", "canfar")


def test_use_needs_a_saved_record():
    """You cannot select a removed record, or remove it again."""
    authentication.remove("srcnet")

    assert _selection() == ("cadc", "canfar")
    for operation in (authentication.use, authentication.remove):
        with pytest.raises(authentication.AuthenticationError) as exc_info:
            operation("srcnet")
        assert exc_info.value.error.code == ErrorCode.AUTHENTICATION_REQUIRED


def test_the_active_login_is_deleted_only_with_force(saved):
    """Without ``force`` both functions refuse, and the file stays as it was."""
    before = saved.read_bytes()

    with pytest.raises(authentication.AuthenticationError):
        authentication.remove("cadc")
    with pytest.raises(authentication.AuthenticationError):
        authentication.purge()

    assert saved.read_bytes() == before


def test_unknown_provider_is_a_key_error(login):
    """Selecting and logging in both reject a name that is not built in."""
    with pytest.raises(KeyError, match="Unknown IDP"):
        authentication.use("unknown")
    with pytest.raises(KeyError, match="Unknown IDP"):
        login("unknown")


def test_login_keeps_a_saved_record_without_force(login, saved, serve, capsys):
    """A second login sends nothing and leaves the file alone."""
    serve({})
    before = saved.read_bytes()

    assert login("cadc") is True

    assert capsys.readouterr().out == "Already authenticated for 'cadc'.\n"
    assert saved.read_bytes() == before


def test_forced_x509_login_replaces_the_record_only(login, serve, certificate, capsys):
    """The login saves new Servers, but does not change the active selection."""
    generate_cert(certificate)
    serve(platform(REGISTRY_URL, "cadc.nrc.ca", "extra.example"))

    assert login("cadc", force=True) is True

    assert capsys.readouterr().out == (
        "Discovering servers for 'cadc'.\nAuthenticated for 'cadc'.\n"
    )
    config = Configuration()
    assert _selection() == ("cadc", "canfar")
    assert config.authentication["cadc"].model_dump() == {
        "idp": "cadc",
        "mode": "x509",
        "path": certificate,
        "expiry": x509.expiry(certificate),
    }
    assert set(config.servers) == {"canfar", "SRCNet", "extra-example"}


@pytest.mark.parametrize("problem", ["missing", "unreadable"])
def test_login_without_a_certificate_is_a_structured_error(login, certificate, problem):
    """The error has a stable code and names the Identity Provider."""
    if problem == "unreadable":
        generate_cert(certificate).chmod(0)
    with pytest.raises(authentication.AuthenticationError) as exc_info:
        login("cadc", force=True)

    assert exc_info.value.error.code == ErrorCode.AUTHENTICATION_CREDENTIAL_MISSING
    assert str(exc_info.value) == "No usable X509 credential found for IDP 'cadc'."


def test_failed_discovery_ends_the_login(login, saved, serve, certificate):
    """The error keeps its own type, and the login does not save the new record."""
    generate_cert(certificate)
    before = saved.read_bytes()
    serve(lambda _: 503)

    with pytest.raises(ServerDiscoveryError):
        login("cadc", force=True)

    assert saved.read_bytes() == before


def test_a_new_installation_has_a_record_for_cadc(login, saved, serve):
    """So the first login checks the certificate only with ``force``."""
    saved.unlink()
    serve({})

    assert login("cadc") is True
    assert authentication.show().expiry is None
    assert not saved.exists()


def test_oidc_login_prints_the_challenge_and_saves_the_record(login, serve, capsys):
    """The login keeps the selection, and what another program saves meanwhile."""

    def approve(_: object) -> object:
        config = Configuration()
        config.editor.set("console.width", 99)
        config.editor.save()
        return DEVICE_LOGIN[f"{ISSUER}/token"]

    answers = {**DEVICE_LOGIN, f"{ISSUER}/token": approve}
    serve({**answers, **platform(SRC_REGISTRY_URL, "src.example")})
    authentication.remove("srcnet")

    assert login("srcnet") is True

    assert capsys.readouterr().out == (
        f"Verification URL: {ISSUER}/approve\n"
        f"Verification URL (complete): {ISSUER}/approve?code=ABC123\n"
        "Device code: ABC123\n"
        "Waiting for approval.\n"
        "Discovering servers for 'srcnet'.\n"
        "Authenticated for 'srcnet'.\n"
    )
    config = Configuration()
    assert _selection() == ("cadc", "canfar")
    assert config.console.width == 99
    token = config.authentication["srcnet"].token
    assert token.access.get_secret_value() == "access-token"
    assert "src-example" in config.servers


def test_refused_oidc_login_is_a_structured_error(login, saved, serve):
    """The file keeps the record it had before."""
    before = saved.read_bytes()
    timeout = httpx2.ReadTimeout("")
    serve({**DEVICE_LOGIN, f"{ISSUER}/device": timeout})

    with pytest.raises(authentication.AuthenticationError) as exc_info:
        login("srcnet", force=True)

    assert exc_info.value.error.code == ErrorCode.AUTHENTICATION_CREDENTIAL_MISSING
    assert str(exc_info.value) == "OIDC authentication failed: ReadTimeout"
    assert saved.read_bytes() == before


def test_package_exports():
    """You can import ``login`` and the constants from ``canfar`` itself."""
    assert canfar.authentication is importlib.import_module("canfar.authentication")
    assert canfar.login is authentication.login
    assert canfar.alogin is authentication.alogin
    assert "AuthMode" in authentication.__all__
    assert authentication.AuthMode.__args__ == ("x509", "oidc")
    assert {"CONFIG_DIR", "CONFIG_PATH"} <= set(canfar.__all__)
