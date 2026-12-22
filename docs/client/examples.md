---
icon: lucide/code
---

<div id="python-client-examples"></div>
<div id="examples"></div>

# Common tasks in Python

Launch Sessions from Python, wait until they run, find them, read their events and logs, handle a failed launch, and
clean up. Each recipe is a complete script, for `Session` and for `AsyncSession`.

Both clients have the same methods and return the same values. Use `AsyncSession` in a program that already uses
`async` and `await`.

!!! note "Before you start"
    - [Install the client and log in](get-started.md).
    - <span id="async-workflow"></span>The async recipes are scripts. In a notebook, an event loop already runs, so
      write `await main()` instead of `asyncio.run(main())`.

<span id="create-sessions"></span>

## Launch a Session { #launch }

`create()` returns a list of Session IDs. An ID means that the Server accepted the Session, not that it runs already.

<span id="notebook"></span>
<span id="resource-allocation-modes"></span>

### Launch a notebook

=== "Python"

    ```python
    from canfar.sessions import Session

    with Session() as session:
        ids = session.create(
            name="my-notebook",
            image="skaha/astroml:latest",
            kind="notebook",
            cores=2,
            ram=4,
        )
    print(ids)
    ```

=== "Async Python"

    ```python
    import asyncio

    from canfar.sessions import AsyncSession


    async def main() -> None:
        async with AsyncSession() as session:
            ids = await session.create(
                name="my-notebook",
                image="skaha/astroml:latest",
                kind="notebook",
                cores=2,
                ram=4,
            )
        print(ids)


    asyncio.run(main())
    ```

```text
['ikvp1jtp']
```

