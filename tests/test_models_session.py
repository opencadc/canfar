"""Tests for Session requests and responses."""

from __future__ import annotations

from contextlib import nullcontext
from typing import get_args

import pytest
from pydantic import ValidationError

from canfar.models.session import CreateRequest, FetchRequest, FetchResponse
from canfar.models.types import Kind, Pruneable, Status
from canfar.utils.build import create_request

HEADLESS = {"name": "test", "image": "skaha/test", "kind": "headless"}
HEADLESS_ONLY = {"cmd": "python", "args": "--verbose", "env": {"VAR": "value"}}


def test_supported_values():
    """The accepted kinds and statuses are part of the public API."""
    pruneable = ("desktop", "notebook", "carta", "headless", "firefly", "contributed")

    assert get_args(Pruneable) == pruneable
    assert get_args(Kind) == (*pruneable[:-1], "desktop-app", "contributed")
    assert get_args(Status) == (
        *("Pending", "Running", "Terminating", "Succeeded"),
        *("Completed", "Error", "Failed"),
    )


def test_create_request_is_sent_by_alias_without_client_options():
    """The request has ``kind`` as ``type``, and leaves out ``replicas``."""
    minimal = CreateRequest(**HEADLESS)
    options = {**HEADLESS_ONLY, "cores": 8, "ram": 16, "gpus": 2}
    full = CreateRequest(**HEADLESS, **options, replicas=3)

    sent = {
        "name": "test",
        "image": "images.canfar.net/skaha/test:latest",
        "type": "headless",
    }
    assert minimal == create_request("test", "skaha/test")
    assert minimal.replicas == 1
    assert minimal.model_dump(by_alias=True, exclude_none=True) == sent
    assert full.replicas == 3
    assert full.model_dump(by_alias=True) == {**sent, **options}
    assert CreateRequest.model_config["populate_by_name"]


@pytest.mark.parametrize(
    ("field", "largest"),
    [("cores", 256), ("ram", 512), ("gpus", 28), ("replicas", 256)],
)
def test_create_request_limits(field, largest):
    """The model accepts both ends of each range, and rejects one step beyond."""
    for value in (1, largest):
        assert getattr(CreateRequest(**HEADLESS, **{field: value}), field) == value
    for value in (0, largest + 1):
        with pytest.raises(ValidationError, match=field):
            CreateRequest(**HEADLESS, **{field: value})


@pytest.mark.parametrize("kind", get_args(Kind))
def test_create_request_options_depend_on_the_kind(kind):
    """Only ``headless`` takes a command. Two kinds take no replicas."""
    request = {**HEADLESS, "kind": kind}
    single = kind in {"firefly", "desktop"}

    assert CreateRequest(**request).kind == kind
    if kind != "headless":
        for name, value in HEADLESS_ONLY.items():
            with pytest.raises(ValidationError, match="only allowed for headless"):
                CreateRequest(**request, **{name: value})
    if single:
        with pytest.raises(ValidationError, match=f"replicas invalid for {kind}"):
            CreateRequest(**request, replicas=2)
    ignored = f"cmd, args, cores and ram ignored for {kind} sessions"
    for limit in ("cores", "ram"):
        warns = pytest.warns(UserWarning, match=ignored)
        with warns if single else nullcontext([]) as warned:
            CreateRequest(**request, **{limit: 8})
        assert len(warned) == single


@pytest.mark.parametrize(
    ("image", "normalized", "host"),
    [
        ("skaha/a", "images.canfar.net/skaha/a:latest", "images.canfar.net"),
        ("skaha/a:v1.0-b.1", "images.canfar.net/skaha/a:v1.0-b.1", "images.canfar.net"),
        (
            "skaha/a@sha256:abc123",
            "images.canfar.net/skaha/a@sha256:abc123",
            "images.canfar.net",
        ),
        ("images.canfar.net/p/a", "images.canfar.net/p/a:latest", "images.canfar.net"),
        (
            "Harbor.test:50/p/a@sha256:b",
            "Harbor.test:50/p/a@sha256:b",
            "harbor.test:50",
        ),
        ("localhost/p/a:1", "localhost/p/a:1", "localhost"),
    ],
)
def test_images_get_a_registry_and_a_tag(image, normalized, host):
    """A digest replaces the tag, and the host is compared in lowercase."""
    for private in {False, "/" in image.removeprefix("skaha/")}:
        request = CreateRequest(**{**HEADLESS, "image": image, "private": private})
        assert (request.image, request.registry_host) == (normalized, host)
        assert "private" not in request.model_dump()


