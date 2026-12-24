"""HTTPX2 hooks that renew an expired OIDC token.

``HTTPClient`` installs these request hooks when it uses a saved OIDC record.
They refresh an expired access token, save it to the configuration file, and
send it with this request and the ones that follow. An X.509 certificate needs a
new login instead. The hooks never refresh a token that the caller passed.
"""

from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import TYPE_CHECKING

from canfar.auth import oidc
from canfar.exceptions.context import AuthRequiredError
from canfar.models.auth import OIDCCredential
from canfar.models.config import Configuration

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Generator

    from httpx2 import AsyncClient, Client, Request

    from canfar.client import HTTPClient

log = logging.getLogger(__name__)


class AuthenticationError(Exception):
    """The client could not renew a saved token.

    The Identity Provider gave no usable reply, or the client could not write your
    configuration file. Try again later. You need a new login only when the client
    raises [`AuthRequiredError`][canfar.exceptions.context.AuthRequiredError].

    This is not the error of the same name in
    [`canfar.authentication`][canfar.authentication.AuthenticationError].
    """


RefreshParameters = tuple[str, str, str, str]


def _refresh(
    client: HTTPClient,
) -> tuple[OIDCCredential | None, RefreshParameters | None]:
    """Return the saved OIDC record, and what a refresh needs if its token has expired.

    Both are ``None`` when the client does not use a saved OIDC record.
    """
    credential = (
        None if client.uses_runtime_credentials else client.authentication_record
    )
    if not isinstance(credential, OIDCCredential):
        log.debug("Skipping auth refresh without a saved OIDC record.")
        return None, None
    if not credential.access_usable:
        # Another program may have refreshed this login and got a new refresh token.
        saved = Configuration().authentication.get(credential.idp)
        if isinstance(saved, OIDCCredential) and saved.client == credential.client:
            client.config.editor.set(f"authentication.{saved.idp}", saved)
            credential = saved
    if credential.access_usable:
        return credential, None
    parameters = oidc.refresh_parameters(credential)
    if parameters is None:
        reason = (
            "OIDC client secret expired."
            if credential.client.secret_expired
            else "OIDC refresh credentials are missing or expired."
        )
        raise AuthRequiredError(credential.idp, reason)
    return credential, parameters


@contextmanager
def _refresh_errors(credential: OIDCCredential) -> Generator[None, None, None]:
    """Turn a failed refresh into an error that does not show the reply."""
    try:
        yield
    except oidc.ReauthenticationRequiredError as err:
        raise AuthRequiredError(credential.idp, str(err)) from None
    except (ValueError, OSError):
        msg = "Failed to refresh OIDC token"
        raise AuthenticationError(msg) from None


def _authorize(
    client: Client | AsyncClient,
    request: Request,
    credential: OIDCCredential,
    *,
    refreshed: bool,
) -> None:
    """Send the current access token with this request and the ones that follow."""
    if credential.token.access is not None:
        header = f"Bearer {credential.token.access.get_secret_value()}"
        client.headers["Authorization"] = request.headers["Authorization"] = header
    if refreshed:
        log.info("OIDC Access Token Refreshed.")
    else:
        log.debug("Skipping auth refresh, access token is not expired.")


async def current_record(client: HTTPClient) -> OIDCCredential | None:
    """Return the saved OIDC record, and refresh it if its token has expired.

    Only one request at a time runs this, so concurrent requests share one refresh.
    """
    async with client.refresh_lock:
        credential, parameters = _refresh(client)
        if credential is None or parameters is None:
            return credential
        with _refresh_errors(credential):
            tokens = await oidc.refresh(*parameters)
            return oidc.persist(client.config, credential, tokens)


def refresh(client: HTTPClient) -> Callable[[Request], None]:
    """Create the synchronous token refresh hook for ``client``."""

    def hook(request: Request) -> None:
        credential, parameters = _refresh(client)
        if credential is None:
            return
        if parameters is not None:
            with _refresh_errors(credential):
                token = oidc.sync_refresh(*parameters)
                credential = oidc.persist(client.config, credential, token)
        refreshed = parameters is not None
        _authorize(client.client, request, credential, refreshed=refreshed)

    return hook


def arefresh(client: HTTPClient) -> Callable[[Request], Awaitable[None]]:
    """Create the asynchronous token refresh hook for ``client``."""

    async def ahook(request: Request) -> None:
        previous = client.authentication_record
        credential = await current_record(client)
        if credential is not None:
            refreshed = credential != previous
            _authorize(client.asynclient, request, credential, refreshed=refreshed)

    return ahook