`name` holds letters, digits and hyphens, and the Server stores it in lower case. An `image` without a host comes
from `images.canfar.net`. `cores` and `ram` reserve cores and GB of memory. Leave both out for
[flexible resources](../platform/sessions/limits.md#flexible-and-fixed).

<span id="headless"></span>

### Launch a script in several replicas

A `headless` Session runs one command and ends, and only this kind takes `cmd`, `args` and `env`. With `replicas`,
the client launches that many Sessions. Replace `PROJECT` with your project.

=== "Python"

    ```python
    from canfar.sessions import Session

    with Session() as session:
        ids = session.create(
            name="reduce",
            image="skaha/astroml:latest",
            kind="headless",
            cmd="python",
            args="/arc/projects/PROJECT/reduce.py --night 2026-12-21",
            env={"DATASET": "example"},
            replicas=3,
        )
    print(ids)
    ```

=== "Async Python"

    ```python
    import asyncio

    from canfar.sessions import AsyncSession


    async def main() -> None:
        async with AsyncSession() as session:
            ids = await session.create(
                name="reduce",
                image="skaha/astroml:latest",
                kind="headless",
                cmd="python",
                args="/arc/projects/PROJECT/reduce.py --night 2026-12-21",
                env={"DATASET": "example"},
                replicas=3,
            )
        print(ids)


    asyncio.run(main())
    ```

```text
['v3yig0sv', 'dkayll21', 'q8m2xk7c']
```

The Sessions get the names `reduce-1`, `reduce-2` and `reduce-3`. The client sets `REPLICA_ID` and `REPLICA_COUNT` in
each Session, with which your script [takes its share of the work](../platform/sessions/batch.md#replicas). The Server
splits `args` at each space, and quotes do not keep words together, so use paths without spaces.

## Wait until a Session runs, then open it { #wait }

A new Session is `Pending`, and `connect()` opens only a Session that is `Running`. Ask for the status until it is
`Running`, with two ways out: the Session ends, or the time is up.

=== "Python"

    ```python
    import time

    from canfar.sessions import Session

    ENDED = {"Completed", "Failed", "Terminating"}


    def wait_until_running(session: Session, session_id: str, limit: float) -> None:
        """Return when the Session runs. Raise if it ends, or after `limit` seconds."""
        deadline = time.monotonic() + limit
        while time.monotonic() < deadline:
            records = session.info(session_id)
            status = records[0]["status"] if records else "unknown"
            if status == "Running":
                return
            if status in ENDED:
                msg = f"Session {session_id} is {status}."
                raise RuntimeError(msg)
            time.sleep(5)
        msg = f"Session {session_id} did not run within {limit} seconds."
        raise TimeoutError(msg)


    with Session() as session:
        ids = session.create(
            name="my-notebook", image="skaha/astroml:latest", kind="notebook"
        )
        for session_id in ids:
            wait_until_running(session, session_id, limit=600)
        session.connect(ids)
    ```

=== "Async Python"

    ```python
    import asyncio

    from canfar.sessions import AsyncSession

    ENDED = {"Completed", "Failed", "Terminating"}


    async def wait_until_running(session: AsyncSession, session_id: str) -> None:
        """Return when the Session runs. Raise if it ends."""
        while True:
            records = await session.info(session_id)
            status = records[0]["status"] if records else "unknown"
            if status == "Running":
                return
            if status in ENDED:
                msg = f"Session {session_id} is {status}."
                raise RuntimeError(msg)
            await asyncio.sleep(5)


    async def main() -> None:
        async with AsyncSession() as session:
            ids = await session.create(
                name="my-notebook", image="skaha/astroml:latest", kind="notebook"
            )
            async with asyncio.timeout(600):
                await asyncio.gather(*(wait_until_running(session, i) for i in ids))
            await session.connect(ids)


    asyncio.run(main())
    ```

The Session opens in a new tab of your browser. If the wait fails, the Session still exists. Read its
[events](#read-events-and-logs) for the reason, then [delete it](#clean-up).

<span id="discover-and-filter-sessions"></span>
<span id="inspect-sessions"></span>

## Find your Sessions { #find }

`fetch()` lists your Sessions on the active Server. Filter by kind, by status, or by both.

=== "Python"

    ```python
    from canfar.sessions import Session

    with Session() as session:
        notebooks = session.fetch(kind="notebook", status="Running")
        everything = session.fetch()
    for record in notebooks:
        print(record["id"], record["name"], record["status"])
    print(len(everything), "Sessions")
    ```

=== "Async Python"

    ```python
    import asyncio

    from canfar.sessions import AsyncSession


    async def main() -> None:
        async with AsyncSession() as session:
            notebooks = await session.fetch(kind="notebook", status="Running")
            everything = await session.fetch()
        for record in notebooks:
            print(record["id"], record["name"], record["status"])
        print(len(everything), "Sessions")


    asyncio.run(main())
    ```

```text
ikvp1jtp my-notebook Running
4 Sessions
```

Each record is a dictionary as the Server sends it, and not every value is text. `fetch()` raises an error when the
request fails, so an empty list means that no Session matches.

| Filter | Values |
| --- | --- |
| `kind` | `notebook`, `desktop`, `carta`, `firefly`, `contributed`, `headless`, `desktop-app` |
| `status` | `Pending`, `Running`, `Terminating`, `Completed`, `Failed` |

Without `kind`, the list has no `desktop-app` Sessions. The client also accepts the status values `Succeeded` and
`Error`, which the Server never reports, so these two filters find nothing.

`info(ids)` returns the same records for the IDs that you name. By default, the Server removes a `headless` Session
one hour after it ends, and then neither `fetch()` nor `info()` finds it.

<span id="inspect-events-and-logs"></span>

## Read events and logs

The events say what the Server did to start a Session. The logs hold what the Session printed, and they are empty
until it runs. Replace `SESSION_ID` with your ID.

=== "Python"

    ```python
    from canfar.sessions import Session

    ids = ["SESSION_ID"]

    with Session() as session:
        events = session.events(ids)
        logs = session.logs(ids)
    for item in events:
        for session_id, text in item.items():
            print(f"Events of {session_id}:\n{text}")
    for session_id, text in logs.items():
        print(f"Logs of {session_id}:\n{text}")
    ```

=== "Async Python"

    ```python
    import asyncio

    from canfar.sessions import AsyncSession


    ids = ["SESSION_ID"]


    async def main() -> None:
        async with AsyncSession() as session:
            events = await session.events(ids)
            logs = await session.logs(ids)
        for item in events:
            for session_id, text in item.items():
                print(f"Events of {session_id}:\n{text}")
        for session_id, text in logs.items():
            print(f"Logs of {session_id}:\n{text}")


    asyncio.run(main())
    ```

<span id="events"></span>
<span id="logs"></span>
Both methods leave out a Session whose request failed. With `verbose=True`, they return `None` and send the texts to
the logger `canfar.sessions`. Call `canfar.configure_logging("info")` first, or you see nothing.

## Handle a failed launch { #handle-failures }

By default, `create()` does not raise when the Server refuses a request. It logs the failure and leaves that replica
out. With 5 replicas of which 2 fail, you get 3 IDs. If all fail, you get `[]`.

The log names only the kind of error, as in `Failed to create session: replica 2/5 (HTTPStatusError)`. To get an
exception with the reason of the Server, pass `errors="raise"`.

=== "Python"

    ```python hl_lines="12 14 15 18"
    from canfar.exceptions.session import SessionRequestError
    from canfar.sessions import Session

    with Session() as session:
        try:
            ids = session.create(
                name="reduce",
                image="skaha/astroml:latest",
                kind="headless",
                cmd="env",
                replicas=5,
                errors="raise",
            )
        except SessionRequestError as error:
            ids = error.results
            for replica, failure in error.errors.items():
                reply = getattr(failure, "response", None)
                reason = reply.text.strip() if reply is not None else repr(failure)
                print(f"Replica {replica} failed: {reason}")
    print(ids)
    ```

=== "Async Python"

    ```python hl_lines="16 18 19 22"
    import asyncio

    from canfar.exceptions.session import SessionRequestError
    from canfar.sessions import AsyncSession


    async def main() -> None:
        async with AsyncSession() as session:
            try:
                ids = await session.create(
                    name="reduce",
                    image="skaha/astroml:latest",
                    kind="headless",
                    cmd="env",
                    replicas=5,
                    errors="raise",
                )
            except SessionRequestError as error:
                ids = error.results
                for replica, failure in error.errors.items():
                    reply = getattr(failure, "response", None)
                    reason = reply.text.strip() if reply is not None else repr(failure)
                    print(f"Replica {replica} failed: {reason}")
        print(ids)


    asyncio.run(main())
    ```

An underscore in the name makes the Server refuse every replica. With `name="reduce_night"` and `replicas=2`, the
script prints:

```text
Replica 1 failed: name can only contain alpha-numeric chars and '-'
Replica 2 failed: name can only contain alpha-numeric chars and '-'
[]
```

The client sends every request before it raises, so the other replicas run. `error.results` holds the IDs of the
Sessions that the Server did create, and `error.errors` the error of each failed replica, by replica number from 1. A
timeout has no `response`, which is why the recipe looks for it first.

Some failures raise under both policies. A value that the client refuses raises `pydantic.ValidationError`, and the
client sends nothing. A missing or expired login raises an error of `canfar.exceptions.context`, such as
`AuthExpiredError`. A client without an active Server, and a private launch without a registry credential, raise
[errors of their own](exceptions.md).

To make `"raise"` the default of a client, use `Session(errors="raise")` or set `CANFAR_ERRORS=raise`. The
[other methods](session.md) take `errors` too, with Session IDs as keys.

### Retry after a timeout without duplicates

After a timeout, you do not know whether the Server accepted the launch. The request can arrive while the answer gets
lost. Look for Sessions with your name before you launch again, and give each run a name of its own.

=== "Python"

    ```python hl_lines="5 6 7 8 9 10"
    from canfar.sessions import Session

    NAME = "reduce-20261221"  # lower case, as the Server stores it

    with Session(timeout=120) as session:
        found = [
            record
            for record in session.fetch(kind="headless")
            if record["name"] == NAME or record["name"].startswith(f"{NAME}-")
        ]
        if found:
            ids = [record["id"] for record in found]
            print({record["name"]: record["status"] for record in found})
        else:
            ids = session.create(
                name=NAME,
                image="skaha/astroml:latest",
                kind="headless",
                cmd="env",
                replicas=3,
            )
    print(ids)
    ```

=== "Async Python"

    ```python hl_lines="9 10 11 12 13 14"
    import asyncio

    from canfar.sessions import AsyncSession

    NAME = "reduce-20261221"  # lower case, as the Server stores it


    async def main() -> None:
        async with AsyncSession(timeout=120) as session:
            found = [
                record
                for record in await session.fetch(kind="headless")
                if record["name"] == NAME or record["name"].startswith(f"{NAME}-")
            ]
            if found:
                ids = [record["id"] for record in found]
                print({record["name"]: record["status"] for record in found})
            else:
                ids = await session.create(
                    name=NAME,
                    image="skaha/astroml:latest",
                    kind="headless",
                    cmd="env",
                    replicas=3,
                )
        print(ids)


    asyncio.run(main())
    ```

A second run of this script launches nothing. It prints the Sessions of the first run:

```text { .canfar-wide }
{'reduce-20261221-1': 'Completed', 'reduce-20261221-2': 'Completed', 'reduce-20261221-3': 'Completed'}
['v3yig0sv', 'dkayll21', 'q8m2xk7c']
```

- **Wait longer.** A request waits 30 seconds by default. Set `timeout` from 1 to 300, or `CANFAR_TIMEOUT`.
- **Some replicas are missing.** Do not launch the same name again, because each launch starts all replicas. Launch
  the missing work under a new name, as the [Batch pipeline in Python](advanced-examples.md) does with a worker that
  skips finished results.
- **The check has a limit.** It sees a finished `headless` Session for one hour after its end, by default.

<span id="cleanup"></span>
<span id="cleanup-sessions"></span>

## Clean up { #clean-up }

!!! danger "You lose the files in `/scratch`"
    The Server deletes `/scratch`, the logs and the events together with a Session. Save results under `/arc` first,
    and delete only Sessions of your own run. These calls ask for no confirmation.

Delete Sessions by their IDs. Keep the IDs that `create()` returns for this purpose, and put them in place of
`SESSION_ID`.

=== "Python"

    ```python
    from canfar.sessions import Session

    with Session() as session:
        print(session.destroy(["SESSION_ID"]))
    ```

=== "Async Python"

    ```python
    import asyncio

    from canfar.sessions import AsyncSession


    async def main() -> None:
        async with AsyncSession() as session:
            print(await session.destroy(["SESSION_ID"]))


    asyncio.run(main())
    ```

```text
{'ikvp1jtp': True}
```

### Delete finished batch Sessions by name

`destroy_with()` deletes the Sessions whose names start with a text. The keyword arguments `kind` and `status` default
to `"headless"` and `"Completed"`, so it leaves Sessions that still run. For Sessions that failed, call it again with
`status="Failed"`. Then list the Sessions again to prove that they are gone.

=== "Python"

    ```python
    from canfar.sessions import Session

    with Session() as session:
        deleted = session.destroy_with("reduce-", kind="headless", status="Completed")
        left = [
            record["name"]
            for record in session.fetch(kind="headless")
            if record["id"] in deleted
        ]
    print(deleted)
    print("Still listed:", left)
    ```

=== "Async Python"

    ```python
    import asyncio

    from canfar.sessions import AsyncSession


    async def main() -> None:
        async with AsyncSession() as session:
            deleted = await session.destroy_with(
                "reduce-", kind="headless", status="Completed"
            )
            left = [
                record["name"]
                for record in await session.fetch(kind="headless")
                if record["id"] in deleted
            ]
        print(deleted)
        print("Still listed:", left)


    asyncio.run(main())
    ```

```text
{'v3yig0sv': True, 'dkayll21': True, 'q8m2xk7c': True}
Still listed: []
```

`destroy()` and `destroy_with()` return a dictionary from Session ID to `True` or `False`:

- **`True` is not proof.** It means that the Server accepted the request, and the Server also accepts an ID that does
  not exist. The second list is the proof.
- **`False` means that the request failed.** Keep the ID and try again.
- **The text is the start of the name, in lower case.** `reduce-` matches `reduce-1`, and not the plain name `reduce`
  of a single replica. Use a text that fits only the Sessions of your run.
- **A text with a character such as `.`, `*` or `$` is a regular expression.** It matches anywhere in the name.

<span id="private-container-registry"></span>

## Launch a private image

For an image in a private project, save a credential for its registry once, in a terminal:
`canfar registry login images.canfar.net`. Then name the image with its host and pass `private=True`. Replace
`PROJECT/IMAGE:TAG` with your image.

=== "Python"

    ```python
    from canfar.sessions import Session

    with Session() as session:
        ids = session.create(
            name="private-test",
            image="images.canfar.net/PROJECT/IMAGE:TAG",
            kind="notebook",
            private=True,
        )
    print(ids)
    ```

=== "Async Python"

    ```python
    import asyncio

    from canfar.sessions import AsyncSession


    async def main() -> None:
        async with AsyncSession() as session:
            ids = await session.create(
                name="private-test",
                image="images.canfar.net/PROJECT/IMAGE:TAG",
                kind="notebook",
                private=True,
            )
        print(ids)


    asyncio.run(main())
    ```

The client refuses `PROJECT/IMAGE:TAG` without its host when `private=True`. Without a credential, or
[the variables that can replace it](../platform/containers/registry.md#private), the launch raises
`RegistryCredentialsRequired` before any request. If you pass a `CreateRequest`, set `private=True` on the request.

## Next steps

- [Batch pipeline in Python](advanced-examples.md) combines these recipes into a run that survives failures.
- [Session](session.md) and [AsyncSession](async_session.md) list every method and argument.
- [A launch or a Session fails](../platform/support/index.md#failed) lists the reasons of the Server for a refused
  launch.
