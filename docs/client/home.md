---
icon: lucide/house
---

<div id="python-client"></div>

# Client overview

Use CANFAR from your terminal or from Python: launch and delete Sessions, list Container Images, copy files, and read
the limits of a Server. One package, `canfar`, holds the command and the Python modules.

<span id="install-and-authenticate"></span>

## Install and log in

```bash title="On your computer"
pip install canfar
canfar login cadc
```

You need Python 3.11 or later. The login saves an Authentication Record and selects a Science Platform Server. The
command line and the Python clients use both by default.

[Install and log in](get-started.md) has uv, pipx, and the login for the SKA Regional Centre Network (SRCNet). Python
can also [log in without the command line](../cli/authentication-contexts.md#python).

<span id="try-the-same-task-in-python"></span>
<span id="minimal-example"></span>
<span id="minimal-synchronous-example"></span>
<span id="async-example"></span>
<span id="minimal-asynchronous-example"></span>

## List your running notebooks in three ways

=== "CLI"

    ```bash title="On your computer"
    canfar ps --kind notebook --status Running
    ```

=== "Python"

    ```python title="list_notebooks.py"
    from canfar.sessions import Session

    with Session() as session:
        print(session.fetch(kind="notebook", status="Running"))
    ```

=== "Async Python"

    ```python title="list_notebooks.py"
    import asyncio

    from canfar.sessions import AsyncSession


    async def main() -> None:
        async with AsyncSession() as session:
            print(await session.fetch(kind="notebook", status="Running"))


    asyncio.run(main())
    ```

    In a notebook, an event loop already runs. Write `await main()` instead of the last line.

An empty result means that no notebook matches.

<span id="core-workflows"></span>
<span id="read-next"></span>

## Guides and reference

<div class="grid cards" markdown>

-   :lucide-rocket: **Launch your first Session**

    Launch a notebook, open it, read its logs and delete it.

    :lucide-arrow-right: [First Session with the CLI](../cli/quick-start.md)

    :lucide-arrow-right: [First Session in Python](quick-start.md)

-   :lucide-lock-keyhole: **Log in and select a Server**

    Log in to CADC or SRCNet, change between Servers, and give a program a token.

    :lucide-arrow-right: [Log in and select a Server](../cli/authentication-contexts.md)

-   :lucide-monitor-play: **Automate Sessions in Python**

    Wait for a Session, handle failed launches, clean up, and run a batch pipeline.

    :lucide-arrow-right: [Common tasks in Python](examples.md)

    :lucide-arrow-right: [Batch pipeline in Python](advanced-examples.md)

-   :lucide-database: **Work with files**

    Copy files on the command line. Open remote files in Python by Storage Identifier, with fsspec methods.

    :lucide-arrow-right: [Data commands](../cli/data.md)

    :lucide-arrow-right: [Remote files in Python](data.md)

-   :lucide-book-marked: **Look up a command or a setting**

    Every command with its options, and every setting with its environment variable.

    :lucide-arrow-right: [CLI commands](../cli/cli-help.md)

    :lucide-arrow-right: [Settings and variables](configuration.md)

-   :lucide-sparkles: **See what changed**

    What each release added, and what to change in your scripts when you upgrade.

    :lucide-arrow-right: [What's new](updates.md)

    :lucide-arrow-right: [Upgrade guide](migration.md)

-   :lucide-life-buoy: **Solve a problem**

    Find a problem of the client by its message, and report a bug.

    :lucide-arrow-right: [Troubleshooting and bug reports](bug-reports.md)

-   :lucide-bot: **Work with a coding agent**

    Give your agent the CANFAR skill, which describes the commands and the Python calls.

    :lucide-arrow-right: [Use CANFAR with a coding agent](../platform/agent-skill.md)

</div>

<span id="main-modules"></span>

## Python modules

| Module | Use it to |
| --- | --- |
| [`canfar.sessions`](session.md) | Launch Sessions of every kind, find, open, renew and delete them, and read their events, their logs and the load of the platform |
| [`canfar.images`](images.md) | List Container Images, or read the details of one |
| [`canfar.storage`](storage.md) | List Storage Identifiers and open them as fsspec filesystems |
| [`canfar.context`](context.md) | Read the limits of a Session that a Server reports |
| [`canfar.overview`](overview.md) | Check whether a Server is available |
| [`canfar.authentication`](authentication.md) | Log in and manage saved logins |
| [`canfar.server`](server.md) | List the Servers of a login and select one |
| [`canfar.client`](client.md) | Send your own requests to a Server, with or without async |
| [`canfar.helpers.distributed`](helpers.md) | Share a list of work between the replicas of a Session |

[AsyncSession](async_session.md) has the same methods as `Session`, with `await`.
