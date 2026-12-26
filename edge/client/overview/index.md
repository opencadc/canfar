# Overview API

`Overview` asks a Server whether it reports itself as available. Use it to check a Server before you send other requests.

`availability()` reads the availability document of the Virtual Observatory Support Interfaces (VOSI). When the reply is empty or does not say, it returns `False` and logs a message. `Overview` takes the credentials and settings of [`HTTPClient`](<https://www.opencadc.org/canfar/edge/client/client/index.md>).

This script stops when the Server is down:

```python
import sys

from canfar.overview import Overview

with Overview() as overview:
    if not overview.availability():
        sys.exit("The Server is not available.")
```

If the Server does not answer at all, `availability()` raises an `httpx2.HTTPError`, which also ends the script.

[Up to v1.6.0](<https://www.opencadc.org/canfar/edge/client/updates/index.md#after-v160>), `Overview` ignores the `transport` that you pass and sends real requests.

## canfar.overview.Overview

```python
Overview(
    *,
    transport: BaseTransport | AsyncBaseTransport | None = None,
    **values: Any,
)
```

Bases: `HTTPClient`

Ask a Science Platform Server whether it is available.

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
| `availability` | Check whether the Server reports itself as available. |

### availability

```python
availability() -> bool
```

Check whether the Server reports itself as available.

Returns:

| Type | Description |
| --- | --- |
| `bool` | `True` if it does. `False` if it says no, or if its reply is empty or does not say. |

Raises:

| Type | Description |
| --- | --- |
| `httpx2.HTTPError` | The request failed, or the Server refused it. |
| `xml.etree.ElementTree.ParseError` | The reply is not valid XML. |

Examples:

```pycon
>>> from canfar.overview import Overview
>>> with Overview() as overview:
...     print(overview.availability())
True
```
