"""Tests for the settings, credentials, hooks and transports of ``HTTPClient``."""

from __future__ import annotations

import asyncio
import logging
import time
from contextlib import nullcontext
from email.utils import formatdate
from functools import partial
from unittest.mock import Mock, PropertyMock, patch
from urllib.parse import parse_qs

import httpx2
import pytest
from pydantic import ValidationError

from canfar.auth.x509 import CertificateError, expiry
from canfar.client import HTTPClient
from canfar.config.editor import ConfigurationEditor
from canfar.config.migration import ConfigResetRequiredError
from canfar.context import Context
from canfar.exceptions.context import (
    AuthContextError,
    AuthExpiredError,
    AuthRequiredError,
)
from canfar.hooks.httpx.auth import AuthenticationError, arefresh, refresh
from canfar.hooks.httpx.errors import acatch, catch
from canfar.hooks.httpx.expiry import acheck, check
from canfar.images import Images
from canfar.models.auth import Token, X509Credential
from canfar.models.config import Configuration
from canfar.overview import Overview
from canfar.sessions import AsyncSession
from tests.helpers.config import (
    generate_cert,
    oidc_config,
    oidc_credential,
    x509_config,
)

API = "https://platform.example/skaha"
PROBE = f"{API}/v1/probe"
TOKEN_URL = "https://oidc.example.com/token"
REFRESHED = {
    "access_token": "refreshed",
    "refresh_token": "rotated",
    "token_type": "Bearer",
    "scope": "openid profile",
    "expires_in": 300,
}
# Claims an expiry in 2286; the saved expiry decides.
FUTURE_JWT = "e30.eyJleHAiOjk5OTk5OTk5OTl9.e30"
LEAK = "secret-provider-diagnostic"
REQUEST = httpx2.Request("GET", PROBE)

pytestmark = pytest.mark.usefixtures("config_path")


@pytest.fixture(params=["sync", "async"])
def get(request):
    """Send one GET through the native sync or async client, then close it."""

    async def send(client: HTTPClient, path: str = "probe") -> httpx2.Response:
        if request.param == "sync":
            with client:
                return client.client.get(path)
        async with client:
            return await client.asynclient.get(path)

    return send


async def _run(hook, message: httpx2.Request | httpx2.Response) -> None:
    """Call a sync or async hook."""
    waiting = hook(message)
    if waiting is not None:
        await waiting


def test_defaults():
    """A client without settings uses the saved configuration."""
    client = HTTPClient()

    assert (client.timeout, client.concurrency) == (30, 32)
    assert client.token is client.certificate is client.url is None
    assert isinstance(client.config, Configuration)


def test_arguments_win_over_the_environment(monkeypatch):
    """``CANFAR_*`` variables fill in what is not passed. Empty ones count as unset."""
    for name, value in {
        "TIMEOUT": "45",
        "CONCURRENCY": "16",
        "TOKEN": "env-token",
        "URL": "https://env.example.com",
    }.items():
        monkeypatch.setenv(f"CANFAR_{name}", value)

    client = HTTPClient()
    assert (client.timeout, client.concurrency) == (45, 16)
    assert client.token.get_secret_value() == "env-token"
    assert str(client.url) == "https://env.example.com/"

    for name in ("TIMEOUT", "TOKEN", "URL", "CERTIFICATE"):
        monkeypatch.setenv(f"CANFAR_{name}", "")
    client = HTTPClient()
    assert client.timeout == 30
    assert client.token is client.certificate is client.url is None

    config = Configuration()
    client = HTTPClient(
        timeout=90, concurrency=64, token="argument", url=API, config=config
    )
    assert (client.timeout, client.concurrency) == (90, 64)
    assert client.token.get_secret_value() == "argument"
    assert str(client.url) == API
    assert client.config is config


@pytest.mark.parametrize("timeout", [30, 7])
async def test_only_async_pool_waits_have_no_deadline(timeout):
    """Queued requests may wait for a connection longer than the timeout."""
    client = HTTPClient(token="token", url=API, timeout=timeout)
    async with client:
        with client:
            assert client.client.timeout == httpx2.Timeout(timeout)
            assert client.asynclient.timeout == httpx2.Timeout(timeout, pool=None)