def test_images_need_two_or_three_parts():
    """An image is ``PROJECT/IMAGE`` or ``HOST/PROJECT/IMAGE``."""
    for image in ("terminal", "a/b/c/d", "/", "/img", "repo/", "a//b"):
        with pytest.raises(ValidationError, match="invalid image container reference"):
            CreateRequest(**{**HEADLESS, "image": image})


def test_private_images_name_their_host():
    """The error suggests a full name when it can guess the host."""
    short = {**HEADLESS, "private": True}
    assert CreateRequest(**{**short, "image": "ghcr.io/a:b"}).registry_host == "ghcr.io"
    for image, suggestion in (
        ("skaha/a", "Did you mean images.canfar.net/skaha/a:latest?"),
        ("skaha/a:v1", "Did you mean images.canfar.net/skaha/a:v1?"),
        ("skaha/proj/a", ""),
    ):
        with pytest.raises(ValidationError, match="HOST/PROJECT/IMAGE") as caught:
            CreateRequest(**{**short, "image": image})
        assert suggestion in str(caught.value)
        assert ("Did you mean" in str(caught.value)) is bool(suggestion)


def test_assignments_are_validated():
    """Changing a field runs the same checks as a new request."""
    request = CreateRequest(**HEADLESS)
    request.image = "skaha/b"
    assert request.image == "images.canfar.net/skaha/b:latest"
    request.private = True
    with pytest.raises(ValidationError, match="HOST/PROJECT/IMAGE"):
        request.image = "p/b"
    unknown_host = CreateRequest(**{**HEADLESS, "image": "skaha/proj/a"})
    with pytest.raises(ValidationError, match="HOST/PROJECT/IMAGE"):
        unknown_host.private = True
    several = CreateRequest(**{**HEADLESS, "kind": "notebook"}, replicas=2)
    with pytest.raises(ValidationError, match="replicas invalid for desktop"):
        several.kind = "desktop"
    desktop = CreateRequest(**{**HEADLESS, "kind": "desktop"})
    with pytest.warns(UserWarning, match="ignored for desktop") as warned:
        desktop.cores = 8
    assert len(warned) == 1


def test_fetch_request_accepts_either_name():
    """``kind`` and ``type`` are the same filter."""
    for name in ("type", "kind"):
        request = FetchRequest.model_validate({name: "notebook", "status": "Running"})
        assert (request.kind, request.status) == ("notebook", "Running")
    request.kind = "carta"
    assert request.model_dump(by_alias=True) == {"type": "carta", "status": "Running"}
    with pytest.raises(ValidationError):
        request.status = "invalid"
    assert set(FetchRequest().model_dump().values()) == {None}


def test_incomplete_responses_are_readable():
    """The model gives missing fields a default, and lists them as anomalies."""
    status = "Failed (DeadlineExceeded)"
    sparse = {"id": "abc123", "status": status, "type": "desktop-app"}
    response = FetchResponse.model_validate(sparse)

    assert response.model_dump(exclude_defaults=True) == sparse
    assert response.name == "Unknown"
    assert response.isFixedResources is True
    assert response.anomalies == [
        "missing name in response",
        *(
            f"missing or invalid {field} in response"
            for field in ("startTime", "expiryTime", "ramInUse", "cpuCoresInUse")
        ),
    ]


def test_malformed_response_fields_fall_back():
    """The model replaces and lists bad values, and keeps unknown fields."""
    response = FetchResponse.model_validate(
        {
            "id": "",
            "name": None,
            "status": "Running",
            "type": "unheard-of",
            "startTime": "not-a-datetime",
            "expiryTime": 12345,
            "isFixedResources": "false",
            "ramInUse": "512Mi",
            "new": "field",
            "supplementalGroups": ["1001", 1002, "staff", None],
        }
    )

    assert (response.id, response.name, response.type) == (
        *("Unknown", "Unknown"),
        "headless",
    )
    assert response.startTime is response.expiryTime is None
    assert response.isFixedResources is False
    assert (response.ramInUse, response.new) == ("512Mi", "field")
    assert response.supplementalGroups == [1001, 1002]
    assert {
        "missing id in response",
        "missing or invalid startTime in response",
        "missing or invalid expiryTime in response",
    } <= set(response.anomalies)
    assert FetchResponse(supplementalGroups="staff").supplementalGroups == []
    times = {"startTime": "2222-12-14T02:24:06Z"}
    assert FetchResponse(**times).startTime.isoformat() == "2222-12-14T02:24:06+00:00"
