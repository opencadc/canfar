"""Tests for the OIDC device login and token refresh, sync and async."""

from __future__ import annotations

import base64
import json
import logging
import time
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from urllib.parse import parse_qs

import httpx2
import pytest
from authlib.integrations.httpx_client import AsyncOAuth2Client
from pydantic import SecretStr

from canfar.auth import oidc
from canfar.idp import get_idp
from canfar.models.auth import (
    Client,
    DeviceAuthorization,
    Endpoint,
    Expiry,
    OIDCCredential,
    Token,
)
from tests.helpers.platform import CHALLENGE, DEVICE_LOGIN, ISSUER

STEPS = ("discovery", "register", "device", "token", "userinfo")
URLS = dict(zip(STEPS, DEVICE_LOGIN, strict=True))
METADATA, CLIENT, _, TOKENS, _ = DEVICE_LOGIN.values()
BASIC = "Basic " + base64.b64encode(b"client-id:client-secret").decode()
LEAK = "secret-provider-diagnostic"
FAILED = "OIDC device authorization failed"
MALFORMED_TOKEN = f"{FAILED}: malformed token response"


def _status(code: int, **body: object):
    """Reply with an error status, and a body that no error may repeat."""
    return lambda _: httpx2.Response(code, **body)


def _oauth_error(error: str):
    return _status(400, json={"error": error, "error_description": LEAK})


def _in_turn(*replies: object):
    """Answer each request with the next reply."""
    remaining = iter(replies)
    return lambda _: next(remaining)


def _record(**fields: object) -> OIDCCredential:
    return OIDCCredential(
        idp="srcnet", endpoints=Endpoint(discovery=URLS["discovery"]), **fields
    )


@pytest.fixture(params=["sync_", ""], ids=["sync", "async"])
def run(request):
    """Call the sync or async version of one ``canfar.auth.oidc`` function."""

    async def call(name: str, *args: object, **kwargs: object):
        result = getattr(oidc, f"{request.param}{name}")(*args, **kwargs)
        return result if request.param else await result

    return call


@pytest.fixture
def login(run, serve):
    """Log in, with the named replies of the Identity Provider replaced."""

    async def sign_in(record=None, on_challenge=None, **replies: object):
        answers = {URLS[name]: reply for name, reply in replies.items()}
        sign_in.requests = serve({**DEVICE_LOGIN, **answers})
        return await run(
            "authenticate_credential",
            record or _record(),
            expected_issuer=f"{ISSUER}/",
            on_challenge=on_challenge,
        )

    return sign_in


@pytest.fixture(autouse=True)
def naps(monkeypatch):
    """Record each wait instead of sleeping. Only these waits move the clock."""
    waits: list[float] = []

    async def sleep(seconds: float) -> None:
        waits.append(seconds)

    clock = {**vars(time), "monotonic": lambda: sum(waits), "sleep": waits.append}
    monkeypatch.setattr(oidc, "time", SimpleNamespace(**clock))
    monkeypatch.setattr(oidc, "asyncio", SimpleNamespace(sleep=sleep))
    return waits


async def test_login_follows_the_device_flow(login, caplog):
    """The flow gives the challenge to the caller, and never uses the terminal."""
    caplog.set_level(logging.DEBUG, logger="canfar.auth.oidc")
    record, presented = _record(), []
    terminal = AssertionError("OIDC protocol invoked interactive presentation")

    with (
        patch("canfar.utils.console.get_console", side_effect=terminal),
        patch("webbrowser.get", side_effect=terminal),
        patch("segno.make", side_effect=terminal),
    ):
        assert await login(record, presented.append) is record

    assert presented == [DeviceAuthorization.model_validate(CHALLENGE)]
    assert record.endpoints == Endpoint(
        discovery=URLS["discovery"],
        device=URLS["device"],
        registration=URLS["register"],
        token=URLS["token"],
    )
    assert record.client == Client(identity="client-id", secret="client-secret")
    assert record.token == Token(
        access="access-token",
        refresh="refresh-token",
        token_type="Bearer",
        scope="openid profile",
    )
    assert record.expiry.access == pytest.approx(time.time() + 3600, abs=30)
    assert record.expiry.refresh is None

    assert [str(request.url) for request in login.requests] == list(URLS.values())
    _, register, device, token, userinfo = login.requests
    assert json.loads(register.content) == {
        "client_name": json.loads(register.content)["client_name"],
        "grant_types": [
            "urn:ietf:params:oauth:grant-type:device_code",
            "refresh_token",
        ],
        "response_types": ["token"],
        "token_endpoint_auth_method": "client_secret_basic",
        "scope": "openid profile email offline_access",
    }
    assert b"Science Platform CLI @" in register.content
    assert parse_qs(device.content.decode()) == {
        "client_id": ["client-id"],
        "scope": ["openid profile email offline_access"],
    }
    assert parse_qs(token.content.decode()) == {
        "grant_type": ["urn:ietf:params:oauth:grant-type:device_code"],
        "device_code": ["secret-device-code"],
    }
    assert device.headers["Authorization"] == BASIC
    assert token.headers["Authorization"] == BASIC
    assert userinfo.headers["Authorization"] == "Bearer access-token"
    assert "OIDC dynamic client registration succeeded." in caplog.messages
    for secret in ("client-secret", "ABC123", "secret-device-code", "access-token"):
        assert secret not in caplog.text


