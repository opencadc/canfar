"""Tests for the sync and async Session clients."""

from __future__ import annotations

import asyncio
import json
import logging
from inspect import signature
from unittest.mock import Mock
from urllib.parse import parse_qs, urlsplit

import httpx2
import pytest

from canfar.exceptions.context import AuthRequiredError
from canfar.exceptions.session import SessionRequestError
from canfar.models.session import CreateRequest
from canfar.sessions import AsyncSession, Session, connection_url
from tests.helpers.platform import API

IDS = ["one", "failed", "three"]
IMAGE = "images.canfar.net/skaha/terminal:latest"

_ERRORS = "errors: \"Literal['ignore', 'raise'] | None\" = None"
SIGNATURES = {
    "fetch": (
        "(self, kind: 'Kind | None' = None, "
        "status: 'Status | None' = None) -> 'list[dict[str, str]]'"
    ),
    "stats": "(self) -> 'dict[str, Any]'",
    "info": f"(self, ids: 'list[str] | str', *, {_ERRORS}) -> 'list[dict[str, Any]]'",
    "logs": (
        "(self, ids: 'list[str] | str', verbose: 'bool' = False, *, "
        f"{_ERRORS}) -> 'dict[str, str] | None'"
    ),
    "create": (
        "(self, name: 'str | CreateRequest', image: 'str | None' = None, "
        "cores: 'int | None' = None, ram: 'int | None' = None, "
        "kind: 'Kind' = 'headless', gpu: 'int | None' = None, "
        "cmd: 'str | None' = None, args: 'str | None' = None, "
        "env: 'dict[str, Any] | None' = None, replicas: 'int' = 1, *, "
        f"private: 'bool' = False, {_ERRORS}) -> 'list[str]'"
    ),
    "events": (
        "(self, ids: 'str | list[str]', verbose: 'bool' = False, *, "
        f"{_ERRORS}) -> 'list[dict[str, str]] | None'"
    ),
    "destroy": f"(self, ids: 'str | list[str]', *, {_ERRORS}) -> 'dict[str, bool]'",
    "destroy_with": (
        "(self, prefix: 'str', *, kind: 'Kind' = 'headless', "
        f"status: 'Status' = 'Completed', {_ERRORS}) -> 'dict[str, bool]'"
    ),
    "renew": f"(self, ids: 'str | list[str]', *, {_ERRORS}) -> 'dict[str, bool]'",
    "connect": "(self, ids: 'list[str] | str') -> 'None'",
}


@pytest.mark.parametrize(("method", "expected"), SIGNATURES.items(), ids=SIGNATURES)
def test_signatures_are_stable_and_parallel(method, expected):
    """Both clients take the same arguments in the same order."""
    assert str(signature(getattr(Session, method))) == expected
    assert str(signature(getattr(AsyncSession, method))) == expected


# One request per Session


def _answer(request: httpx2.Request) -> object:
    """Reply as a platform that cannot reach the Session ``failed``."""
    name, view = request.url.path.rsplit("/", 1)[-1], request.url.params.get("view")
    if name == "failed":
        return httpx2.ConnectError("connection refused", request=request)
    return f"{view} of {name}" if view else {"id": name}


@pytest.mark.parametrize(
    ("method", "sent", "expected"),
    [
        ("info", "GET {}", [{"id": "one"}, {"id": "three"}]),
        (
            *("logs", "GET {}?view=logs"),
            {"one": "logs of one", "three": "logs of three"},
        ),
        (
            *("events", "GET {}?view=events"),
            [{"one": "events of one"}, {"three": "events of three"}],
        ),
        ("destroy", "DELETE {}", {"one": True, "failed": False, "three": True}),
        (
            *("renew", "POST {}?action=renew"),
            {"one": True, "failed": False, "three": True},
        ),
    ],
)
async def test_requests_share_one_failure_policy(
    call, serve, monkeypatch, method, sent, expected
):
    """``errors`` decides if a failure raises, after every request has run."""
    requests = serve(_answer)

    assert await call(method, IDS) == expected
    assert [f"{request.method} {request.url}" for request in requests] == [
        sent.format(f"{API}/session/{name}") for name in IDS
    ]
    one = expected[:1] if isinstance(expected, list) else {"one": expected["one"]}
    assert await call(method, "one") == one
    assert await call(method, []) == type(expected)()

    for options, default in (({"errors": "raise"}, "ignore"), ({}, "raise")):
        monkeypatch.setenv("CANFAR_ERRORS", default)
        with pytest.raises(SessionRequestError) as caught:
            await call(method, IDS, **options)
        error = caught.value
        assert (error.operation, error.results) == (method, expected)
        assert list(error.errors) == ["failed"]
        assert isinstance(error.__cause__, httpx2.ConnectError)
        assert error.__cause__ is error.errors["failed"]
    assert await call(method, IDS, errors="ignore") == expected