def test_invalid_settings_are_rejected(pem):
    """A runtime credential needs a URL, and a certificate must be readable.

    The error does not show the token.
    """
    with pytest.raises(ValidationError):
        HTTPClient(url="ws-uv.canfar.net")
    for credential in ({"token": "invented"}, {"certificate": pem}):
        with pytest.raises(ValueError, match="Server URL must be provided") as caught:
            HTTPClient(**credential)
        assert "invented" not in str(caught.value)
    with pytest.raises(FileNotFoundError):
        HTTPClient(certificate="/nonexistent/path.pem", url=API)
    pem.chmod(0)
    with pytest.raises(PermissionError):
        HTTPClient(certificate=pem, url=API)
    with pytest.raises(ValidationError, match="timeout"):
        HTTPClient.build(
            config=oidc_config(), authentication_idp="TestOIDC", url=API, timeout=0
        )


@pytest.mark.parametrize("options", [{}, {"token": "token", "url": API}])
@pytest.mark.parametrize(
    ("content", "mode", "error"),
    [
        ("version: 99", 0o600, ConfigResetRequiredError),
        ("version: 3\nconsole: {width: 0}", 0o600, ValidationError),
        ("version: 3", 0, PermissionError),
    ],
    ids=["newer", "wrong-value", "unreadable"],
)
def test_an_unusable_configuration_file_stops_the_client(
    config_path, content, mode, error, options
):
    """The client reads the file even when it gets a credential of its own."""
    config_path.write_text(content)
    config_path.chmod(mode)

    with pytest.raises(error):
        HTTPClient(**options)


def test_token_replaces_a_certificate_with_a_warning(pem, caplog):
    """Only one runtime credential is ever used."""
    client = HTTPClient(token="token", certificate=pem, url=API)

    assert client.certificate is None
    assert "Runtime token takes precedence over certificate." in caplog.text


def test_saved_authentication_needs_a_server_with_a_url():
    """A missing URL and a missing Server have their own errors."""
    config = oidc_config()

    config.servers["TestOIDC"].url = None
    with pytest.raises(ValueError, match="Active server has no URL configured"):
        _ = HTTPClient(config=config).client
    config.active.server = None
    with pytest.raises(ValueError, match="Server not found for Authentication Record"):
        _ = HTTPClient(config=config).client


def test_authentication_selector_is_transient():
    """Choosing another record does not change the configuration."""
    config = x509_config()
    config.authentication["other"] = oidc_credential("other")
    before = config.model_dump_json()

    client = HTTPClient(config=config, authentication_idp="other", url=API)

    assert client.authentication_record is config.authentication["other"]
    assert "authentication_idp" not in client.model_dump()
    assert config.model_dump_json() == before


async def test_exit_closes_the_native_client():
    """Each context manager closes only its own client."""
    client = HTTPClient(token="token", url=API)
    async with client:
        with client:
            sync, asynchronous = client.client, client.asynclient
        assert (sync.is_closed, asynchronous.is_closed) == (True, False)
    assert asynchronous.is_closed


@pytest.mark.parametrize(
    ("saved", "runtime", "authorization", "mode"),
    [
        ("none", {}, None, None),
        ("oidc", {}, "Bearer access-token", "OIDC"),
        ("oidc", {"token": ""}, "Bearer access-token", "OIDC"),
        ("x509", {}, None, "X509"),
        ("expired-oidc", {"token": "runtime"}, "Bearer runtime", "RUNTIME-TOKEN"),
        ("expired-x509", {"token": "runtime"}, "Bearer runtime", "RUNTIME-TOKEN"),
        ("oidc", {"certificate": True}, None, "RUNTIME-X509"),
    ],
)
async def test_request_authentication(
    get, serve, pem, tmp_path, saved, runtime, authorization, mode
):
    """Runtime credentials come first, without a refresh or an expiry check."""
    expired = generate_cert(tmp_path / "expired.pem", expired=True)
    config = {
        "none": lambda: x509_config(server_url=API),
        "oidc": lambda: oidc_config(server_url=API),
        "x509": lambda: x509_config(server_url=API, path=pem, expiry=expiry(pem)),
        "expired-oidc": lambda: oidc_config(discovery=None, access_expiry=1.0),
        "expired-x509": lambda: x509_config(path=expired, expiry=0.0),
    }[saved]()
    before = config.model_dump_json()
    if runtime.get("certificate"):
        runtime = {"certificate": pem}
    uses_runtime = any(runtime.values())
    if uses_runtime:
        runtime = {**runtime, "url": API}
    requests = serve(lambda _: {"ok": True})

    with patch("canfar.client.formatdate", wraps=formatdate) as mock_formatdate:
        client = HTTPClient(config=config, **runtime)
        assert client.uses_runtime_credentials is uses_runtime
        response = await get(client)

    assert response.json() == {"ok": True}
    [request] = requests
    headers = request.headers
    assert str(request.url) == (f"{API}/probe" if uses_runtime else PROBE)
    assert headers.get("Authorization") == authorization
    assert headers.get("X-Skaha-Authentication-Type") == mode
    assert headers["Content-Type"] == "application/x-www-form-urlencoded"
    assert headers["Accept"] == "application/json"
    assert headers["User-Agent"].startswith("python-canfar/")
    assert headers["Date"].endswith("GMT")
    mock_formatdate.assert_called_once_with(usegmt=True)
    assert "X-Skaha-Registry-Auth" not in headers
    assert "test-secret" not in str(headers)
    assert config.model_dump_json() == before


