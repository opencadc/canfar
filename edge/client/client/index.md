# HTTPClient

`HTTPClient` holds the connection to one Science Platform Server: its address, your credential, the timeouts, and the `httpx2` clients that send the requests. `Session`, `AsyncSession`, `Images`, `Context`, and `Overview` inherit it, so the settings below work on all of them.

Use `HTTPClient` itself for a request that those classes do not cover.

## Send a request yourself

`client` is an `httpx2.Client`, and `asynclient` is an `httpx2.AsyncClient`. Each opens on first use, and adds the address of the Server and your credential, so pass a relative address.

```python
from canfar.client import HTTPClient

with HTTPClient(timeout=60) as http:
    reply = http.client.get("context")
    print(reply.json()["cores"])
```

```python
from canfar.client import HTTPClient

async with HTTPClient(timeout=60) as http:
    reply = await http.asynclient.get("context")
    print(reply.json()["cores"])
```

`with` closes the connections of `client`, and `async with` closes those of `asynclient`. In a script, [wrap the asynchronous code in a function](<https://www.opencadc.org/canfar/edge/client/async_session/index.md#run-in-a-notebook-or-a-script>).

`timeout` limits each wait for the Server, not the run time of a Session. The synchronous client also waits at most `timeout` seconds for a free connection. The asynchronous client waits for one without a limit, so many queued requests do not time out on your side.

## Credentials

[Give a program a token](<https://www.opencadc.org/canfar/edge/cli/authentication-contexts/index.md#token>) shows how to replace your saved login for one client. The reference below has the order of the credentials. If a `certificate` has expired, or `token` or `certificate` comes without `url`, the constructor raises `pydantic.ValidationError`.

Without a `token` or a `certificate`, the client reads the saved Authentication Record when you first use `client` or `asynclient`:

- If an OpenID Connect (OIDC) token has expired, the client refreshes it and saves the new token.
- If the certificate file is missing or damaged, or the record has no refresh token, that first use raises a [login error](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#login-errors>).
- If the certificate or the refresh token has expired, the first request raises a login error. The client sends the Server nothing.

## Share connections between clients

A service that calls the Science Platform for many users can give one `transport` to every client. The clients then share its connections:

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

- Pass an `httpx2.BaseTransport` for synchronous requests, and an `httpx2.AsyncBaseTransport` for asynchronous ones. The wrong kind raises `TypeError` when you first use `client` or `asynclient`.
- A client never closes your transport. Close it when your service stops.
- The transport sets the number of connections, and `concurrency` has no effect. `timeout` still applies to each request.
- A transport works with tokens only. A `certificate`, or a saved login with a certificate, raises `ValueError`.
- `transport` is an argument of the constructor only. No environment variable sets it.

## Test without a Server

To test code that calls the client, pass an `httpx2.MockTransport`. It sends each request to a function of yours, which returns the reply. Pass a `token` and a `url` as well, so that the client does not read your saved login. Any text works as the token.

test\_launch.py

```python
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

`httpx2.MockTransport` fits `AsyncSession` and the other clients too. `Overview` uses your transport only in clients after v1.6.0.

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

## Errors and logging

A reply with a status of 400 or above raises `httpx2.HTTPStatusError`, unless you set `raise_http_errors=False`. [Exceptions](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md>) lists every error and what to do about it.

To see what the client sends and receives, call `canfar.configure_logging("debug")` before the first request. The messages go to standard error, and [Logging](<https://www.opencadc.org/canfar/edge/cli/logging/index.md>) lists the other levels. Without an argument, the function uses `CANFAR_LOGLEVEL`, or else shows only critical messages. If you never call the function, Python prints warnings and errors.

Do not log tokens, certificates, or Authentication Records yourself.

To change a setting of your configuration file, see [Change a setting](<https://www.opencadc.org/canfar/edge/client/configuration/index.md#edit>).

## canfar.client.HTTPClient

```python
HTTPClient(
    *,
    transport: BaseTransport | AsyncBaseTransport | None = None,
    **values: Any,
)
```

Bases: `BaseSettings`

Base of all CANFAR clients, with the connection to one Science Platform Server.

`Session`, `AsyncSession`, `Images`, `Context` and `Overview` inherit everything below. Use `HTTPClient` itself for an address of the Server that they do not cover.

Each field in the table is a keyword argument. It can also come from an environment variable, which is `CANFAR_` and the name in capitals, such as `CANFAR_TIMEOUT`. If you set both, the client uses the argument. It ignores a name that is not in the table, without an error.

The client uses the first credential that it finds:

1. `token`, which needs `url`.
2. `certificate`, which needs `url`.
3. The saved Authentication Record that `authentication_idp` names.
4. The active Authentication Record, which `canfar auth show` prints.

The client connects with the first request. A `with` block closes the connections of `client`, and `async with` closes those of `asynclient`. Closing a client does not end any Session.

Examples:

```pycon
>>> from canfar.client import HTTPClient
>>> with HTTPClient(timeout=60) as http:
...     context = http.client.get("context").json()
...     print(context["maxInteractiveSessions"])
5
```

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `transport` | `BaseTransport \| AsyncBaseTransport \| None` | Your own `httpx2` transport for all requests, such as an `httpx2.MockTransport` in a test, or one connection pool for several clients. The client never closes it. It works with tokens only, and no environment variable can set it. | `None` |
| `**values` | `Any` | The fields in the table below. | `{}` |

Raises:

| Type | Description |
| --- | --- |
| `pydantic.ValidationError` | A value is out of range, `token` or `certificate` comes without `url`, `certificate` is not a certificate, or a value in your configuration file is wrong. |
| `FileNotFoundError` | The `certificate` file does not exist. |
| `PermissionError` | You may not read `certificate`, or your configuration file. |
| `canfar.config.migration.ConfigResetRequiredError` | Your configuration file is damaged, or comes from another version of CANFAR. |
| `pydantic_settings.SettingsError` | The `CANFAR_*` variable for a group of settings is not JSON. |
| `ValueError` | The client would use an X.509 certificate, which does not work with `transport`. Pass a `token` instead. |

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `token` | `SecretStr \| None` | Bearer token to use instead of a saved Authentication Record. It needs `url`. If you also set `certificate`, the client uses the token. An empty text counts as no token, so the client uses the saved record. | `None` |
| `certificate` | `Path \| None` | PEM file with an X.509 certificate and its key, to use instead of a saved Authentication Record. It needs `url`. | `None` |
| `url` | `AnyHttpUrl \| None` | Address of the Server with its API version, such as `https://ws-uv.canfar.net/skaha/v1`. `None` uses the active Server. | `None` |
| `authentication_idp` | `str \| None` | Identity Provider whose saved Authentication Record this client uses, such as `cadc`. `None` uses the active one. If it has no record, the client sends no credential, and the Server refuses most requests with HTTP status 401. | `None` |
| `timeout` | `int` | Seconds that a request waits while the Server connects, takes data or sends data. The whole request can take longer. An async request waits for a free connection without a limit. Limits: \> 0, ≤ 300. | `30` |
| `concurrency` | `int` | Largest number of connections that `asynclient` opens at the same time. `client` ignores it, and so does your own `transport`. Limits: ≥ 1, ≤ 128. | `32` |
| `raise_http_errors` | `bool` | Raise `httpx2.HTTPStatusError` for a 4xx or 5xx reply. With `False`, `Session.create()` returns the text of such a reply as an ID, and `Session.destroy()` reports `True`. Turn it off only to read replies from `client` or `asynclient` yourself. | `True` |
| `config` | `Configuration` | Saved Authentication Records, Servers and selections. The default reads your configuration file. | `Configuration()` |

Methods:

| Name | Description |
| --- | --- |
| `build` | Create a client for one Identity Provider and one Server. |

### transport

```python
transport: BaseTransport | AsyncBaseTransport | None
```

The `transport` given to the constructor, or `None`.

### refresh\_lock

```python
refresh_lock: asyncio.Lock
```

The lock that lets only one async request at a time renew the token.

### client

```python
client: Client
```

The `httpx2.Client` for synchronous requests, opened on first use.

It adds the address of the Server, your credential and `timeout`, so pass relative addresses such as `"session"`. If the saved credential has expired and the client cannot renew it, the first request raises a [login error](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#login-errors> "Login errors").

Raises:

| Type | Description |
| --- | --- |
| `canfar.server.ServerSelectorError` | No Server is selected. |
| `canfar.exceptions.context.AuthRequiredError` | The saved certificate does not exist, or the client can no longer renew the saved token. |
| `canfar.exceptions.context.AuthContextError` | The saved certificate is damaged, or you may not read it. |
| `ssl.SSLError` | `certificate` does not hold the key of its certificate. |
| `TypeError` | `transport` is not an `httpx2.BaseTransport`. |

### asynclient

```python
asynclient: AsyncClient
```

The `httpx2.AsyncClient` for `await`, opened on first use.

It adds the address of the Server, your credential and `timeout`, so pass relative addresses such as `"session"`. If the saved credential has expired and the client cannot renew it, the first request raises a [login error](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#login-errors> "Login errors").

Raises:

| Type | Description |
| --- | --- |
| `canfar.server.ServerSelectorError` | No Server is selected. |
| `canfar.exceptions.context.AuthRequiredError` | The saved certificate does not exist, or the client can no longer renew the saved token. |
| `canfar.exceptions.context.AuthContextError` | The saved certificate is damaged, or you may not read it. |
| `ssl.SSLError` | `certificate` does not hold the key of its certificate. |
| `TypeError` | `transport` is not an `httpx2.AsyncBaseTransport`. |

### uses\_runtime\_credentials

```python
uses_runtime_credentials: bool
```

Whether `token` or `certificate` replaces the saved credential.

### authentication\_record

```python
authentication_record: AuthenticationCredential | None
```

The saved Authentication Record that this client selects, or `None`.

It is `None` when the Identity Provider has no record, or when the record names no certificate file. `token` and `certificate` do not change it.

### build

```python
build(
    *,
    config: Configuration,
    authentication_idp: str,
    url: Any,
    token: Any = None,
    certificate: Any = None,
    **extra: Any,
) -> Self
```

Create a client for one Identity Provider and one Server.

If you do not pass `token` and `certificate`, the client still reads `CANFAR_TOKEN` and `CANFAR_CERTIFICATE`.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `config` | `Configuration` | Saved Authentication Records and Servers. | *required* |
| `authentication_idp` | `str` | Identity Provider whose saved record the client uses. | *required* |
| `url` | `Any` | Address of the Server with its API version. | *required* |
| `token` | `Any` | Bearer token to use instead of the saved record. | `None` |
| `certificate` | `Any` | PEM file to use instead of the saved record. | `None` |
| `**extra` | `Any` | Other fields of the client. | `{}` |

Returns:

| Type | Description |
| --- | --- |
| `Self` | A client of the class that you call this on. |

Raises:

| Type | Description |
| --- | --- |
| `pydantic.ValidationError` | The constructor refuses a value. |
