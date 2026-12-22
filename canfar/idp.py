"""The built-in Identity Providers of CANFAR."""

from __future__ import annotations

from typing import Literal

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field

AuthMode = Literal["x509", "oidc"]
"""Way to log in, with a certificate or in the browser."""


class IdpInfo(BaseModel):
    """Details of a built-in Identity Provider."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str = Field(description="Key of the Identity Provider, such as `cadc`.")
    name: str = Field(description="Full name of the Identity Provider.")
    auth_mode: AuthMode = Field(description="Way to log in.")
    registry_url: AnyHttpUrl = Field(
        description="Address of the IVOA registry that lists its Servers."
    )
    registry_name: str | None = Field(
        default=None, description="Name of that registry."
    )
    leaf: str | None = Field(
        default=None,
        description="Last part of the IVOA URI of its VOSpace Services, such as `arc`.",
    )
    dev_registries: dict[str, str] = Field(
        default_factory=dict,
        description="Names of its development registries, by address.",
    )
    oidc_discovery_url: AnyHttpUrl | None = Field(
        default=None, description="Address of its OIDC metadata."
    )
    oidc_issuer: AnyHttpUrl | None = Field(
        default=None, description="Issuer that the OIDC metadata must name."
    )


_BUILTIN_IDPS: dict[str, IdpInfo] = {
    "cadc": IdpInfo(
        key="cadc",
        name="Canadian Astronomy Data Centre",
        auth_mode="x509",
        registry_name="CADC",
        leaf="arc",
        registry_url=AnyHttpUrl("https://cadc-west-01.canfar.net/reg/resource-caps"),
        dev_registries={
            "https://rc-ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/reg/resource-caps": (
                "CADC@keel-dev"
            ),
        },
    ),
    "srcnet": IdpInfo(
        key="srcnet",
        name="SKA Regional Centre Network",
        auth_mode="oidc",
        registry_name="SRCNet",
        leaf="cavern",
        registry_url=AnyHttpUrl("https://spsrc27.iaa.csic.es/reg/resource-caps"),
        oidc_discovery_url=AnyHttpUrl(
            "https://ska-iam.stfc.ac.uk/.well-known/openid-configuration"
        ),
        oidc_issuer=AnyHttpUrl("https://ska-iam.stfc.ac.uk/"),
    ),
}


def list_idps() -> list[IdpInfo]:
    """Return the details of all built-in Identity Providers."""
    return list(_BUILTIN_IDPS.values())


def get_idp(key: str) -> IdpInfo:
    """Return the details of an Identity Provider, or raise ``KeyError``."""
    try:
        return _BUILTIN_IDPS[key]
    except KeyError as exc:
        message = f"Unknown IDP: {key}"
        raise KeyError(message) from exc


def registry_sources(key: str, *, include_dev: bool = False) -> dict[str, str]:
    """Return the names of the registries of an IDP, by address."""
    idp = get_idp(key)
    sources = {str(idp.registry_url): idp.registry_name or idp.name}
    if include_dev:
        sources.update(idp.dev_registries)
    return sources