def test_unusable_saved_records_raise_typed_safe_errors(tmp_path):
    """The message names the problem and never a secret."""

    def error(config: Configuration) -> str:
        with pytest.raises(AuthContextError) as exc_info:
            _ = HTTPClient(config=config).client
        return str(exc_info.value)

    unusable = oidc_config(discovery=None, access=None, refresh="refresh-secret")
    assert "-secret" not in error(unusable)
    assert "X.509 certificate" in error(x509_config(path=tmp_path, expiry=9e9))
    absent = x509_config(path=tmp_path / "absent.pem")
    assert "Not authenticated" in error(absent)
    with pytest.raises(AuthRequiredError):
        _ = HTTPClient(config=absent).client


@pytest.mark.parametrize(
    ("reply", "token", "refresh_expiry"),
    [
        (
            REFRESHED,
            Token(
                access="refreshed",
                refresh="rotated",
                token_type="Bearer",
                scope="openid profile",
            ),
            None,
        ),
        (
            {"access_token": "refreshed", "refresh_token": None, "expires_in": 300},
            Token(
                access="refreshed",
                refresh="refresh-token",
                token_type="Legacy",
                scope="openid",
            ),
            9_999_999_999.0,
        ),
    ],
    ids=["rotated", "optional-fields-omitted"],
)
async def test_refresh_is_saved_and_sent(get, serve, reply, token, refresh_expiry):
    """Fields missing from the reply keep their saved values."""
    config = oidc_config(
        server_url=API,
        access=None,
        access_expiry=None,
        token_type="Legacy",
        scope="openid",
    )
    config.editor.save()
    requests = serve({TOKEN_URL: reply, PROBE: 200})

    await get(HTTPClient(config=config))

    assert [str(request.url) for request in requests] == [TOKEN_URL, PROBE]
    assert requests[1].headers["Authorization"] == "Bearer refreshed"
    record = config.authentication["test"]
    assert record == Configuration().authentication["test"]
    assert record.token == token
    assert record.expiry.access == pytest.approx(time.time() + 300, abs=30)
    assert record.expiry.refresh == refresh_expiry


async def test_refresh_keeps_what_another_program_saved(get, serve, monkeypatch):
    """The refresh adds no variable to the file, which may be newer by now."""
    config = oidc_config(server_url=API, access_expiry=1.0)
    config.editor.save()
    other = Configuration()
    other.editor.set("console.width", 99)
    other.editor.save()
    monkeypatch.setenv("CANFAR_CONSOLE__WIDTH", "77")
    serve({TOKEN_URL: REFRESHED, PROBE: 200})

    await get(HTTPClient(config=config))

    monkeypatch.delenv("CANFAR_CONSOLE__WIDTH")
    saved = Configuration()
    assert saved.console.width == 99
    assert saved.authentication["test"] == config.authentication["test"]


@pytest.mark.parametrize("identity", [None, "other-client"], ids=["logout", "login"])
async def test_refresh_keeps_a_later_logout_or_login(get, serve, config_path, identity):
    """The program goes on with its own login, and the file stays as it is."""
    config = oidc_config(server_url=API, access_expiry=1.0)
    later = oidc_config(identity=identity) if identity else x509_config()
    later.editor.save()
    before = config_path.read_bytes()
    requests = serve({TOKEN_URL: REFRESHED, PROBE: 200})

    await get(HTTPClient(config=config))

    assert requests[-1].headers["Authorization"] == "Bearer refreshed"
    assert config_path.read_bytes() == before


