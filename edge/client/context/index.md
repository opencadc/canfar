# Context API

`Context` reads what a Server offers to Sessions: cores, memory, GPUs, and the number of interactive Sessions. Use it to choose `cores`, `ram`, and `gpu` for `Session.create()`.

A fixed amount must be one of the `options` in the reply, or the Server refuses the launch.

## Read the limits as ranges

[`ServerResources.from_context()`](<https://www.opencadc.org/canfar/edge/client/models/http/index.md#canfar.models.http.ServerResources.from_context> "            from_context            classmethod   ") turns the reply into ranges. The discovery of Servers does the same, and saves the result as the `resources` of each Server:

```python
from canfar.context import Context
from canfar.models.http import ServerResources

with Context() as context:
    reply = context.resources()
limits = ServerResources.from_context(reply)
print(limits.flexible.cores)
print(limits.fixed.ram)
print(reply["memoryGB"]["options"][:5])
```

A Server with the default limits prints:

```text
1-8
1-192
[1, 2, 4, 6, 8]
```

`flexible.cores` runs from the guaranteed share to the limit of a flexible Session. `fixed.ram` runs from the smallest to the largest option in GB, and the Server can refuse an amount between them. In this example, 3 GB is not an option.

A limit that the Server does not advertise is `None`. `from_context()` raises `ValueError` when the reply holds no limit that it recognizes, as from older platform versions.

## canfar.context.Context

```python
Context(
    *,
    transport: BaseTransport | AsyncBaseTransport | None = None,
    **values: Any,
)
```

Bases: `HTTPClient`

Read what a Science Platform Server offers to Sessions.

The method can also raise [login errors](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#login-errors> "Login errors").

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
| `resources` | Get the CPU, memory and GPU amounts that a Session can request. |

### resources

```python
resources() -> dict[str, Any]
```

Get the CPU, memory and GPU amounts that a Session can request.

Returns:

| Type | Description |
| --- | --- |
| `dict[str, Any]` | The reply of the Server, unchanged. `cores` and `memoryGB` hold the guaranteed share of a flexible Session as `defaultRequest`, its limit as `defaultLimit`, and the amounts for a fixed Session as `options`. `gpus` holds the possible GPU counts, and `maxInteractiveSessions` is the number of interactive Sessions that you can have. A Server can leave out keys. [`ServerResources.from_context`](<https://www.opencadc.org/canfar/edge/client/models/http/index.md#canfar.models.http.ServerResources.from_context> "            from_context            classmethod   ") turns the reply into ranges. |

Raises:

| Type | Description |
| --- | --- |
| `httpx2.HTTPError` | The request failed, or the Server refused it. |
| `json.JSONDecodeError` | The reply is not JSON. |

Examples:

```pycon
>>> from canfar.context import Context
>>> with Context() as context:
...     memory = context.resources()["memoryGB"]
...     print(memory["defaultLimit"], max(memory["options"]))
32 192
```
