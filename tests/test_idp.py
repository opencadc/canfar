"""Tests for the built-in Identity Providers."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from canfar.idp import IdpInfo, get_idp, list_idps, registry_sources

CADC_REGISTRY = "https://cadc-west-01.canfar.net/reg/resource-caps"
KEEL_REGISTRY = "https://rc-ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/reg/resource-caps"


def test_builtin_identity_providers():
    """The names, registries, and issuers are fixed."""
    cadc, srcnet = get_idp("cadc"), get_idp("srcnet")

    assert list(list_idps()) == [cadc, srcnet]
    assert [(idp.key, idp.name, idp.auth_mode, idp.leaf) for idp in list_idps()] == [
        ("cadc", "Canadian Astronomy Data Centre", "x509", "arc"),
        ("srcnet", "SKA Regional Centre Network", "oidc", "cavern"),
    ]
    assert str(cadc.registry_url) == CADC_REGISTRY
    assert str(srcnet.registry_url) == "https://spsrc27.iaa.csic.es/reg/resource-caps"
    assert str(srcnet.oidc_issuer) == "https://ska-iam.stfc.ac.uk/"
    with pytest.raises(KeyError, match="unknown"):
        get_idp("unknown")


def test_development_registries_are_opt_in():
    """Only ``include_dev`` adds the development registry."""
    assert registry_sources("cadc") == {CADC_REGISTRY: "CADC"}
    assert registry_sources("cadc", include_dev=True) == {
        CADC_REGISTRY: "CADC",
        KEEL_REGISTRY: "CADC@keel-dev",
    }


def test_identity_provider_fields_are_fixed():
    """A record loads from its own dump and takes no extra fields."""
    record = get_idp("cadc").model_dump()

    assert IdpInfo(**record) == get_idp("cadc")
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        IdpInfo(**record, unexpected="value")
    required = ("key", "name", "auth_mode", "registry_url")
    minimal = IdpInfo(**{name: record[name] for name in required})
    assert minimal.registry_name is minimal.leaf is None