@pytest.mark.parametrize(
    ("saved", "refreshes", "succeeds"),
    [
        ({"refresh": None, "refresh_expiry": None, "secret_expires_at": 1}, 0, True),
        ({"refresh_expiry": 1.0, "secret_expires_at": 1}, 0, True),
        ({"access": None, "refresh_expiry": None}, 1, True),
        ({"access_expiry": 1.0}, 1, True),
        ({"access_expiry": 1.0, "refresh_expiry": None}, 1, True),
        ({"access_expiry": 1.0, "secret_expires_at": 0}, 1, True),
        ({"access_expiry": 1.0, "secret_expires_at": 1}, 0, False),
        ({"access_expiry": 1.0, "refresh_expiry": 1.0}, 0, False),
        ({"access_expiry": 1.0, "refresh": None, "secret_expires_at": 0}, 0, False),
        ({"access_expiry": 1.0, "discovery": None}, 0, False),
    ],
    ids=[
        "access-without-refresh",
        "access-outlives-refresh-credentials",
        "missing-access",
        "expired-access",
        "unknown-refresh-expiry",
        "nonexpiring-secret",
        "expired-secret",
        "expired-refresh-token",
        "missing-refresh-token",
        "unrefreshable",
    ],
)
async def test_oidc_request_recovery(get, serve, saved, refreshes, succeeds):
    """The saved expiry decides, not the claims inside the token."""
    config = oidc_config(server_url=API, **{"access": FUTURE_JWT, **saved})
    config.editor.save()
    reply = {"access_token": "refreshed", "expires_in": 300}
    requests = serve({TOKEN_URL: reply, PROBE: 200})

    with nullcontext() if succeeds else pytest.raises(AuthRequiredError):
        await get(HTTPClient(config=config))

    assert [str(request.url) for request in requests] == (
        [TOKEN_URL] * refreshes + [PROBE] * succeeds
    )
    if succeeds:
        token = "refreshed" if refreshes else FUTURE_JWT
        assert requests[-1].headers["Authorization"] == f"Bearer {token}"
    if refreshes:
        client = Configuration().authentication["test"].client
        assert client.secret_expires_at == saved.get("secret_expires_at")


async def test_concurrent_requests_share_one_oidc_refresh(serve, caplog):
    """A refresh token may work only once, so requests must not race."""
    caplog.set_level("INFO", logger="canfar")

    async def answer(request: httpx2.Request) -> httpx2.Response:
        if str(request.url) != TOKEN_URL:
            return httpx2.Response(200)
        await asyncio.sleep(0.01)
        return httpx2.Response(200, json=REFRESHED)

    requests = serve(answer)
    config = oidc_config(server_url=API, access_expiry=1.0)

    async with HTTPClient(config=config) as client:
        await asyncio.gather(
            client.asynclient.get("one"),
            client.asynclient.get("two"),
            arefresh(client, httpx2.Request("GET", f"{API}/three")),
        )

    assert [str(request.url) for request in requests].count(TOKEN_URL) == 1
    assert caplog.text.count("OIDC Access Token Refreshed.") == 1
    assert [request.headers["Authorization"] for request in requests[1:]] == [
        "Bearer refreshed"
    ] * 2


async def test_async_refresh_reaches_the_open_sync_client(serve):
    """Both clients of one object use the new token."""
    requests = serve(lambda item: REFRESHED if str(item.url) == TOKEN_URL else 200)
    config = oidc_config(server_url=API, access_expiry=1.0)

    async with HTTPClient(config=config) as client:
        with client:
            sync = client.client
            await client.asynclient.get("refresh")
            assert sync.headers["Authorization"] == "Bearer access-token"
            sync.get("after-refresh")
            assert sync.headers["Authorization"] == "Bearer refreshed"

    assert [request.headers["Authorization"] for request in requests[1:]] == [
        "Bearer refreshed"
    ] * 2


def _oauth_error(code: str):
    """Reject the refresh with an OAuth error."""
    return lambda _: httpx2.Response(
        400, json={"error": code, "error_description": LEAK}
    )