@pytest.mark.parametrize("errors", ["ignore", "raise"])
@pytest.mark.parametrize(
    ("method", "ids", "error"),
    [("info", IDS, json.JSONDecodeError), ("destroy", ["one\n"], httpx2.InvalidURL)],
    ids=["reply-is-a-web-page", "id-with-a-line-ending"],
)
async def test_other_errors_raise_under_either_policy(
    call, serve, method, ids, error, errors
):
    """The policy covers only HTTP failures."""
    serve(lambda _: "<html>")

    with pytest.raises(error):
        await call(method, ids, errors=errors)


@pytest.mark.parametrize("errors", ["ignore", "raise"])
@pytest.mark.parametrize(
    "arguments", [("fetch",), ("stats",), ("destroy_with", "batch")], ids=str
)
async def test_lists_raise_under_either_policy(
    call, serve, monkeypatch, arguments, errors
):
    """The policy covers requests about one Session, not the request for a list."""
    monkeypatch.setenv("CANFAR_ERRORS", errors)
    requests = serve(lambda _: 503)

    with pytest.raises(httpx2.HTTPStatusError):
        await call(*arguments)

    assert len(requests) == 1


async def test_error_replies_are_results_without_raise_http_errors(
    call, serve, monkeypatch
):
    """Turning off the check hides a refusal from the failure policy."""
    monkeypatch.setenv("CANFAR_RAISE_HTTP_ERRORS", "false")
    serve(lambda _: httpx2.Response(403, text="forbidden"))

    assert await call("create", "batch", IMAGE, errors="raise") == ["forbidden"]
    assert await call("destroy", "one", errors="raise") == {"one": True}


@pytest.mark.parametrize("view", ["logs", "events"])
async def test_verbose_text_goes_to_the_log(call, serve, caplog, view):
    """The method logs each text under its Session ID, and returns nothing."""
    serve(_answer)
    caplog.set_level(logging.INFO, logger="canfar.sessions")

    assert await call(view, IDS, verbose=True) is None

    shown = [
        record.getMessage().strip()
        for record in caplog.records
        if (record.name, record.levelno) == ("canfar.sessions", logging.INFO)
    ]
    assert shown == [
        *("Session ID: one", f"{view} of one"),
        *("Session ID: three", f"{view} of three"),
    ]


@pytest.mark.parametrize(
    "method", ["info", "logs", "events", "destroy", "renew", "create"]
)
async def test_requests_need_a_credential(call, monkeypatch, method):
    """Without a credential, each method raises, even when it ignores errors."""
    monkeypatch.delenv("CANFAR_TOKEN")
    monkeypatch.delenv("CANFAR_URL")

    with pytest.raises(AuthRequiredError):
        await call(method, *(["probe", IMAGE] if method == "create" else [IDS]))


# Create


def _launch(request: httpx2.Request) -> str:
    """Reply with an ID and a line ending, as the platform does."""
    return f"{request.url.params['name']}-id\r\n"


async def test_create_sends_one_request_per_replica(call, serve):
    """The number of a replica replaces a ``REPLICA_ID`` from the caller."""
    requests = serve(_launch)
    env = {"A": "1", "REPLICA_ID": "caller"}
    scalars = ("batch", "custom/image", 2, 4, "headless", 1, "python", "-m w", env, 2)
    request = CreateRequest(
        name="batch",
        image="custom/image",
        kind="headless",
        cores=2,
        ram=4,
        gpus=1,
        cmd="python",
        args="-m w",
        env=env,
        replicas=2,
    )

    assert await call("create", *scalars) == ["batch-1-id", "batch-2-id"]
    assert await call("create", request) == ["batch-1-id", "batch-2-id"]
    assert await call("create", "solo", "custom/image:v1") == ["solo-id"]

    *replicas, solo = requests
    for sent, number in zip(replicas, "1212", strict=True):
        assert (sent.method, sent.url.path) == ("POST", "/skaha/v1/session")
        assert sent.url.params.multi_items() == [
            ("name", f"batch-{number}"),
            ("image", "images.canfar.net/custom/image:latest"),
            ("cores", "2"),
            ("ram", "4"),
            ("type", "headless"),
            ("gpus", "1"),
            ("cmd", "python"),
            ("args", "-m w"),
            ("env", "A=1"),
            ("env", f"REPLICA_ID={number}"),
            ("env", "REPLICA_COUNT=2"),
        ]
    assert solo.url.params.multi_items() == [
        ("name", "solo"),
        ("image", "images.canfar.net/custom/image:v1"),
        ("type", "headless"),
        ("env", "REPLICA_ID=1"),
        ("env", "REPLICA_COUNT=1"),
    ]


