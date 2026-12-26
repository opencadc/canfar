from __future__ import annotations

import re
from typing import TypedDict

from defusedxml import ElementTree

LEGACY_SESSIONS_STDID = "vos://cadc.nrc.ca~vospace/CADC/std/Proc#sessions-1.0"
PLATFORM_PREFIX = "http://www.opencadc.org/std/platform#session-"
VOSPACE_NODES_STDID = "ivo://ivoa.net/std/VOSpace/v2.0#nodes"
_XSI_TYPE = "{http://www.w3.org/2001/XMLSchema-instance}type"

AUTH_RENAME = {
    "token": "oidc",
    "tls-with-certificate": "x509",
}

AUTH_PRIORITY = {
    "x509": 0,
    "oidc": 1,
}

_VSEG_RE = re.compile(r"/(v[0-9]+(?:\.[0-9]+)*)\b")


class Capability(TypedDict):
    """One version of the Session API at one address."""

    baseurl: str
    version: str | None
    auth_modes: list[str]


def _split_version(url: str) -> tuple[str, str | None]:
    """Split an address into its base and its ``vN`` at the end, if it has one."""
    url = re.sub(r"\s+", "", url).rstrip("/")
    match = _VSEG_RE.search(url)
    return (url[: match.start()], match.group(1)) if match else (url, None)


def _version_key(version: str | None) -> tuple[int, ...]:
    """Return a sort key that puts ``v2.1`` above ``v2``, and no version last."""
    return tuple(map(int, version[1:].split("."))) if version else ()


def capabilities(xml: str) -> list[Capability]:
    """Return each base address and version of the Session API, latest first.

    This reads only ``accessURL`` elements with ``use="base"``. An old CADC
    ``standardID`` means version ``v0``. Otherwise the version comes from ``/vN`` in the
    address, or else from the number at the end of the ``standardID``. ``token`` becomes
    ``oidc``, ``tls-with-certificate`` becomes ``x509``, and this leaves out ``cookie``.
    """
    if not xml.strip():
        return []
    families: dict[tuple[str, str | None], set[str]] = {}
    for capability in ElementTree.fromstring(xml).findall(".//{*}capability"):
        std_id = capability.get("standardID") or ""
        legacy = std_id == LEGACY_SESSIONS_STDID
        if not legacy and not std_id.startswith(PLATFORM_PREFIX):
            continue
        major = re.match("[0-9]+", std_id.removeprefix(PLATFORM_PREFIX))
        for interface in capability.findall(".//{*}interface"):
            base_urls = [
                text
                for access in interface.findall("{*}accessURL")
                if access.get("use") == "base" and (text := (access.text or "").strip())
            ]
            if not base_urls:
                continue
            baseurl, version = _split_version(base_urls[0])
            if legacy:
                version = "v0"
            elif version is None and major:
                version = f"v{major.group()}"
            modes = families.setdefault((baseurl, version), set())
            for method in interface.findall("{*}securityMethod"):
                if method_id := method.get("standardID"):
                    mode = method_id.split("#", 1)[-1]
                    modes.add(AUTH_RENAME.get(mode, mode))

    ordered = sorted(families, key=lambda family: family[0])
    ordered.sort(key=lambda family: _version_key(family[1]), reverse=True)
    return [
        Capability(
            baseurl=baseurl,
            version=version,
            auth_modes=sorted(
                families[baseurl, version] - {"cookie"},
                key=lambda mode: (AUTH_PRIORITY.get(mode, 999), mode),
            ),
        )
        for baseurl, version in ordered
    ]


def is_vospace_service(xml: str) -> bool:
    """Return whether the capabilities list the VOSpace nodes endpoint."""
    return any(
        access.get("use") in {None, "base"} and (access.text or "").strip()
        for capability in ElementTree.fromstring(xml).findall(".//{*}capability")
        if capability.get("standardID") == VOSPACE_NODES_STDID
        for interface in capability.findall("{*}interface")
        if interface.get("role") == "std"
        and interface.get(_XSI_TYPE, "").rsplit(":", 1)[-1] == "ParamHTTP"
        for access in interface.findall("{*}accessURL")
    )