@pytest.mark.parametrize("paused", [False, True], ids=["still-usable", "expired-too"])
async def test_programs_share_a_login_whose_refresh_token_changes(get, serve, paused):
    """The provider accepts each refresh token once, so the saved one counts."""
    first, second = (oidc_config(server_url=API, access_expiry=1.0) for _ in range(2))
    first.editor.save()
    valid = ["refresh-token"]

    def answer(request: httpx2.Request) -> object:
        if str(request.url) != TOKEN_URL:
            return 200
        if parse_qs(request.content.decode())["refresh_token"] != valid[-1:]:
            return _oauth_error("invalid_grant")
        valid.append(f"refresh-{len(valid)}")
        return {
            "access_token": f"access-{len(valid) - 1}",
            "refresh_token": valid[-1],
            "expires_in": 300,
        }

    requests = serve(answer)

    await get(HTTPClient(config=first))
    if paused:
        later = Configuration()
        later.editor.set("authentication.test.expiry.access", 1.0)
        later.editor.save()
    await get(HTTPClient(config=second))

    assert [
        item.headers["Authorization"] for item in requests if str(item.url) == PROBE
    ] == ["Bearer access-1", f"Bearer access-{1 + paused}"]
    assert second.authentication["test"] == Configuration().authentication["test"]


async def test_refresh_ignores_another_login_in_the_file(get, serve):
    """That record may belong to someone else."""
    oidc_config(identity="other-client", access="other-access").editor.save()
    requests = serve({TOKEN_URL: REFRESHED, PROBE: 200})

    await get(HTTPClient(config=oidc_config(server_url=API, access_expiry=1.0)))

    assert requests[-1].headers["Authorization"] == "Bearer refreshed"


@pytest.mark.parametrize(
    ("answer", "rejected"),
    [
        (_oauth_error("invalid_client"), "OIDC client credentials were rejected."),
        (_oauth_error("invalid_grant"), "OIDC refresh credentials were rejected."),
        (httpx2.ReadTimeout(LEAK), None),
        (REFRESHED, None),
    ],
    ids=["client-rejected", "grant-rejected", "timeout", "not-saved"],
)
async def test_failed_refresh_keeps_the_last_valid_record(
    get, serve, caplog, monkeypatch, config_path, answer, rejected
):
    """Only refused credentials need a new login. The error shows no secret."""
    config = oidc_config(server_url=API, access_expiry=1.0)
    config.editor.save()
    before = config.model_copy(deep=True), config_path.read_bytes()
    if answer is REFRESHED:
        monkeypatch.setattr(
            ConfigurationEditor, "save", Mock(side_effect=OSError(LEAK))
        )
    requests = serve({TOKEN_URL: answer})

    with pytest.raises(
        AuthRequiredError if rejected else AuthenticationError
    ) as exc_info:
        await get(HTTPClient(config=config))

    assert str(exc_info.value) == (
        f"Not authenticated with 'test'.\nReason: {rejected}"
        if rejected
        else "Failed to refresh OIDC token"
    )
    assert exc_info.value.__cause__ is None
    assert LEAK not in caplog.text
    assert len(requests) == 1
    assert (config, config_path.read_bytes()) == before


@pytest.mark.parametrize("rejected", [False, True], ids=["outage", "rejected"])
@pytest.mark.parametrize(
    ("operation", "arguments"),
    [
        ("create", {"name": "batch", "image": "skaha/worker", "replicas": 2}),
        ("logs", {"ids": ["one", "two"]}),
    ],
)
async def test_bulk_requests_preserve_oidc_recovery_errors(
    serve, operation, arguments, rejected
):
    """A failed refresh stops the whole operation, not one Session."""
    answer = _oauth_error("invalid_client") if rejected else 503
    requests = serve({TOKEN_URL: answer})
    config = oidc_config(server_url=API, access_expiry=1.0)

    async with AsyncSession(config=config) as session:
        with pytest.raises(AuthRequiredError if rejected else AuthenticationError):
            await getattr(session, operation)(**arguments)

    assert {str(request.url) for request in requests} == {TOKEN_URL}


@pytest.mark.parametrize("hook", [refresh, arefresh, check, acheck])
@pytest.mark.parametrize("saved", ["runtime", "none", "x509"])
async def test_hooks_leave_usable_credentials_alone(serve, pem, saved, hook):
    """The hooks send nothing, and leave the request unchanged."""
    serve({})
    client = {
        "runtime": lambda: HTTPClient(
            config=oidc_config(access_expiry=1.0), token="token", url=API
        ),
        "none": lambda: HTTPClient(config=x509_config()),
        "x509": lambda: HTTPClient(config=x509_config(path=pem, expiry=0.0)),
    }[saved]()
    request = httpx2.Request("GET", PROBE)

    await _run(partial(hook, client), request)

    assert "Authorization" not in request.headers


