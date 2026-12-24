"""Log in with the OIDC Device Authorization Flow, async or sync.

Each network step has an async function and a ``sync_`` one. Both send the same
request, and the same function checks the reply.
"""

from __future__ import annotations

import asyncio
import logging
import socket
import time
from collections.abc import Awaitable, Callable, Generator
from contextlib import contextmanager
from functools import partial
from typing import TYPE_CHECKING, Any

from httpx2 import (
    AsyncClient,
    HTTPError,
    HTTPStatusError,
    Response,
    Timeout,
    TransportError,
)
from httpx2 import Client as SyncClient
from pydantic import SecretStr, ValidationError

from canfar.models.auth import (
    Client,
    DeviceAuthorization,
    Endpoint,
    Expiry,
    OIDCCredential,
    Token,
)
from canfar.models.config import Configuration

if TYPE_CHECKING:
    from authlib.integrations.httpx_client import AsyncOAuth2Client, OAuth2Client

    from canfar.idp import IdpInfo

log = logging.getLogger(__name__)
_BASIC_AUTH_METHOD = "client_secret_basic"
_DEVICE_CODE_GRANT_TYPE = "urn:ietf:params:oauth:grant-type:device_code"
"""Grant type of RFC 8628. A copy, so that Authlib loads only for token requests."""
_OIDC_SCOPE = "openid profile email offline_access"
_LOGIN_FAILED = "OIDC device authorization failed"
_MALFORMED_CLIENT = f"{_LOGIN_FAILED}: malformed client response"
_MALFORMED_TOKEN = f"{_LOGIN_FAILED}: malformed token response"
_REFRESH_FAILED = "OIDC token refresh failed"
_MALFORMED_REFRESH = f"{_REFRESH_FAILED}: malformed token response"

DeviceFlow = Callable[
    [str, str, str, str, "AsyncOAuth2Client"],
    Awaitable[dict[str, Any]],
]
ChallengePresenter = Callable[[DeviceAuthorization], None]


class AuthPendingError(Exception):
    """The user has not approved the login yet."""


class SlowDownError(Exception):
    """The Identity Provider wants more time between two requests."""


class ReauthenticationRequiredError(ValueError):
    """The Identity Provider rejected the client or the refresh token."""


_RETRYABLE = (AuthPendingError, SlowDownError, TransportError)
_POLL_ERRORS: dict[str | None, tuple[type[Exception], str]] = {
    "authorization_pending": (AuthPendingError, "authorization_pending"),
    "slow_down": (SlowDownError, "slow_down"),
    "access_denied": (PermissionError, "OIDC device authorization was denied"),
    "expired_token": (TimeoutError, "OIDC device authorization expired"),
}
_REJECTIONS = {
    "invalid_client": "OIDC client credentials were rejected.",
    "invalid_grant": "OIDC refresh credentials were rejected.",
}


def credential_from_idp(info: IdpInfo) -> OIDCCredential:
    """Return an empty OIDC record for a built-in Identity Provider."""
    if info.oidc_discovery_url is None:
        msg = f"OIDC discovery URL is not configured for IDP '{info.key}'."
        raise RuntimeError(msg)
    if info.oidc_issuer is None:
        msg = f"OIDC issuer is not configured for IDP '{info.key}'."
        raise RuntimeError(msg)
    return OIDCCredential(
        idp=info.key,
        endpoints=Endpoint(discovery=str(info.oidc_discovery_url)),
        client=Client(),
        token=Token(),
        expiry=Expiry(),
    )


def _discovered(response: Response, expected_issuer: str) -> dict[str, Any]:
    """Return the metadata of an Identity Provider after checking it."""
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict) or data.get("issuer") != expected_issuer:
        msg = "OIDC discovery issuer mismatch"
        raise ValueError(msg)
    required = (
        "device_authorization_endpoint",
        "registration_endpoint",
        "token_endpoint",
        "userinfo_endpoint",
    )
    if missing := [field for field in required if not data.get(field)]:
        msg = f"OIDC discovery missing required metadata: {', '.join(missing)}"
        raise ValueError(msg)
    log.debug("OIDC Discovery Data: %s", data)
    return data


