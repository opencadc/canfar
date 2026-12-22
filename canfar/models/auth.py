"""CANFAR Authentication Configuration Module."""

from __future__ import annotations

import logging
import math
import time
from pathlib import Path  # noqa: TC003
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr

from canfar.auth import x509
from canfar.idp import AuthMode

log = logging.getLogger(__name__)


def _secret_present(value: SecretStr | None) -> bool:
    """Return whether a secret field holds a non-empty value."""
    return value is not None and bool(value.get_secret_value())


class Authentication(BaseModel):
    """CANFAR Authentication record."""

    model_config = ConfigDict(extra="forbid")

    idp: str = Field(description="Canonical Identity Provider key.")
    name: str = Field(description="Human-readable IDP name.")
    mode: AuthMode = Field(description="Authentication mode.")
    expiry: float | None = Field(
        default=None,
        description="Credential expiry as Unix timestamp when applicable.",
    )
    active: bool = Field(description="Whether this record is active.")
    server: str | None = Field(
        default=None,
        description="Selected server URI reference when available.",
    )


class Endpoint(BaseModel):
    """OIDC URL configuration."""

    discovery: str | None = Field(None, description="OIDC discovery URL")
    device: str | None = Field(None, description="OIDC device authorization URL")
    registration: str | None = Field(None, description="OIDC client registration URL")
    token: str | None = Field(None, description="OIDC token endpoint URL")


class Client(BaseModel):
    """OIDC client configuration."""

    identity: str | None = Field(None, description="OIDC client ID")
    secret: SecretStr | None = Field(None, description="OIDC client secret")
    secret_expires_at: int | None = Field(
        default=None,
        ge=0,
        strict=True,
        description="Secret expiry timestamp; zero means no expiry, None unknown.",
    )

    @property
    def secret_expired(self) -> bool:
        """Return whether the client secret has a known elapsed deadline."""
        expiry = self.secret_expires_at
        return expiry is not None and expiry != 0 and expiry <= time.time()


class Token(BaseModel):
    """OIDC token configuration."""

    access: SecretStr | None = Field(None, description="Access token")
    refresh: SecretStr | None = Field(None, description="Refresh token")
    token_type: str | None = Field(None, description="OAuth token type")
    scope: str | None = Field(None, description="OAuth scope string")


class Expiry(BaseModel):
    """OIDC token expiry times."""

    access: float | None = Field(None, description="Access token expiry in ctime")
    refresh: float | None = Field(None, description="Refresh token expiry in ctime")


class DeviceAuthorization(BaseModel):
    """OIDC device authorization challenge returned for user approval."""

    verification_uri: str = Field(
        description="Provider URL where the user enters their code."
    )
    verification_uri_complete: str | None = Field(
        None,
        description="Optional provider URL containing the user verification code.",
    )
    user_code: SecretStr = Field(description="Short-lived code displayed to the user.")
    expires_in: int = Field(description="Challenge lifetime in seconds.")
    interval: int = Field(5, description="Initial token polling interval in seconds.")
    device_code: SecretStr = Field(
        description="Secret device code sent to the token endpoint."
    )


class RuntimeCredential(BaseModel):
    """One materialized credential, ready to authenticate a request.

    Exactly one field is set: an Authentication Record resolves to either a
    bearer token or a validated X.509 certificate path, never both.

    Attributes:
        token: Bearer token value, when the record provides one.
        certificate: Validated X.509 certificate path, when the record is X.509.
    """

    model_config = ConfigDict(frozen=True)

    token: str | None = None
    certificate: str | None = None


class X509Credential(BaseModel):
    """X.509 authentication credential decoupled from server selection."""

    idp: str = Field(description="Canonical identity provider key.")
    mode: Literal["x509"] = "x509"
    path: Path | None = Field(
        None, title="x509 Certificate", description="Pathlike to PEM certificate"
    )
    expiry: float = Field(
        0.0, title="x509 Expiry Time", description="ctime of cert expiration"
    )

    @property
    def expired(self) -> bool:
        """Return whether this X.509 Authentication Record is expired.

        An unknown (zero) expiry is read from the certificate and kept.
        """
        if self.path is None:
            return True
        if math.isclose(self.expiry, 0.0, abs_tol=1e-9):
            self.expiry = x509.expiry(self.path)
            log.debug("computed expiry from cert: %s", self.expiry)
        return self.expiry <= time.time()


class OIDCCredential(BaseModel):
    """OIDC authentication credential decoupled from server selection."""

    idp: str = Field(description="Canonical identity provider key.")
    mode: Literal["oidc"] = "oidc"
    endpoints: Endpoint = Field(default_factory=Endpoint, description="OIDC Endpoints.")
    client: Client = Field(
        default_factory=Client, description="OIDC Client Credentials."
    )
    token: Token = Field(default_factory=Token, description="OIDC Tokens")
    expiry: Expiry = Field(default_factory=Expiry, description="OIDC Token Expiry.")

    @property
    def valid(self) -> bool:
        """Return whether this Authentication Record can refresh OIDC tokens."""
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
        """Return whether this OIDC Authentication Record's access token expired."""
        if self.expiry.access is None:
            log.warning("OIDC access token expiry is not set.")
            return True
        return self.expiry.access <= time.time()

    @property
    def access_usable(self) -> bool:
        """Return whether a nonempty access token has a future expiry."""
        return _secret_present(self.token.access) and not self.expired

    @property
    def refreshable(self) -> bool:
        """Return whether this record has usable, unexpired refresh credentials."""
        refresh_expiry = self.expiry.refresh
        return (
            self.valid
            and not self.client.secret_expired
            and (refresh_expiry is None or refresh_expiry > time.time())
        )


AuthenticationCredential = Annotated[
    OIDCCredential | X509Credential, Field(discriminator="mode")
]
"""Discriminated union of v1 authentication credentials without embedded server."""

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
