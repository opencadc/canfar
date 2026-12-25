"""Tests of whole Sessions on the live platform.

The offline suite leaves them out. They need a CANFAR Authentication Record.
"""

from __future__ import annotations

import asyncio
import logging
from contextlib import AsyncExitStack
from inspect import isawaitable
from time import monotonic
from typing import Any
from uuid import uuid4

import pytest

from canfar.sessions import AsyncSession, Session
from tests.helpers.cli import run


@pytest.mark.integration
@pytest.mark.slow
@pytest.mark.parametrize("client", [Session, AsyncSession])
async def test_session_lifecycle_is_self_contained(client, caplog) -> None:
    """Create, observe, and clean up one Session."""
    session = client()
    created: list[str] = []

    async def call(method: str, *arguments: Any, **options: Any) -> Any:
        reply = getattr(session, method)(*arguments, **options)
        return await reply if isawaitable(reply) else reply

    async with AsyncExitStack() as stack:
        if client is Session:
            stack.enter_context(session)
        else:
            await stack.enter_async_context(session)
        try:
            with caplog.at_level(logging.DEBUG, logger="canfar.hooks.httpx.debug"):
                created = await call(
                    "create",
                    name=f"contract-{uuid4().hex[:10]}",
                    kind="headless",
                    cores=1,
                    ram=1,
                    image="images.canfar.net/skaha/caom-utils:latest",
                    cmd="env",
                    replicas=1,
                    env={"TEST": "test"},
                    errors="raise",
                )
            [identity] = created

            status, deadline = None, monotonic() + 60
            while status not in {"Succeeded", "Completed"}:
                assert monotonic() < deadline, f"The Session is still {status}."
                await asyncio.sleep(1)
                status = next(iter(await call("info", identity)), {}).get("status")

            assert "TEST=test" in (await call("logs", identity))[identity]
            assert any(identity in event for event in await call("events", identity))
        finally:
            if created:
                await call("destroy", created)


@pytest.mark.integration
@pytest.mark.slow
@pytest.mark.parametrize("command", ["ps", "stats"])
def test_commands_work_with_a_login(command: str) -> None:
    """``ps`` and ``stats`` end with exit code 0."""
    result = run(command)

    assert result.exit_code == 0, result.output


@pytest.mark.integration
@pytest.mark.slow
def test_the_arc_storage_is_listed() -> None:
    """``canfar data`` lists the storage that every account can read."""
    result = run("data", "ls", "-lh", "arc:/")

    assert result.exit_code == 0, result.output
    assert not result.stdout.startswith("@")