def _registration_payload() -> dict[str, Any]:
    """Return the request that registers this client."""
    date = time.strftime("%Y-%m-%d %H:%M", time.gmtime())
    return {
        "client_name": f"Science Platform CLI @ {socket.gethostname()} {date}",
        "grant_types": [_DEVICE_CODE_GRANT_TYPE, "refresh_token"],
        "response_types": ["token"],
        "token_endpoint_auth_method": _BASIC_AUTH_METHOD,
        "scope": _OIDC_SCOPE,
    }


def _registered(response: Response) -> dict[str, Any]:
    """Return the client that the Identity Provider registered."""
    response.raise_for_status()
    data: dict[str, Any] = response.json()
    log.debug("OIDC dynamic client registration succeeded.")
    return data


def _challenged(response: Response) -> DeviceAuthorization:
    """Return the device challenge. The error for an invalid one shows no secret."""
    response.raise_for_status()
    try:
        challenge = DeviceAuthorization.model_validate(response.json())
    except ValidationError:
        msg = "Invalid OIDC device authorization response"
        raise ValueError(msg) from None
    log.debug("OIDC device authorization challenge received")
    return challenge


@contextmanager
def _map_poll_errors() -> Generator[None, None, None]:
    """Turn errors of a token request into ones that do not show the reply.

    A 4xx reply that is not a JSON object counts as a malformed token reply. A 5xx reply
    counts as a failed login, because it raises before anything parses it.
    """
    from authlib.integrations.base_client.errors import OAuthError  # noqa: PLC0415

    try:
        yield
    except OAuthError as error:
        kind, message = _POLL_ERRORS.get(error.error, (ValueError, _LOGIN_FAILED))
        raise kind(message) from None
    except HTTPStatusError as error:
        malformed = error.response.status_code < 500
        raise ValueError(_MALFORMED_TOKEN if malformed else _LOGIN_FAILED) from None
    except ValueError:
        raise ValueError(_MALFORMED_TOKEN) from None


def _polled(token: Any) -> dict[str, Any]:
    """Return the tokens, or raise when the reply has none."""
    if not isinstance(token, dict) or "access_token" not in token:
        raise ValueError(_MALFORMED_TOKEN)
    return token


def _backoff(interval: int, error: Exception) -> int:
    """Return the seconds to wait after an error that allows another try."""
    if isinstance(error, SlowDownError):
        return interval + 5
    return interval * 2 if isinstance(error, TransportError) else interval


@contextmanager
def _map_refresh_errors() -> Generator[None, None, None]:
    """Turn errors of a token refresh into ones with a fixed text and no secret."""
    from authlib.integrations.base_client.errors import OAuthError  # noqa: PLC0415

    try:
        yield
    except OAuthError as err:
        if err.error in _REJECTIONS:
            raise ReauthenticationRequiredError(_REJECTIONS[err.error]) from None
        raise ValueError(_REFRESH_FAILED) from None
    except HTTPError:
        raise ValueError(_REFRESH_FAILED) from None
    except (TypeError, ValueError):
        raise ValueError(_MALFORMED_REFRESH) from None


def _refreshed(tokens: Any) -> dict[str, Any]:
    """Return the new tokens, or raise when the reply is malformed."""
    access = tokens.get("access_token") if isinstance(tokens, dict) else None
    if not isinstance(access, str) or not access:
        raise ValueError(_MALFORMED_REFRESH)
    return dict(tokens)


def _apply_discovery(credential: OIDCCredential, discovery: dict[str, Any]) -> None:
    """Copy the discovered addresses into the record."""
    credential.endpoints.device = discovery["device_authorization_endpoint"]
    credential.endpoints.registration = discovery["registration_endpoint"]
    credential.endpoints.token = discovery["token_endpoint"]