@pytest.mark.parametrize("hook", [refresh, arefresh])
@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"discovery": None}, "OIDC refresh credentials are missing or expired."),
        ({"secret_expires_at": 1}, "OIDC client secret expired."),
    ],
)
async def test_refresh_needs_usable_refresh_credentials(serve, hook, change, reason):
    """The error says what is missing or expired."""
    serve({})
    client = HTTPClient(config=oidc_config(access_expiry=1.0, **change))

    with pytest.raises(AuthRequiredError, match=reason):
        await _run(partial(hook, client), REQUEST)


@pytest.mark.parametrize("hook", [check, acheck])
async def test_expired_records_are_rejected(hook, tmp_path):
    """The error names the Identity Provider and what expired."""

    async def error(config: Configuration) -> str:
        with pytest.raises(AuthExpiredError) as exc_info:
            await _run(partial(hook, HTTPClient(config=config)), REQUEST)
        return str(exc_info.value)

    expired = generate_cert(tmp_path / "expired.pem", expired=True)
    unreadable = PropertyMock(side_effect=CertificateError("certificate issue"))

    assert await error(oidc_config(access_expiry=0.0, refresh_expiry=0.0)) == (
        "Authentication for 'test' expired.\nReason: OIDC access token expired."
    )
    assert await error(x509_config(idp="cadc", path=expired, expiry=1.0)) == (
        "Authentication for 'cadc' expired.\nReason: X.509 certificate expired."
    )
    with patch.object(X509Credential, "expired", unreadable):
        assert "certificate issue" in await error(x509_config(path=expired))


async def test_expired_x509_record_sends_nothing(get, serve, tmp_path):
    """The client checks the certificate before the first request."""
    expired = generate_cert(tmp_path / "expired.pem", expired=True)
    requests = serve({})

    with pytest.raises((AuthExpiredError, AuthContextError), match=r"expired|used"):
        await get(HTTPClient(config=x509_config(path=expired, expiry=0.0)))

    assert requests == []


@pytest.mark.parametrize("runtime", [False, True], ids=["saved", "runtime"])
def test_certificate_is_loaded_for_the_tls_handshake(pem, monkeypatch, runtime):
    """No fake transport sees the handshake, so this checks what the clients get."""
    loaded, used = [], []
    monkeypatch.setattr(
        "ssl.SSLContext.load_cert_chain",
        lambda context, certfile: loaded.append((context, certfile)),
    )
    options = (
        {"certificate": pem, "url": API}
        if runtime
        else {"config": x509_config(path=pem)}
    )
    client = HTTPClient(**options)
    for name, attribute in (("Client", "client"), ("AsyncClient", "asynclient")):
        with patch(f"canfar.client.{name}") as made:
            getattr(client, attribute)
        used.append((made.call_args.kwargs["verify"], pem.as_posix()))

    assert used == loaded


async def test_the_certificate_file_decides_and_not_the_saved_expiry(
    get, serve, pem, tmp_path
):
    """Another tool, such as the launch of a Session, may have replaced the file."""
    serve({PROBE: 200})
    expired = generate_cert(tmp_path / "expired.pem", expired=True)

    renewed = x509_config(server_url=API, path=pem, expiry=1.0)
    assert (await get(HTTPClient(config=renewed))).status_code == 200
    with pytest.raises(AuthExpiredError, match=r"X\.509 certificate expired\."):
        await get(HTTPClient(config=x509_config(server_url=API, path=expired)))


class _BrokenBody(httpx2.SyncByteStream, httpx2.AsyncByteStream):
    """A response body that fails while it is read."""

    def __init__(self, error):
        self.error = error

    def __iter__(self):
        raise self.error(LEAK)

    async def __aiter__(self):
        raise self.error(LEAK)
        yield b""


