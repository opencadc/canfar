# Drive CANFAR from Python

Use `Session` in synchronous scripts and `AsyncSession` inside an async
application or for many concurrent requests. Open both with `with` or
`async with`. They use the identity and Server Selection saved by CLI login;
closing a client leaves its remote Sessions running.

The default HTTP `timeout` is 30 seconds. See
[HTTPClient](https://www.opencadc.org/canfar/edge/client/client/) for timeout
semantics and the async client's wait for connection capacity.
Clients from v1.5.0 onward use native `httpx2` clients; import HTTP exceptions
and test transports from `httpx2`. See the
[upgrade guide](https://www.opencadc.org/canfar/edge/client/migration/#update-http-client-imports).

```python
from canfar.sessions import Session

with Session() as sessions:
    ids = sessions.create(
        name="analysis",
        image="IMAGE",
        kind="notebook",
    )
    if not ids:
        raise RuntimeError("No Session was accepted")
    print(ids, sessions.info(ids))
```

Read the signatures with `help(Session.create)` before adding arguments: the
method takes `cores`, `ram`, and `gpu`, where the CLI spells them `--cpu`,
`--memory`, and `--gpu`. `cmd`, `args` (one command-line string), and `env`
are for `kind="headless"`; [batch.md](batch.md) covers replicas.

## What the methods return

| Call | Returns |
| --- | --- |
| `create(...)` | `list[str]` of accepted IDs; failed HTTP or network attempts are left out, `[]` means none was confirmed, and an invalid request raises |
| `fetch(kind=..., status=...)` | one list of Session dictionaries from a single request |
| `info(ids)` | a list of dictionaries, one request per ID, omitting IDs whose request failed |
| `logs(ids)` | a dictionary keyed by Session ID |
| `events(ids)` | a list of `{id: text}` dictionaries |
| `destroy(ids)` | a dictionary of success booleans |
| `destroy_with(prefix, *, kind=..., status=...)` | the same, for names matching a literal prefix or a regex; the Server stores names in lower case, and an empty prefix matches every name |
| `renew(ids)` | a dictionary of success booleans; moves the end of each Session to 4 days from now by default, and never to an earlier time |
| `connect(ids)` | `None`; opens ready Sessions in a browser after one readiness check |

Those methods except `fetch` and `connect` also take
`errors="raise"` (or `CANFAR_ERRORS=raise`): every request runs, then
`canfar.exceptions.session.SessionRequestError` carries `results` and the
per-ID `errors`. See
[Handle failures](https://www.opencadc.org/canfar/edge/client/examples/#handle-failures).

`logs(..., verbose=True)` and `events(..., verbose=True)` send their text to
the `canfar.sessions` logger and return `None`. A Session is ready when its
record has `status` `Running` and a nonempty `connectURL`; poll `fetch()` or
`info()` on an interval with a deadline.

## Discover what the Server offers

```python
from canfar.context import Context
from canfar.images import Images
from canfar.models.http import ServerResources
from canfar.overview import Overview
from canfar.server import list_servers

print(Context().resources())  # live CPU, memory, and GPU options
print(ServerResources.from_context(Context().resources()))  # as limit ranges
print([server.resources for server in list_servers()])  # saved at discovery
print(Images().fetch(kind="notebook"))  # image names for one Session Kind
print(Overview().availability())  # whether the Server is up
```

`resources` holds `flexible` and `fixed` CPU and memory ranges, `gpus`, and
`sessions`, the interactive Session limit; `None` marks a value the Server
does not advertise, and a Server that never reported limits has
`resources=None`.

## Identity in Python

`canfar.login()` and `canfar.alogin()` return `True` when that Identity
Provider has a saved Authentication Record. They leave the active identity and
Server as they were. Select them with `canfar.authentication.use` and
`canfar.server.use`, or use CLI login, which does the whole flow. A reused
record prints `Already authenticated for '<idp>'.` A new login prints
`Authenticated for '<idp>'.` Python CADC login expects an existing certificate.
A new installation starts with a record for `cadc`, so the first login there is
`canfar.login("cadc", force=True)`; without `force`, nothing is checked. Python
OIDC login prints the verification URL, the user-facing device code, and
`Waiting for approval.`

Inside a running event loop, such as a notebook, `await canfar.alogin(...)`
and run the synchronous selection and discovery calls in a worker thread, as
in `await asyncio.to_thread(canfar.server.use, SELECTOR)`, because Server
discovery starts its own event loop.

For CI, pass `token=` or `certificate=` to the client together with `url=`, the
Server address with its API version. Or set `CANFAR_TOKEN` or
`CANFAR_CERTIFICATE`, and `CANFAR_URL`. Runtime credentials override the saved
record for that client and are never persisted; supply them from the CI secret
store.

Setup and selection are in
[Log in and select a Server](https://www.opencadc.org/canfar/edge/cli/authentication-contexts/#python),
matching sync and async operations in
[Common tasks in Python](https://www.opencadc.org/canfar/edge/client/examples/), and the
full references in [Session](https://www.opencadc.org/canfar/edge/client/session/),
[AsyncSession](https://www.opencadc.org/canfar/edge/client/async_session/),
and [HTTPClient](https://www.opencadc.org/canfar/edge/client/client/).
