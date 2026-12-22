"""Tests for Container Images on the platform."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from canfar.images import Images
from canfar.models.containers import Image


@pytest.mark.integration
@pytest.mark.slow
def test_live_images_are_listed() -> None:
    with Images() as images:
        assert len(images.fetch()) > 0
        notebooks = images.fetch(kind="notebook")
        assert "images.canfar.net/skaha/base-notebook:latest" in notebooks


def test_images_are_listed_and_described(api, serve):
    record = {
        "id": "images.canfar.net/skaha/terminal:1.1.1",
        "types": ["headless", "notebook"],
        "digest": "sha256:deadbeef",
    }
    requests = serve({f"{api}/image": [record]})

    with Images() as images:
        assert images.fetch() == images.fetch(kind="headless") == [record["id"]]
        assert images.details() == [Image(**record)]

    queries = [request.url.query.decode() for request in requests]
    assert queries == ["", "type=headless", ""]


def test_incomplete_details_raise(api, serve):
    serve({f"{api}/image": [{"id": "images.canfar.net/skaha/terminal:1.1.1"}]})

    with Images() as images, pytest.raises(ValidationError, match="digest"):
        images.details()