@pytest.mark.parametrize("hook", [catch, acatch])
async def test_error_hooks_log_failures_without_secrets(hook, caplog):
    """Logs leave out the user, the query, and the response text."""
    request = httpx2.Request("GET", f"https://user:pass@example.com/probe?token={LEAK}")

    ok = httpx2.Response(200, request=request, text="fine")
    await _run(hook, ok)
    assert (ok.text, caplog.records) == ("fine", [])

    for error, response, logged in (
        (
            httpx2.HTTPStatusError,
            httpx2.Response(401, request=request, text=LEAK),
            "HTTP 401 error for GET https://example.com/probe",
        ),
        (
            httpx2.ReadTimeout,
            httpx2.Response(
                200, request=request, stream=_BrokenBody(httpx2.ReadTimeout)
            ),
            (
                "Failed to receive response within the timeout period. The server may "
                "be overloaded or not responding. URL: https://example.com/probe"
            ),
        ),
        (
            httpx2.ReadError,
            httpx2.Response(200, request=request, stream=_BrokenBody(httpx2.ReadError)),
            "Request error for https://example.com/probe (ReadError)",
        ),
    ):
        caplog.clear()
        with pytest.raises(error):
            await _run(hook, response)
        [record] = caplog.records
        assert (record.levelname, record.getMessage()) == ("WARNING", logged)
        assert record.exc_info in {None, False}


@pytest.mark.parametrize("answer", [503, httpx2.ConnectError("refused")], ids=str)
@pytest.mark.parametrize(
    ("client", "method"),
    [
        (Images, "fetch"),
        (Images, "details"),
        (Context, "resources"),
        (Overview, "availability"),
    ],
)
def test_single_requests_raise_http_errors(serve, client, method, answer):
    """These clients have no failure policy, so the caller gets the HTTP error."""
    serve(lambda _: answer)

    with client(url=API, token="token") as opened, pytest.raises(httpx2.HTTPError):
        getattr(opened, method)()


async def test_debug_hooks_log_url_and_response(get, serve, caplog):
    """INFO has one line per response. DEBUG adds the request and the body.

    A launch sends its environment in the query, so no line shows the query.
    """
    serve(lambda _: [{"id": "abc"}])
    client = HTTPClient(token="token", url=f"{API}/")

    with caplog.at_level(logging.DEBUG, logger="canfar.hooks.httpx.debug"):
        await get(client, "probe?env=API_KEY%3Dhunter2")

    records = [item for item in caplog.records if item.name.endswith("httpx.debug")]
    assert [(item.levelname, item.getMessage()) for item in records] == [
        ("DEBUG", f"GET {API}/probe"),
        ("INFO", f"GET {API}/probe -> 200"),
        ("DEBUG", 'HTTP STATUS CODE -> 200\n[{"id":"abc"}]'),
    ]


class _SyncTransport(httpx2.BaseTransport):
    """A sync transport that remembers being closed."""

    closed = False

    def handle_request(self, request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(200, text="pool", request=request)

    def close(self) -> None:
        self.closed = True


class _AsyncTransport(httpx2.AsyncBaseTransport):
    """An async transport that remembers being closed."""

    closed = False

    async def handle_async_request(self, request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(200, text="pool", request=request)

    async def aclose(self) -> None:
        self.closed = True


async def test_injected_transport_is_used_and_never_closed():
    """The caller owns the transport, which must match sync or async use."""
    sync, asynchronous = _SyncTransport(), _AsyncTransport()

    with HTTPClient(token="token", url=API, transport=sync) as client:
        assert client.client.get("probe").text == "pool"
        with pytest.raises(TypeError, match="requires an AsyncBaseTransport"):
            _ = client.asynclient
    async with HTTPClient(token="token", url=API, transport=asynchronous) as client:
        assert (await client.asynclient.get("probe")).text == "pool"
        with pytest.raises(TypeError, match="requires a BaseTransport"):
            _ = client.client

    assert (sync.closed, asynchronous.closed) == (False, False)


async def test_mock_transport_serves_both_clients(get):
    """``httpx2.MockTransport`` is both a sync and an async transport."""
    transport = httpx2.MockTransport(lambda _: httpx2.Response(200, text="mock"))

    client = HTTPClient(token="token", url=API, transport=transport)

    assert (await get(client)).text == "mock"


def test_transport_rejects_x509_and_the_environment(pem, monkeypatch):
    """A transport cannot load certificates, and no variable can set one."""
    transport = httpx2.MockTransport(lambda _: httpx2.Response(200))
    for credential in (
        {"certificate": pem},
        {"config": x509_config(path=pem, expiry=1000.0)},
    ):
        with pytest.raises(ValueError, match=r"X\.509 client certificate"):
            HTTPClient(**credential, url=API, transport=transport)

    monkeypatch.setenv("CANFAR_TRANSPORT", "invalid-transport-string")
    monkeypatch.setenv("TRANSPORT", "invalid-transport-string")
    assert HTTPClient(token="token", url=API).transport is None
