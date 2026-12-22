"""Get proxy certificates from the CADC credential service, and inspect PEM files."""

from __future__ import annotations

import getpass
import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

from cryptography import x509
from defusedxml import ElementTree

from canfar import CERT_PATH, __version__
from canfar.idp import get_idp

if TYPE_CHECKING:
    import httpx2

    from canfar.models.auth import X509Credential

log = logging.getLogger(__name__)

_CREDENTIAL_SERVICE = "ivo://cadc.nrc.ca/cred"
_CDP_PROXY = "ivo://ivoa.net/std/CDP#proxy-1.0"
_BASIC_AA = "ivo://ivoa.net/sso#BasicAA"
_DAYS_VALID = 30
_CDP_TIMEOUT = 30


class CertificateError(ValueError):
    """An X.509 certificate is expired, not yet valid, or unreadable."""

    def __init__(
        self,
        message: str,
        *,
        expired_at: datetime | None = None,
    ) -> None:
        """Store the message, and when the certificate expired."""
        super().__init__(message)
        self.expired_at = expired_at


def assert_valid_dates(
    destination: Path, valid_from: datetime, valid_until: datetime
) -> None:
    """Raise ``CertificateError`` for an expired or not yet valid certificate."""
    now_utc = datetime.now(UTC)
    if valid_from > now_utc:
        msg = (
            f"Certificate {destination} valid from {valid_from.isoformat()} "
            f"until {valid_until.isoformat()}; current time {now_utc.isoformat()}."
        )
        raise CertificateError(msg)

    if valid_until <= now_utc:
        msg = (
            f"Certificate {destination} expired on {valid_until.isoformat()}; "
            f"current time {now_utc.isoformat()}."
        )
        raise CertificateError(msg, expired_at=valid_until)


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

    import httpx2  # noqa: PLC0415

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


def inspect(path: Path = CERT_PATH) -> dict[str, Any]:
    """Return the ``path`` and ``expiry`` of a certificate that you can use now.

    Raises:
        FileNotFoundError: The file does not exist.
        PermissionError: You may not read the file.
        ValueError: The certificate has expired, is not yet valid, or is unreadable.
    """
    return {"path": valid(path), "expiry": expiry(path)}


def valid(path: Path = CERT_PATH) -> str:
    """Return the absolute path of a certificate file that exists and is readable.

    Raises:
        FileNotFoundError: The file does not exist.
        PermissionError: You may not read the file.
        ValueError: The path is not a file.
    """
    try:
        destination = path.resolve(strict=True)
    except FileNotFoundError as err:
        msg = f"{path.as_posix()} does not exist."
        raise FileNotFoundError(msg) from err

    if not destination.is_file():
        msg = f"{destination} is not a file."
        raise ValueError(msg)

    try:
        with destination.open("rb"):
            pass
    except PermissionError as err:
        msg = f"{destination} is not readable."
        raise PermissionError(msg) from err

    return destination.absolute().as_posix()


def expiry(path: Path = CERT_PATH) -> float:
    """Return when the certificate expires, in seconds since 1970, or 0 without a file.

    Raises:
        ValueError: The certificate has expired, is not yet valid, or is unreadable.
    """
    try:
        destination = path.resolve(strict=True)
        cert = x509.load_pem_x509_certificate(destination.read_bytes())
        assert_valid_dates(
            destination, cert.not_valid_before_utc, cert.not_valid_after_utc
        )
        return cert.not_valid_after_utc.timestamp()
    except FileNotFoundError as err:
        log.debug("x509 cert not found: %s", err)
        return 0.0
    except CertificateError:
        raise
    except Exception as err:
        msg = f"Unable to load PEM file at {path.as_posix()}. {err}"
        raise CertificateError(msg) from err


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
