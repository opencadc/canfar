"""The HTTP client that all CANFAR clients share."""

from __future__ import annotations

import asyncio
import logging
import ssl
from datetime import UTC, datetime
from email.utils import formatdate
from pathlib import Path
from typing import TYPE_CHECKING, Any, Self

from httpx2 import (
    URL,
    AsyncBaseTransport,
    AsyncClient,
    BaseTransport,
    Client,
    Limits,
    Request,
    Response,
    Timeout,
)
from pydantic import (
    AnyHttpUrl,
    Field,
    PrivateAttr,
    SecretStr,
    model_validator,
)
from pydantic_settings import BaseSettings, SettingsConfigDict

from canfar import __version__
from canfar.auth import oidc, x509
from canfar.exceptions.context import AuthContextError, AuthRequiredError
from canfar.hooks.httpx import auth, debug, errors, expiry
from canfar.models.auth import (
    AuthenticationCredential,
    OIDCCredential,
    RuntimeCredential,
    X509Credential,
)
from canfar.models.config import Configuration
from canfar.server import ServerSelectorError

if TYPE_CHECKING:
    from types import TracebackType

log = logging.getLogger(__name__)


def _has_runtime_token(token: SecretStr | None) -> bool:
    """Return whether ``token`` holds a non-empty text."""
    return token is not None and bool(token.get_secret_value())


class _UnclosableTransport(BaseTransport):
    """Transport of the caller, which stays open when a sync client closes."""

    def __init__(self, transport: BaseTransport) -> None:
        self._transport = transport

    def handle_request(self, request: Request) -> Response:
        return self._transport.handle_request(request)

    def close(self) -> None:
        """Do nothing, because the caller owns the transport."""


class _UnclosableAsyncTransport(AsyncBaseTransport):
    """Transport of the caller, which stays open when an async client closes."""

    def __init__(self, transport: AsyncBaseTransport) -> None:
        self._transport = transport

    async def handle_async_request(self, request: Request) -> Response:
        return await self._transport.handle_async_request(request)

    async def aclose(self) -> None:
        """Do nothing, because the caller owns the transport."""


