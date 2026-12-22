"""Open CANFAR storage as a filesystem in Python.

Each storage has a short name, its Storage Identifier. A new installation has
``arc`` and ``vault``. ``local`` is the computer that runs your program.

This module and the ``canfar data`` commands are in beta.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from functools import partial
from typing import TYPE_CHECKING

from fsspec.asyn import get_loop, sync
from fsspec.implementations.asyn_wrapper import AsyncFileSystemWrapper
from fsspec.implementations.local import LocalFileSystem

from canfar.client import HTTPClient
from canfar.exceptions.context import AuthContextError, AuthRequiredError
from canfar.models.config import Configuration
from canfar.models.http import LOCAL

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator
    from pathlib import Path

    from fss_cli import AsyncFilesystemSource
    from fsspec.spec import AbstractFileSystem
    from pydantic import SecretStr
    from vosfs import VOSpaceFileSystem

    from canfar.models.auth import RuntimeCredential
    from canfar.models.http import Server, VOSpaceService

__all__ = ["filesystem", "identifiers"]

_LISTINGS_EXPIRY_SECONDS = 30
"""Seconds that a filesystem keeps a directory listing in its cache."""

_LISTINGS_MAX_PATHS = 1000
"""Largest number of directory listings that a filesystem caches."""


def _configured(
    config: Configuration,
) -> dict[str, tuple[Server, VOSpaceService]]:
    """Return the Server and the service of each Storage Identifier."""
    return {
        identifier: (server, service)
        for server in config.servers.values()
        for identifier, service in server.storage.items()
    }


def _service(config: Configuration, identifier: str) -> tuple[str, str]:
    """Return the address of a storage, and the IDP of the Server that owns it."""
    try:
        server, service = _configured(config)[identifier]
    except KeyError:
        msg = f"Storage Identifier '{identifier}' is not configured."
        raise KeyError(msg) from None
    if server.idp is None:
        msg = (
            f"Storage Identifier '{identifier}' belongs to a Science Platform "
            "Server without an IDP."
        )
        raise ValueError(msg)
    return str(service.url), server.idp


async def _resolve(
    identifier: str,
    token: str | SecretStr | None = None,
    certificate: Path | str | None = None,
) -> tuple[str, RuntimeCredential]:
    """Return the address of a storage, and a credential for it.

    ``token`` and ``certificate`` replace the saved Authentication Record.
    """
    config = Configuration()
    endpoint, idp = _service(config, identifier)
    try:
        client = HTTPClient.build(
            config=config,
            authentication_idp=idp,
            url=endpoint,
            token=token,
            certificate=certificate,
        )
        credential = await client._materialize_credentials()  # noqa: SLF001
    except AuthRequiredError:
        # The upstream data CLI renders exception text, without structured hints.
        reason = f"Credential cannot be used. Run 'canfar login {idp}'."
        raise AuthRequiredError(idp, reason) from None
    except (KeyError, OSError, TypeError, ValueError):
        reason = "Credential cannot be used. Run 'canfar login' for this IDP."
        raise AuthContextError(idp, reason) from None
    return endpoint, credential


def _build(
    endpoint: str,
    credential: RuntimeCredential,
    *,
    asynchronous: bool,
) -> VOSpaceFileSystem:
    """Return a VOSpace filesystem that uses ``credential``."""
    from vosfs import VOSpaceFileSystem as _VOSpaceFileSystem  # noqa: PLC0415

    build = partial(
        _VOSpaceFileSystem,
        endpoint,
        asynchronous=asynchronous,
        skip_instance_cache=True,
        use_listings_cache=True,
        listings_expiry_time=_LISTINGS_EXPIRY_SECONDS,
        max_paths=_LISTINGS_MAX_PATHS,
    )
    if credential.token is not None:
        return build(token=credential.token)
    return build(certfile=credential.certificate)


def _vospace(identifier: str) -> AsyncFilesystemSource:
    """Return a source that opens a new async filesystem on each entry."""

    @asynccontextmanager
    async def source() -> AsyncGenerator[AbstractFileSystem, None]:
        endpoint, credential = await _resolve(identifier)
        filesystem = _build(endpoint, credential, asynchronous=True)
        try:
            yield filesystem
        finally:
            await filesystem.aclose()

    return source


@asynccontextmanager
async def _local() -> AsyncGenerator[AbstractFileSystem, None]:
    """Yield a new async wrapper around the local filesystem."""
    yield AsyncFileSystemWrapper(
        LocalFileSystem(skip_instance_cache=True),
        asynchronous=True,
    )


def _sources() -> dict[str, AsyncFilesystemSource]:
    """Return the source of each Storage Identifier, ``local`` included."""
    config = Configuration()
    return {**{name: _vospace(name) for name in _configured(config)}, LOCAL: _local}


def identifiers() -> list[str]:
    """List the names that [`filesystem`][canfar.storage.filesystem] can open.

    Returns:
        The Storage Identifiers of all saved Servers, sorted, and then ``"local"``.

    Examples:
        >>> from canfar import storage
        >>> storage.identifiers()
        ['arc', 'vault', 'local']
    """
    config = Configuration()
    return [*sorted(_configured(config)), LOCAL]


def filesystem(
    identifier: str,
    *,
    token: str | SecretStr | None = None,
    certificate: Path | str | None = None,
) -> AbstractFileSystem:
    """Open one storage.

    This uses the Authentication Record of the Server that owns the storage, whichever
    record is active. ``arc`` and ``vault`` therefore always need one for ``cadc``. The
    first read or write contacts the storage. This call does not.

    Paths start at the top of the storage. A file that your Sessions find at
    ``/arc/home/astronomer/fit.py`` is ``/home/astronomer/fit.py`` in ``arc``.

    Args:
        identifier: Storage Identifier, such as ``"arc"``, or ``"local"``.
        token: Bearer token to use instead of the saved record. If you also pass
            ``certificate``, this uses the token.
        certificate: PEM file with an X.509 certificate and its key, to use instead
            of the saved record.

    Returns:
        A filesystem with the methods of
            [fsspec](https://filesystem-spec.readthedocs.io/), such as ``ls``,
            ``open``, ``get_file`` and ``put_file``. Close it with ``close()``, except
            ``"local"``.

    Raises:
        KeyError: ``identifier`` is not configured.
        ValueError: The Server that owns the storage has no Identity Provider.
        canfar.exceptions.context.AuthContextError: The saved record or
            ``certificate`` is missing or does not work.
        canfar.hooks.httpx.auth.AuthenticationError: The client could not renew the
            saved token.

    Examples:
        >>> from canfar import storage
        >>> arc = storage.filesystem("arc")
        >>> arc.ls("/home/astronomer", detail=False)
        ['/home/astronomer/catalogue.fits']
        >>> arc.close()
    """
    if identifier == LOCAL:
        return LocalFileSystem(skip_instance_cache=True)
    # fsspec's sync() runs on its own loop, so this works inside a running loop.
    endpoint, credential = sync(get_loop(), _resolve, identifier, token, certificate)
    return _build(endpoint, credential, asynchronous=False)
