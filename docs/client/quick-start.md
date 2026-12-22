---
icon: lucide/timer
---

<div id="python-quickstart"></div>

# First Session in Python

Launch a notebook Session from Python, wait until it runs, open it in the browser, read its logs and delete it. Each
step shows the code and what it prints.

We run the steps in one Python prompt or one notebook, in this order. Step 2 saves the ID of the Session in `ids`, and
the later steps use it.

!!! note "Before you start"
    - [Install the client](get-started.md#install) into the Python environment that you use here.
    - You need a CADC account [with access to the platform](../platform/get-started.md#get-access). With an account of
      the SKA Regional Centre Network, [log in to SRCNet](../cli/authentication-contexts.md#srcnet) in step 1.

<span id="1-authenticate"></span>

## 1. Log in

Log in once in a terminal, and type your CADC username and password when the client asks. Python uses the saved login.

```bash title="On your computer"
canfar login cadc
```

!!! success "You should see"
    ```text
    ✓ Login completed successfully
    ```

<span id="2-create-a-notebook"></span>

## 2. Launch a notebook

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

`create()` returns a list with the ID of the new Session. Your ID differs. The Server accepted the Session, and the
notebook is not ready yet.

<span id="troubleshooting"></span>
If the list is empty, the launch failed. [Handle a failed launch](examples.md#handle-failures) shows how to get the
reason of the Server.

<span id="3-inspect-and-connect"></span>

## 3. Wait until it runs

A new Session is `Pending` while the Server finds resources, gets the image and starts JupyterLab. Ask for the status
every 5 seconds, for at most 5 minutes.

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

If the Session stays `Pending`, print `session.events(ids)` to see what the Server is doing.
[Find out why a Session waits](../platform/sessions/manage.md#events) explains the answer.

<span id="3-open-the-notebook"></span>

## 4. Open the notebook

```python title="On your computer"
with Session() as session:
    session.connect(ids)
```

!!! success "You should see"
    JupyterLab in a new tab of your browser. The code prints nothing.

`connect()` opens only a Session that runs. For any other status it opens nothing and logs a warning.

You can close the tab, and you can close Python. The Session keeps running, and `connect()` brings you back. By
default it ends after 4 days.

<span id="4-read-events-and-logs"></span>
<span id="4-inspect-events-and-logs"></span>

## 5. Read the logs

The logs hold what JupyterLab printed since the Session started. `logs()` returns a dictionary from Session ID to
text.

```python title="On your computer"
with Session() as session:
    logs = session.logs(ids)
print(logs[ids[0]])
```

!!! success "You should see"
    The lines that JupyterLab printed when it started.

<span id="5-clean-up"></span>

## 6. Delete the Session

!!! danger "You lose the files in `/scratch`"
    The Server deletes `/scratch`, the logs and the events together with the Session. Save what you want to keep
    under `/arc` first.

```python title="On your computer"
with Session() as session:
    print(session.destroy(ids))
```

!!! success "You should see"
    ```text
    {'ikvp1jtp': True}
    ```

`destroy()` returns `True` for each ID whose request the Server accepted.

## Next steps

- <span id="async-version"></span>[Common tasks in Python](examples.md) has a recipe for each step, for `Session` and
  for `AsyncSession`, with a time limit and the handling of errors.
- [Batch pipeline in Python](advanced-examples.md) runs a script in many `headless` Sessions and checks the results.
- [Session](session.md) lists every method and argument.