class HTTPClient(BaseSettings):
    """Base of all CANFAR clients, with the connection to one Science Platform Server.

    ``Session``, ``AsyncSession``, ``Images``, ``Context`` and ``Overview``
    inherit everything below. Use ``HTTPClient`` itself for an address of the
    Server that they do not cover.

    Each field in the table is a keyword argument. It can also come from an
    environment variable, which is ``CANFAR_`` and the name in capitals, such as
    ``CANFAR_TIMEOUT``. If you set both, the client uses the argument. It ignores
    a name that is not in the table, without an error.

    The client uses the first credential that it finds:

    1. ``token``, which needs ``url``.
    2. ``certificate``, which needs ``url``.
    3. The saved Authentication Record that ``authentication_idp`` names.
    4. The active Authentication Record, which ``canfar auth show`` prints.

    The client connects with the first request. A ``with`` block closes the
    connections of ``client``, and ``async with`` closes those of ``asynclient``.
    Closing a client does not end any Session.

    Examples:
        >>> from canfar.client import HTTPClient
        >>> with HTTPClient(timeout=60) as http:
        ...     context = http.client.get("context").json()
        ...     print(context["maxInteractiveSessions"])
        5
    """

    model_config = SettingsConfigDict(
        title="CANFAR Client V2",
        env_prefix="CANFAR_",
        env_nested_delimiter="__",
        case_sensitive=False,
        extra="ignore",
        hide_input_in_errors=True,
    )

    token: SecretStr | None = Field(
        None,
        title="Runtime Authentication Token",
        description=(
            "Bearer token to use instead of a saved Authentication Record. It needs "
            "`url`. If you also set `certificate`, the client uses the token. An empty "
            "text counts as no token, so the client uses the saved record."
        ),
        examples=["your-bearer-token-here"],
        exclude=True,
    )
    certificate: Path | None = Field(
        None,
        title="Runtime X.509 Certificate",
        description=(
            "PEM file with an X.509 certificate and its key, to use instead of a saved "
            "Authentication Record. It needs `url`."
        ),
        examples=[Path.home() / ".ssl" / "cadcproxy.pem"],
    )
    url: AnyHttpUrl | None = Field(
        None,
        title="Server URL",
        description=(
            "Address of the Server with its API version, such as "
            "`https://ws-uv.canfar.net/skaha/v1`. `None` uses the active Server."
        ),
        examples=["https://ws-uv.canfar.net/server/v0/"],
    )
    authentication_idp: str | None = Field(
        default=None,
        title="Transient Authentication IDP",
        description=(
            "Identity Provider whose saved Authentication Record this client uses, "
            "such as `cadc`. `None` uses the active one. If it has no record, the "
            "client sends no credential, and the Server refuses most requests with "
            "HTTP status 401."
        ),
        exclude=True,
    )
    timeout: int = Field(
        30,
        title="HTTP Timeout",
        description=(
            "Seconds that a request waits while the Server connects, takes data or "
            "sends data. The whole request can take longer. An async request waits for "
            "a free connection without a limit."
        ),
        gt=0,
        le=300,
    )
    concurrency: int = Field(
        32,
        title="HTTP Concurrency",
        description=(
            "Largest number of connections that `asynclient` opens at the same time. "
            "`client` ignores it, and so does your own `transport`."
        ),
        ge=1,
        le=128,
    )
    raise_http_errors: bool = Field(
        default=True,
        title="Raise HTTP Errors",
        description=(
            "Raise `httpx2.HTTPStatusError` for a 4xx or 5xx reply. With `False`, "
            "`Session.create()` returns the text of such a reply as an ID, and "
            "`Session.destroy()` reports `True`. Turn it off only to read replies "
            "from `client` or `asynclient` yourself."
        ),
        exclude=True,
    )
    config: Configuration = Field(
        default_factory=Configuration,
        title="Configuration Object",
        description=(
            "Saved Authentication Records, Servers and selections. The default "
            "reads your configuration file."
        ),
    )

    _client: Client | None = PrivateAttr(default=None)
    _asynclient: AsyncClient | None = PrivateAttr(default=None)
    _refresh_lock: asyncio.Lock = PrivateAttr(default_factory=asyncio.Lock)
    _transport: BaseTransport | AsyncBaseTransport | None = PrivateAttr(default=None)

    def __init__(
        self,
        *,
        transport: BaseTransport | AsyncBaseTransport | None = None,
        **values: Any,
    ) -> None:
        """Check the settings, without contacting the Server.

        Args:
            transport: Your own ``httpx2`` transport for all requests, such as an
                ``httpx2.MockTransport`` in a test, or one connection pool for
                several clients. The client never closes it. It works with tokens
                only, and no environment variable can set it.
            **values: The fields in the table below.

        Raises:
            pydantic.ValidationError: A value is out of range, ``token`` or
                ``certificate`` comes without ``url``, ``certificate`` is not a
                certificate, or a value in your configuration file is wrong.
            FileNotFoundError: The ``certificate`` file does not exist.
            PermissionError: You may not read ``certificate``, or your configuration
                file.
            canfar.config.migration.ConfigResetRequiredError: Your configuration file
                is damaged, or comes from another version of CANFAR.
            ValueError: The client would use an X.509 certificate, which does not work
                with ``transport``. Pass a ``token`` instead.
        """
        # A constructor argument, not a field, so no settings source can supply it.
        super().__init__(**values)
        if transport is not None and self._uses_x509():
            msg = (
                "Injected transport cannot be used with X.509 client certificate "
                "authentication; Bearer tokens only."
            )
            raise ValueError(msg)
        self._transport = transport

    @property
    def transport(self) -> BaseTransport | AsyncBaseTransport | None:
        """The ``transport`` given to the constructor, or ``None``."""
        return self._transport

    @property
    def client(self) -> Client:
        """The ``httpx2.Client`` for synchronous requests, opened on first use.

        It adds the address of the Server, your credential and ``timeout``, so
        pass relative addresses such as ``"session"``. If the saved credential has
        expired and the client cannot renew it, the first request raises a
        [login error][login-errors].

        Raises:
            canfar.server.ServerSelectorError: No Server is selected.
            canfar.exceptions.context.AuthRequiredError: The saved certificate does
                not exist, or the client can no longer renew the saved token.
            canfar.exceptions.context.AuthContextError: The saved certificate is
                damaged, or you may not read it.
            TypeError: ``transport`` is not an ``httpx2.BaseTransport``.
        """
        if not self._client:
            self._client = Client(**self._client_options(asynchronous=False))
            log.debug("Synchronous HTTPX2 client created")
        return self._client

    @property
    def asynclient(self) -> AsyncClient:
        """The ``httpx2.AsyncClient`` for ``await``, opened on first use.

        It adds the address of the Server, your credential and ``timeout``, so
        pass relative addresses such as ``"session"``. If the saved credential has
        expired and the client cannot renew it, the first request raises a
        [login error][login-errors].

        Raises:
            canfar.server.ServerSelectorError: No Server is selected.
            canfar.exceptions.context.AuthRequiredError: The saved certificate does
                not exist, or the client can no longer renew the saved token.
            canfar.exceptions.context.AuthContextError: The saved certificate is
                damaged, or you may not read it.
            TypeError: ``transport`` is not an ``httpx2.AsyncBaseTransport``.
        """
        if not self._asynclient:
            self._asynclient = AsyncClient(**self._client_options(asynchronous=True))
            log.debug("Asynchronous HTTPX2 client created")
        return self._asynclient

    @property
    def uses_runtime_credentials(self) -> bool:
        """Whether ``token`` or ``certificate`` replaces the saved credential."""
        return _has_runtime_token(self.token) or self.certificate is not None

    @property
    def authentication_record(self) -> AuthenticationCredential | None:
        """The saved Authentication Record that this client selects, or ``None``.

        It is ``None`` when the Identity Provider has no record, or when the record
        names no certificate file. ``token`` and ``certificate`` do not change it.
        """
        idp = self.authentication_idp
        if idp is None:
            idp = self.config.active.authentication
        credential = self.config.authentication.get(idp)
        if isinstance(credential, X509Credential) and credential.path is None:
            return None
        return credential

    @model_validator(mode="after")
    def _validate(self) -> Self:
        """Check the settings, and drop ``certificate`` when there is a token."""
        if _has_runtime_token(self.token) and self.certificate is not None:
            log.warning("Both runtime token and certificate values provided.")
            log.warning("Runtime token takes precedence over certificate.")
            log.warning("Certificate will be ignored in favor of the token.")
            self.certificate = None

        if self.uses_runtime_credentials and not self.url:
            msg = "Server URL must be provided when using runtime credentials."
            raise ValueError(msg)

        if self.certificate is not None:
            info = x509.inspect(self.certificate)
            until = datetime.fromtimestamp(info["expiry"], tz=UTC).isoformat()
            log.debug("%s valid till %s", self.certificate, until)
        return self

    def _uses_x509(self) -> bool:
        """Return whether requests would use an X.509 certificate."""
        return self.certificate is not None or (
            not _has_runtime_token(self.token)
            and isinstance(self.authentication_record, X509Credential)
        )

    def _client_options(self, *, asynchronous: bool) -> dict[str, Any]:
        """Return the keyword arguments for the sync or async HTTPX2 client."""
        credential = self._resolved_authentication_record()
        options: dict[str, Any] = {
            # Queued bulk requests wait for a connection without timing out locally.
            "timeout": Timeout(self.timeout, pool=None)
            if asynchronous
            else Timeout(self.timeout),
            "event_hooks": self._event_hooks(asynchronous, credential),
            "base_url": self._get_base_url(),
            "headers": self._http_headers(credential),
        }
        if self.transport is not None:
            options["transport"] = self._unclosable_transport(asynchronous)
        elif asynchronous:
            options["limits"] = Limits(
                max_connections=self.concurrency,
                max_keepalive_connections=self.concurrency // 4,
            )
        if _has_runtime_token(self.token):
            return options
        if self.certificate is not None:
            log.debug("Creating runtime SSL context with: %s", self.certificate)
            options["verify"] = self._get_ssl_context(self.certificate)
        elif isinstance(credential, X509Credential):
            options["verify"] = self._saved_ssl_context(credential)
        return options

    def _resolved_authentication_record(self) -> AuthenticationCredential | None:
        """Return the saved record in use. Raise for a token that it cannot renew."""
        if self.uses_runtime_credentials:
            return None
        credential = self.authentication_record
        if (
            isinstance(credential, OIDCCredential)
            and not credential.access_usable
            and not credential.valid
        ):
            raise AuthRequiredError(
                credential.idp,
                "OIDC Authentication Record cannot refresh tokens.",
            )
        return credential

    async def _refresh_oidc(self) -> OIDCCredential | None:
        """Return the saved OIDC record, and refresh it if its token has expired.

        Only one request at a time runs this, so concurrent requests share one
        refresh.
        """
        async with self._refresh_lock:
            credential, parameters = auth._refresh(self)  # noqa: SLF001
            if credential is None or parameters is None:
                return credential
            with auth._refresh_errors(credential):  # noqa: SLF001
                refreshed = await oidc.refresh(*parameters)
                return oidc._persist(  # noqa: SLF001
                    self.config, credential, refreshed
                )

    @classmethod
    def build(
        cls,
        *,
        config: Configuration,
        authentication_idp: str,
        url: Any,
        token: Any = None,
        certificate: Any = None,
        **extra: Any,
    ) -> Self:
        """Create a client for one Identity Provider and one Server.

        If you do not pass ``token`` and ``certificate``, the client still reads
        ``CANFAR_TOKEN`` and ``CANFAR_CERTIFICATE``.

        Args:
            config: Saved Authentication Records and Servers.
            authentication_idp: Identity Provider whose saved record the client uses.
            url: Address of the Server with its API version.
            token: Bearer token to use instead of the saved record.
            certificate: PEM file to use instead of the saved record.
            **extra: Other fields of the client.

        Returns:
            A client of the class that you call this on.

        Raises:
            pydantic.ValidationError: The constructor refuses a value.
        """
        supplied = {"token": token, "certificate": certificate}
        return cls(
            config=config,
            authentication_idp=authentication_idp,
            url=url,
            **{key: value for key, value in supplied.items() if value is not None},
            **extra,
        )

    async def _materialize_credentials(self) -> RuntimeCredential:
        """Return a token or a certificate path that is ready to use."""
        if _has_runtime_token(self.token):
            assert self.token is not None
            return RuntimeCredential(token=self.token.get_secret_value())
        if self.certificate is not None:
            return RuntimeCredential(certificate=x509.valid(self.certificate))

        credential = self.authentication_record
        if isinstance(credential, X509Credential):
            assert credential.path is not None
            certificate = x509.inspect(credential.path)["path"]
            return RuntimeCredential(certificate=str(certificate))
        credential = await self._refresh_oidc()
        if credential is None or credential.token.access is None:
            msg = "No saved credential to materialize."
            raise ValueError(msg)
        return RuntimeCredential(token=credential.token.access.get_secret_value())

    def _get_base_url(self) -> URL:
        """Return ``url``, or else the address and version of the active Server."""
        if self.url:
            return URL(str(self.url))
        name = self.config.active.server
        server = self.config.servers.get(name) if name is not None else None
        hint = "Run `canfar server ls`, then `canfar server use NAME`."
        if server is None:
            msg = (
                "Server not found for Authentication Record: "
                f"{self.config.active.authentication}"
            )
            raise ServerSelectorError(msg, hint=hint)
        if server.url is None:
            msg = f"Active server has no URL configured: {server}"
            raise ServerSelectorError(msg, hint=hint)
        return URL(f"{server.url}/{server.version}")

    def _unclosable_transport(
        self, asynchronous: bool
    ) -> BaseTransport | AsyncBaseTransport:
        """Wrap ``transport`` after checking that it fits the client."""
        if asynchronous and isinstance(self.transport, AsyncBaseTransport):
            return _UnclosableAsyncTransport(self.transport)
        if not asynchronous and isinstance(self.transport, BaseTransport):
            return _UnclosableTransport(self.transport)
        needs = (
            "Async client requires an AsyncBaseTransport"
            if asynchronous
            else "Sync client requires a BaseTransport"
        )
        msg = f"{needs}; got {type(self.transport).__name__}"
        raise TypeError(msg)

    def _saved_ssl_context(self, credential: X509Credential) -> ssl.SSLContext:
        """Load a saved certificate, or raise an error that names its IDP."""
        assert credential.path is not None
        try:
            x509.valid(credential.path)
            return self._get_ssl_context(credential.path)
        except FileNotFoundError as err:
            reason = "X.509 certificate has not been issued."
            raise AuthRequiredError(credential.idp, reason) from err
        except (OSError, ValueError) as err:
            reason = "X.509 certificate cannot be used."
            raise AuthContextError(credential.idp, reason) from err

    def _event_hooks(
        self, asynchronous: bool, credential: AuthenticationCredential | None
    ) -> dict[str, list[Any]]:
        """Return the hooks for token refresh, expiry, logging and HTTP errors."""
        request: list[Any] = []
        if isinstance(credential, OIDCCredential):
            request.append(auth.arefresh(self) if asynchronous else auth.refresh(self))
        if credential is not None:
            request.append(expiry.acheck(self) if asynchronous else expiry.check(self))
        request.append(debug.arequest if asynchronous else debug.request)
        response: list[Any] = [debug.aresponse if asynchronous else debug.response]
        if self.raise_http_errors:
            response.append(errors.acatch if asynchronous else errors.catch)
        return {"request": request, "response": response}

    def _get_ssl_context(self, source: Path) -> ssl.SSLContext:
        """Return a context for TLS 1.2 or later with the certificate at ``source``."""
        ctx = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.load_cert_chain(certfile=source.as_posix())
        return ctx

    def _http_headers(
        self, credential: AuthenticationCredential | None
    ) -> dict[str, str]:
        """Return the headers of every request, with the credential in use."""
        headers: dict[str, str] = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
            "Date": formatdate(usegmt=True),
            "User-Agent": f"python-canfar/{__version__}",
        }
        token = self.token if _has_runtime_token(self.token) else None
        if token is not None:
            mode = "RUNTIME-TOKEN"
        elif self.certificate is not None:
            mode = "RUNTIME-X509"
        elif isinstance(credential, OIDCCredential):
            mode, token = "OIDC", credential.token.access
        elif isinstance(credential, X509Credential):
            mode = "X509"
        else:
            return headers
        if token is not None:
            headers["Authorization"] = f"Bearer {token.get_secret_value()}"
        headers["X-Skaha-Authentication-Type"] = mode
        return headers

    def __enter__(self) -> Self:
        """Return this client."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Close ``client``."""
        self._close()

    def _close(self) -> None:
        """Close ``client`` if it is open."""
        client, self._client = self._client, None
        if client is not None:
            client.close()

    async def __aenter__(self) -> Self:
        """Return this client."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Close ``asynclient``."""
        await self._aclose()

    async def _aclose(self) -> None:
        """Close ``asynclient`` if it is open."""
        client, self._asynclient = self._asynclient, None
        if client is not None:
            await client.aclose()
