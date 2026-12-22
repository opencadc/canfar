"""Tests for the availability of the platform."""

from __future__ import annotations

from xml.etree.ElementTree import ParseError

import httpx2
import pytest

from canfar.overview import Overview

OVERVIEW = "https://example.test/skaha"


@pytest.mark.integration
@pytest.mark.slow
def test_live_server_is_available() -> None:
    with Overview() as overview:
        assert overview.availability(), "Server should be available"


@pytest.mark.usefixtures("api")
@pytest.mark.parametrize(
    ("body", "available"),
    [
        ("<v:available>true</v:available><v:note>ok</v:note>", True),
        ("<v:available>false</v:available>", False),
        ("<v:note>missing</v:note>", False),
        (None, False),
    ],
)
def test_availability_is_read_from_the_unversioned_address(serve, body, available):
    namespace = 'xmlns:v="http://www.ivoa.net/xml/VOSIAvailability/v1.0"'
    reply = f"<v:availability {namespace}>{body}</v:availability>" if body else ""
    serve({f"{OVERVIEW}/availability": reply})

    with Overview() as overview:
        assert overview.availability() is available
        assert overview.asynclient.base_url == f"{OVERVIEW}/"


@pytest.mark.usefixtures("api")
def test_malformed_availability_raises(serve):
    serve({f"{OVERVIEW}/availability": "<html>"})

    with Overview() as overview, pytest.raises(ParseError):
        overview.availability()


@pytest.mark.usefixtures("config_path")
@pytest.mark.parametrize("path", ["skaha", "skaha/v1", "skaha/v0/"])
def test_overview_uses_the_callers_transport_and_address(path):
    """This removes only a version at the end, not a host that starts with v."""
    requests = []

    class _Transport(httpx2.BaseTransport):
        def handle_request(self, request):
            requests.append(str(request.url))
            return httpx2.Response(200)

    overview = Overview(
        url=f"https://vm.example/{path}", token="token", transport=_Transport()
    )

    assert overview.availability() is False
    assert requests == ["https://vm.example/skaha/availability"]
