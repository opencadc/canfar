"""Fixtures that need ``canfar``, which reads the home directory on import."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from canfar import sessions
from canfar.auth import x509
from canfar.models.config import default_authentication
from tests.helpers.config import generate_cert

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path


@pytest.fixture
def config_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Give each test its own configuration and certificate paths, without files."""
    login, path = default_authentication["cadc"], tmp_path / "config.yaml"
    monkeypatch.setattr(login, "path", tmp_path / "cadcproxy.pem")
    for module in ("canfar", "canfar.models.config", "canfar.cli.config"):
        monkeypatch.setattr(f"{module}.CONFIG_PATH", path)
    return path


@pytest.fixture(params=["Session", "AsyncSession"])
def call(request: pytest.FixtureRequest, api: str) -> Callable[..., Any]:  # noqa: ARG001
    """Call one method of a new sync or async Session client, then close it."""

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
    path, inspect = tmp_path / "cadcproxy.pem", x509.inspect
    monkeypatch.setattr(x509, "inspect", lambda found=path: inspect(found))
    return path


@pytest.fixture
def pem(tmp_path: Path) -> Path:
    """Write a certificate that is valid for one day."""
    return generate_cert(tmp_path / "client.pem")
