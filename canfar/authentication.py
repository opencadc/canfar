"""Log in to an Identity Provider, and manage your Authentication Records.

An Identity Provider (IDP) is the organization that manages your account. You can use
``cadc``, the Canadian Astronomy Data Centre, or ``srcnet``, the SKA Regional Centre
Network. When you log in to one of them, CANFAR saves an Authentication Record.

These functions change the configuration file. A client that is already open keeps
the settings that it started with.
"""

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
    """A login failed, or an Authentication Record is missing or protected.

    Attributes:
        error: What happened and what to do. Its ``code`` is
            ``"authentication.credential_missing"`` when a login failed, and
            ``"authentication.required"`` otherwise.
    """

    error: StructuredError

    def __init__(self, error: StructuredError | Mapping[str, object]) -> None:
        """Check the details.

        Args:
            error: The details, as a model or as its fields.
        """
        self.error = StructuredError.model_validate(error)
        super().__init__(self.error.message)


def _fail(message: str, hint: str) -> NoReturn:
    """Raise an ``AuthenticationError`` with ``message`` and ``hint``."""
    raise AuthenticationError(
        {"code": ErrorCode.AUTHENTICATION_REQUIRED, "message": message, "hint": hint}
    )


def login(idp: str, force: bool = False) -> bool:
    """Log in to an Identity Provider, and save an Authentication Record.

    This also saves the Servers of the Identity Provider, and prints its progress to
    standard output. ``canfar.login`` is the same function. In a notebook, use
    [`alogin`][canfar.authentication.alogin].

    - For ``srcnet``, it prints a web address and a code, and waits until you approve
      the login in a browser.
    - For ``cadc``, it reads the X.509 certificate in ``~/.ssl/cadcproxy.pem``. The
      command ``canfar login cadc`` asks for your password and creates that file.

    A new installation already has a record for ``cadc``. Your first login there
    therefore needs ``force=True``. Without it, this function checks nothing.

    This does not change which record is active. Select one with
    [`use`][canfar.authentication.use], and then a Server with
    [`canfar.server.use`][canfar.server.use].

    Args:
        idp: Identity Provider, ``"cadc"`` or ``"srcnet"``.
        force: Log in again even when a record exists.

    Returns:
        Always ``True``, even when this keeps an old record without checking it. A
            login that fails raises an error.

    Raises:
        KeyError: ``idp`` is not a known Identity Provider.
        canfar.authentication.AuthenticationError: There is no valid certificate, you
            did not approve the login in time, or the login was refused. Nothing was
            saved.
        canfar.server.ServerDiscoveryError: The discovery found no Server. Nothing was
            saved.

    Examples:
        >>> import canfar
        >>> from canfar import authentication, server
        >>> canfar.login("cadc", force=True)
        Discovering servers for 'cadc'.
        Authenticated for 'cadc'.
        True
        >>> authentication.use("cadc")
        >>> server.use("canfar")
    """
    idp_info = get_idp(idp)
    config = Configuration()

    if idp in config.authentication and not force:
        _print_status(f"Already authenticated for '{idp}'.")
        return True

    return _save_login(config, idp, _authenticate(idp_info))