def _install_client(credential: OIDCCredential, device: Any) -> tuple[str, str]:
    """Copy the registered client into the record, and return its ID and secret."""
    names = ("client_id", "client_secret")
    if not isinstance(device, dict) or not all(
        isinstance(device.get(name), str) for name in names
    ):
        raise ValueError(_MALFORMED_CLIENT)
    identity, secret = (device[name] for name in names)
    try:
        client = Client(
            identity=identity,
            secret=SecretStr(secret),
            secret_expires_at=device.get("client_secret_expires_at"),
        )
    except ValidationError:
        raise ValueError(_MALFORMED_CLIENT) from None
    credential.client.identity = client.identity
    credential.client.secret = client.secret
    credential.client.secret_expires_at = client.secret_expires_at
    return identity, secret


def _install_tokens(credential: OIDCCredential, tokens: dict[str, Any]) -> None:
    """Check the tokens, and copy them into the record."""
    try:
        token = Token(
            access=tokens["access_token"],
            refresh=tokens.get("refresh_token"),
            token_type=tokens.get("token_type"),
            scope=tokens.get("scope"),
        )
        expiry = Expiry(access=tokens.get("expires_at"), refresh=None)
    except (KeyError, TypeError, ValidationError):
        raise ValueError(_MALFORMED_TOKEN) from None
    credential.token, credential.expiry = token, expiry


def _userinfo_headers(credential: OIDCCredential) -> dict[str, str]:
    """Return the header with the access token for the UserInfo request."""
    access = credential.token.access
    return {"Authorization": f"Bearer {access.get_secret_value() if access else ''}"}


def _username(response: Response) -> str | None:
    """Return the username from the UserInfo reply, if it has one."""
    response.raise_for_status()
    return response.json().get("preferred_username")


def refresh_parameters(
    credential: OIDCCredential,
) -> tuple[str, str, str, str] | None:
    """Return what ``refresh`` needs, or ``None`` for a record that it cannot renew."""
    url, client, token = credential.endpoints.token, credential.client, credential.token
    if (
        not credential.refreshable
        or url is None
        or client.identity is None
        or client.secret is None
        or token.refresh is None
    ):
        return None
    return (
        url,
        client.identity,
        client.secret.get_secret_value(),
        token.refresh.get_secret_value(),
    )


def persist(
    config: Configuration, credential: OIDCCredential, refreshed: dict[str, Any]
) -> OIDCCredential:
    """Check the new tokens, and save them without changing other settings.

    Another program may have saved other settings since ``config`` was read. If the
    reply has no refresh token, the old one stays, with its expiry. The expiry of a new
    refresh token is unknown.
    """
    refreshed, previous = _refreshed(refreshed), credential.token
    returned = refreshed.get("refresh_token")
    try:
        token = Token(
            access=refreshed["access_token"],
            refresh=returned
            if isinstance(returned, str) and returned
            else previous.refresh,
            token_type=refreshed.get("token_type") or previous.token_type,
            scope=refreshed.get("scope") or previous.scope,
        )
        kept = token.refresh == previous.refresh
        expiry = Expiry(
            access=refreshed.get("expires_at"),
            refresh=credential.expiry.refresh if kept else None,
        )
    except (TypeError, ValidationError):
        raise ValueError(_MALFORMED_REFRESH) from None

    updated = credential.model_copy(update={"token": token, "expiry": expiry})
    if credential.idp not in config.authentication:
        msg = f"Authentication record for IDP '{credential.idp}' not found."
        raise KeyError(msg)
    latest = Configuration()
    latest.editor.set(f"authentication.{updated.idp}", updated)
    latest.editor.save()
    config.editor.set(f"authentication.{updated.idp}", updated)
    return updated


async def discover(
    url: str, client: AsyncClient, *, expected_issuer: str
) -> dict[str, Any]:
    """Return the metadata at ``url``, which must name ``expected_issuer``."""
    return _discovered(await client.get(url), expected_issuer)


def sync_discover(
    url: str, client: SyncClient, *, expected_issuer: str
) -> dict[str, Any]:
    """Return the metadata at ``url``, which must name ``expected_issuer``."""
    return _discovered(client.get(url), expected_issuer)