async def test_create_omits_failed_replicas(call, serve, caplog, monkeypatch):
    """The log shows each failure without the environment of the Session."""

    def answer(request: httpx2.Request) -> object:
        if request.url.params["name"] == "batch-1":
            return _launch(request)
        return httpx2.Response(503, text="no capacity", request=request)

    serve(answer)
    batch = {"name": "batch", "image": IMAGE, "env": {"TOKEN": "env-s3cret"}}

    assert await call("create", **batch, replicas=2) == ["batch-1-id"]
    assert await call("create", **batch) == []
    assert "Failed to create session: replica 2/2 (HTTPStatusError)" in caplog.text
    assert "Failed to create session: replica 1/1 (HTTPStatusError)" in caplog.text
    assert "env-s3cret" not in caplog.text

    with pytest.raises(SessionRequestError) as caught:
        await call("create", **batch, replicas=3, errors="raise")
    error = caught.value
    assert (error.operation, error.results) == ("create", ["batch-1-id"])
    assert list(error.errors) == [2, 3]
    assert isinstance(error.__cause__, httpx2.HTTPStatusError)
    assert error.__cause__ is error.errors[2]
    monkeypatch.setenv("CANFAR_ERRORS", "raise")
    with pytest.raises(SessionRequestError):
        await call("create", **batch)


@pytest.mark.parametrize(
    ("method", "options", "error"),
    [
        ("create", {"name": "x"}, "image is required"),
        ("create", {"name": "x", "image": IMAGE, "kind": "invalid"}, "kind"),
        (
            "create",
            {"name": "x", "image": IMAGE, "kind": "notebook", "cmd": "python"},
            "only allowed for headless",
        ),
        ("create", {"name": "x", "image": IMAGE, "replicas": 0}, "replicas"),
        ("create", {"name": "x", "image": IMAGE, "replicas": 513}, "replicas"),
        ("fetch", {"kind": "invalid"}, "type"),
        ("fetch", {"status": "invalid"}, "status"),
        ("destroy_with", {"prefix": "["}, r"Invalid regex pattern '\['"),
        ("destroy_with", {"prefix": "x", "kind": "invalid"}, "type"),
        ("destroy_with", {"prefix": "x", "status": "invalid"}, "status"),
    ],
)
async def test_invalid_arguments_send_nothing(call, serve, method, options, error):
    """The client checks arguments before the first request."""
    requests = serve({})

    with pytest.raises((TypeError, ValueError), match=error):
        await call(method, **options)

    assert requests == []


@pytest.mark.usefixtures("api")
async def test_async_create_waits_for_a_free_connection(monkeypatch):
    """Replicas queue for longer than the timeout, one connection at a time."""
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    active = peak = 0

    async def respond(reader, writer) -> None:
        nonlocal active, peak
        head = await reader.readuntil(b"\r\n\r\n")
        [name] = parse_qs(urlsplit(head.split(b" ", 2)[1].decode()).query)["name"]
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.6)
        body = f"{name}-id".encode()
        length = f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n"
        writer.write(b"HTTP/1.1 200 OK\r\n" + length.encode() + body)
        active -= 1
        writer.close()
        await writer.wait_closed()

    server = await asyncio.start_server(respond, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]
    settings = {"url": f"http://127.0.0.1:{port}/", "concurrency": 1, "timeout": 1}
    async with server, AsyncSession(**settings) as session:
        ids = await asyncio.wait_for(session.create("batch", IMAGE, replicas=3), 10)

    assert ids == ["batch-1-id", "batch-2-id", "batch-3-id"]
    assert peak == 1


# Platform views


