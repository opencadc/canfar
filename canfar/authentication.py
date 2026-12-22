"""CANFAR Authentication API."""

from __future__ import annotations

import asyncio
import sys
from contextlib import contextmanager
from copy import deepcopy
from typing import TYPE_CHECKING, NoReturn

from httpx2 import HTTPError

import canfar.server as server_service
from canfar.auth import oidc
from canfar.errors import ErrorCode, StructuredError
from canfar.idp import IdpInfo, get_idp
from canfar.models.auth import (
    Authentication,
    AuthenticationCredential,
    AuthMode,
    DeviceAuthorization,
    X509Credential,
)
from canfar.models.config import (
    Configuration,
    default_active,
    default_authentication,
    default_servers,
)

if TYPE_CHECKING:
    import builtins
    from collections.abc import Generator, Mapping


class AuthenticationError(Exception):
    """Authentication operation failed."""

    error: StructuredError

    def __init__(self, error: StructuredError | Mapping[str, object]) -> None:
        """Validate and attach a structured error payload.

        Args:
            error: Structured error fields or a validated model instance.
        """
        self.error = StructuredError.model_validate(error)
        super().__init__(self.error.message)


def _fail(message: str, hint: str) -> NoReturn:
    """Raise the structured error for an unusable Authentication selection."""
    raise AuthenticationError(
        {"code": ErrorCode.AUTHENTICATION_REQUIRED, "message": message, "hint": hint}
    )


def login(idp: str, force: bool = False) -> bool:
    """Authenticate IDP, discover servers, save records.

    Skips work when auth already saved and ``force`` is false. Does not change
    active auth or server selection. Prints a status line and returns ``True``
    when ``idp`` has a saved Authentication Record.

    Args:
        idp: Canonical Identity Provider key.
        force: Re-authenticate and rediscover when true.

    Returns:
        True when ``idp`` has a saved Authentication Record after the call.

    Raises:
        KeyError: Unknown IDP key.
        AuthenticationError: Credential or discovery failure.
    """
    idp_info = get_idp(idp)
    config = Configuration()

    if idp in config.authentication and not force:
        _print_status(f"Already authenticated for '{idp}'.")
        return True

    return _save_login(config, idp, _authenticate(idp_info))


async def alogin(idp: str, force: bool = False) -> bool:
    """Authenticate an IDP from an existing asynchronous event loop.

    The OIDC protocol uses native asynchronous HTTP and polling. Synchronous
    X.509 inspection and Science Platform discovery run in worker threads so
    this API does not block the caller's event loop. Prints a status line and
    returns ``True`` when ``idp`` has a saved Authentication Record.

    Args:
        idp: Canonical Identity Provider key.
        force: Re-authenticate and rediscover when true.

    Returns:
        True when ``idp`` has a saved Authentication Record after the call.

    Raises:
        KeyError: Unknown IDP key.
        AuthenticationError: Credential or discovery failure.
    """
    idp_info = get_idp(idp)
    config = Configuration()

    if idp in config.authentication and not force:
        _print_status(f"Already authenticated for '{idp}'.")
        return True

    credential = await _authenticate_async(idp_info)
    return await asyncio.to_thread(_save_login, config, idp, credential)


def _save_login(
    config: Configuration, idp: str, credential: AuthenticationCredential
) -> bool:
    """Discover the servers for ``idp`` and save them with its new credential."""
    config.editor.set(f"authentication.{credential.idp}", credential)
    _print_status(f"Discovering servers for '{idp}'.")
    server_service.discover(idp, config=config, save=False)
    config.editor.save()
    _print_status(f"Authenticated for '{idp}'.")
    return True


def use(idp: str) -> None:
    """Set active authentication to ``idp``.

    Clears active server when it is incompatible with ``idp``.

    Args:
        idp: Canonical Identity Provider key.

    Raises:
        KeyError: Unknown IDP key.
        AuthenticationError: Saved authentication missing for ``idp``.
    """
    get_idp(idp)
    config = Configuration()

    if idp not in config.authentication:
        _fail(
            f"Authentication for IDP '{idp}' is not configured.",
            "Run canfar.login() for this IDP before selecting it.",
        )

    server_service.activate_authentication(idp, config=config)


def list() -> builtins.list[Authentication]:  # noqa: A001
    """Return saved authentication records.

    Returns:
        Authentication records for configured IDPs. Order not guaranteed.
    """
    config = Configuration()
    return [
        _authentication_for_credential(config, cred)
        for cred in config.authentication.values()
    ]


