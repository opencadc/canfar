"""Inspect the PEM file of an X.509 certificate, without an HTTP library."""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from cryptography import x509

from canfar import CERT_PATH

if TYPE_CHECKING:
    from pathlib import Path

log = logging.getLogger(__name__)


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