async def test_fetch_and_stats_return_the_reply_unchanged(call, serve):
    """The request has only the filters that the caller gave."""
    records = [{"id": "session-1", "name": "notebook", "status": "Running"}]
    stats = {
        "cores": {"requestedCPUCores": 873.25, "maxCPUCores": {"withRam": "192G"}},
        "ram": {"requestedRAM": "9432.822G"},
        "gpu": {"requestedGPU": 15, "gpuAvailable": 112, "maxGPU": 7},
    }
    requests = serve(lambda request: stats if "view" in request.url.params else records)

    assert await call("fetch") == records
    assert await call("fetch", kind="notebook", status="Running") == records
    assert await call("stats") == stats
    assert [str(request.url) for request in requests] == [
        f"{API}/session",
        f"{API}/session?type=notebook&status=Running",
        f"{API}/session?view=stats",
    ]


async def test_destroy_with_matches_names(call, serve):
    """Plain text is a prefix. Text with regex characters is a pattern."""
    names = ("batch-1", "batch.2", "other-batch")
    listed = [{"id": f"id of {name}", "name": name} for name in names]
    requests = serve(lambda request: listed if request.method == "GET" else 204)

    for selector, options, matched, query in (
        ("batch", {}, names[:2], "type=headless&status=Completed"),
        (
            "other-.*",
            {"kind": "carta", "status": "Running"},
            names[2:],
            "type=carta&status=Running",
        ),
        ("batch$", {}, names[2:], "type=headless&status=Completed"),
        ("nothing", {}, (), "type=headless&status=Completed"),
        ("", {}, names, "type=headless&status=Completed"),
    ):
        requests.clear()
        destroyed = await call("destroy_with", selector, **options)
        assert destroyed == {f"id of {name}": True for name in matched}
        assert [request.method for request in requests] == [
            "GET",
            *["DELETE"] * len(matched),
        ]
        assert requests[0].url.query.decode() == query


async def test_destroy_with_reports_failed_deletions(call, serve):
    """The policy covers the deletions."""
    listed = [{"id": "one", "name": "batch-1"}, {"id": "failed", "name": "batch-2"}]
    serve(lambda request: listed if request.method == "GET" else _answer(request))

    assert await call("destroy_with", "batch") == {"one": True, "failed": False}
    with pytest.raises(SessionRequestError) as caught:
        await call("destroy_with", "batch", errors="raise")

    error = caught.value
    assert (error.operation, list(error.errors)) == ("destroy", ["failed"])
    assert error.results == {"one": True, "failed": False}


SESSIONS = {
    "running": {"status": "Running", "connectURL": "https://example.test/open"},
    "stopped": {"status": "Stopped", "connectURL": "https://example.test/stopped"},
    "ending": {"status": "Terminating", "connectURL": "https://example.test/ending"},
    "no-url": {"status": "Running"},
    "empty-url": {"status": "Running", "connectURL": ""},
    "unknown": {},
}


async def test_connect_opens_running_sessions(call, serve, monkeypatch, caplog):
    """A warning names each Session that is not running."""
    serve(
        {
            f"{API}/session/{name}": json.dumps({"id": name, **record})
            for name, record in SESSIONS.items()
        }
    )
    opened = Mock()
    monkeypatch.setattr("canfar.sessions.open_new_tab", opened)

    await call("connect", list(SESSIONS))
    await call("connect", "running")

    assert [args for args, _ in opened.call_args_list] == [
        ("https://example.test/open",)
    ] * 2
    waiting = [text for text in caplog.messages if "is currently" in text]
    assert waiting == [
        "Session stopped is currently Stopped.",
        "Session ending is currently Terminating.",
        "Session unknown is currently unknown.",
    ]
    urls = {name: connection_url(record) for name, record in SESSIONS.items()}
    assert {name for name, url in urls.items() if url} == {"running"}


async def test_connect_follows_the_policy_of_the_client(call, serve, monkeypatch):
    """A failed request skips its Session, or raises before any tab opens."""

    def answer(request: httpx2.Request) -> object:
        reply = _answer(request)
        return {**reply, **SESSIONS["running"]} if isinstance(reply, dict) else reply

    serve(answer)
    opened = Mock()
    monkeypatch.setattr("canfar.sessions.open_new_tab", opened)

    await call("connect", IDS)
    assert opened.call_count == 2

    monkeypatch.setenv("CANFAR_ERRORS", "raise")
    with pytest.raises(SessionRequestError):
        await call("connect", IDS)
    assert opened.call_count == 2
