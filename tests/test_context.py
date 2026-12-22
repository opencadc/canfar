"""Tests for the resources that the platform offers."""

from __future__ import annotations

import httpx2
import pytest

from canfar.context import Context


@pytest.mark.integration
@pytest.mark.slow
def test_live_resources_name_the_cores() -> None:
    with Context() as context:
        assert "cores" in context.resources()


def test_resources_are_returned_unchanged_or_raise(api, serve):
    resources = {"cores": {"default": 1}}
    replies = iter([resources, 404])
    serve({f"{api}/context": lambda _: next(replies)})

    with Context(raise_http_errors=False) as context:
        assert context.resources() == resources
        with pytest.raises(httpx2.HTTPStatusError):
            context.resources()
