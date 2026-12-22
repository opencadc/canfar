"""Replies of the CANFAR Science Platform and its Identity Providers for tests."""

from __future__ import annotations

API = "https://example.test/skaha/v1"
REGISTRY_URL = "https://cadc-west-01.canfar.net/reg/resource-caps"
SRC_REGISTRY_URL = "https://spsrc27.iaa.csic.es/reg/resource-caps"
ISSUER = "https://ska-iam.stfc.ac.uk"

VOSPACE = """
    <capabilities xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
      <capability standardID="ivo://ivoa.net/std/VOSpace/v2.0#nodes">
        <interface xsi:type="ParamHTTP" role="std">
          <accessURL use="base">https://storage.example/arc/nodes</accessURL>
        </interface>
      </capability>
    </capabilities>
"""

CHALLENGE = {
    "verification_uri": f"{ISSUER}/approve",
    "verification_uri_complete": f"{ISSUER}/approve?code=ABC123",
    "user_code": "ABC123",
    "expires_in": 60,
    "interval": 5,
    "device_code": "secret-device-code",
}
DEVICE_LOGIN = {
    f"{ISSUER}/.well-known/openid-configuration": {
        "issuer": f"{ISSUER}/",
        "device_authorization_endpoint": f"{ISSUER}/device",
        "registration_endpoint": f"{ISSUER}/register",
        "token_endpoint": f"{ISSUER}/token",
        "userinfo_endpoint": f"{ISSUER}/userinfo",
    },
    f"{ISSUER}/register": {"client_id": "client-id", "client_secret": "client-secret"},
    f"{ISSUER}/device": CHALLENGE,
    f"{ISSUER}/token": {
        "access_token": "access-token",
        "refresh_token": "refresh-token",
        "token_type": "Bearer",
        "scope": "openid profile",
        "expires_in": 3600,
    },
    f"{ISSUER}/userinfo": {"preferred_username": "astronomer"},
}
"""Replies to one approved SRCNet device login, in the order they are requested."""


def capabilities(url: str, *modes: str, version: str = "v1") -> str:
    """Return a VOSI document for one session API and its security methods."""
    methods = "".join(
        f'<securityMethod standardID="ivo://ivoa.net/sso#{mode}" />' for mode in modes
    )
    major = version[1:].split(".", maxsplit=1)[0]
    standard = f"http://www.opencadc.org/std/platform#session-{major}"
    return (
        f'<capabilities><capability standardID="{standard}"><interface>'
        f'<accessURL use="base">{url}/{version}</accessURL>{methods}'
        "</interface></capability></capabilities>"
    )


def platform(registry: str, *hosts: str) -> dict[str, object]:
    """Reply as one registry and the complete Servers that it lists."""
    leaf, mode = (
        ("arc", "tls-with-certificate")
        if registry == REGISTRY_URL
        else ("cavern", "token")
    )
    records, replies = [], {}
    for host in hosts:
        url, storage = f"https://{host}/skaha", f"https://{host}/{leaf}"
        records += [
            f"ivo://{host}/skaha = {url}/capabilities",
            f"ivo://{host}/{leaf} = {storage}/capabilities",
        ]
        replies |= {
            url: 200,
            f"{url}/capabilities": capabilities(url, mode),
            f"{url}/v1/context": {"maxInteractiveSessions": 3},
            f"{storage}/capabilities": VOSPACE,
        }
    return {registry: "\n".join(records), **replies}
