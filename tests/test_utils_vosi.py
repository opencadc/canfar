"""Tests for the VOSI capabilities parser."""

from __future__ import annotations

from xml.etree.ElementTree import ParseError

import pytest

from canfar.utils.vosi import capabilities

LEGACY = "vos://cadc.nrc.ca~vospace/CADC/std/Proc#sessions-1.0"
PLATFORM = "http://www.opencadc.org/std/platform#session-"
NAMESPACES = (
    'xmlns:vosi="http://www.ivoa.net/xml/VOSICapabilities/v1.0" '
    'xmlns:vs="http://www.ivoa.net/xml/VODataService/v1.1" '
    'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"'
)


def _capability(standard: str, *interfaces: tuple[str, ...]) -> str:
    """Return one capability; each interface is a URL and its security methods."""
    body = "".join(
        '<interface xsi:type="vs:ParamHTTP" role="std" version="1.0">'
        f'<accessURL use="base">{url}</accessURL>'
        + "".join(
            f'<securityMethod standardID="ivo://ivoa.net/sso#{mode}"/>'
            for mode in modes
        )
        + "</interface>"
        for url, *modes in interfaces
    )
    return f'<capability standardID="{standard}">{body}</capability>'


def _parse(*entries: str) -> list[tuple[str, str | None, list[str]]]:
    xml = f"<vosi:capabilities {NAMESPACES}>{''.join(entries)}</vosi:capabilities>"
    return [tuple(family.values()) for family in capabilities(xml)]


BASE = "https://a.example/skaha"


@pytest.mark.parametrize(
    ("capability", "expected"),
    [
        (
            (LEGACY, (f"{BASE}/v0",), (f"{BASE}/v0", "token")),
            [(BASE, "v0", ["oidc"])],
        ),
        ((f"{PLATFORM}1", (f"{BASE}/v1", "token")), [(BASE, "v1", ["oidc"])]),
        ((f"{PLATFORM}2", (f"{BASE}/v2.1",)), [(BASE, "v2.1", [])]),
        ((f"{PLATFORM}3", (f" {BASE}/ ",)), [(BASE, "v3", [])]),
        (
            (
                f"{PLATFORM}1",
                (f"{BASE}/v1", "basic", "cookie", "token", "tls-with-certificate"),
            ),
            [(BASE, "v1", ["x509", "oidc", "basic"])],
        ),
        (("ivo://ivoa.net/std/VOSI#availability", (f"{BASE}/v1",)), []),
        ((f"{PLATFORM}1", ("",)), []),
    ],
    ids=["legacy", "platform", "url", "standard", "modes", "unrelated", "no-url"],
)
def test_session_endpoints_name_their_version_and_modes(capability, expected):
    assert _parse(_capability(*capability)) == expected


def test_endpoints_are_merged_and_newest_first():
    v1, v2, v2_oidc, beta = (
        _capability(f"{PLATFORM}{version}", (url, *modes))
        for version, url, *modes in (
            (1, f"{BASE}/v1"),
            (2, f"{BASE}/v2", "tls-with-certificate"),
            (2, f"{BASE}/v2", "token"),
            (2, "https://b.example/skaha/v2", "token"),
        )
    )
    expected = [
        (BASE, "v2", ["x509", "oidc"]),
        ("https://b.example/skaha", "v2", ["oidc"]),
        (BASE, "v1", []),
    ]

    assert _parse(v1, beta, v2, v2_oidc) == expected
    assert _parse(v2_oidc, beta, v2, v1) == expected


def test_empty_and_malformed_documents():
    assert capabilities(xml="  \n") == []
    with pytest.raises(ParseError):
        capabilities(xml="<capabilities>")
