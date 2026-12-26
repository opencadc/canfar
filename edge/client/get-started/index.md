# Get Started with the Client

Use CANFAR from your terminal or from Python: launch and delete Sessions, list Container Images, copy files, and read the limits of a Server. One package, `canfar`, holds the [command](<https://www.opencadc.org/canfar/edge/cli/cli-help/index.md>) and the [Python modules](<https://www.opencadc.org/canfar/edge/client/api/index.md>).

On this page, we install the client on your computer, log in, and run a first Session. We launch a notebook, open it in the browser, read its logs, and delete it.

> [!NOTE]
>
> **Before you start**
>
> - You need Python 3.11 or later.
> - You need a CADC account [with access to the platform](<https://www.opencadc.org/canfar/edge/platform/get-started/index.md#get-access>), or an account of the SKA Regional Centre Network (SRCNet).
> - To work only in your browser, [start with the Science Portal](<https://www.opencadc.org/canfar/edge/platform/get-started/index.md>) instead. That way needs no client.

## 1\. Install the client

Install the package `canfar` into a virtual environment.

On your computer

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install canfar
```

Check the result. The command prints the installed version, and [What's New](<https://www.opencadc.org/canfar/edge/client/updates/index.md>) names the newest one.

On your computer

```bash
canfar version
```

In a new terminal, run the line with `activate` again before you use the client.

You can also install the client with [uv](<https://docs.astral.sh/uv/>) or [pipx](<https://pipx.pypa.io/>).

| You need | Install with |
| --- | --- |
| Only the `canfar` command, in every terminal | `uv tool install canfar` or `pipx install canfar` |
| `canfar` as a dependency of a project with a `pyproject.toml` | `uv add canfar`. Then put `uv run` before each command, as in `uv run canfar version`. |

> [!WARNING]
>
> **A tool install hides `canfar` from your Python**
>
> `uv tool` and `pipx` put the client into an environment of its own and add only the command to your `PATH`. `import canfar` then fails in your own Python with `ModuleNotFoundError`.

If you already have a client, [upgrade it](<https://www.opencadc.org/canfar/edge/client/updates/index.md#upgrade>). To test unreleased changes, [install the development branch](<https://www.opencadc.org/canfar/edge/client/updates/index.md#development>).

## 2\. Log in

For a CADC account, run this command and type your CADC username and password.

On your computer

```bash
canfar login cadc
```

> [!TIP]
>
> **You should see**
>
> ```text
> Username: USERNAME
> Password:
> Checked 1 server in 0.4s with a 10s request timeout.
> ✓ Login completed successfully
> ```

The client saves a certificate for 30 days and selects the CANFAR Server. With a valid certificate from an earlier login, it asks nothing.

For an SRCNet account, run `canfar login srcnet`, approve the login in your browser, and type the number of a Server. [Login](<https://www.opencadc.org/canfar/edge/cli/authentication-contexts/index.md#log-in>) explains each step.

Check the login with a command that contacts the Server.

On your computer

```bash
canfar ps
```

> [!TIP]
>
> **You should see**
>
> ```text
> No pending or running sessions found.
> Use --all to show all sessions.
> ```

Without a valid login, `canfar ps` fails and names the command to run. `canfar auth show` does not prove a login, because a new installation already shows the login `cadc` and the Server `canfar`.

Each command first prints the name of the active Server, such as `@canfar`. The outputs on this page leave that line out.

Python uses the same saved login and Server. To log in without the command line, for example in a notebook, use [`canfar.login()`](<https://www.opencadc.org/canfar/edge/cli/authentication-contexts/index.md#python>). It works for SRCNet, and it cannot get a CADC certificate.

[Settings & Variables](<https://www.opencadc.org/canfar/edge/client/configuration/index.md#edit>) shows how to read and change what the client saved.

## 3\. Run your first Session

Choose **CLI** or **Python** in the first step, and the other steps follow your choice. Run the Python steps in one prompt or one notebook, in this order. The first step saves the ID of the Session in `ids`, and the later steps use it.

For a program that uses `async` and `await`, [Common Tasks](<https://www.opencadc.org/canfar/edge/client/examples/index.md>) has each step with `AsyncSession`.

### Launch a notebook

On your computer

```bash
canfar create --name first-notebook notebook skaha/astroml:latest
```

> [!TIP]
>
> **You should see**
>
> ```text
> Successfully created session 'first-notebook' (ID: ikvp1jtp)
> ```

Your ID differs. In the next steps, replace `SESSION_ID` with your ID.

On your computer

```python
from canfar.sessions import Session

with Session() as session:
    ids = session.create(
        name="first-notebook",
        image="skaha/astroml:latest",
        kind="notebook",
    )
print(ids)
```

> [!TIP]
>
> **You should see**
>
> ```text
> ['ikvp1jtp']
> ```

`create()` returns a list with the ID of the new Session. Your ID differs.

The Server accepted the Session, and the notebook is not ready yet. The image `skaha/astroml:latest` is short for `images.canfar.net/skaha/astroml:latest`. `canfar image ls --kind notebook` lists the other images for notebooks.

To choose cores and memory, to run a script without a browser, or to use a private image, see the [settings of a launch](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#settings>).

If the launch fails, the command prints `Failed to create session(s).`, and `create()` returns an empty list. To see the reason of the Server, put `-vv` before `create`, or [catch the error in Python](<https://www.opencadc.org/canfar/edge/client/examples/index.md#handle-failures>). [A launch or a Session fails](<https://www.opencadc.org/canfar/edge/platform/support/index.md#failed>) lists the common reasons.

### Wait until it runs

A new Session is `Pending` while the Server finds resources, gets the image and starts JupyterLab.

List your Sessions. Run the command again until the status is `Running`.

On your computer

```bash
canfar ps
```

> [!TIP]
>
> **You should see**
>
> ```text
>                                             CANFAR Sessions
>
>   SESSION ID   NAME             KIND       STATUS    IMAGE                                    CREATED
>  ──────────────────────────────────────────────────────────────────────────────────────────────────────
>   ikvp1jtp     first-notebook   notebook   Pending   images.canfar.net/skaha/astroml:latest   20 seconds
> ```

The command lists your `Pending` and `Running` Sessions. For every other status, add `--all`. To filter a long list, add `--kind` or `--status`, as in `canfar ps --kind notebook --status Running`.

Ask for the status every 5 seconds, for at most 5 minutes.

On your computer

```python
import time

with Session() as session:
    for _ in range(60):
        status = session.info(ids)[0]["status"]
        print(status)
        if status != "Pending":
            break
        time.sleep(5)
```

> [!TIP]
>
> **You should see**
>
> ```text
> Pending
> Running
> ```

`info()` returns one dictionary per Session. The loop ends at any status other than `Pending`, so it also ends when the Session fails. If it stops with an `IndexError`, the request failed. Run the step again.

If the Session stays `Pending` for several minutes, ask the Server for the reason with `canfar events SESSION_ID`, or print `session.events(ids)` in Python. [Find out why a Session waits](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#events>) explains the answer.

### Open the notebook

On your computer

```bash
canfar open SESSION_ID
```

> [!TIP]
>
> **You should see**
>
> ```text
> Opening session ikvp1jtp in a new tab.
> ```
>
> JupyterLab opens in your browser.

If the Session does not run yet, the command opens nothing and prints `Session ikvp1jtp is not ready to connect (status: Pending).`

On your computer

```python
with Session() as session:
    session.connect(ids)
```

> [!TIP]
>
> **You should see**
>
> JupyterLab opens in a new tab of your browser. The code prints nothing.

`connect()` opens only a Session that runs. For any other status it opens nothing and logs a warning.

You can close the tab and the terminal. The Session keeps running, and the same step brings you back. By default it ends after 4 days. `canfar info SESSION_ID` prints the remaining time as `Expiry Time`.

### Read the logs

The logs hold what JupyterLab printed since the Session started. They are empty while the Session is `Pending`.

On your computer

```bash
canfar logs SESSION_ID
```

> [!TIP]
>
> **You should see**
>
> ```text
>  Logs for session ikvp1jtp
> ```
>
> The lines of JupyterLab follow this title.

On your computer

```python
with Session() as session:
    logs = session.logs(ids)
print(logs[ids[0]])
```

> [!TIP]
>
> **You should see**
>
> The lines that JupyterLab printed when it started.

`logs()` returns a dictionary from Session ID to text.

### Delete the Session

> [!CAUTION]
>
> **You lose the files in `/scratch`**
>
> The Server deletes `/scratch`, the logs and the events together with the Session. Save what you want to keep under `/arc` first.

Files under `/arc` stay. [`canfar data`](<https://www.opencadc.org/canfar/edge/cli/data/index.md>) copies them to your computer, even after the Session is gone.

Run the command, and type `y` when the client asks.

On your computer

```bash
canfar delete SESSION_ID
```

> [!TIP]
>
> **You should see**
>
> ```text
> Confirm deletion of 1 session(s)? [y/n] (n): y
> Successfully deleted 1 session(s).
> ```

In a script, `canfar delete --force SESSION_ID` deletes without the question.

On your computer

```python
with Session() as session:
    print(session.destroy(ids))
```

> [!TIP]
>
> **You should see**
>
> ```text
> {'ikvp1jtp': True}
> ```

`destroy()` returns `True` for each ID whose request the Server accepted.

Run `canfar ps` once more. The Session is no longer in the list.