async def register(url: str, client: AsyncClient) -> dict[str, Any]:
    """Register a new device-flow client with the Identity Provider."""
    return _registered(await client.post(url, json=_registration_payload()))


def sync_register(url: str, client: SyncClient) -> dict[str, Any]:
    """Register a new device-flow client with the Identity Provider."""
    return _registered(client.post(url, json=_registration_payload()))


async def start_device_authorization(
    url: str, identity: str, secret: str, client: AsyncClient
) -> DeviceAuthorization:
    """Request a device challenge, which the caller shows to the user."""
    data = {"client_id": identity, "scope": _OIDC_SCOPE}
    return _challenged(await client.post(url, data=data, auth=(identity, secret)))


def sync_start_device_authorization(
    url: str, identity: str, secret: str, client: SyncClient
) -> DeviceAuthorization:
    """Request a device challenge, which the caller shows to the user."""
    data = {"client_id": identity, "scope": _OIDC_SCOPE}
    return _challenged(client.post(url, data=data, auth=(identity, secret)))


async def poll_device_token(
    token_url: str, challenge: DeviceAuthorization, client: AsyncOAuth2Client
) -> dict[str, Any]:
    """Ask for the tokens until the user approves the device challenge.

    The challenge sets the seconds between two requests. This adds 5 seconds when the
    Identity Provider asks for it, and doubles them after a network error.

    Raises:
        PermissionError: The user denied the login.
        TimeoutError: The challenge expired.
        ValueError: The token endpoint failed, or its reply is malformed.
    """
    code = challenge.device_code.get_secret_value()
    interval, deadline = challenge.interval, time.monotonic() + challenge.expires_in
    while time.monotonic() < deadline:
        try:
            with _map_poll_errors():
                token = await client.fetch_token(
                    token_url, grant_type=_DEVICE_CODE_GRANT_TYPE, device_code=code
                )
                return _polled(token)
        except _RETRYABLE as error:
            interval = _backoff(interval, error)
        await asyncio.sleep(max(0, min(interval, deadline - time.monotonic())))
    msg = "Device flow timed out"
    raise TimeoutError(msg)


def sync_poll_device_token(
    token_url: str, challenge: DeviceAuthorization, client: OAuth2Client
) -> dict[str, Any]:
    """Ask for the tokens until the user approves the device challenge.

    :func:`poll_device_token` describes the timing and the errors.
    """
    code = challenge.device_code.get_secret_value()
    interval, deadline = challenge.interval, time.monotonic() + challenge.expires_in
    while time.monotonic() < deadline:
        try:
            with _map_poll_errors():
                token = client.fetch_token(
                    token_url, grant_type=_DEVICE_CODE_GRANT_TYPE, device_code=code
                )
                return _polled(token)
        except _RETRYABLE as error:
            interval = _backoff(interval, error)
        time.sleep(max(0, min(interval, deadline - time.monotonic())))
    msg = "Device flow timed out"
    raise TimeoutError(msg)


async def authflow(
    device_auth_url: str,
    token_url: str,
    identity: str,
    secret: str,
    client: AsyncOAuth2Client,
    *,
    on_challenge: ChallengePresenter | None = None,
) -> dict[str, Any]:
    """Run the device flow, and call ``on_challenge`` when the challenge arrives."""
    challenge = await start_device_authorization(
        device_auth_url, identity, secret, client
    )
    if on_challenge is not None:
        on_challenge(challenge)
    return await poll_device_token(token_url, challenge, client)


def sync_authflow(
    device_auth_url: str,
    token_url: str,
    identity: str,
    secret: str,
    client: OAuth2Client,
    *,
    on_challenge: ChallengePresenter | None = None,
) -> dict[str, Any]:
    """Run the device flow, and call ``on_challenge`` when the challenge arrives."""
    challenge = sync_start_device_authorization(
        device_auth_url, identity, secret, client
    )
    if on_challenge is not None:
        on_challenge(challenge)
    return sync_poll_device_token(token_url, challenge, client)


