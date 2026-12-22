"""Session lifecycles on the live platform.

They are excluded from the deterministic local gate, and require a configured
CANFAR Authentication Record.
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
            # A refused launch then shows the reason that the platform gave.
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


@pytest.mark.slow
@pytest.mark.parametrize("command", ["ps", "stats"])
def test_commands_end_cleanly_with_or_without_a_login(command: str) -> None:
    """Report the live Sessions or the reason that they cannot be read."""
    assert run(command).exit_code in {0, 1}