def remove(idp: str, *, force: bool = False) -> None:
    """Remove authentication and servers for ``idp``.

    Args:
        idp: Canonical Identity Provider key.
        force: Allow removing the active authentication record.

    Raises:
        KeyError: Unknown IDP key.
        AuthenticationError: Missing auth or active auth removed without force.
    """
    get_idp(idp)
    config = Configuration()

    if idp not in config.authentication:
        _fail(
            f"Authentication for IDP '{idp}' is not configured.",
            "Nothing to remove for this IDP.",
        )
    if config.active.authentication == idp and not force:
        _fail(
            f"Cannot remove active authentication '{idp}' without --force.",
            "Use --force or switch authentication before removing.",
        )

    kept = {key: value for key, value in config.authentication.items() if key != idp}
    if not kept:
        _purge(config)
        return
    servers = {
        name: server for name, server in config.servers.items() if server.idp != idp
    }
    active = config.active
    updates: dict[str, object] = {
        "servers": {
            key: name
            for key, name in active.servers.items()
            if key != idp and name in servers
        }
    }
    if active.authentication == idp:
        updates["authentication"] = next(iter(kept))
    if active.authentication == idp or active.server not in servers:
        updates["server"] = None
    config.editor._set_top_level(  # noqa: SLF001
        active=active.model_copy(update=updates),
        authentication=kept,
        servers=servers,
    )
    config.editor.save()


def purge(*, force: bool = False) -> None:
    """Reset authentication and server state.

    Preserves registry and console settings.

    Args:
        force: Required to perform the purge.

    Raises:
        AuthenticationError: ``force`` is false.
    """
    if not force:
        _fail(
            "Authentication purge requires --force.",
            "Re-run with --force to reset authentication and server state.",
        )
    _purge(Configuration())


def _purge(config: Configuration) -> None:
    """Reset Authentication and Server state while preserving other settings."""
    config.editor._set_top_level(  # noqa: SLF001
        active=deepcopy(default_active),
        authentication=deepcopy(default_authentication),
        servers=deepcopy(default_servers),
    )
    config.editor.save()


def show() -> Authentication:
    """Return the active authentication record.

    Returns:
        Active authentication record.
    """
    config = Configuration()
    return _authentication_for_credential(
        config, config.authentication[config.active.authentication]
    )


def _authentication_for_credential(
    config: Configuration,
    credential: AuthenticationCredential,
) -> Authentication:
    """Summarize one saved record, naming its server when both are active."""
    active = config.active.authentication == credential.idp
    server = config.servers.get(config.active.server or "") if active else None
    expiry = (
        credential.expiry
        if isinstance(credential, X509Credential)
        else credential.expiry.access
    )
    return Authentication(
        idp=credential.idp,
        name=get_idp(credential.idp).name,
        mode=credential.mode,
        expiry=expiry or None,
        active=active,
        server=server.name if server and server.idp == credential.idp else None,
    )


def _authenticate(info: IdpInfo) -> AuthenticationCredential:
    """Acquire one Authentication Record with native sync I/O."""
    if info.auth_mode == "x509":
        return _authenticate_x509(info.key)
    credential = oidc.credential_from_idp(info)
    with _device_login_errors():
        return oidc.sync_authenticate_credential(
            credential,
            expected_issuer=str(info.oidc_issuer),
            on_challenge=_print_device_challenge,
        )


async def _authenticate_async(info: IdpInfo) -> AuthenticationCredential:
    """Acquire one Authentication Record without blocking an event loop."""
    if info.auth_mode == "x509":
        return await asyncio.to_thread(_authenticate_x509, info.key)
    credential = oidc.credential_from_idp(info)
    with _device_login_errors():
        return await oidc.authenticate_credential(
            credential,
            expected_issuer=str(info.oidc_issuer),
            on_challenge=_print_device_challenge,
        )


@contextmanager
def _device_login_errors() -> Generator[None, None, None]:
    """Translate an OIDC device-login failure into a structured error."""
    try:
        yield
    except (PermissionError, TimeoutError, TypeError, ValueError, HTTPError) as exc:
        error = {
            "code": ErrorCode.AUTHENTICATION_CREDENTIAL_MISSING,
            "message": f"OIDC authentication failed: {exc}",
            "hint": "Complete the device authorization before it expires.",
        }
        raise AuthenticationError(error) from exc


def _authenticate_x509(idp: str) -> X509Credential:
    from canfar.auth import x509  # noqa: PLC0415

    try:
        info = x509.inspect()
    except (FileNotFoundError, ValueError) as exc:
        error = {
            "code": ErrorCode.AUTHENTICATION_CREDENTIAL_MISSING,
            "message": f"No usable X509 credential found for IDP '{idp}'.",
            "hint": "Obtain a certificate before calling canfar.login().",
        }
        raise AuthenticationError(error) from exc

    return X509Credential(
        idp=idp,
        path=info["path"],
        expiry=float(info["expiry"] or 0.0),
    )


def _print_status(message: str) -> None:
    """Print one login status line to stdout immediately."""
    sys.stdout.write(f"{message}\n")
    sys.stdout.flush()


def _print_device_challenge(challenge: DeviceAuthorization) -> None:
    """Print only user-facing device authorization data to the terminal."""
    lines = [f"Verification URL: {challenge.verification_uri}"]
    if challenge.verification_uri_complete is not None:
        lines.append(
            f"Verification URL (complete): {challenge.verification_uri_complete}"
        )
    lines.append(f"Device code: {challenge.user_code.get_secret_value()}")
    lines.append("Waiting for approval.")
    _print_status("\n".join(lines))


__all__ = [
    "AuthMode",
    "Authentication",
    "AuthenticationError",
    "alogin",
    "list",
    "login",
    "purge",
    "remove",
    "show",
    "use",
]