async def test_optional_reply_fields_may_be_missing(login):
    presented = []
    record = await login(
        on_challenge=presented.append,
        device={
            key: CHALLENGE[key]
            for key in ("verification_uri", "user_code", "expires_in", "device_code")
        },
        token={"access_token": "access-token", "expires_at": 1893456000},
    )

    [challenge] = presented
    assert (challenge.verification_uri_complete, challenge.interval) == (None, 5)
    assert record.token == Token(access="access-token")
    assert record.expiry == Expiry(access=1893456000)


@pytest.mark.parametrize("expiry", [None, 0, 1893456000])
async def test_client_secret_expiry_is_kept(login, expiry):
    reported = {} if expiry is None else {"client_secret_expires_at": expiry}

    record = await login(register={**CLIENT, **reported})

    assert record.client.secret_expires_at == expiry


@pytest.mark.parametrize(
    ("replies", "waits"),
    [
        ([_oauth_error("authorization_pending"), TOKENS], [5]),
        (
            [_oauth_error("slow_down"), _oauth_error("authorization_pending"), TOKENS],
            [10, 10],
        ),
        ([httpx2.ConnectTimeout(LEAK), TOKENS], [10]),
    ],
    ids=["pending", "slow-down", "network-timeout"],
)
async def test_poll_waits_between_requests(login, naps, caplog, replies, waits):
    record = await login(token=_in_turn(*replies))

    assert naps == waits
    assert record.token.access == SecretStr("access-token")
    assert LEAK not in caplog.text


async def test_poll_stops_at_the_deadline(login, naps):
    pending = _oauth_error("authorization_pending")

    with pytest.raises(TimeoutError, match="Device flow timed out"):
        await login(
            device={**CHALLENGE, "expires_in": 6},
            token=_in_turn(pending, pending, TOKENS),
        )

    assert naps == [5, 1]


@pytest.mark.parametrize(
    ("replies", "error", "message"),
    [
        (
            {"discovery": {**METADATA, "issuer": ISSUER}},
            ValueError,
            "OIDC discovery issuer mismatch",
        ),
        (
            {"discovery": {**METADATA, "token_endpoint": None}},
            ValueError,
            "OIDC discovery missing required metadata: token_endpoint",
        ),
        (
            {"register": {**CLIENT, "client_secret_expires_at": LEAK}},
            ValueError,
            f"{FAILED}: malformed client response",
        ),
        (
            {"register": {"client_id": LEAK}},
            ValueError,
            f"{FAILED}: malformed client response",
        ),
        (
            {"device": {"user_code": LEAK, "expires_in": 600, "device_code": LEAK}},
            ValueError,
            "Invalid OIDC device authorization response",
        ),
        (
            {"token": _oauth_error("access_denied")},
            PermissionError,
            "OIDC device authorization was denied",
        ),
        (
            {"token": _oauth_error("expired_token")},
            TimeoutError,
            "OIDC device authorization expired",
        ),
        ({"token": _oauth_error("invalid_grant")}, ValueError, FAILED),
        ({"token": _status(500, text=LEAK)}, ValueError, FAILED),
        ({"token": _status(400, json={})}, ValueError, MALFORMED_TOKEN),
        ({"token": _status(400, json=[LEAK])}, ValueError, MALFORMED_TOKEN),
        (
            {
                "token": _status(
                    400, text=LEAK, headers={"Content-Type": "application/json"}
                )
            },
            ValueError,
            MALFORMED_TOKEN,
        ),
        ({"token": {"refresh_token": LEAK}}, ValueError, MALFORMED_TOKEN),
        (
            {"token": {**TOKENS, "token_type": [LEAK]}},
            ValueError,
            MALFORMED_TOKEN,
        ),
        (
            {"token": {"access_token": LEAK, "expires_at": LEAK}},
            ValueError,
            MALFORMED_TOKEN,
        ),
    ],
    ids=[
        "other-issuer",
        "incomplete-metadata",
        "client-expiry",
        "incomplete-client",
        "incomplete-challenge",
        "access-denied",
        "expired-token",
        "invalid-grant",
        "server-error",
        "empty-error",
        "nonobject-json",
        "invalid-json",
        "no-access-token",
        "token-type",
        "access-expiry",
    ],
)
async def test_unusable_replies_end_the_login_without_secrets(
    login, caplog, naps, replies, error, message
):
    with pytest.raises(error) as exc_info:
        await login(**replies)

    assert str(exc_info.value) == message
    assert LEAK not in caplog.text
    assert naps == []
    assert str(login.requests[-1].url) == URLS[next(iter(replies))]


