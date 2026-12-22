# Session API

`Session` launches, lists, renews, and deletes your Sessions from Python, one request after the other. An ID from
`create()` means that the Server accepted the launch, not that the Session runs.

Read the version of this page that [matches your installed client](get-started.md#install).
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
each failure in `errors`:

```python
from canfar.exceptions.session import SessionRequestError
from canfar.sessions import Session

with Session() as session:
    try:
        ids = session.create(
            name="fit",
            image="skaha/astroml:latest",
            cmd="env",
            replicas=5,
            errors="raise",
        )
    except SessionRequestError as error:
        ids = error.results
        print("Failed replicas:", list(error.errors))
    print(ids)
```

If replicas 2 and 5 fail, this prints:

```text
Failed replicas: [2, 5]
['ikvp1jtp', 'hjko98yg', 'mrjdtbn9']
```

`errors` holds an `httpx2.HTTPError` for each failure, by Session ID, or by replica number from 1 for `create()`.
[Handle a failed launch](examples.md#handle-failures) has a complete recipe.

## Find the method for a task

Each task has a method in the reference below, and a recipe with a complete example:

- <span id="create-and-manage-a-session"></span><span id="creating-sessions"></span>**Launch.**
  [`create`][canfar.sessions.Session.create] names its argument `gpu`, while `CreateRequest` and the Server name
  the field `gpus`. Use an image built for the GPU stack of the Server, and confirm the device inside the
  Session with `nvidia-smi`. See [Launch a Session](examples.md#launch).
- **Wait and inspect.** [`info`][canfar.sessions.Session.info] gives the status,
  [`events`][canfar.sessions.Session.events] tells why a Session stays `Pending`, and
  [`logs`][canfar.sessions.Session.logs] returns its output. See [Wait until a Session runs](examples.md#wait) and
  [Find your Sessions](examples.md#find).
- <span id="renew-an-interactive-session"></span>**Renew.** [`renew`][canfar.sessions.Session.renew] does the same
  as **Extend time** in the Science Portal. [Lifetime](../platform/sessions/limits.md#lifetime) says how long a
  Session then lives.
- <span id="select-sessions-for-cleanup"></span>**Delete.** [`destroy`][canfar.sessions.Session.destroy] takes
  IDs. [`destroy_with`][canfar.sessions.Session.destroy_with] takes the start of a name, and the keyword-only
  filters `kind` and `status`. Neither asks for confirmation, and `destroy_with("")` deletes all your completed
  `headless` Sessions. See [Clean up](examples.md#clean-up).
- **Open.** [`connect`][canfar.sessions.Session.connect] opens Sessions that are `Running` in your browser.

::: canfar.sessions.Session
