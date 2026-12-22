---
icon: lucide/download
---

<div id="install-and-set-up"></div>

# Install and log in

Install the `canfar` client on your computer and log in once. The command line and your Python programs then use the
same saved login to launch Sessions, list Container Images, read logs and clean up.

!!! note "Before you start"
    - You need Python 3.11 or later.
    - You need a CADC account [with access to the platform](../platform/get-started.md#get-access), or an account of
      the SKA Regional Centre Network (SRCNet).

<span id="use-the-published-release"></span>

## Install the client { #install }

The package `canfar` holds the `canfar` command and the Python modules. Choose by what you need.

| You need | Install with | You get |
| --- | --- | --- |
| The `canfar` command | `uv tool install` or `pipx install` | The command, in every terminal |
| `import canfar` in programs and notebooks | `pip install` in a virtual environment | The command and the modules, in that environment |
| `canfar` as a dependency of a project | `uv add` | The command and the modules, in that project |

!!! warning "A tool install hides `canfar` from your Python"
    `uv tool` and `pipx` put the client into an environment of its own and add only the command to your `PATH`.
    `import canfar` then fails in your own Python with `ModuleNotFoundError`.

Install the command alone as a tool, with [uv](https://docs.astral.sh/uv/) or [pipx](https://pipx.pypa.io/).

```bash title="On your computer"
uv tool install canfar
```

```bash title="On your computer"
pipx install canfar
```

Install the modules with `pip`, into the virtual environment of your program or notebook.

```bash title="On your computer"
python -m venv .venv
source .venv/bin/activate
pip install --upgrade canfar
```

In a project that uv manages, add the client as a dependency. This command needs a `pyproject.toml`. Then put `uv run`
before each command of this page, as in `uv run canfar version`.

```bash title="On your computer"
uv add canfar
```

Check the result. `canfar version` prints the installed version, and [What's new](updates.md) names the newest one.

```bash title="On your computer"
canfar version
```

To upgrade, run `uv tool upgrade canfar`, `pipx upgrade canfar` or `pip install --upgrade canfar`. Before you upgrade
from v1.5 or older, read the [Upgrade guide](migration.md), because v1.6.0 deletes your saved registry credential.

<span id="try-this-development-branch"></span>

??? note "Try the development branch"
    To test unreleased changes, use a separate checkout with its own environment. You need Git and uv.

    ```bash title="On your computer"
    git clone --branch main https://github.com/opencadc/canfar.git canfar-preview
    cd canfar-preview
    uv sync
    source .venv/bin/activate
    canfar --help
    ```

    The line with `activate` is for a shell on macOS or Linux. In another shell, put `uv run` before each command in
    the checkout, as in `uv run canfar ps`. A checkout can print the version of the last release. To see whether a
    feature is there, read the help of its command, such as `canfar create --help`.

    The checkout uses your normal `~/.canfar/config.yaml` and can upgrade it. An older client then cannot read the
    file. Read the [Upgrade guide](migration.md) first.

<span id="authenticate"></span>

## Log in { #log-in }

For a CADC account, run this command and type your CADC username and password.

```bash title="On your computer"
canfar login cadc
```

```text
Username: USERNAME
Password:
Checked 1 server in 0.4s with a 10s request timeout.
✓ Login completed successfully
```

The client saves a certificate for 30 days and selects the CANFAR Server. For an SRCNet account, run
`canfar login srcnet`, approve the login in your browser, and type the number of a Server.
[Log in and select a Server](../cli/authentication-contexts.md#log-in) explains each step.

To check the login, run a command that contacts the Server.

```bash title="On your computer"
canfar ps
```

```text
No pending or running sessions found.
Use --all to show all sessions.
```

!!! note "`canfar auth show` does not prove a login"
    A new installation already shows the login `cadc` and the Server `canfar`. `canfar ps` fails without a valid login
    and names the command to run.

<span id="create-a-session"></span>
<span id="use-async-workflows"></span>
<span id="use-fixed-resources"></span>

### Use the login in Python

Python uses the saved login and the selected Server, so a client such as `Session()` needs no arguments.
[First Session in Python](quick-start.md) launches a Session, and [Common tasks in Python](examples.md#launch) has the
async client and the settings for cores and memory.

<span id="log-in-directly-from-python"></span>
<span id="select-the-identity-and-server-in-python"></span>
To log in without the command line, for example in a notebook, use
[`canfar.login()`](../cli/authentication-contexts.md#python). It works for SRCNet, and it cannot get a CADC
certificate.

<span id="read-next"></span>

## Next steps

- [First Session with the CLI](../cli/quick-start.md) launches a notebook, opens it and deletes it.
- <span id="edit-and-save-configuration"></span>[Settings and variables](configuration.md#edit) shows what the client
  saved, and how to change it from the command line or from Python.
- <span id="private-container-images"></span>[Launch a private image](../platform/containers/registry.md#private)
  saves a registry credential for an image in a private project.
