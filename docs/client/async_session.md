# Asynchronous Sessions

`AsyncSession` has the methods of [`Session`](session.md) as coroutines, and sends the requests for several
Sessions or replicas at the same time. Use it in a Jupyter notebook, or in a program that runs on `asyncio`.

<span id="async-workflow"></span>
<span id="creating-sessions"></span>

## Run in a notebook or a script

A Jupyter notebook already runs an event loop. Write `await` and `async with` directly in a cell, and do not
call `asyncio.run()` there:

```python title="In a notebook cell"
from canfar.sessions import AsyncSession

async with AsyncSession() as session:
    ids = await session.create(
        name="async-analysis",
        image="skaha/astroml:latest",
        kind="notebook",
    )
    print(ids)
```

In a script, `await` outside a function is a `SyntaxError`. Put the code into a coroutine, and run it with
`asyncio.run()`:

```python title="launch.py"
import asyncio

from canfar.sessions import AsyncSession


async def main() -> None:
    async with AsyncSession() as session:
        ids = await session.create(
            name="async-analysis",
            image="skaha/astroml:latest",
            kind="notebook",
        )
        print(ids)


asyncio.run(main())
```

`async with` closes the connections. To log in from a notebook, use `await canfar.alogin()`. See
[Log in from Python](../cli/authentication-contexts.md#python).

<span id="return-shapes-and-parity"></span>
<span id="select-sessions-for-cleanup"></span>
<span id="renew-an-interactive-session"></span>
<span id="raise-on-failures"></span>

## Results and failures

Each method takes the arguments of its counterpart in `Session`, and returns the same result once you `await` it.
[What the methods return](session.md#what-the-methods-return), [Raise on failures](session.md#raise-on-failures),
and [Find the method for a task](session.md#find-the-method-for-a-task) therefore hold here too.

After v1.6.0, a failure that is not an HTTP error, such as a reply to `info()` that is not JSON, raises as in
`Session`. Up to v1.6.0, `AsyncSession` logs it and returns the other results.

`AsyncSession` uses an `httpx2.AsyncClient` of its own, not a synchronous client in a thread. To share its
connections with other clients, pass an `httpx2.AsyncBaseTransport`. See
[Share connections between clients](client.md#share-connections).

::: canfar.sessions.AsyncSession
