# Launch & Manage Sessions

Launch a Session, find out why it waits, open it, renew it, and delete it, in the browser, on the command line, or from Python.

> [!NOTE]
>
> **Before you start**
>
> - For the portal, you need [an account with access to CANFAR](<https://www.opencadc.org/canfar/edge/platform/get-started/index.md#get-access>).
> - For the command line and Python, [install the client and log in](<https://www.opencadc.org/canfar/edge/client/get-started/index.md>).

## Launch a Session

In the [Science Portal](<https://www.canfar.net/science-portal/>), go to **Launch Session**:

1. Choose the **Kind**.
2. Keep the suggested **Name**, or enter your own.
3. Choose the **Project** and the **Image**. The form starts with a common image for each kind.
4. Under **Resources**, keep **Flexible**. If you choose [**Fixed**](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#flexible-and-fixed>), it starts at 1 GB and 1 core, so raise both.
5. Select **Launch**. The Session appears as a card under **Active Sessions**.

```bash
canfar create --name my-analysis notebook skaha/astroml:latest
```

The command prints the Session ID, which the other commands need:

```text
Successfully created session 'my-analysis' (ID: ikvp1jtp)
```

```python
from canfar.sessions import Session

with Session() as session:
    ids = session.create(
        name="my-analysis",
        image="skaha/astroml:latest",
        kind="notebook",
    )
print(ids)  # ["ikvp1jtp"]
```

A Session ID means that the Server accepted the Session, not that it runs already. [Check its status](<#status>) before you open it.

### Settings

| Portal | CLI | Python | Rule |
| --- | --- | --- | --- |
| **Kind** | `KIND` | `kind` | One of the [kinds of Session](<https://www.opencadc.org/canfar/edge/platform/sessions/index.md#kinds>). The portal does not offer `headless`. |
| **Name** | `--name` | `name` | Letters, digits, and hyphens. At most 15 characters in the portal. |
| **Project**, **Image** | `IMAGE` | `image` | `PROJECT/IMAGE:TAG`, such as `skaha/astroml:latest`. |
| **Memory** | `--memory` | `ram` | In GB. Leave it out for [flexible memory](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#flexible-and-fixed>). |
| **Compute** | `--cpu` | `cores` | In cores. Leave it out for [flexible cores](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#flexible-and-fixed>). |
| **Request a GPU** | `--gpu` | `gpu` | Needs a [Server with GPUs](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#gpus>). One GPU in the portal. |
| **Username**, **Secret** (**Advanced** tab) | `--private` | `private` | For a [private image](<https://www.opencadc.org/canfar/edge/platform/containers/registry/index.md#private>). |
|  | `--replicas` | `replicas` | [Several numbered copies](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md#replicas>). |
|  | `--env` | `env` | Environment variables. `headless` only. |
|  | `-- COMMAND` | `cmd`, `args` | The [command to run](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md#run-one-script>). `headless` only. |

[Look up the limits of your Server](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#server-limits>) for memory, cores, and GPUs.

## Check the status

In the Science Portal, each card under **Active Sessions** shows the status of one Session. The portal does not show `headless` or failed Sessions.

```bash
canfar ps
```

The list has your `Pending` and `Running` Sessions. Add `--all` to see every status.

To see one Session with its expiry time, run:

```bash
canfar info SESSION_ID
```

```python
with Session() as session:
    for record in session.info("SESSION_ID"):
        print(record["status"], record.get("expiryTime"))
```

`expiryTime` is missing until the Session starts.

[States of a Session](<https://www.opencadc.org/canfar/edge/platform/sessions/index.md#states>) explains each status.

## Find out why a Session waits

A `Pending` Session waits for free resources, for its image, or for its application to start. Its events name the reason, and its logs hold the output of the application.

In the Science Portal, select **View launch info** on the card to see the events. Select **View session logs** to see the logs. The buttons on a card are icons, and their names appear when you point at them.

```bash
canfar events SESSION_ID
canfar logs SESSION_ID
```

```python
with Session() as session:
    print(session.events("SESSION_ID"))
    print(session.logs("SESSION_ID"))
```

For the common reasons, see [A Session stays `Pending`](<https://www.opencadc.org/canfar/edge/platform/support/index.md#pending>).

## Open a Session

In the Science Portal, click the card when its status is `Running`. The Session opens in a new tab.

```bash
canfar open SESSION_ID
```

If the Session does not run yet, the command prints its status and opens nothing.

```python
with Session() as session:
    session.connect("SESSION_ID")
```

Closing the tab does not end the Session. To come back, open it again in the same way. If your browser loses the connection, [check the status](<#status>) before you launch a new Session.

A `headless` Session has nothing to open. [Read its logs](<#events>) instead.

## Renew a Session

By default, an interactive Session ends 4 days after it starts. If you renew it, it ends 4 days from that moment. The Server does not limit how often you do that.

> [!WARNING]
>
> **Renew before the Session ends**
>
> You cannot renew a Session that has ended, or one that the Server has not started yet.

In the Science Portal, the card shows when the Session expires. Select **Extend time** on it.

```bash
canfar renew SESSION_ID
```

```python
with Session() as session:
    print(session.renew("SESSION_ID"))  # {"SESSION_ID": True}
```

## Delete a Session

> [!CAUTION]
>
> **You lose the files in `/scratch`**
>
> The Server deletes `/scratch`, the logs, and the events together with the Session, and you cannot get them back. Copy your results to `/arc` first. Files in `/arc` stay.

In the Science Portal, select **Delete session** on the card and confirm.

```bash
canfar delete SESSION_ID
```

The command asks for confirmation. Add `--force` to skip the question.

```python
with Session() as session:
    print(session.destroy("SESSION_ID"))  # {"SESSION_ID": True}
```

Check the ID first, because the Server also reports success for an ID that does not exist.

## Delete many Sessions

Delete finished Sessions by the start of their names, their kind, and their status. Write the name in lower case, because the Server stores every name in lower case. The portal has no such function.

> [!CAUTION]
>
> **There is no confirmation**
>
> List the Sessions first, and check that the start of the name fits only the ones you want to delete.

```bash
canfar ps --all --kind headless
canfar prune reduce- headless Completed
```

```python
with Session() as session:
    deleted = session.destroy_with("reduce-", kind="headless", status="Completed")
print(deleted)
```

For Sessions that failed, write `Failed` in place of `Completed`.

An empty name matches every Session, so `canfar prune "" headless Completed` deletes all your `Completed` `headless` Sessions. `canfar prune` can also match a [pattern](<https://www.opencadc.org/canfar/edge/cli/cli-help/index.md#canfar-prune>).
