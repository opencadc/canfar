"""Tests for Storage Identifiers and the filesystems they open."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import fsspec
import pytest
import vosfs
from fsspec.implementations.local import LocalFileSystem

from canfar import storage
from canfar.auth.x509 import CertificateError
from canfar.exceptions.context import AuthContextError, AuthRequiredError
from canfar.hooks.httpx.auth import AuthenticationError
from canfar.models.active import ActiveConfig
from canfar.models.config import Configuration
from canfar.models.http import Server
from canfar.storage import _local, _sources, _vospace
from tests.helpers.config import generate_cert, oidc_credential, x509_credential

ENDPOINT = "https://inactive.example/vospace"
TOKEN_URL = "https://oidc.example.com/token"
OPTIONS = {
    "skip_instance_cache": True,
    "use_listings_cache": True,
    "listings_expiry_time": 30,
    "max_paths": 1000,
}

pytestmark = pytest.mark.usefixtures("config_path")


@pytest.fixture
def built(monkeypatch):
    """Record the VOSpace filesystems that are built, without connecting them."""
    filesystems = []

    def build(endpoint: str, **options) -> SimpleNamespace:
        opened = {"endpoint": endpoint, "options": options, "aclose": AsyncMock()}
        filesystems.append(SimpleNamespace(**opened))
        return filesystems[-1]

    monkeypatch.setattr(vosfs, "VOSpaceFileSystem", build)
    return filesystems


@pytest.fixture
def certificate(tmp_path):
    path = tmp_path / "client.pem"
    generate_cert(path)
    return path


def _save(credential=None, **storages: str) -> Configuration:
    """Save storage of a Server whose Identity Provider is not the active one."""
    credential = credential or oidc_credential("inactive")
    config = Configuration(
        active=ActiveConfig(authentication="active", server=None),
        authentication={
            "active": x509_credential("active"),
            "inactive": credential,
        },
        servers={
            name: Server(
                idp="inactive",
                storage={name: {"uri": f"ivo://a.example/{name}", "url": endpoint}},
            )
            for name, endpoint in (storages or {"archive": ENDPOINT}).items()
        },
    )
    config.editor.save()
    return config


async def test_source_opens_a_fresh_filesystem_each_time(built):
    source = _vospace("archive")
    _save(archive="https://changed.example/vospace")

    async with source() as first:
        assert first.endpoint == "https://changed.example/vospace"
        assert first.options == {
            **OPTIONS,
            "asynchronous": True,
            "token": "access-token",
        }
        first.aclose.assert_not_awaited()
    async with source() as second:
        pass

    assert built == [first, second]
    for filesystem in built:
        filesystem.aclose.assert_awaited_once_with()


@pytest.mark.parametrize("failure", [RuntimeError, asyncio.CancelledError])
async def test_source_closes_after_a_failure(built, failure):
    _save()

    with pytest.raises(failure):
        async with _vospace("archive")():
            raise failure

    built[0].aclose.assert_awaited_once_with()


async def test_runtime_credentials_win(built, monkeypatch, certificate):
    """Arguments beat the environment, which beats the saved record."""
    path = certificate.as_posix()
    _save()
    monkeypatch.setenv("CANFAR_CERTIFICATE", path)
    async with _vospace("archive")():
        pass
    storage.filesystem("archive", token="runtime-token", certificate="ignored.pem")
    monkeypatch.delenv("CANFAR_CERTIFICATE")
    storage.filesystem("archive", certificate=certificate)
    monkeypatch.setenv("CANFAR_TOKEN", "environment-token")
    storage.filesystem("archive")

    assert [filesystem.options for filesystem in built] == [
        {**OPTIONS, "asynchronous": True, "certfile": path},
        {**OPTIONS, "asynchronous": False, "token": "runtime-token"},
        {**OPTIONS, "asynchronous": False, "certfile": path},
        {**OPTIONS, "asynchronous": False, "token": "environment-token"},
    ]


def test_saved_certificate_is_checked_first(built, certificate):
    _save(x509_credential("inactive", path=certificate))
    opened = storage.filesystem("archive")
    assert opened is built.pop()
    assert opened.options["certfile"] == str(certificate.resolve())

    certificate.write_text("certificate parse detail")
    with pytest.raises(AuthContextError, match="canfar login") as caught:
        storage.filesystem("archive")

    assert "certificate parse detail" not in str(caught.value)
    assert not isinstance(caught.value, CertificateError)
    assert built == []


def test_expired_token_is_refreshed_once_and_saved(built, serve):
    renewed = {"access_token": "new-access", "expires_at": 9_999_999_999}
    requests = serve({TOKEN_URL: renewed})
    _save(oidc_credential("inactive", access="old-access", access_expiry=1.0))

    for _ in range(2):
        storage.filesystem("archive")

    assert [filesystem.options["token"] for filesystem in built] == ["new-access"] * 2
    [request] = requests
    assert b"refresh_token=refresh-token" in request.content
    saved = Configuration().authentication["inactive"].token.access
    assert saved.get_secret_value() == "new-access"


@pytest.mark.parametrize(
    ("credential", "reply", "error", "advice"),
    [
        (
            {"access_expiry": 1.0, "refresh_expiry": 1.0},
            None,
            AuthRequiredError,
            "canfar login inactive",
        ),
        (
            {"access": "", "refresh": None},
            None,
            AuthRequiredError,
            "canfar login inactive",
        ),
        (
            {"access_expiry": 1.0},
            {"error": "invalid_grant"},
            AuthRequiredError,
            "canfar login inactive",
        ),
        ({"access_expiry": 1.0}, 503, AuthenticationError, None),
    ],
    ids=["expired", "empty", "rejected", "outage"],
)
def test_unusable_token_opens_nothing(
    built, serve, config_path, credential, reply, error, advice
):
    serve({} if reply is None else {TOKEN_URL: reply})
    _save(oidc_credential("inactive", **credential))
    original = config_path.read_bytes()

    with pytest.raises(error) as caught:
        storage.filesystem("archive")

    message = str(caught.value)
    assert (advice or "Failed to refresh") in message
    assert ("canfar login" in message) is bool(advice)
    assert "access-token" not in message
    assert "refresh-token" not in message
    assert config_path.read_bytes() == original
    assert built == []


def test_identifiers_come_from_every_server(built):
    _save(second=ENDPOINT, archive=ENDPOINT)

    assert storage.identifiers() == ["archive", "second", "local"]
    assert set(_sources()) == {"archive", "second", "local"}
    assert not {"archive", "sources"} & set(vars(storage))
    assert isinstance(storage.filesystem("local"), LocalFileSystem)
    assert fsspec.get_filesystem_class("file") is LocalFileSystem
    with pytest.raises(KeyError, match="'missing' is not configured"):
        storage.filesystem("missing")
    assert built == []


async def test_local_source_wraps_a_fresh_filesystem():
    async with _local() as first, _local() as second:
        assert first.asynchronous is second.asynchronous is True
        assert first.sync_fs is not second.sync_fs


def test_storage_needs_a_server_with_an_identity_provider():
    config = _save()
    config.servers["archive"].idp = None
    config.editor.save()

    with pytest.raises(ValueError, match="'archive' belongs to a Science Platform"):
        storage.filesystem("archive")
