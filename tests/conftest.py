"""Shared pytest fixtures for deterministic CANFAR tests."""

from __future__ import annotations

import logging
import os
import tempfile
from collections.abc import Awaitable
from pathlib import Path
from typing import TYPE_CHECKING, Any

import httpx2
import pytest

from tests.helpers.platform import API

if TYPE_CHECKING:
    from collections.abc import Callable

_REQUESTED_TEST_HOME = os.environ.get("CANFAR_TEST_HOME")
if _REQUESTED_TEST_HOME is None:
    _REQUESTED_TEST_HOME = tempfile.mkdtemp(prefix="canfar-test-home-")

ISOLATED_HOME = Path(_REQUESTED_TEST_HOME)
os.environ["CANFAR_TEST_HOME"] = _REQUESTED_TEST_HOME
os.environ["HOME"] = _REQUESTED_TEST_HOME
ISOLATED_HOME.mkdir(parents=True, exist_ok=True)


@pytest.fixture(autouse=True)
def isolate_canfar_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove the CANFAR variables of the shell, and the logging of earlier commands."""
    for key in list(os.environ):
        if key.startswith("CANFAR_") and key != "CANFAR_TEST_HOME":
            monkeypatch.delenv(key, raising=False)
    for name in ("canfar", "vosfs", "fss_cli"):
        logging.getLogger(name).propagate = True
        logging.getLogger(name).setLevel(logging.NOTSET)


@pytest.fixture
def config_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Give each test its own configuration and certificate paths, without files."""
    from canfar.models.config import default_authentication  # noqa: PLC0415

    login, path = default_authentication["cadc"], tmp_path / "config.yaml"
    monkeypatch.setattr(login, "path", tmp_path / "cadcproxy.pem")
    for module in ("canfar", "canfar.models.config", "canfar.cli.config"):
        monkeypatch.setattr(f"{module}.CONFIG_PATH", path)
    return path


@pytest.fixture
def api(config_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:  # noqa: ARG001
    """Point clients at a test Science Platform, and return its API address."""
    monkeypatch.setenv("CANFAR_TOKEN", "test-token")
    monkeypatch.setenv("CANFAR_URL", f"{API}/")
    return API


@pytest.fixture(params=["Session", "AsyncSession"])
def call(request: pytest.FixtureRequest, api: str) -> Callable[..., Any]:  # noqa: ARG001
    """Call one method of a new sync or async Session client, then close it."""
    from canfar import sessions  # noqa: PLC0415

    async def call(method: str, *arguments: Any, **options: Any) -> Any:
        if request.param == "Session":
            with sessions.Session() as session:
                return getattr(session, method)(*arguments, **options)
        async with sessions.AsyncSession() as session:
            return await getattr(session, method)(*arguments, **options)

    return call


@pytest.fixture
def certificate(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return the path of the default certificate, which does not exist yet."""
    from canfar.auth import x509  # noqa: PLC0415

    path, inspect = tmp_path / "cadcproxy.pem", x509.inspect
    monkeypatch.setattr(x509, "inspect", lambda found=path: inspect(found))
    return path


def _reply(answer: Any, request: httpx2.Request) -> Any:
    """Turn a status, text, bytes, JSON value, error, or handler into a reply."""
    if callable(answer):
        return _reply(answer(request), request)
    if isinstance(answer, (httpx2.Response, Awaitable)):
        return answer
    if isinstance(answer, Exception):
        raise answer
    if isinstance(answer, int):
        return httpx2.Response(answer, request=request)
    kind = {str: "text", bytes: "content"}.get(type(answer), "json")
    return httpx2.Response(200, request=request, **{kind: answer})


@pytest.fixture
def serve(monkeypatch: pytest.MonkeyPatch) -> Callable[[Any], list[httpx2.Request]]:
    """Answer every HTTP request of one test, and return the list of requests.

    Pass one handler, or a dictionary of answers by URL without the query. A request
    that the dictionary does not name fails the test.
    """

    def install(answers: Any) -> list[httpx2.Request]:
        requests: list[httpx2.Request] = []

        def handle(request: httpx2.Request) -> Any:
            requests.append(request)
            if callable(answers):
                return _reply(answers, request)
            url = str(request.url.copy_with(query=None))
            assert url in answers, f"Unexpected request: {request.method} {url}"
            return _reply(answers[url], request)

        mock = httpx2.MockTransport(handle)
        monkeypatch.setattr(
            httpx2.HTTPTransport,
            "handle_request",
            lambda _, request: mock.handle_request(request),
        )
        monkeypatch.setattr(
            httpx2.AsyncHTTPTransport,
            "handle_async_request",
            lambda _, request: mock.handle_async_request(request),
        )
        return requests

    return install
