"""Tests for Science Platform Servers, their storage, and their limits."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from canfar.models.config import Configuration
from canfar.models.http import (
    ResourceRange,
    Server,
    ServerResources,
    SessionResources,
    VOSpaceService,
)

ARC = {"uri": "ivo://cadc.nrc.ca/arc", "url": "https://ws-cadc.canfar.net/arc"}


# Storage


@pytest.mark.parametrize(
    "change",
    [
        {"uri": "not-a-url"},
        {"uri": None},
        {"url": "vos://example.com/arc"},
        {"url": None},
        {"url": f"{ARC['url']}/capabilities"},
        {"url": f"{ARC['url']}/capabilities/"},
        {"name": "arc"},
    ],
)
def test_storage_needs_a_uri_and_a_base_url(change):
    """The URL is the service itself, not its ``/capabilities`` page."""
    assert VOSpaceService(**ARC).model_dump(mode="json") == ARC
    with pytest.raises(ValidationError):
        VOSpaceService(**(ARC | change))


@pytest.mark.parametrize(
    "name",
    [
        *("", "local", " local ", "-archive", "archive:old", "archive\x00old"),
        *("archive\nold", "archive\n", "archive\r", "archive\r\n"),
    ],
)
def test_invalid_storage_identifiers_are_rejected(name):
    """Names must work in ``IDENTIFIER:/PATH``, and ``local`` is reserved."""
    with pytest.raises(ValidationError, match="Invalid Storage Identifier") as caught:
        Server(storage={name: ARC})

    assert repr(name) in str(caught.value)


@pytest.mark.usefixtures("config_path")
def test_storage_identifiers_are_trimmed_and_unique():
    """An identifier names one service across all Servers."""
    names = ["a" * 257, " arc ", "filesystem", "identifiers", "sources"]
    storage = Server(storage=dict.fromkeys(names, ARC)).storage
    assert list(storage) == [name.strip() for name in names]

    error = "Storage Identifiers 'arc' and ' arc ' both normalize to 'arc'"
    with pytest.raises(ValidationError, match=error):
        Server(storage={"arc": ARC, " arc ": ARC})
    shared = Server(storage={"shared": ARC})
    error = (
        "Duplicate Storage Identifier 'shared' in Science Platform "
        "Servers 'canfar' and 'srcnet'"
    )
    with pytest.raises(ValidationError, match=error):
        Configuration(servers={"canfar": shared, "srcnet": shared})


# Servers


def test_server_ignores_the_environment(monkeypatch):
    """``CANFAR_SERVER_*`` variables do not fill in a Server."""
    monkeypatch.setenv("CANFAR_SERVER_NAME", "Environment Server")
    monkeypatch.setenv("CANFAR_SERVER_RESOURCES", '{"sessions": 64}')

    unknown = dict.fromkeys(Server.model_fields)

    assert Server().model_dump() == {**unknown, "storage": {}}


@pytest.mark.parametrize(
    ("field", "valid", "invalid"),
    [
        ("name", ["SRCnet-UK-CAM", "A" * 256], ["", "A" * 257]),
        ("uri", ["ivo://swesrc.chalmers.se/skaha"], ["not-a-valid-uri", ""]),
        (
            "url",
            ["https://example.com/", "http://localhost:8080/path"],
            ["not-a-valid-url", "sftp://example.com"],
        ),
        ("version", ["v0", "v2.1", "v9999999"], ["1", "version1", "v", "v11111111"]),
        ("invalid_field", [], ["value"]),
    ],
)
def test_server_fields_are_validated(field, valid, invalid):
    """The model trims values first, and rejects unknown fields."""
    for value in valid:
        assert str(getattr(Server(**{field: f" {value} "}), field)) == value
    for value in invalid:
        with pytest.raises(ValidationError):
            Server(**{field: value})


# Resources


def test_limits_are_read_from_a_context():
    """Fixed limits span the options. An empty GPU list means none."""
    context = {
        "cores": {"defaultRequest": 1, "defaultLimit": 8, "options": [16, 1, 2]},
        "memoryGB": {"defaultRequest": 4, "defaultLimit": 32, "options": [1, 192]},
        "gpus": {"options": [1, 2, 28]},
        "maxInteractiveSessions": "5",
    }
    limits = {
        "flexible": {"cores": {"min": 1, "max": 8}, "ram": {"min": 4, "max": 32}},
        "fixed": {"cores": {"min": 1, "max": 16}, "ram": {"min": 1, "max": 192}},
        "gpus": {"min": 1, "max": 28},
        "sessions": 5,
    }

    assert ServerResources.from_context(context).model_dump() == limits
    without_gpus = ServerResources.from_context({**context, "gpus": {"options": []}})
    assert without_gpus.model_dump() == {**limits, "gpus": {"min": 0, "max": 0}}


def test_missing_or_malformed_limits_stay_unknown():
    """A save leaves out unknown limits, and writes no default for them."""
    resources = ServerResources.from_context(
        {
            "cores": {"defaultRequest": 8, "defaultLimit": 2, "options": [1, 2]},
            "memoryGB": {"defaultRequest": 2, "defaultLimit": 20, "options": []},
            "maxInteractiveSessions": 0,
        }
    )

    assert resources == ServerResources(
        flexible=SessionResources(ram=ResourceRange(min=2, max=20)),
        fixed=SessionResources(cores=ResourceRange(min=1, max=2)),
    )
    server = Server(name="canSRC", resources=resources)
    saved = server.model_dump(mode="json", exclude_none=True)
    assert saved["resources"] == {
        "flexible": {"ram": {"min": 2, "max": 20}},
        "fixed": {"cores": {"min": 1, "max": 2}},
    }
    assert Server.model_validate(saved) == server


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"error": "not found", "cores": 4},
        {"cores": {"default-request": 1}, "memory": {"options-gb": [1, 2, 4]}},
    ],
    ids=["empty", "unrelated", "pre-2024-keys"],
)
def test_context_without_limits_is_rejected(payload):
    """A reply without any known limit is an error, not an empty result."""
    with pytest.raises(ValueError, match="no recognizable resource limits"):
        ServerResources.from_context(payload)


def test_ranges_are_ordered_and_readable():
    """A range prints as ``1-2``, or as one number when both ends match."""
    assert (str(ResourceRange(min=1, max=2)), str(ResourceRange(min=3, max=3))) == (
        "1-2",
        "3",
    )
    for bounds in ({"min": 3, "max": 2}, {"min": -1, "max": 2}, {"min": 1}):
        with pytest.raises(ValidationError):
            ResourceRange.model_validate(bounds)