@pytest.mark.parametrize("step", ["discovery", "register", "device"])
async def test_http_errors_end_the_login(login, step):
    with pytest.raises(httpx2.HTTPStatusError):
        await login(**{step: 404})


async def test_failed_userinfo_keeps_the_issued_tokens(login):
    record = _record(
        client=Client(),
        token=Token(access="old-access", refresh="old-refresh"),
        expiry=Expiry(access=1, refresh=2),
    )
    endpoints, client = record.endpoints, record.client

    with pytest.raises(httpx2.HTTPStatusError):
        await login(record, userinfo=500)

    assert record.endpoints is endpoints
    assert record.client is client
    assert record.token.access == SecretStr("access-token")
    assert record.token.refresh == SecretStr("refresh-token")
    assert record.expiry.access > time.time()
    assert record.expiry.refresh is None


async def test_poll_rejects_a_reply_without_an_access_token(serve):
    serve({URLS["token"]: {"refresh_token": LEAK}})
    challenge = DeviceAuthorization.model_validate(CHALLENGE)

    async with AsyncOAuth2Client("client-id", "client-secret") as client:
        with pytest.raises(ValueError, match=f"^{MALFORMED_TOKEN}$"):
            await oidc.poll_device_token(URLS["token"], challenge, client)


@pytest.mark.parametrize("field", ["oidc_discovery_url", "oidc_issuer"])
def test_login_needs_provider_metadata(field):
    info = get_idp("srcnet").model_copy(update={field: None})

    with pytest.raises(RuntimeError, match="is not configured for IDP 'srcnet'"):
        oidc.credential_from_idp(info)


async def test_async_login_takes_a_flow_a_timeout_and_an_observer(serve):
    requests = serve(DEVICE_LOGIN)
    flow, usernames = AsyncMock(return_value=TOKENS), []

    record = await oidc.authenticate_credential(
        _record(),
        expected_issuer=f"{ISSUER}/",
        timeout=7,
        device_flow=flow,
        on_authenticated=usernames.append,
    )

    assert record.token.access == SecretStr("access-token")
    assert usernames == ["astronomer"]
    assert flow.await_args.args[:4] == (
        URLS["device"],
        URLS["token"],
        "client-id",
        "client-secret",
    )
    assert {item.extensions["timeout"]["read"] for item in requests} == {7}


@pytest.mark.parametrize("rotated", ["rotated-refresh", None])
async def test_refresh_exchanges_the_token_once(run, serve, rotated):
    reply = {**TOKENS, "refresh_token": rotated}
    if rotated is None:
        del reply["refresh_token"]
    requests = serve({URLS["token"]: reply})

    result = await run("refresh", URLS["token"], "client-id", "client-secret", "old")

    assert result == {
        **reply,
        "refresh_token": rotated or "old",
        "expires_at": pytest.approx(time.time() + 3600, abs=30),
    }
    [request] = requests
    assert request.headers["Authorization"] == BASIC
    assert parse_qs(request.content.decode()) == {
        "grant_type": ["refresh_token"],
        "refresh_token": ["old"],
    }


@pytest.mark.parametrize(
    ("reply", "message"),
    [
        (_oauth_error("invalid_client"), "OIDC client credentials were rejected."),
        (_oauth_error("invalid_grant"), "OIDC refresh credentials were rejected."),
        (_oauth_error("temporarily_unavailable"), "OIDC token refresh failed"),
        (_status(503, text=LEAK), "OIDC token refresh failed"),
        (LEAK, "OIDC token refresh failed: malformed token response"),
        (
            {"access_token": "", "refresh_token": LEAK},
            "OIDC token refresh failed: malformed token response",
        ),
    ],
)
async def test_refresh_failures_are_fixed_and_secret_safe(
    run, serve, caplog, reply, message
):
    serve({URLS["token"]: reply})
    rejected = "rejected" in message

    with pytest.raises(
        oidc.ReauthenticationRequiredError if rejected else ValueError
    ) as exc_info:
        await run("refresh", URLS["token"], "client-id", "client-secret", "old")

    assert str(exc_info.value) == message
    assert exc_info.value.__cause__ is None
    assert LEAK not in caplog.text
