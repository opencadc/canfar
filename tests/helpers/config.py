"""Test helpers for configuration fixtures."""

from __future__ import annotations

import datetime as dt
from typing import TYPE_CHECKING

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

from canfar.models.active import ActiveConfig
from canfar.models.auth import (
    Client,
    Endpoint,
    Expiry,
    OIDCCredential,
    Token,
    X509Credential,
)
from canfar.models.config import Configuration
from canfar.models.http import Server

if TYPE_CHECKING:
    from pathlib import Path

    from canfar.models.auth import AuthenticationCredential


def generate_cert(
    path: Path,
    valid_for_days: int = 1,
    not_before_days: int = 0,
    *,
    expired: bool = False,
) -> Path:
    """Write a self-signed certificate and its private key to ``path``."""
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "test.example.com")])
    start = dt.datetime.now(dt.UTC) + dt.timedelta(
        days=-30 if expired else not_before_days
    )
    certificate = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(start)
        .not_valid_after(start + dt.timedelta(days=valid_for_days))
        .sign(key, hashes.SHA256())
    )
    private = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    path.write_bytes(private + certificate.public_bytes(serialization.Encoding.PEM))
    return path


def save_active_server(name: str, resources: dict[str, object] | None) -> None:
    """Save one CADC Server with these limits, and select it."""
    server = {"url": f"https://{name}.example/skaha", "version": "v1", "idp": "cadc"}
    editor = Configuration().editor
    editor.set(f"servers.{name}", {**server, "resources": resources})
    editor.set("active.server", name)
    editor.save()


def oidc_credential(
    idp: str = "test",
    *,
    discovery: str | None = "https://oidc.example.com/.well-known/openid-configuration",
    identity: str = "test-client",
    secret: str = "test-secret",  # noqa: S107
    secret_expires_at: int | None = None,
    access: str | None = "access-token",
    refresh: str | None = "refresh-token",
    access_expiry: float | None = 9_999_999_999.0,
    refresh_expiry: float | None = 9_999_999_999.0,
    **token: str | None,
) -> OIDCCredential:
    """Build a complete OIDC credential for tests."""
    return OIDCCredential(
        idp=idp,
        endpoints=Endpoint(discovery=discovery, token="https://oidc.example.com/token"),
        client=Client(
            identity=identity, secret=secret, secret_expires_at=secret_expires_at
        ),
        token=Token(access=access, refresh=refresh, **token),
        expiry=Expiry(access=access_expiry, refresh=refresh_expiry),
    )


def x509_credential(
    idp: str = "test",
    *,
    path: Path | None = None,
    expiry: float = 9_999_999_999.0,
) -> X509Credential:
    """Build an X.509 credential for tests."""
    return X509Credential(idp=idp, path=path, expiry=expiry)


def server_at(name: str, /, **updates: object) -> Server:
    """Build a CADC Server at a host that is named after it."""
    place = f"{name}.example/skaha"
    values = {"name": name, "uri": f"ivo://{place}", "url": f"https://{place}"}
    known = {"idp": "cadc", "version": "v1", "auths": ["x509"]}
    return Server(**{**known, **values, **updates})


def _selected(
    credential: AuthenticationCredential, name: str, url: str
) -> Configuration:
    """Build a Configuration that selects this credential and one Server."""
    idp, uri = credential.idp, "ivo://test/skaha"
    return Configuration(
        active=ActiveConfig(authentication=idp, server=name),
        authentication={idp: credential},
        servers={name: Server(idp=idp, name=name, uri=uri, url=url, version="v1")},
    )


def oidc_config(
    *, server_url: str = "https://oidc.example.com", **credential: object
) -> Configuration:
    """Build a Configuration with an OIDC credential and its Server."""
    return _selected(oidc_credential(**credential), "TestOIDC", server_url)


def x509_config(
    *, server_url: str = "https://x509.example.com", **credential: object
) -> Configuration:
    """Build a Configuration with an X.509 credential and its Server."""
    return _selected(x509_credential(**credential), "TestX509", server_url)
