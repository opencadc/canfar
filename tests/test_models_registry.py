"""Tests for Container Registry credentials and discovery records."""

from __future__ import annotations

from base64 import b64encode

import pytest
from pydantic import AnyHttpUrl, ValidationError

from canfar.models.registry import (
    IVOARegistry,
    RegistryCredential,
    Server,
    parse_host,
)
from canfar.utils import discover


def test_discovery_records_keep_their_required_fields():
    """Records need all their fields. The built-in lists keep known names."""
    assert ("CADC", "ivo://canfar.net/src/skaha") in discover.OMIT
    assert {"dev", "test", "staging"} <= set(discover.DEVELOPMENT_MARKERS)
    assert discover.NAMES["ivo://cadc.nrc.ca/skaha"] == "canfar"

    registry = IVOARegistry(name="CADC", content="")
    assert (registry.success, registry.error) == (True, None)
    record = {"registry": "CADC", "uri": "ivo://a.test/skaha", "url": "https://a.test"}
    server = Server(**record)
    assert server.status is server.name is None
    for model, fields in (
        (IVOARegistry, {"name": "", "content": ""}),
        (Server, record),
    ):
        for missing in fields:
            with pytest.raises(ValidationError, match="Field required"):
                model(**{name: fields[name] for name in fields if name != missing})


@pytest.mark.parametrize(
    ("value", "host"),
    [
        ("https://Registry.Example.com/", "registry.example.com"),
        ("http://localhost:5000", "localhost:5000"),
        (" harbor.local:5000 ", "harbor.local:5000"),
        (AnyHttpUrl("https://images.canfar.net"), "images.canfar.net"),
        *((invalid, None) for invalid in ("sftp://registry.com", "https://", "")),
        *((f"https://registry.com/{end}", None) for end in ("project", "?q", "#f")),
        ("https://user@registry.com", None),
    ],
)
def test_registry_urls_are_reduced_to_a_host(value, host):
    """Only a host and a port may stay. A path, a query or a user is an error."""
    if host:
        assert parse_host(value) == host
    else:
        with pytest.raises(ValueError, match="invalid container registry host"):
            parse_host(value)


def test_credential_header_is_base64():
    """The Science Platform expects ``username:secret`` in base64."""
    credential = RegistryCredential(username="user@domain.com", secret="p@ss:w0rd!")

    assert credential.header() == b64encode(b"user@domain.com:p@ss:w0rd!").decode()


@pytest.mark.parametrize("field", ["username", "secret"])
def test_credential_fields_hold_1_to_255_characters(field):
    """The model accepts both ends of the range, and rejects one step beyond."""
    pair = {"username": "user", "secret": "secret"}

    for length in (1, 255):
        RegistryCredential(**{**pair, field: "a" * length})
    for length in (0, 256):
        with pytest.raises(ValidationError, match=field):
            RegistryCredential(**{**pair, field: "a" * length})
