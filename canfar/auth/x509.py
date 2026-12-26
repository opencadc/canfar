"""Get proxy certificates from the CADC credential service, and inspect PEM files."""

from __future__ import annotations

import getpass
from pathlib import Path
from typing import TYPE_CHECKING, Any

import httpx2
from defusedxml import ElementTree

from canfar import __version__
from canfar.auth.certificate import (
    CertificateError,
    assert_valid_dates,
    expiry,
    inspect,
    valid,
)
from canfar.idp import get_idp

if TYPE_CHECKING:
    from canfar.models.auth import X509Credential

__all__ = [
    "CertificateError",
    "assert_valid_dates",
    "authenticate_credential",
    "expiry",
    "gather",
    "inspect",
    "valid",
]

_CREDENTIAL_SERVICE = "ivo://cadc.nrc.ca/cred"
_CDP_PROXY = "ivo://ivoa.net/std/CDP#proxy-1.0"
_BASIC_AA = "ivo://ivoa.net/sso#BasicAA"
_DAYS_VALID = 30
_CDP_TIMEOUT = 30


def gather(
    username: str | None = None,
    cert_path: Path | None = None,
) -> dict[str, Any]:
    """Ask for the CADC password, and save a new proxy certificate.

    The CADC credential service issues a certificate for 30 days through the Credential
    Delegation Protocol (CDP) of the IVOA, as ``cadc-get-cert`` does. Without
    ``username``, this asks for it. ``cert_path`` defaults to ``~/.ssl/cadcproxy.pem``.
    The result holds the ``path`` and the ``expiry`` of the certificate.

    Raises:
        ValueError: The password is empty, or this could not fetch or save a
            certificate.
    """
    if not username:
        username = input("Username: ")
    if cert_path is None:
        cert_path = Path.home() / ".ssl" / "cadcproxy.pem"

    password = getpass.getpass("Password: ")
    if not password:
        msg = "Failed to obtain X509 certificate: Password cannot be empty"
        raise ValueError(msg)
    try:
        with httpx2.Client(
            headers={"User-Agent": f"python-canfar/{__version__}"},
            timeout=_CDP_TIMEOUT,
        ) as client:
            response = client.get(
                _certificate_url(client),
                params={"daysValid": _DAYS_VALID},
                auth=(username, password),
            )
            response.raise_for_status()
        cert_path.parent.mkdir(parents=True, exist_ok=True)
        cert_path.touch(0o600)
        cert_path.chmod(0o600)
        cert_path.write_text(response.text)
        return inspect(cert_path)
    except Exception as e:
        msg = f"Failed to obtain X509 certificate: {e}"
        raise ValueError(msg) from e


def _certificate_url(client: httpx2.Client) -> str:
    """Return the address where the CADC service issues certificates for a password."""
    response = client.get(str(get_idp("cadc").registry_url))
    response.raise_for_status()
    for line in response.text.splitlines():
        uri, _, url = line.partition("=")
        if uri.strip() == _CREDENTIAL_SERVICE:
            break
    else:
        msg = f"The CADC registry does not list {_CREDENTIAL_SERVICE}."
        raise ValueError(msg)

    response = client.get(url.strip())
    response.raise_for_status()
    for capability in ElementTree.fromstring(response.text).findall(".//{*}capability"):
        if capability.get("standardID") != _CDP_PROXY:
            continue
        for interface in capability.findall("{*}interface"):
            methods = {
                sm.get("standardID") for sm in interface.findall("{*}securityMethod")
            }
            access = interface.findtext("{*}accessURL")
            if _BASIC_AA in methods and access:
                return access.strip()
    msg = f"{_CREDENTIAL_SERVICE} offers no password login for certificates."
    raise ValueError(msg)


def authenticate_credential(credential: X509Credential) -> X509Credential:
    """Get a new certificate, and store its path and expiry in the record."""
    try:
        data = gather()
        candidate = type(credential)(
            idp=credential.idp, path=data["path"], expiry=data["expiry"]
        )
        credential.path, credential.expiry = candidate.path, candidate.expiry
    except Exception as err:
        msg = f"Failed to authenticate with X509 certificate: {err}"
        raise ValueError(msg) from err

    return credential
