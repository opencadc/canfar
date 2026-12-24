"""Authentication Records, and the values that they hold."""

from __future__ import annotations

import logging
import math
import time
from pathlib import Path  # noqa: TC003
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr

from canfar.auth import certificate
from canfar.idp import AuthMode

log = logging.getLogger(__name__)


def _secret_present(value: SecretStr | None) -> bool:
    """Return whether ``value`` holds a non-empty text."""
    return value is not None and bool(value.get_secret_value())


class Authentication(BaseModel):
    """Summary of an Authentication Record, without its token or certificate."""

    model_config = ConfigDict(extra="forbid")

    idp: str = Field(description="Identity Provider, such as `cadc`.")
    name: str = Field(description="Full name of the Identity Provider.")
    mode: AuthMode = Field(
        description="`x509` for a certificate, `oidc` for a login in the browser."
    )
    expiry: float | None = Field(
        default=None,
        description=(
            "When the certificate or the access token expires, in seconds since 1970. "
            "`None` when it is unknown. The client renews access tokens for you."
        ),
    )
    active: bool = Field(description="Whether new clients use this record.")
    server: str | None = Field(
        default=None,
        description="Server Name of the active Server, if this record is active.",
    )


class Endpoint(BaseModel):
    """Addresses of an Identity Provider that uses OpenID Connect (OIDC)."""

    discovery: str | None = Field(
        None, description="Address that lists the other addresses."
    )
    device: str | None = Field(
        None, description="Address that starts a login in the browser."
    )
    registration: str | None = Field(
        None, description="Address that registers this client."
    )
    token: str | None = Field(
        None, description="Address that issues and renews tokens."
    )


class Client(BaseModel):
    """This client, as the Identity Provider registered it."""

    identity: str | None = Field(None, description="Client ID.")
    secret: SecretStr | None = Field(None, description="Client secret.")
    secret_expires_at: int | None = Field(
        default=None,
        ge=0,
        strict=True,
        description=(
            "When the secret expires, in seconds since 1970. `0` means never, and "
            "`None` means that it is unknown."
        ),
    )

    @property
    def secret_expired(self) -> bool:
        """Whether the secret is known to have expired."""
        expiry = self.secret_expires_at
        return expiry is not None and expiry != 0 and expiry <= time.time()


class Token(BaseModel):
    """The tokens of a login in the browser."""

    access: SecretStr | None = Field(
        None, description="Token that the client sends with requests."
    )
    refresh: SecretStr | None = Field(
        None, description="Token that gets a new access token."
    )
    token_type: str | None = Field(None, description="Type, such as `Bearer`.")
    scope: str | None = Field(None, description="What the token gives access to.")


class Expiry(BaseModel):
    """When the tokens expire, in seconds since 1970."""

    access: float | None = Field(None, description="Expiry of the access token.")
    refresh: float | None = Field(None, description="Expiry of the refresh token.")


class DeviceAuthorization(BaseModel):
    """A login that waits for your approval in the browser."""

    verification_uri: str = Field(description="Address where you enter the code.")
    verification_uri_complete: str | None = Field(
        None, description="Address that contains the code already."
    )
    user_code: SecretStr = Field(description="Code that you enter.")
    expires_in: int = Field(description="Seconds until the code expires.")
    interval: int = Field(
        5, description="Seconds between two checks for your approval."
    )
    device_code: SecretStr = Field(description="Secret that gets the tokens.")


class RuntimeCredential(BaseModel):
    """A credential that is ready for a request. Only one of the fields is set."""

    model_config = ConfigDict(frozen=True)

    token: str | None = Field(None, description="Bearer token, not masked.")
    certificate: str | None = Field(None, description="Path of a valid certificate.")


class X509Credential(BaseModel):
    """Authentication Record with an X.509 certificate."""

    idp: str = Field(description="Identity Provider, such as `cadc`.")
    mode: Literal["x509"] = Field("x509", description="Always `x509`.")
    path: Path | None = Field(
        None,
        title="x509 Certificate",
        description="PEM file with the certificate and its key.",
    )
    expiry: float = Field(
        0.0,
        title="x509 Expiry Time",
        description=(
            "When the certificate expires, in seconds since 1970. `0` means that "
            "nothing has read the file yet."
        ),
    )

    @property
    def expired(self) -> bool:
        """Whether the certificate has expired. This may read the file."""
        if self.path is None:
            return True
        if math.isclose(self.expiry, 0.0, abs_tol=1e-9):
            self.expiry = certificate.expiry(self.path)
            log.debug("computed expiry from cert: %s", self.expiry)
        return self.expiry <= time.time()


class OIDCCredential(BaseModel):
    """Authentication Record of a login in the browser."""

    idp: str = Field(description="Identity Provider, such as `srcnet`.")
    mode: Literal["oidc"] = Field("oidc", description="Always `oidc`.")
    endpoints: Endpoint = Field(
        default_factory=Endpoint, description="Addresses of the Identity Provider."
    )
    client: Client = Field(
        default_factory=Client,
        description="This client, as the Identity Provider registered it.",
    )
    token: Token = Field(default_factory=Token, description="The tokens.")
    expiry: Expiry = Field(
        default_factory=Expiry, description="When the tokens expire."
    )

    @property
    def valid(self) -> bool:
        """Whether the record holds everything that renews the access token."""
        if not (
            self.endpoints.discovery
            and self.endpoints.token
            and self.client.identity
            and _secret_present(self.client.secret)
            and _secret_present(self.token.refresh)
        ):
            log.warning("Missing required OIDC configuration.")
            return False
        return True

    @property
    def expired(self) -> bool:
        """Whether the access token has expired, or its expiry is unknown."""
        if self.expiry.access is None:
            log.warning("OIDC access token expiry is not set.")
            return True
        return self.expiry.access <= time.time()

    @property
    def access_usable(self) -> bool:
        """Whether the access token works without a refresh."""
        return _secret_present(self.token.access) and not self.expired

    @property
    def refreshable(self) -> bool:
        """Whether the client can still renew the access token."""
        refresh_expiry = self.expiry.refresh
        return (
            self.valid
            and not self.client.secret_expired
            and (refresh_expiry is None or refresh_expiry > time.time())
        )


AuthenticationCredential = Annotated[
    OIDCCredential | X509Credential, Field(discriminator="mode")
]
"""An Authentication Record of either kind. ``mode`` tells which."""

__all__ = [
    "AuthMode",
    "Authentication",
    "AuthenticationCredential",
    "Client",
    "DeviceAuthorization",
    "Endpoint",
    "Expiry",
    "OIDCCredential",
    "Token",
    "X509Credential",
]
