"""Find Science Platform Servers in IVOA registries."""

from __future__ import annotations

import logging
import time
from urllib.parse import urlsplit, urlunsplit

from httpx2 import AsyncClient, HTTPError, Timeout, TimeoutException

from canfar.models.registry import IVOARegistry, Server

log = logging.getLogger(__name__)

NAMES: dict[str, str] = {
    "ivo://canfar.net/src/skaha": "canSRC",
    "ivo://swesrc.chalmers.se/skaha": "sweSRC",
    "ivo://canfar.cam.uksrc.org/skaha": "ukCAM",
    "ivo://canfar.ral.uksrc.org/skaha": "ukRAL",
    "ivo://src.skach.org/skaha": "chSRC",
    "ivo://espsrc.iaa.csic.es/skaha": "espSRC",
    "ivo://canfar.itsrc.oact.inaf.it/skaha": "itaINAF",
    "ivo://shion-sp.mtk.nao.ac.jp/skaha": "jpSRC",
    "ivo://canfar.krsrc.kr/skaha": "krSRC",
    "ivo://canfar.ska.zverse.space/skaha": "cnSRC",
    "ivo://canfar.itsrc.ext.cineca.it/skaha": "itCINECA",
    "ivo://canfar.srcnet.skao.int/skaha": "skaSRC",
    "ivo://aussrc.org/skaha": "ausSRC",
    "ivo://cadc.nrc.ca/skaha": "canfar",
}
"""Server Names for known IVOA URIs."""

OMIT = frozenset({("CADC", "ivo://canfar.net/src/skaha")})
"""Records that discovery skips, as pairs of registry name and URI."""

DEVELOPMENT_MARKERS = (
    "dev",
    "development",
    "test",
    "demo",
    "stage",
    "staging",
    "rc-",
    "preprod",
)
"""Parts of a URI or URL that mark a development record."""


def client(timeout: int) -> AsyncClient:
    """Return the HTTP client for requests to registries and Servers."""
    return AsyncClient(timeout=Timeout(timeout), http2=True, follow_redirects=True)


async def fetch(
    http: AsyncClient,
    url: str,
    name: str,
    *,
    development: bool = False,
) -> IVOARegistry:
    """Fetch the content of a registry, or note the error."""
    registry = IVOARegistry(name=name, source=url, development=development, content="")
    try:
        start_time = time.time()
        response = await http.get(url)
        response.raise_for_status()
        registry.content = response.text
        log.info("Fetched %s in %.2fs", name, time.time() - start_time)
    except HTTPError as error:
        registry.success = False
        registry.error = str(error)
    return registry


def extract(
    registry: IVOARegistry,
    *,
    leaf: str | None,
    dev: bool = False,
) -> list[Server]:
    """Return the records of Science Platforms and of VOSpace Services.

    Their URIs end with ``skaha`` and with ``leaf``. ``dev`` adds development records.
    """
    if not registry.success:
        return []

    endpoints: list[Server] = []
    for entry in registry.content.splitlines():
        line = entry.strip()
        if line.startswith("#") or "=" not in line:
            continue

        uri, url = (part.strip() for part in line.split("=", 1))
        record_leaf = uri.rpartition("/")[2]
        if record_leaf not in {"skaha", leaf}:
            continue
        base = _without_terminal_capabilities(url)
        if base is None or (registry.name, uri) in OMIT:
            continue
        development = any(
            marker in uri.lower() or marker in base.lower()
            for marker in DEVELOPMENT_MARKERS
        )
        if development and not dev:
            continue
        endpoints.append(
            Server(
                registry=registry.source or registry.name,
                development=registry.development or development,
                uri=uri,
                url=base,
                name=NAMES.get(uri) if record_leaf == "skaha" else None,
            )
        )
    return endpoints


async def check(http: AsyncClient, endpoint: Server) -> Server:
    """Store the HTTP status of a ``HEAD`` request, or why no response arrived."""
    endpoint.status = None
    try:
        endpoint.status = (await http.head(endpoint.url)).status_code
    except TimeoutException:
        endpoint.failure = "timeout"
    except HTTPError:
        endpoint.failure = "unreachable"
    return endpoint


def _without_terminal_capabilities(url: str) -> str | None:
    """Return ``url`` without ``/capabilities`` at its end, or ``None`` without it."""
    parsed = urlsplit(url)
    if not parsed.path.endswith("/capabilities"):
        return None
    return urlunsplit(parsed._replace(path=parsed.path.removesuffix("/capabilities")))
