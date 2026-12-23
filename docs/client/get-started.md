---
title: Get Started with the Client
icon: lucide/rocket
---

<!-- --8<-- [start:page] -->
<div id="python-client"></div>
<div id="main-modules"></div>
<div id="core-workflows"></div>
<div id="install-and-set-up"></div>
<div id="cli-quickstart"></div>
<div id="python-quickstart"></div>

# Get Started with the Client

Use CANFAR from your terminal or from Python: launch and delete Sessions, list Container Images, copy files, and read
the limits of a Server. One package, `canfar`, holds the [command](../cli/cli-help.md) and the
[Python modules](api/index.md).

On this page, we install the client on your computer, log in, and run a first Session. We launch a notebook, open it
in the browser, read its logs, and delete it.

!!! note "Before you start"
    - You need Python 3.11 or later.
    - You need a CADC account [with access to the platform](../platform/get-started.md#get-access), or an account of
      the SKA Regional Centre Network (SRCNet).
    - To work only in your browser, [start with the Science Portal](../platform/get-started.md) instead. That way needs
      no client.

<span id="use-the-published-release"></span>
<span id="install-and-log-in"></span>
<span id="install-and-authenticate"></span>
<span id="1-install"></span>

## 1. Install the client { #install }

Install the package `canfar` into a virtual environment.

```bash title="On your computer"
python3 -m venv .venv
source .venv/bin/activate
pip install canfar
```

Check the result. The command prints the installed version, and [What's New](updates.md) names the newest one.

```bash title="On your computer"
canfar version
```

In a new terminal, run the line with `activate` again before you use the client.

You can also install the client with [uv](https://docs.astral.sh/uv/) or [pipx](https://pipx.pypa.io/).

| You need | Install with |
| --- | --- |
| Only the `canfar` command, in every terminal | `uv tool install canfar` or `pipx install canfar` |
| `canfar` as a dependency of a project with a `pyproject.toml` | `uv add canfar`. Then put `uv run` before each command, as in `uv run canfar version`. |

!!! warning "A tool install hides `canfar` from your Python"
    `uv tool` and `pipx` put the client into an environment of its own and add only the command to your `PATH`.
    `import canfar` then fails in your own Python with `ModuleNotFoundError`.

<span id="try-this-development-branch"></span>
If you already have a client, [upgrade it](updates.md#upgrade). To test unreleased changes,
[install the development branch](updates.md#development).

<span id="authenticate"></span>
<span id="2-log-in"></span>
<span id="1-authenticate"></span>

## 2. Log in { #log-in }

For a CADC account, run this command and type your CADC username and password.

```bash title="On your computer"
canfar login cadc
```

!!! success "You should see"
    ```text
    Username: USERNAME
    Password:
    Checked 1 server in 0.4s with a 10s request timeout.
    ✓ Login completed successfully
    ```

The client saves a certificate for 30 days and selects the CANFAR Server. With a valid certificate from an earlier
login, it asks nothing.

For an SRCNet account, run `canfar login srcnet`, approve the login in your browser, and type the number of a Server.
[Login](../cli/authentication-contexts.md#log-in) explains each step.

Check the login with a command that contacts the Server.

```bash title="On your computer"
canfar ps
```

!!! success "You should see"
    ```text
    No pending or running sessions found.
    Use --all to show all sessions.
    ```

Without a valid login, `canfar ps` fails and names the command to run. `canfar auth show` does not prove a login,
because a new installation already shows the login `cadc` and the Server `canfar`.

Each command first prints the name of the active Server, such as `@canfar`. The outputs on this page leave that line
out.

<span id="log-in-directly-from-python"></span>
<span id="select-the-identity-and-server-in-python"></span>
Python uses the same saved login and Server. To log in without the command line, for example in a notebook, use
[`canfar.login()`](../cli/authentication-contexts.md#python). It works for SRCNet, and it cannot get a CADC
certificate.

<span id="edit-and-save-configuration"></span>
[Settings & Variables](configuration.md#edit) shows how to read and change what the client saved.

<span id="create-a-session"></span>
<span id="try-the-same-task-in-python"></span>
<span id="minimal-example"></span>
<span id="minimal-synchronous-example"></span>

## 3. Run your first Session { #first-session }

Choose **CLI** or **Python** in the first step, and the other steps follow your choice. Run the Python steps in one
prompt or one notebook, in this order. The first step saves the ID of the Session in `ids`, and the later steps use it.

<span id="use-async-workflows"></span>
<span id="async-version"></span>
<span id="async-example"></span>
<span id="minimal-asynchronous-example"></span>
For a program that uses `async` and `await`, [Common Tasks](examples.md) has each step with `AsyncSession`.

<span id="create-a-notebook-session"></span>
<span id="2-create-a-notebook"></span>
<span id="3-create-a-notebook"></span>
<span id="4-create-a-notebook"></span>

### Launch a notebook

=== "CLI"

    ```bash title="On your computer"
    canfar create --name first-notebook notebook skaha/astroml:latest
    ```

    !!! success "You should see"
        ```text
        Successfully created session 'first-notebook' (ID: ikvp1jtp)
        ```

    Your ID differs. In the next steps, replace `SESSION_ID` with your ID.

=== "Python"

    ```python title="On your computer"
    from canfar.sessions import Session

    with Session() as session:
        ids = session.create(
            name="first-notebook",
            image="skaha/astroml:latest",
            kind="notebook",
        )
    print(ids)
    ```

    !!! success "You should see"
        ```text
        ['ikvp1jtp']
        ```

    `create()` returns a list with the ID of the new Session. Your ID differs.

The Server accepted the Session, and the notebook is not ready yet. The image `skaha/astroml:latest` is short for
`images.canfar.net/skaha/astroml:latest`. `canfar image ls --kind notebook` lists the other images for notebooks.

<span id="use-fixed-resources"></span>
<span id="fixed-resources"></span>
<span id="headless-job"></span>
<span id="private-container-images"></span>
To choose cores and memory, to run a script without a browser, or to use a private image, see the
[settings of a launch](../platform/sessions/manage.md#settings).

<span id="troubleshooting"></span>
If the launch fails, the command prints `Failed to create session(s).`, and `create()` returns an empty list. To see
the reason of the Server, put `-vv` before `create`, or [catch the error in Python](examples.md#handle-failures).
[A launch or a Session fails](../platform/support/index.md#failed) lists the common reasons.

<span id="check-and-open-the-session"></span>
<span id="3-inspect-and-connect"></span>
<span id="4-check-status"></span>
<span id="5-check-status"></span>

### Wait until it runs

A new Session is `Pending` while the Server finds resources, gets the image and starts JupyterLab.

=== "CLI"

    List your Sessions. Run the command again until the status is `Running`.

    ```bash title="On your computer"
    canfar ps
    ```

    !!! success "You should see"
        ```text { .canfar-wide }
                                                    CANFAR Sessions

          SESSION ID   NAME             KIND       STATUS    IMAGE                                    CREATED
         ──────────────────────────────────────────────────────────────────────────────────────────────────────
          ikvp1jtp     first-notebook   notebook   Pending   images.canfar.net/skaha/astroml:latest   20 seconds
        ```

    The command lists your `Pending` and `Running` Sessions. For every other status, add `--all`. To filter a long
    list, add `--kind` or `--status`, as in `canfar ps --kind notebook --status Running`.

=== "Python"

    Ask for the status every 5 seconds, for at most 5 minutes.

    ```python title="On your computer"
    import time

    with Session() as session:
        for _ in range(60):
            status = session.info(ids)[0]["status"]
            print(status)
            if status != "Pending":
                break
            time.sleep(5)
    ```

    !!! success "You should see"
        ```text
        Pending
        Running
        ```

    `info()` returns one dictionary per Session. The loop ends at any status other than `Pending`, so it also ends when
    the Session fails. If it stops with an `IndexError`, the request failed. Run the step again.

<span id="6-inspect-startup-events"></span>
<span id="7-inspect-startup-events"></span>
If the Session stays `Pending` for several minutes, ask the Server for the reason with `canfar events SESSION_ID`, or
print `session.events(ids)` in Python. [Find out why a Session waits](../platform/sessions/manage.md#events) explains
the answer.

<span id="3-open-the-notebook"></span>
<span id="5-open-the-notebook"></span>
<span id="6-open-the-notebook"></span>

### Open the notebook

=== "CLI"

    ```bash title="On your computer"
    canfar open SESSION_ID
    ```

    !!! success "You should see"
        ```text
        Opening session ikvp1jtp in a new tab.
        ```

        JupyterLab opens in your browser.

    If the Session does not run yet, the command opens nothing and prints
    `Session ikvp1jtp is not ready to connect (status: Pending).`

=== "Python"

    ```python title="On your computer"
    with Session() as session:
        session.connect(ids)
    ```

    !!! success "You should see"
        JupyterLab opens in a new tab of your browser. The code prints nothing.

    `connect()` opens only a Session that runs. For any other status it opens nothing and logs a warning.

You can close the tab and the terminal. The Session keeps running, and the same step brings you back. By default it
ends after 4 days. `canfar info SESSION_ID` prints the remaining time as `Expiry Time`.

<span id="4-read-events-and-logs"></span>
<span id="4-inspect-events-and-logs"></span>

### Read the logs

The logs hold what JupyterLab printed since the Session started. They are empty while the Session is `Pending`.

=== "CLI"

    ```bash title="On your computer"
    canfar logs SESSION_ID
    ```

    !!! success "You should see"
        ```text
         Logs for session ikvp1jtp
        ```

        The lines of JupyterLab follow this title.

=== "Python"

    ```python title="On your computer"
    with Session() as session:
        logs = session.logs(ids)
    print(logs[ids[0]])
    ```

    !!! success "You should see"
        The lines that JupyterLab printed when it started.

    `logs()` returns a dictionary from Session ID to text.

<span id="remove-the-session"></span>
<span id="5-clean-up"></span>
<span id="7-clean-up"></span>
<span id="8-clean-up"></span>

### Delete the Session

!!! danger "You lose the files in `/scratch`"
    The Server deletes `/scratch`, the logs and the events together with the Session. Save what you want to keep
    under `/arc` first.

<span id="optional-data-check"></span>
<span id="3-work-with-data"></span>
Files under `/arc` stay. [`canfar data`](../cli/data.md) copies them to your computer, even after the Session is gone.

=== "CLI"

    Run the command, and type `y` when the client asks.

    ```bash title="On your computer"
    canfar delete SESSION_ID
    ```

    !!! success "You should see"
        ```text
        Confirm deletion of 1 session(s)? [y/n] (n): y
        Successfully deleted 1 session(s).
        ```

    In a script, `canfar delete --force SESSION_ID` deletes without the question.

=== "Python"

    ```python title="On your computer"
    with Session() as session:
        print(session.destroy(ids))
    ```

    !!! success "You should see"
        ```text
        {'ikvp1jtp': True}
        ```

    `destroy()` returns `True` for each ID whose request the Server accepted.

<span id="read-next"></span>
<span id="next-steps"></span>
Run `canfar ps` once more. The Session is no longer in the list.
