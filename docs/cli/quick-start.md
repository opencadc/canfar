---
icon: lucide/timer
---

<div id="cli-quickstart"></div>

# First Session with the CLI

Launch a notebook Session from your terminal, wait until it runs, open it in the browser, read its logs and delete it.
Each step shows the command and what it prints.

!!! note "Before you start"
    - [Install the client](../client/get-started.md#install).
    - You need a CADC account [with access to the platform](../platform/get-started.md#get-access). With an account of
      the SKA Regional Centre Network, [log in to SRCNet](authentication-contexts.md#srcnet) in step 1.

<span id="install-and-log-in"></span>
<span id="1-install"></span>
<span id="2-log-in"></span>

## 1. Log in

Run the login, and type your CADC username and password when the client asks.

```bash title="On your computer"
canfar login cadc
```

!!! success "You should see"
    ```text
    ✓ Login completed successfully
    ```

With a valid certificate from an earlier login, the client asks nothing. From now on, each command first prints the
name of the active Server, `@canfar`. The outputs on this page leave that line out.

<span id="create-a-notebook-session"></span>
<span id="3-create-a-notebook"></span>
<span id="4-create-a-notebook"></span>

## 2. Launch a notebook

```bash title="On your computer"
canfar create --name first-notebook notebook skaha/astroml:latest
```

!!! success "You should see"
    ```text
    Successfully created session 'first-notebook' (ID: ikvp1jtp)
    ```

The Server accepted the Session. Your ID differs. In the next steps, replace `SESSION_ID` with your ID.

The image `skaha/astroml:latest` is short for `images.canfar.net/skaha/astroml:latest`.
`canfar image ls --kind notebook` lists the other images for notebooks.

<span id="troubleshooting"></span>
If the command prints `Failed to create session(s).`, put `-vv` before `create` to see the reason of the Server.
[A launch or a Session fails](../platform/support/index.md#failed) lists the common reasons.

<span id="check-and-open-the-session"></span>
<span id="4-check-status"></span>
<span id="5-check-status"></span>

## 3. Wait until it runs

A new Session is `Pending` while the Server finds resources, gets the image and starts JupyterLab. List your Sessions.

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

Run `canfar ps` again until the status is `Running`. The command lists your `Pending` and `Running` Sessions. For
every other status, add `--all`.

<span id="6-inspect-startup-events"></span>
<span id="7-inspect-startup-events"></span>
If the Session stays `Pending` for several minutes, ask the Server for the reason with `canfar events SESSION_ID`.
[Find out why a Session waits](../platform/sessions/manage.md#events) explains the answer.

<span id="5-open-the-notebook"></span>
<span id="6-open-the-notebook"></span>

## 4. Open the notebook

```bash title="On your computer"
canfar open SESSION_ID
```

!!! success "You should see"
    ```text
    Opening session ikvp1jtp in a new tab.
    ```

JupyterLab opens in your browser. If the Session does not run yet, the command opens nothing and prints
`Session ikvp1jtp is not ready to connect (status: Pending).`

You can close the tab. The Session keeps running, and `canfar open` brings you back. By default it ends after 4 days.
`canfar info SESSION_ID` prints the remaining time as `Expiry Time`.

## 5. Read the logs

The logs hold what JupyterLab printed since the Session started. They are empty while the Session is `Pending`.

```bash title="On your computer"
canfar logs SESSION_ID
```

!!! success "You should see"
    ```text
     Logs for session ikvp1jtp
    ```

    The lines of JupyterLab follow this title.

<span id="remove-the-session"></span>
<span id="7-clean-up"></span>
<span id="8-clean-up"></span>

## 6. Delete the Session

!!! danger "You lose the files in `/scratch`"
    The Server deletes `/scratch`, the logs and the events together with the Session. Save what you want to keep
    under `/arc` first.

Delete the Session, and type `y` when the client asks.

```bash title="On your computer"
canfar delete SESSION_ID
```

!!! success "You should see"
    ```text
    Confirm deletion of 1 session(s)? [y/n] (n): y
    Successfully deleted 1 session(s).
    ```

Run `canfar ps` once more. The Session is no longer in the list. In a script, `canfar delete --force SESSION_ID`
deletes without the question.

## Next steps

- <span id="fixed-resources"></span>[Launch and manage Sessions](../platform/sessions/manage.md#settings) sets cores,
  memory and the other options of a launch, and renews a Session.
- <span id="headless-job"></span>[Batch processing](../platform/sessions/batch.md#run-one-script) runs a script in a
  `headless` Session, without a browser.
- <span id="optional-data-check"></span><span id="3-work-with-data"></span>[Data commands](data.md) lists and copies
  the files in your storage.
