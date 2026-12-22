<div id="features"></div>

# HTTPClient

`HTTPClient` holds the connection to one Science Platform Server: its address, your credential, the timeouts, and
the `httpx2` clients that send the requests. `Session`, `AsyncSession`, `Images`, `Context`, and `Overview` inherit
it, so the settings below work on all of them.

Use `HTTPClient` itself for a request that those classes do not cover.

<span id="construct-a-client"></span>

## Send a request yourself

`client` is an `httpx2.Client`, and `asynclient` is an `httpx2.AsyncClient`. Each opens on first use, and adds the
address of the Server and your credential, so pass a relative address.

=== "Python"

    ```python
    from canfar.client import HTTPClient

    with HTTPClient(timeout=60) as http:
        reply = http.client.get("context")
        print(reply.json()["cores"])
    ```

=== "Async Python"

    ```python
    from canfar.client import HTTPClient

    async with HTTPClient(timeout=60) as http:
        reply = await http.asynclient.get("context")
        print(reply.json()["cores"])
    ```

`with` closes the connections of `client`, and `async with` closes those of `asynclient`. In a script,
[wrap the asynchronous code in a function](async_session.md#run-in-a-notebook-or-a-script).

`timeout` limits each wait for the Server, not the run time of a Session. The synchronous client also waits at
most `timeout` seconds for a free connection. The asynchronous client waits for one without a limit, so many
queued requests do not time out on your side.

<span id="credential-precedence-and-lifecycle"></span>
<span id="authentication-modes"></span>
<span id="authentication-expiry"></span>

## Credentials { #credentials }

A client uses the first credential that it finds: `token`, then `certificate`, then the saved Authentication
Record of `authentication_idp`, then the active one. To
[give a program a token](../cli/authentication-contexts.md#token) instead of your saved login, pass `token` and
`url`, or set `CANFAR_TOKEN` and `CANFAR_URL`:

```python
from canfar.sessions import Session

with Session(token="TOKEN", url="https://ws-uv.canfar.net/skaha/v1") as session:
    print(session.fetch())
```

A `token` or a `certificate` replaces your saved login for this client only:

- It needs `url`, the address of the Server with its API version. Without `url`, or with a `certificate` that
  has expired, the constructor raises `pydantic.ValidationError`.
- The client never saves it or refreshes it, and nothing checks when a `token` expires.
- An empty `token` counts as no token.

Without them, the client reads the saved Authentication Record when you first use `client` or `asynclient`:

- If an OpenID Connect (OIDC) token has expired, the client refreshes it and saves the new token.
- If the certificate file is missing or damaged, or the record has no refresh token, that first use raises a
  [login error](exceptions.md#login-errors).
- If the certificate or the refresh token has expired, the first request raises a login error. The client sends
  the Server nothing.

<span id="share-a-connection-pool"></span>

## Share connections between clients { #share-connections }

A service that calls the Science Platform for many users can give one `transport` to every client. The clients
then share its connections:

=== "Python"

    ```python
    import httpx2

    from canfar.sessions import Session

    tokens = ["TOKEN_OF_FIRST_USER", "TOKEN_OF_SECOND_USER"]
    transport = httpx2.HTTPTransport(limits=httpx2.Limits(max_connections=64))
    for token in tokens:
        with Session(
            token=token,
            url="https://ws-uv.canfar.net/skaha/v1",
            transport=transport,
        ) as session:
            print(session.fetch())
    transport.close()
    ```

=== "Async Python"

    ```python
    import asyncio

    import httpx2

    from canfar.sessions import AsyncSession


    async def sessions_of(token: str, transport: httpx2.AsyncBaseTransport) -> list:
        async with AsyncSession(
            token=token,
            url="https://ws-uv.canfar.net/skaha/v1",
            transport=transport,
        ) as session:
            return await session.fetch()


    async def main() -> None:
        tokens = ["TOKEN_OF_FIRST_USER", "TOKEN_OF_SECOND_USER"]
        limits = httpx2.Limits(max_connections=64)
        transport = httpx2.AsyncHTTPTransport(limits=limits)
        print(await asyncio.gather(*(sessions_of(token, transport) for token in tokens)))
        await transport.aclose()


    asyncio.run(main())
    ```

These rules hold for a transport of your own:

- Pass an `httpx2.BaseTransport` for synchronous requests, and an `httpx2.AsyncBaseTransport` for asynchronous
  ones. The wrong kind raises `TypeError` when you first use `client` or `asynclient`.
- A client never closes your transport. Close it when your service stops.
- The transport sets the number of connections, and `concurrency` has no effect. `timeout` still applies to each
  request.
- A transport works with tokens only. A `certificate`, or a saved login with a certificate, raises `ValueError`.
- `transport` is an argument of the constructor only. No environment variable sets it.

## Test without a Server { #test-without-a-server }

To test code that calls the client, pass an `httpx2.MockTransport`. It sends each request to a function of yours,
which returns the reply. Pass a `token` and a `url` as well, so that the client does not read your saved login.
Any text works as the token.

```python title="test_launch.py"
import httpx2
import pytest

from canfar.exceptions.session import SessionRequestError
from canfar.sessions import Session


def launch(session: Session) -> str:
    """Launch one notebook and return its Session ID. This is the code to test."""
    ids = session.create(
        name="my-analysis",
        image="skaha/astroml:latest",
        kind="notebook",
        errors="raise",
    )
    return ids[0]


def mock_session(handler) -> Session:
    """Return a client that sends every request to the handler."""
    return Session(
        token="test-token",
        url="https://example.test/skaha/v1",
        transport=httpx2.MockTransport(handler),
    )


def test_launch_returns_the_id() -> None:
    seen = []

    def accept(request: httpx2.Request) -> httpx2.Response:
        seen.append(request)
        return httpx2.Response(200, text="ikvp1jtp")

    with mock_session(accept) as session:
        assert launch(session) == "ikvp1jtp"
    assert seen[0].method == "POST"
    assert seen[0].url.params["image"] == "images.canfar.net/skaha/astroml:latest"


def test_launch_raises_when_the_server_refuses() -> None:
    def refuse(request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(400, text="image not found")

    with mock_session(refuse) as session, pytest.raises(SessionRequestError) as caught:
        launch(session)
    assert caught.value.errors[1].response.text == "image not found"
```

`pytest` runs both tests of this file. To run them in a notebook, call them:

```python
test_launch_returns_the_id()
test_launch_raises_when_the_server_refuses()
```

`httpx2.MockTransport` fits `AsyncSession` and the other clients too. `Overview` uses your transport only in
clients after v1.6.0.

Your function sees these requests, each below the `url` of the client:

| Method | Request | Reply to return |
| --- | --- | --- |
| `create()` | `POST session`, with the settings in the query | The Session ID as text |
| `fetch()` | `GET session` | A JSON list of records |
| `stats()` | `GET session` with `view=stats` | One JSON record |
| `info()` | `GET session/SESSION_ID` | One JSON record |
| `logs()`, `events()` | `GET session/SESSION_ID` with `view=logs` or `view=events` | Text |
| `destroy()` | `DELETE session/SESSION_ID` | Status 200 |
| `renew()` | `POST session/SESSION_ID` with `action=renew` | Status 200 |

`destroy_with()` first lists the Sessions as `fetch()` does, and then deletes each match as `destroy()` does.

<span id="logging"></span>
<span id="error-handling"></span>
<span id="debug-logging"></span>

## Errors and logging

A reply with a status of 400 or above raises `httpx2.HTTPStatusError`, unless you set `raise_http_errors=False`.
[Exceptions](exceptions.md) lists every error and what to do about it.

To see what the client sends and receives, call `canfar.configure_logging("debug")` before the first request. The
messages go to standard error, and [Logging](../cli/logging.md) lists the other levels. Without an argument, the
function uses `CANFAR_LOGLEVEL`, or else shows only critical messages. If you never call the function, Python
prints warnings and errors.

Do not log tokens, certificates, or Authentication Records yourself.

<span id="configuration-editing"></span>
<span id="configuration"></span>

To change a setting of your configuration file, see [Change a setting](configuration.md#edit).

<span id="api-reference"></span>

::: canfar.client.HTTPClient
