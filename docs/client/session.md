# Session API

`Session` launches, lists, renews, and deletes your Sessions from Python, one request after the other. An ID from
`create()` means that the Server accepted the launch, not that the Session runs.

[`AsyncSession`](async_session.md) has the same methods and sends many requests at the same time. `Session`
inherits its credentials, timeouts, and transports from [`HTTPClient`](client.md).

<span id="return-shapes-and-failure-behavior"></span>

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

The last column describes the default, `errors="ignore"`, which also logs each failure. Invalid arguments and
[login errors](exceptions.md#login-errors) always raise, before the client sends anything.

## Raise on failures

With the default, a launch that the Server refuses looks like an empty list. To get an exception instead, pass
`errors="raise"` to one call or to `Session()`, or set `CANFAR_ERRORS=raise` for every new client. A call wins
over the client, and the client over the variable. `fetch()`, `stats()`, and `connect()` have no such argument.

The method still sends all its requests. Then it raises
[`SessionRequestError`][canfar.exceptions.session.SessionRequestError], which holds what worked in `results` and
each failure in `errors`. [Handle a failed launch](examples.md#handle-failures) has a complete recipe.

<span id="create-and-manage-a-session"></span>
<span id="creating-sessions"></span>
<span id="renew-an-interactive-session"></span>
<span id="select-sessions-for-cleanup"></span>

::: canfar.sessions.Session