async def alogin(idp: str, force: bool = False) -> bool:
    """Log in as ``login`` does, without blocking a running event loop.

    ``canfar.alogin`` is the same function. Use it in a notebook, or in a program that
    uses ``asyncio``. [`login`][canfar.authentication.login] describes what it does and
    what it leaves to you.

    Args:
        idp: Identity Provider, ``"cadc"`` or ``"srcnet"``.
        force: Log in again even when a record exists.

    Returns:
        Always ``True``, even when this keeps an old record without checking it. A
            login that fails raises an error.

    Raises:
        KeyError: ``idp`` is not a known Identity Provider.
        canfar.authentication.AuthenticationError: There is no valid certificate, you
            did not approve the login in time, or the login was refused. Nothing was
            saved.
        canfar.server.ServerDiscoveryError: The discovery found no Server. Nothing was
            saved.

    Examples:
        >>> import canfar
        >>> await canfar.alogin("srcnet")
        Verification URL: https://idp.example/device
        Device code: ABC123
        Waiting for approval.
        Discovering servers for 'srcnet'.
        Authenticated for 'srcnet'.
        True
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
    """Discover the Servers of ``idp``, and save them with the new record."""
    config.editor.set(f"authentication.{credential.idp}", credential)
    _print_status(f"Discovering servers for '{idp}'.")
    server_service.discover(idp, config=config, save=False)
    config.editor.save()
    _print_status(f"Authenticated for '{idp}'.")
    return True


def use(idp: str) -> None:
    """Make an Authentication Record the active one, which new clients use.

    The Server that you last used with it becomes active too. Without one, no Server
    is active until you call [`canfar.server.use`][canfar.server.use].

    Args:
        idp: Identity Provider, ``"cadc"`` or ``"srcnet"``.

    Raises:
        KeyError: ``idp`` is not a known Identity Provider.
        canfar.authentication.AuthenticationError: There is no record for ``idp``.

    Examples:
        >>> from canfar import authentication
        >>> authentication.use("srcnet")
        >>> authentication.show().idp
        'srcnet'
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
    """List your Authentication Records.

    Returns:
        One [`Authentication`][canfar.models.auth.Authentication] for each Identity
            Provider, without its token or certificate.

    Examples:
        >>> from canfar import authentication
        >>> for record in authentication.list():
        ...     print(record.idp, record.mode, record.active)
        cadc x509 True
        srcnet oidc False
    """
    config = Configuration()
    return [
        _authentication_for_credential(config, cred)
        for cred in config.authentication.values()
    ]


def remove(idp: str, *, force: bool = False) -> None:
    """Delete an Authentication Record and the Servers of its Identity Provider.

    If it was the active record, another one becomes active, without a Server. If it was
    the only record, this resets everything as [`purge`][canfar.authentication.purge]
    does. The certificate file stays.

    Args:
        idp: Identity Provider, ``"cadc"`` or ``"srcnet"``.
        force: Delete the record even when it is the active one.

    Raises:
        KeyError: ``idp`` is not a known Identity Provider.
        canfar.authentication.AuthenticationError: There is no record for ``idp``, or it
            is the active one and ``force`` is ``False``.

    Examples:
        >>> from canfar import authentication
        >>> authentication.remove("srcnet")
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
    """Reset all Authentication Records and Servers to those of a new installation.

    Container Registry credentials, console settings and certificate files stay.

    Args:
        force: Must be ``True``, so that you cannot do this by accident.

    Raises:
        canfar.authentication.AuthenticationError: ``force`` is ``False``.

    Examples:
        >>> from canfar import authentication
        >>> authentication.purge(force=True)
    """
    if not force:
        _fail(
            "Authentication purge requires --force.",
            "Re-run with --force to reset authentication and server state.",
        )
    _purge(Configuration())


def _purge(config: Configuration) -> None:
    """Reset the Authentication Records and Servers, and keep the other settings."""
    config.editor._set_top_level(  # noqa: SLF001
        active=deepcopy(default_active),
        authentication=deepcopy(default_authentication),
        servers=deepcopy(default_servers),
    )
    config.editor.save()


def show() -> Authentication:
    """Get the active Authentication Record.

    A new installation reports ``cadc`` without an expiry, so a result does not prove
    that you have logged in.

    Returns:
        The [`Authentication`][canfar.models.auth.Authentication], without its token
            or certificate. ``expiry`` is in seconds since 1970, or ``None`` when it
            is unknown.

    Examples:
        >>> from canfar import authentication
        >>> record = authentication.show()
        >>> print(record.idp, record.server)
        cadc canfar
    """
    config = Configuration()
    return _authentication_for_credential(
        config, config.authentication[config.active.authentication]
    )


def _authentication_for_credential(
    config: Configuration,
    credential: AuthenticationCredential,
) -> Authentication:
    """Summarize one record, with its Server when both are active."""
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
    """Log in with blocking requests, and return the new record."""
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
    """Log in without blocking the event loop, and return the new record."""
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
    """Turn the error of a failed browser login into ``AuthenticationError``."""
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
    """Print one line about the login, and flush standard output."""
    sys.stdout.write(f"{message}\n")
    sys.stdout.flush()


def _print_device_challenge(challenge: DeviceAuthorization) -> None:
    """Print the web addresses and the code for the user, but no secret."""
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