async def refresh(url: str, identity: str, secret: str, token: str) -> dict[str, Any]:
    """Exchange a refresh token for new tokens.

    Raises:
        ReauthenticationRequiredError: The Identity Provider rejected the client or the
            refresh token.
        ValueError: The request failed, or the reply has no access token.
    """
    from authlib.integrations.httpx_client import AsyncOAuth2Client  # noqa: PLC0415

    with _map_refresh_errors():
        async with AsyncOAuth2Client(
            identity, secret, token_endpoint_auth_method=_BASIC_AUTH_METHOD
        ) as client:
            return _refreshed(await client.refresh_token(url, refresh_token=token))


def sync_refresh(url: str, identity: str, secret: str, token: str) -> dict[str, Any]:
    """Exchange a refresh token as :func:`refresh` does, with synchronous requests."""
    from authlib.integrations.httpx_client import OAuth2Client  # noqa: PLC0415

    with (
        _map_refresh_errors(),
        OAuth2Client(
            identity, secret, token_endpoint_auth_method=_BASIC_AUTH_METHOD
        ) as client,
    ):
        return _refreshed(client.refresh_token(url, refresh_token=token))


async def authenticate_credential(
    credential: OIDCCredential,
    *,
    expected_issuer: str,
    timeout: int | None = None,
    device_flow: DeviceFlow | None = None,
    on_challenge: ChallengePresenter | None = None,
    on_authenticated: Callable[[str | None], None] | None = None,
) -> OIDCCredential:
    """Fill the record with tokens from the OIDC Device Authorization Flow.

    The default flow is :func:`authflow`, which calls ``on_challenge`` and shows nothing
    itself. ``device_flow`` replaces it. ``on_authenticated`` gets the username. Without
    ``timeout``, the default of the HTTP library applies.
    """
    from authlib.integrations.httpx_client import AsyncOAuth2Client  # noqa: PLC0415

    options: dict[str, Any] = {} if timeout is None else {"timeout": Timeout(timeout)}
    flow = device_flow or partial(authflow, on_challenge=on_challenge)
    endpoints = credential.endpoints
    async with AsyncClient(**options) as client:
        metadata = await discover(
            str(endpoints.discovery), client, expected_issuer=expected_issuer
        )
        _apply_discovery(credential, metadata)
        device = await register(str(endpoints.registration), client)
        identity, secret = _install_client(credential, device)
        async with AsyncOAuth2Client(
            identity, secret, token_endpoint_auth_method=_BASIC_AUTH_METHOD, **options
        ) as oauth_client:
            tokens = await flow(
                str(endpoints.device),
                str(endpoints.token),
                identity,
                secret,
                oauth_client,
            )
        _install_tokens(credential, tokens)
        headers = _userinfo_headers(credential)
        username = _username(
            await client.get(metadata["userinfo_endpoint"], headers=headers)
        )
        if on_authenticated is not None:
            on_authenticated(username)
        return credential


def sync_authenticate_credential(
    credential: OIDCCredential,
    *,
    expected_issuer: str,
    on_challenge: ChallengePresenter | None = None,
) -> OIDCCredential:
    """Fill the record as :func:`authenticate_credential`, with synchronous requests."""
    from authlib.integrations.httpx_client import OAuth2Client  # noqa: PLC0415

    endpoints = credential.endpoints
    with SyncClient() as client:
        metadata = sync_discover(
            str(endpoints.discovery), client, expected_issuer=expected_issuer
        )
        _apply_discovery(credential, metadata)
        device = sync_register(str(endpoints.registration), client)
        identity, secret = _install_client(credential, device)
        with OAuth2Client(
            identity, secret, token_endpoint_auth_method=_BASIC_AUTH_METHOD
        ) as oauth_client:
            tokens = sync_authflow(
                str(endpoints.device),
                str(endpoints.token),
                identity,
                secret,
                oauth_client,
                on_challenge=on_challenge,
            )
        _install_tokens(credential, tokens)
        headers = _userinfo_headers(credential)
        _username(client.get(metadata["userinfo_endpoint"], headers=headers))
        return credential
