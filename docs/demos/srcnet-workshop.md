---
icon: lucide/presentation
---

<div id="from-interactive-notebooks-to-batch-processing-with-canfar"></div>

# SRCNet workshop: from a notebook to many replicas

In this workshop we log in to a Science Platform Server of the SKA Regional Centre Network (SRCNet) and launch a
Jupyter notebook. Then we run a script as a batch job and share its work between two replicas. We type the commands
on our own computer and write the scripts in the notebook.

!!! note "Before you start"
    - You need an SRCNet account, and Python 3.11 or later on your computer.
    - To work only in your browser, follow [Get started](../platform/get-started.md). That way needs no client.

<span id="cli-setup"></span>
<span id="step-0-prerequisites"></span>
<span id="step-1-installation"></span>

## 1. Install the client

We need the `canfar` command now and the Python package in step 9. A virtual environment gives us both.

```bash title="On your computer"
python3 -m venv canfar-workshop
source canfar-workshop/bin/activate
pip install canfar
```

Run `canfar version` to check the installation. [Install the client](../client/get-started.md#install) has the other
ways.

??? note "Install only the command with pipx"
    `pipx` installs and runs Python applications in isolated environments. After `pipx install canfar` you have the
    command, and steps 1 to 7 work. Your `python` cannot import `canfar`, so step 9 fails.

    === "macOS"

        ```bash
        brew install pipx
        pipx ensurepath
        ```

    === "Linux"

        ```bash
        sudo apt update
        sudo apt install pipx
        pipx ensurepath
        ```

        These commands are for Ubuntu and Debian.

    === "Windows"

        ```powershell
        scoop install pipx
        pipx ensurepath
        ```

    Without a package manager, run `python3 -m pip install --user pipx` and then `python3 -m pipx ensurepath`.

<span id="step-2-authentication"></span>

## 2. Log in to SRCNet

```bash title="On your computer"
canfar login srcnet
```

The client prints a link, a code and a QR code, and opens the link in your browser when it can. We log in on that web
page and approve the request. You type no password into the client. The client then looks for the Servers of SRCNet
and asks which one to use. We type its number.

!!! success "You should see"
    ```text
    ✓ Successfully authenticated as USERNAME
    Select a Science Platform Server
      1. canSRC (ivo://canfar.net/src/skaha)
      2. espSRC (ivo://espsrc.iaa.csic.es/skaha)
      3. sweSRC (ivo://swesrc.chalmers.se/skaha)
    Number [1/2/3]: 1
    ✓ Login completed successfully
    ```

Your list can differ. If the client finds one Server, it selects that Server and asks nothing.

The client saved [the login](../cli/authentication-contexts.md#srcnet) and the selected Server. Every later command
uses both, and so does Python. Each command now first prints the name of the Server, such as `@canSRC`. The outputs
below leave that line out.

<span id="your-first-interactive-notebook"></span>
<span id="step-1-create-the-notebook"></span>

## 3. Launch a notebook

We list the notebook images of the Server and launch one. The image `skaha/astroml` includes astronomy libraries such
as `astropy`, `scipy` and `matplotlib`.

```bash title="On your computer"
canfar image ls --kind notebook
canfar create --name workshop notebook skaha/astroml:latest
```

!!! success "You should see"
    The table of the images, and then this line.

    ```text
    Successfully created session 'workshop' (ID: ikvp1jtp)
    ```

Your ID differs. In the next steps, replace `SESSION_ID` with your ID.

The title of the table names the registry host of the images. A short name such as `skaha/astroml:latest` always
stands for `images.canfar.net/skaha/astroml:latest`. If the title names another host, write the full name instead,
`HOST/PROJECT/IMAGE:TAG`.

<span id="step-2-check-the-status-of-your-session"></span>
<span id="step-3-open-in-your-browser"></span>

## 4. Wait until it runs, then open it

```bash title="On your computer"
canfar ps
```

!!! success "You should see"
    ```text { .canfar-wide }
                                              CANFAR Sessions

      SESSION ID   NAME       KIND       STATUS    IMAGE                                    CREATED
     ──────────────────────────────────────────────────────────────────────────────────────────────────
      ikvp1jtp     workshop   notebook   Pending   images.canfar.net/skaha/astroml:latest   20 seconds
    ```

We run `canfar ps` again until the status is `Running`. Then we open the notebook.

```bash title="On your computer"
canfar open SESSION_ID
```

!!! success "You should see"
    ```text
    Opening session ikvp1jtp in a new tab.
    ```

JupyterLab opens in your browser. It runs on the Science Platform, and not on your computer.

## 5. Save a script in your storage

In JupyterLab, we open a terminal, look up our home directory and save a small script there.

```bash title="In your Session"
echo $HOME
mkdir -p ~/workshop
echo 'print("Hello from a batch job")' > ~/workshop/echo.py
python ~/workshop/echo.py
```

!!! success "You should see"
    ```text
    /cavern/home/USERNAME
    Hello from a batch job
    ```

Your home directory stays when a Session ends, and every Session of yours on this Server sees it. Its path depends on
the Server. `/cavern/home/USERNAME` is the default of the platform, and the CANFAR Server uses `/arc/home/USERNAME`.
In the next steps, replace `/cavern/home/USERNAME` with the path that you got.

<span id="headless-mode-from-interactive-to-batch"></span>

## 6. Run the script as a batch job

A `headless` Session runs one command without a page in the browser, and ends when the command ends. We use the image
of the notebook, so the script finds the same software. The Session needs permission to read the script and its
inputs. In your home directory it has that.

```bash title="On your computer"
canfar create --name echo headless skaha/astroml:latest -- python /cavern/home/USERNAME/workshop/echo.py
```

!!! success "You should see"
    ```text
    Successfully created session 'echo' (ID: x8k2pd7q)
    ```

Everything after `--` is the command of the Session. We read what the script printed.

```bash title="On your computer"
canfar logs SESSION_ID
```

!!! success "You should see"
    ```text
     Logs for session x8k2pd7q

    Hello from a batch job
    ```

The logs are empty until the script has started. `canfar ps --all` shows the status. It ends as `Completed`, or as
`Failed` if the script fails. By default, the Server removes a `headless` Session and its logs one hour after its end.

<span id="scaling-up-from-one-to-many"></span>

## 7. Launch two replicas

One option launches the same command several times.

```bash title="On your computer"
canfar create --name echo --replicas 2 headless skaha/astroml:latest -- python /cavern/home/USERNAME/workshop/echo.py
```

!!! success "You should see"
    ```text
    Successfully created 2 sessions named 'echo':
      - m4w9c2hz
      - t7b5n1ye
    ```

These are two separate Sessions, `echo-1` and `echo-2`. The Server decides when each of them runs, and that depends
on the free resources. Keep the IDs, and check the status and the output of each Session. If the client reports fewer
IDs than replicas, a part of the work did not start.

Both replicas ran the same script and printed the same line.

<span id="the-python-client-distributing-your-workload"></span>
<span id="the-problem"></span>

## 8. Give each replica its share

We have six FITS files and two replicas. Each replica must choose its own files, and for that all replicas need the
same ordered list. In the notebook, we run this cell once. It saves the list.

```python title="In your Session"
import json
from pathlib import Path

folder = Path.home() / "workshop"
folder.mkdir(exist_ok=True)
files = [f"image-{n:02d}.fits" for n in range(1, 7)]
(folder / "files.json").write_text(json.dumps(files))
```

<span id="the-solution"></span>
The client gives each replica of a `headless` Session its number in `REPLICA_ID` and the number of replicas in
`REPLICA_COUNT`. The functions in `canfar.helpers.distributed` read the two values and share a list. We save this
script as `worker.py` in the directory `workshop`.

```python title="worker.py" hl_lines="10"
import json
import os
from pathlib import Path

from canfar.helpers import distributed

folder = Path.home() / "workshop"
files = json.loads((folder / "files.json").read_text())
replica = os.environ.get("REPLICA_ID", "1")
for name in distributed.chunk(files):
    (folder / f"{name}.txt").write_text(f"processed by replica {replica}\n")
    print(f"Replica {replica} processed {name}")
```

- **`chunk(files)`** gives each replica one block of neighbouring items, and the last replica also gets the rest. It
  fits inputs of a similar size.
- **`stripe(files)`** gives each replica every Nth item. It fits inputs whose size varies along the list.
- **The line that writes a file** stands for your analysis. Your worker must write one result for each input, under a
  name of its own, into storage that stays.

The image of the workers must contain Python, the `canfar` package and the packages of your analysis.

<span id="putting-it-all-together-a-complete-workflow"></span>

## 9. Launch the workers from Python

On our computer, we save this script as `launch.py`, with our own path in `args`. Python uses the login of step 2.

```python title="launch.py"
from canfar.sessions import Session

with Session() as session:
    ids = session.create(
        name="workshop-batch",
        image="skaha/astroml:latest",
        kind="headless",
        cmd="python",
        args="/cavern/home/USERNAME/workshop/worker.py",
        replicas=2,
    )
print(f"Launched {len(ids)} of 2 Sessions: {ids}")
```

```bash title="On your computer"
python launch.py
canfar logs c6j3x8qd z2f9r4ku
```

!!! success "You should see"
    ```text
    Launched 2 of 2 Sessions: ['c6j3x8qd', 'z2f9r4ku']

     Logs for session c6j3x8qd

    Replica 1 processed image-01.fits
    Replica 1 processed image-02.fits
    Replica 1 processed image-03.fits


     Logs for session z2f9r4ku

    Replica 2 processed image-04.fits
    Replica 2 processed image-05.fits
    Replica 2 processed image-06.fits
    ```

Use your own IDs in the second command, and run it when the Sessions have ended. If the script reports fewer than 2
Sessions, a launch failed. [Handle a failed launch](../client/examples.md#handle-failures) shows how to get the
reason.

<span id="step-4-clean-up"></span>

## 10. Clean up

!!! danger "You lose every file outside your storage"
    The Server deletes a Session together with its logs and with the files that are not in your home or project
    directory. Save notebooks, scripts and results there first, and check that another Session can read them.

We delete only the Sessions that we launched, so that others can use the resources. The client asks before it
deletes, and we type `y`.

```bash title="On your computer"
canfar delete SESSION_ID
```

!!! success "You should see"
    ```text
    Confirm deletion of 1 session(s)? [y/n] (n): y
    Successfully deleted 1 session(s).
    ```

The command takes several IDs.

??? note "Recordings of an earlier workshop"
    Older recordings may show earlier commands. Where a recording differs from this page, use the commands of this
    page and the help of the installed command, such as `canfar create --help`.

    Install the client.
    <script src="https://asciinema.org/a/IVLebHvaeWcBrPqlBa3hD2swz.js" id="asciicast-IVLebHvaeWcBrPqlBa3hD2swz" async="true"></script> <!-- pragma: allowlist secret -->

    Log in.
    <script src="https://asciinema.org/a/a0bGaulLPlR2g3Go95I5BYKIz.js" id="asciicast-a0bGaulLPlR2g3Go95I5BYKIz" async="true"></script> <!-- pragma: allowlist secret -->

    Launch a notebook.
    <script src="https://asciinema.org/a/RXcq9uqXnx31TFM420pJdoId4.js" id="asciicast-RXcq9uqXnx31TFM420pJdoId4" async="true"></script> <!-- pragma: allowlist secret -->

    Check the status.
    <script src="https://asciinema.org/a/IXgNpwRGNratcRFnqOKXRh3qA.js" id="asciicast-IXgNpwRGNratcRFnqOKXRh3qA" async="true"></script> <!-- pragma: allowlist secret -->

    Clean up.
    <script src="https://asciinema.org/a/eQHnbK2Y5qnVogwELX1UUpUf3.js" id="asciicast-eQHnbK2Y5qnVogwELX1UUpUf3" async="true"></script> <!-- pragma: allowlist secret -->

## Next steps

- [Batch pipeline in Python](../client/advanced-examples.md) adds what a real run needs: a check of every result, a
  new attempt for missing work, and clean-up.
- [Batch processing](../platform/sessions/batch.md#replicas) explains replicas and their limits.
- [Select a Server](../cli/authentication-contexts.md#select-a-server) changes to another Server of SRCNet.
