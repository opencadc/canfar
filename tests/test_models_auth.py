"""Tests for the credentials of an Authentication Record."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from canfar.models.auth import Client, Endpoint, Expiry, Token
from tests.helpers.config import oidc_credential, x509_credential


@pytest.fixture(autouse=True)
def _clock(monkeypatch):
    """Stop the clock at 1000 seconds."""
    monkeypatch.setattr("canfar.models.auth.time.time", lambda: 1_000.0)


@pytest.mark.parametrize("model", [Endpoint, Client, Token, Expiry])
def test_unset_fields_are_unknown(model):
    """Every field of an empty record is None, never a default."""
    assert set(model().model_dump().values()) == {None}


def test_secrets_are_masked_but_readable():
    """Printing a record shows no secret."""
    credential = oidc_credential(secret="hidden", access="hidden", refresh="hidden")

    assert "hidden" not in repr(credential)
    for secret in (
        credential.client.secret,
        credential.token.access,
        credential.token.refresh,
    ):
        assert secret.get_secret_value() == "hidden"


@pytest.mark.parametrize("expiry", [-1, True, 1.5, "not-a-timestamp"])
def test_client_rejects_invalid_secret_expiry(expiry):
    """The expiry is a whole number of seconds, zero or more."""
    with pytest.raises(ValidationError):
        Client.model_validate({"secret_expires_at": expiry})


@pytest.mark.parametrize(
    ("expiry", "access_expired", "refreshable"),
    [
        (None, True, True),
        (0.0, True, False),
        (1_000.0, True, False),
        (1_001.0, False, True),
    ],
)
def test_tokens_expire_at_their_deadline(expiry, access_expired, refreshable):
    """An unknown expiry counts as expired for access, but not for refresh."""
    assert oidc_credential(access_expiry=expiry).expired is access_expired
    assert oidc_credential(refresh_expiry=expiry).refreshable is refreshable


@pytest.mark.parametrize(
    ("expiry", "refreshable"),
    [(None, True), (0, True), (999, False), (1_000, False), (1_001, True)],
)
def test_expired_client_secret_only_stops_refresh(expiry, refreshable):
    """Zero means that the secret never expires."""
    credential = oidc_credential(secret_expires_at=expiry)

    assert (credential.refreshable, credential.access_usable) == (refreshable, True)


@pytest.mark.parametrize(("expiry", "expired"), [(1_000.0, True), (1_001.0, False)])
def test_certificate_expires_at_its_deadline(expiry, expired):
    """The deadline itself already counts as expired."""
    credential = x509_credential(path=Path("/unused/cert.pem"), expiry=expiry)

    assert credential.expired is expired
