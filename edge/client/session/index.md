# Session API

`Session` launches, lists, renews, and deletes your Sessions from Python, one request after the other. An ID from `create()` means that the Server accepted the launch, not that the Session runs.

[`AsyncSession`](<https://www.opencadc.org/canfar/edge/client/async_session/index.md>) has the same methods and sends many requests at the same time. `Session` inherits its credentials, timeouts, and transports from [`HTTPClient`](<https://www.opencadc.org/canfar/edge/client/client/index.md>).

## What the methods return

| Method | Returns | If a request fails |
| --- | --- | --- |
| `create()` | `list[str]`, the IDs of the Sessions that the Server accepted | No ID for that replica. If all fail, the list is `[]`. |
| `fetch()`, `stats()` | A list of records, or one dictionary | Raises `httpx2.HTTPError` |
| `info()` | `list[dict]`, one record for each Session | No record for that Session |
| `logs()` | `dict[str, str]`, the output by Session ID | No entry for that Session |
| `events()` | `list[dict[str, str]]`, one dictionary for each Session | No entry for that Session |
| `destroy()`, `destroy_with()`, `renew()` | `dict[str, bool]` by Session ID | `False` for that Session. `destroy_with()` raises `httpx2.HTTPError` if it cannot list your Sessions. |
| `connect()` | `None` | The Session does not open |

The last column describes the default, `errors="ignore"`, which also logs each failure. Invalid arguments and [login errors](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#login-errors>) always raise, before the client sends anything.

## Raise on failures

With the default, a launch that the Server refuses looks like an empty list. To get an exception instead, pass `errors="raise"` to one call or to `Session()`, or set `CANFAR_ERRORS=raise` for every new client. A call wins over the client, and the client over the variable. `fetch()`, `stats()`, and `connect()` have no such argument.

The method still sends all its requests. Then it raises [`SessionRequestError`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.exceptions.session.SessionRequestError> "            canfar.exceptions.session.SessionRequestError"), which holds what worked in `results` and each failure in `errors`. [Handle a failed launch](<https://www.opencadc.org/canfar/edge/client/examples/index.md#handle-failures>) has a complete recipe.

## canfar.sessions.Session

```python
Session(
    *,
    transport: BaseTransport | AsyncBaseTransport | None = None,
    **values: Any,
)
```

Bases: `HTTPClient`

Create, monitor and delete your Sessions, one request at a time.

[`AsyncSession`](<https://www.opencadc.org/canfar/edge/client/async_session/index.md#canfar.sessions.AsyncSession> "            canfar.sessions.AsyncSession") has the same methods for programs that use `asyncio`.

Methods that take `errors` send one request for each Session ID or replica, and send them all even when some fail. The setting decides what happens to a request that fails in the network or that the Server refuses:

- `"ignore"`, the default, leaves it out of the result, or reports `False` for it. It also logs an error, which Python prints by default.
- `"raise"` raises [`SessionRequestError`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.exceptions.session.SessionRequestError> "            canfar.exceptions.session.SessionRequestError") after the last request. The exception holds the results of the other requests.

Invalid arguments and [login errors](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#login-errors> "Login errors") raise under both settings. A token or certificate that the Server does not accept counts as a refused request, with HTTP status 401.

Examples:

Run a command, wait for its end, read its output and clean up. When a request fails, this stops with an error and leaves the Session as it is:

```pycon
>>> import time
>>> from canfar.sessions import Session
>>> with Session(errors="raise") as session:
...     ids = session.create(
...         "fit-m31",
...         "skaha/astroml:latest",
...         cmd="python",
...         args="/arc/projects/m31/fit.py",
...     )
...     while session.info(ids)[0]["status"] in {"Pending", "Running"}:
...         time.sleep(30)
...     print(session.logs(ids))
...     print(session.destroy(ids))
{'ikvp1jtp': 'chi2 = 1.02'}
{'ikvp1jtp': True}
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
| `errors` | `Literal['ignore', 'raise']` | Policy for failed requests. `"ignore"` logs them and returns the other results. `"raise"` raises `SessionRequestError` after the last request. | `'ignore'` |

Methods:

| Name | Description |
| --- | --- |
| `fetch` | List your Sessions. |
| `stats` | Get the load of the whole platform. |
| `info` | Get the current details of one or more Sessions. |
| `logs` | Get the logs of one or more Sessions. |
| `create` | Create a canfar session. |
| `events` | Get the events of one or more Sessions. |
| `destroy` | Delete one or more Sessions. |
| `renew` | Renew Sessions before they expire. |
| `destroy_with` | Delete the Sessions whose names match a prefix. |
| `connect` | Open running Sessions in your web browser. |

### fetch

```python
fetch(
    kind: Kind | None = None, status: Status | None = None
) -> list[dict[str, str]]
```

List your Sessions.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `kind` | `Kind \| None` | Keep only this [kind](<https://www.opencadc.org/canfar/edge/client/models/types/index.md#canfar.models.types.Kind> "            canfar.models.types.Kind            module-attribute   ") of Session. `None` keeps all kinds. | `None` |
| `status` | `Status \| None` | Keep only Sessions with this [status](<https://www.opencadc.org/canfar/edge/client/models/types/index.md#canfar.models.types.Status> "            canfar.models.types.Status            module-attribute   "). `None` keeps them all. | `None` |

Returns:

| Type | Description |
| --- | --- |
| `list[dict[str, str]]` | One record for each Session, as the Server sends it, or an empty list. [`FetchResponse`](<https://www.opencadc.org/canfar/edge/client/models/session/index.md#canfar.models.session.FetchResponse> "            canfar.models.session.FetchResponse") describes the keys. |

Raises:

| Type | Description |
| --- | --- |
| `httpx2.HTTPError` | The request failed, or the Server refused it. `errors` does not apply here. |
| `json.JSONDecodeError` | The reply is not JSON. |
| `pydantic.ValidationError` | `kind` or `status` is not a known value. |

Examples:

```pycon
>>> from canfar.sessions import Session
>>> with Session() as session:
...     notebooks = session.fetch(kind="notebook", status="Running")
...     for record in notebooks:
...         print(record["id"], record["name"])
ikvp1jtp explore-m31
```

### stats

```python
stats() -> dict[str, Any]
```

Get the load of the whole platform.

Returns:

| Type | Description |
| --- | --- |
| `dict[str, Any]` | The statistics as the Server sends them. `cores` and `ram` hold what the Server has set aside for Sessions and what it has in total. `gpu` is there only when the Server reports GPUs. |

Raises:

| Type | Description |
| --- | --- |
| `httpx2.HTTPError` | The request failed, or the Server refused it. `errors` does not apply here. |
| `json.JSONDecodeError` | The reply is not JSON. |

Examples:

```pycon
>>> from canfar.sessions import Session
>>> with Session() as session:
...     load = session.stats()
...     print(load["cores"]["requestedCPUCores"], "cores requested")
873.25 cores requested
```

### info

```python
info(
    ids: list[str] | str, *, errors: Literal["ignore", "raise"] | None = None
) -> list[dict[str, Any]]
```

Get the current details of one or more Sessions.

The Server deletes a finished Session after a while, by default after one hour for `headless` and after one day for the other kinds. Read its [`logs`](<https://www.opencadc.org/canfar/edge/client/session/index.md#canfar.sessions.Session.logs> "            logs") before that. Afterwards they are gone, and this request fails with HTTP status 404.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `ids` | `list[str] \| str` | One Session ID, or a list of them. | *required* |
| `errors` | `Literal['ignore', 'raise'] \| None` | Failure policy for this call. `None` uses the client's `errors`. | `None` |

Returns:

| Type | Description |
| --- | --- |
| `list[dict[str, Any]]` | One record for each Session whose request succeeded, in the order of `ids`. `status` tells whether the Session runs, and `expiryTime` when it ends. [`FetchResponse`](<https://www.opencadc.org/canfar/edge/client/models/session/index.md#canfar.models.session.FetchResponse> "            canfar.models.session.FetchResponse") describes the other keys. |

Raises:

| Type | Description |
| --- | --- |
| `canfar.exceptions.session.SessionRequestError` | `errors` is `"raise"` and a request failed. `results` holds the other records. |
| `json.JSONDecodeError` | A reply is not JSON, such as the maintenance page of a proxy. `errors` does not apply here, and the other records are lost. |

Examples:

```pycon
>>> from canfar.sessions import Session
>>> with Session() as session:
...     for record in session.info(["hjko98yg", "ikvp1jtp"]):
...         print(record["id"], record["status"])
hjko98yg Completed
ikvp1jtp Running
```

### logs

```python
logs(
    ids: list[str] | str,
    verbose: bool = False,
    *,
    errors: Literal["ignore", "raise"] | None = None,
) -> dict[str, str] | None
```

Get the logs of one or more Sessions.

The logs are what a Session has printed to its standard output and standard error. They are empty before the Session runs, and after the Server has deleted it.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `ids` | `list[str] \| str` | One Session ID, or a list of them. | *required* |
| `verbose` | `bool` | Send the logs to the `canfar.sessions` logger instead of returning them. `canfar.configure_logging("info")` makes them visible. | `False` |
| `errors` | `Literal['ignore', 'raise'] \| None` | Failure policy for this call. `None` uses the client's `errors`. | `None` |

Returns:

| Type | Description |
| --- | --- |
| `dict[str, str] \| None` | The logs by Session ID, without the Sessions whose request failed. `None` with `verbose=True`. |

Raises:

| Type | Description |
| --- | --- |
| `canfar.exceptions.session.SessionRequestError` | `errors` is `"raise"` and a request failed. `results` holds the other logs. |

Examples:

```pycon
>>> from canfar.sessions import Session
>>> with Session() as session:
...     texts = session.logs("ikvp1jtp")
...     print(texts["ikvp1jtp"])
chi2 = 1.02
```

### create

```python
create(
    name: str | CreateRequest,
    image: str | None = None,
    cores: int | None = None,
    ram: int | None = None,
    kind: Kind = "headless",
    gpu: int | None = None,
    cmd: str | None = None,
    args: str | None = None,
    env: dict[str, Any] | None = None,
    replicas: int = 1,
    *,
    private: bool = False,
    errors: Literal["ignore", "raise"] | None = None,
) -> list[str]
```

Create a canfar session.

An ID in the result means that the Server accepted the request, not that the Session runs already. Check its status with [`info`](<https://www.opencadc.org/canfar/edge/client/session/index.md#canfar.sessions.Session.info> "            info"), and read its [`events`](<https://www.opencadc.org/canfar/edge/client/session/index.md#canfar.sessions.Session.events> "            events") when it stays `Pending`.

Without `cores` and `ram`, the Session is flexible. It starts with a small guaranteed share, and uses free capacity up to a limit of the Server. With both, the Session is fixed. It starts when that much is free, keeps it, and gets no more. With only one of them, the other stays flexible. [`Context.resources`](<https://www.opencadc.org/canfar/edge/client/context/index.md#canfar.context.Context.resources> "            resources") lists the amounts that the Server offers.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `name` | `str \| CreateRequest` | Name of the Session, made of letters, digits and hyphens. The Server stores it in lower case. With several `replicas`, each name ends with a number, such as `fit-m31-1`. You can pass a [`CreateRequest`](<https://www.opencadc.org/canfar/edge/client/models/session/index.md#canfar.models.session.CreateRequest> "            canfar.models.session.CreateRequest") instead, which replaces all other arguments except `errors`. | *required* |
| `image` | `str \| None` | Container Image, such as `skaha/astroml:latest`. Without a host it comes from `images.canfar.net`, and without a tag it is `latest`. Leave it out only when `name` is a `CreateRequest`. | `None` |
| `cores` | `int \| None` | CPU cores to reserve, from 1 to 256. | `None` |
| `ram` | `int \| None` | Memory to reserve in GB, from 1 to 512. The Server counts `2**30` bytes as 1 GB. | `None` |
| `kind` | `Kind` | [Kind](<https://www.opencadc.org/canfar/edge/client/models/types/index.md#canfar.models.types.Kind> "            canfar.models.types.Kind            module-attribute   ") of Session. `"headless"` runs a command and ends. The other kinds are interactive. | `'headless'` |
| `gpu` | `int \| None` | GPUs to reserve, from 1 to 28. `None` reserves none. | `None` |
| `cmd` | `str \| None` | Command that a `headless` Session runs. `None` runs the default command of the image. | `None` |
| `args` | `str \| None` | Arguments for `cmd`, as one string. | `None` |
| `env` | `dict[str, Any] \| None` | Environment variables for a `headless` Session. | `None` |
| `replicas` | `int` | Number of Sessions to create, from 1 to 256. `desktop` and `firefly` allow only one. Each replica of a `headless` Session finds its number, counted from 1, in the environment variable `REPLICA_ID`, and the total in `REPLICA_COUNT`. | `1` |
| `private` | `bool` | Send your credential for the Container Registry of `image`, which must then name its host. `canfar registry login` saves one. If none is saved, this uses `CANFAR_REGISTRY__USERNAME` and `CANFAR_REGISTRY__SECRET`. | `False` |
| `errors` | `Literal['ignore', 'raise'] \| None` | Failure policy for this call. `None` uses the client's `errors`. | `None` |

Returns:

| Type | Description |
| --- | --- |
| `list[str]` | The Session IDs, in the order of the replicas. With `"ignore"`, the list is shorter when some requests fail, and empty when all fail. |

Raises:

| Type | Description |
| --- | --- |
| `TypeError` | `image` is missing, or `private=True` comes with a `CreateRequest`, which has its own `private`. |
| `pydantic.ValidationError` | A value is out of range or not allowed for this `kind`. Nothing was sent. |
| `canfar.exceptions.session.RegistryCredentialsRequired` | `private` is set, but there is no credential for the host of `image`. Nothing was sent. |
| `canfar.exceptions.session.SessionRequestError` | `errors` is `"raise"` and a request failed. `results` holds the IDs of the Sessions that the Server did create, and `errors` holds the failures by replica number. |

Warns:

| Type | Description |
| --- | --- |
| `UserWarning` | `cores` or `ram` is set for `desktop` or `firefly`, which ignore them. |

Examples:

```pycon
>>> from canfar.sessions import Session
>>> with Session() as session:
...     ids = session.create(
...         "fit-m31",
...         "skaha/astroml:latest",
...         cmd="python",
...         args="/arc/projects/m31/fit.py",
...         replicas=2,
...     )
...     print(ids)
['hjko98yg', 'ikvp1jtp']
```

### events

```python
events(
    ids: str | list[str],
    verbose: bool = False,
    *,
    errors: Literal["ignore", "raise"] | None = None,
) -> list[dict[str, str]] | None
```

Get the events of one or more Sessions.

The events are the steps that the Server took to start a Session. They tell why it stays `Pending`, for example because its image does not exist or because too little capacity is free.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `ids` | `str \| list[str]` | One Session ID, or a list of them. | *required* |
| `verbose` | `bool` | Send the events to the `canfar.sessions` logger instead of returning them. `canfar.configure_logging("info")` makes them visible. | `False` |
| `errors` | `Literal['ignore', 'raise'] \| None` | Failure policy for this call. `None` uses the client's `errors`. | `None` |

Returns:

| Type | Description |
| --- | --- |
| `list[dict[str, str]] \| None` | One dictionary for each Session whose request succeeded, with its ID as the key and its events as the value. `None` with `verbose=True`. |

Raises:

| Type | Description |
| --- | --- |
| `canfar.exceptions.session.SessionRequestError` | `errors` is `"raise"` and a request failed. `results` holds the other events. |

Examples:

```pycon
>>> from canfar.sessions import Session
>>> with Session() as session:
...     for entry in session.events(["hjko98yg", "ikvp1jtp"]):
...         for session_id, text in entry.items():
...             print(session_id, text)
hjko98yg Normal Pulled Successfully pulled image
ikvp1jtp Warning FailedScheduling Insufficient memory
```

### destroy

```python
destroy(
    ids: str | list[str], *, errors: Literal["ignore", "raise"] | None = None
) -> dict[str, bool]
```

Delete one or more Sessions.

This also ends Sessions that are still running, and does not ask for confirmation. You lose `/scratch` and unsaved work. Files under `/arc` stay.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `ids` | `str \| list[str]` | One Session ID, or a list of them. | *required* |
| `errors` | `Literal['ignore', 'raise'] \| None` | Failure policy for this call. `None` uses the client's `errors`. | `None` |

Returns:

| Type | Description |
| --- | --- |
| `dict[str, bool]` | `True` for each Session that the Server deleted and `False` for each request that failed, by Session ID. An ID that the Server does not know counts as deleted. |

Raises:

| Type | Description |
| --- | --- |
| `canfar.exceptions.session.SessionRequestError` | `errors` is `"raise"` and a request failed. The other Sessions are deleted. |

Examples:

```pycon
>>> from canfar.sessions import Session
>>> with Session() as session:
...     print(session.destroy(["hjko98yg", "ikvp1jtp"]))
{'hjko98yg': True, 'ikvp1jtp': True}
```

### renew

```python
renew(
    ids: str | list[str], *, errors: Literal["ignore", "raise"] | None = None
) -> dict[str, bool]
```

Renew Sessions before they expire.

The Server moves the end of each Session to one full lifetime from now. A Session with more time left keeps its end, and still reports `True`. The request fails for a Session that has ended, or that still waits in the queue. The new end is the `expiryTime` in the result of [`info`](<https://www.opencadc.org/canfar/edge/client/session/index.md#canfar.sessions.Session.info> "            info").

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `ids` | `str \| list[str]` | One Session ID, or a list of them. | *required* |
| `errors` | `Literal['ignore', 'raise'] \| None` | Failure policy for this call. `None` uses the client's `errors`. | `None` |

Returns:

| Type | Description |
| --- | --- |
| `dict[str, bool]` | `True` for each Session that the Server renewed and `False` for each request that failed, by Session ID. |

Raises:

| Type | Description |
| --- | --- |
| `canfar.exceptions.session.SessionRequestError` | `errors` is `"raise"` and a request failed. The other Sessions are renewed. |

Examples:

```pycon
>>> from canfar.sessions import Session
>>> with Session() as session:
...     print(session.renew("ikvp1jtp"))
{'ikvp1jtp': True}
```

### destroy\_with

```python
destroy_with(
    prefix: str,
    *,
    kind: Kind = "headless",
    status: Status = "Completed",
    errors: Literal["ignore", "raise"] | None = None,
) -> dict[str, bool]
```

Delete the Sessions whose names match a prefix.

This does not ask for confirmation. It deletes only Sessions of one `kind` and one `status`, by default `headless` Sessions that completed.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `prefix` | `str` | Start of the name. An empty text matches every name. A text with any of `.^$*+?{}[]()\|` is a regular expression instead. It may match anywhere in the name, unless it starts with `^`. Use lower case, as the Server does for all names. | *required* |
| `kind` | `Kind` | Delete only this [kind](<https://www.opencadc.org/canfar/edge/client/models/types/index.md#canfar.models.types.Kind> "            canfar.models.types.Kind            module-attribute   ") of Session. | `'headless'` |
| `status` | `Status` | Delete only Sessions with this [status](<https://www.opencadc.org/canfar/edge/client/models/types/index.md#canfar.models.types.Status> "            canfar.models.types.Status            module-attribute   "). | `'Completed'` |
| `errors` | `Literal['ignore', 'raise'] \| None` | Failure policy for this call. `None` uses the client's `errors`. | `None` |

Returns:

| Type | Description |
| --- | --- |
| `dict[str, bool]` | `True` for each Session that the Server deleted and `False` for each deletion that failed, by Session ID. The dictionary is empty when no name matched. |

Raises:

| Type | Description |
| --- | --- |
| `ValueError` | `prefix` is not a valid regular expression. Nothing was sent. |
| `pydantic.ValidationError` | `kind` or `status` is not a known value. Nothing was sent. |
| `httpx2.HTTPError` | The request for the list of Sessions failed. Nothing was deleted, and `errors` does not apply here. |
| `json.JSONDecodeError` | The list of Sessions is not JSON. Nothing was deleted. |
| `canfar.exceptions.session.SessionRequestError` | `errors` is `"raise"` and a deletion failed. The other Sessions are deleted. |

Examples:

```pycon
>>> from canfar.sessions import Session
>>> with Session() as session:
...     print(session.destroy_with("fit-m31"))
...     print(session.destroy_with("^fit-.*-old$", status="Failed"))
{'hjko98yg': True, 'ikvp1jtp': True}
{}
```

### connect

```python
connect(ids: list[str] | str) -> None
```

Open running Sessions in your web browser.

This skips a Session that does not run yet, and logs a warning.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `ids` | `list[str] \| str` | One Session ID, or a list of them. | *required* |

Raises:

| Type | Description |
| --- | --- |
| `canfar.exceptions.session.SessionRequestError` | The client's `errors` is `"raise"` and a request failed. Nothing was opened. |
| `json.JSONDecodeError` | A reply is not JSON. Nothing was opened. |

Examples:

```pycon
>>> from canfar.sessions import Session
>>> with Session() as session:
...     session.connect("ikvp1jtp")
```
