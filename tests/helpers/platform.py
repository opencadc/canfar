"""Replies of the CANFAR Science Platform and its Identity Providers for tests."""

from __future__ import annotations

from itertools import count
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import httpx2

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
"""Replies for one approved SRCNet login, in the order of the requests."""

PLATFORM = {
    "image": [{"id": "images.canfar.net/skaha/astroml:latest", "digest": "1"}],
    "context": {
        "cores": {"defaultRequest": 1, "defaultLimit": 16, "options": [1, 2, 16]},
        "memoryGB": {"defaultRequest": 4, "defaultLimit": 32, "options": [1, 2, 192]},
        "gpus": {"options": [1]},
        "maxInteractiveSessions": 5,
    },
    "availability": (
        '<availability xmlns="http://www.ivoa.net/xml/VOSIAvailability/v1.0">'
        "<available>true</available></availability>"
    ),
}
"""Replies of a Science Platform that do not depend on its Sessions."""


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


class Platform:
    """A Science Platform that keeps Sessions in memory, as an HTTP handler.

    A new Session is ``Pending`` when it is first read. After that it is ``Running``,
    or ``Completed`` if it is headless.
    """

    def __init__(self, *running: str) -> None:
        """Start with one running notebook for each ID."""
        self.sessions: dict[str, dict[str, Any]] = {}
        self.numbers = count(1)
        for each in running:
            self._launch(each, name=each, kind="notebook")["status"] = "Running"

    def _launch(self, each: str, *, name: str, kind: str) -> dict[str, Any]:
        self.sessions[each] = {
            "id": each,
            "userid": "astronomer",
            "runAsUID": "1",
            "runAsGID": "1",
            "supplementalGroups": [1],
            "image": "images.canfar.net/skaha/astroml:latest",
            "type": kind,
            "status": "Pending",
            "name": name,
            "startTime": "2026-12-21T17:04Z",
            "expiryTime": "2026-12-25T17:04Z",
            "connectURL": f"https://example.test/{name}",
        }
        return self.sessions[each]

    def __call__(self, request: httpx2.Request) -> Any:
        """Reply to one request."""
        address = str(request.url.copy_with(query=None))
        name = address.rstrip("/").rpartition("/")[2]
        query = dict(request.url.params)
        if name in PLATFORM:
            return PLATFORM[name]
        if name == "session" and request.method == "POST":
            new = f"session{next(self.numbers)}"
            return self._launch(new, name=query["name"], kind=query["type"])["id"]
        if name == "session":
            wanted = {key: query[key] for key in ("type", "status") if key in query}
            return [s for s in self.sessions.values() if wanted.items() <= s.items()]
        return (
            self._session(request.method, name, query) if name in self.sessions else 404
        )

    def _session(self, method: str, each: str, query: dict[str, str]) -> Any:
        """Reply to a request for one Session."""
        if method == "DELETE":
            del self.sessions[each]
            return 200
        if method == "POST" or "view" in query:
            return "text"
        session = self.sessions[each]
        shown = dict(session)
        if session["status"] == "Pending":
            ended = session["type"] == "headless"
            session["status"] = "Completed" if ended else "Running"
        return shown
