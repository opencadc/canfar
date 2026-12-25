"""HTTPX2 hooks that reject a request when the saved credential has expired."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from canfar.auth import x509
from canfar.exceptions.context import AuthExpiredError

log = logging.getLogger(__name__)

if TYPE_CHECKING:
    from httpx2 import Request

    from canfar.client import HTTPClient


def check(client: HTTPClient, _request: Request) -> None:
    """Reject a request when the saved Authentication Record has expired.

    Raises:
        AuthExpiredError: The record has expired, or this cannot load its X.509
            certificate.
    """
    if client.uses_runtime_credentials:
        log.debug(
            "Skipping saved Authentication Record expiry check; "
            "runtime credentials are active."
        )
        return

    credential = client.authentication_record
    if credential is None:
        return

    try:
        expired = credential.expired
    except x509.CertificateError as err:
        reason = "X.509 certificate expired." if err.expired_at else str(err)
        raise AuthExpiredError(context=credential.idp, reason=reason) from err

    if expired:
        reason = (
            "X.509 certificate expired."
            if credential.mode == "x509"
            else "OIDC access token expired."
        )
        raise AuthExpiredError(context=credential.idp, reason=reason)


async def acheck(client: HTTPClient, request: Request) -> None:
    """Run the expiry check as an httpx2 async event hook."""
    check(client, request)
