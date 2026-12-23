---
icon: lucide/monitor-off
---

<div id="batch-processing"></div>

# Headless Sessions

A `headless` Session runs your script on CANFAR without a browser and without a screen. Other computing centres call
this a batch job. You are needed only at the start and at the end:

<div class="canfar-steps" markdown>

1.  :lucide-send: Launch

    You start your script with one command.

2.  :lucide-server: Run

    CANFAR runs it for minutes, hours, or days. You can close your laptop.

3.  :lucide-folder-check: Results

    You find them in `/arc`, your storage on CANFAR.

</div>

Use it for code that already works, when a run takes hours or when you have many files:

| | Notebook | Headless |
| --- | --- | --- |
| You work in | JupyterLab in your browser | Nothing. You launch a script and read later what it printed. |
| The code runs | When you run a cell | From the first line to the last, without you |
| The Session ends | When you delete it, or by default after 4 days | When the script ends, or by default after 14 days |
| Use it to | Explore data and write code | Run finished code for hours, or on many files |

On this page, we launch a small practice script and find its results. Then you
[run your own script](#run-one-script) and [share many files between copies](#replicas).

!!! note "Before you start"

    - [Launch a Notebook Session](notebook.md) with the image `skaha/astroml:latest`. We write and test the script
      there.
    - [Install the client and log in](../../client/get-started.md) on your computer, because the Science Portal
      cannot launch or show `headless` Sessions. On CANFAR, you can also type the `canfar` commands of this page in
      a terminal of that notebook, **File > New > Terminal**. The client is installed there, and you
      [are logged in](../../cli/authentication-contexts.md#cadc).

<span id="submit-from-the-cli"></span>
<span id="submit-a-headless-session"></span>

## 1. Save the script

Open a notebook in JupyterLab and run this cell. It writes ten practice files, each with 500 brightness values of an
invented star:

```python title="In a notebook cell"
import random
from pathlib import Path

stars = Path.home() / "headless" / "stars"
stars.mkdir(parents=True, exist_ok=True)

random.seed(1)
for number in range(1, 11):
    values = [random.gauss(100, number) for _ in range(500)]
    text = "\n".join(f"{value:.2f}" for value in values)
    (stars / f"star-{number:02}.txt").write_text(text)
```

The next cell holds the script. Its first line tells the notebook to save the cell as the file `measure.py` and not
to run it:

```python title="In a notebook cell"
%%writefile ~/headless/measure.py
import statistics
from pathlib import Path

folder = Path.home() / "headless"
results = folder / "results"
results.mkdir(exist_ok=True)

files = sorted((folder / "stars").glob("*.txt"))
for path in files:
    values = [float(line) for line in path.read_text().split()]
    mean = statistics.mean(values)
    spread = statistics.stdev(values)
    (results / path.name).write_text(f"{mean:.1f} {spread:.1f}\n")
    print(f"{path.stem}: mean {mean:.1f}, spread {spread:.1f}", flush=True)
```

For each star, the script prints one line and saves one small file in the folder `results`. `Path.home()` is your
home directory, `/arc/home/USERNAME`. Files there stay when a Session ends.

## 2. Test the script

A third cell runs the file from its first line to its last, as the `headless` Session will do:

```bash title="In a notebook cell"
!python ~/headless/measure.py
```

!!! success "You should see"

    ```text
    star-01: mean 100.1, spread 1.0
    star-02: mean 99.8, spread 2.1
    star-03: mean 100.1, spread 3.1
    star-04: mean 100.2, spread 3.9
    star-05: mean 99.7, spread 4.9
    star-06: mean 100.2, spread 5.8
    star-07: mean 100.0, spread 6.8
    star-08: mean 100.2, spread 8.1
    star-09: mean 99.8, spread 9.0
    star-10: mean 99.5, spread 9.8
    ```

If you see an error, repair it now. In the notebook you see each error at once, and in a `headless` Session only
when you read the log.

Then delete the results of the test. Each result that you find later comes from the `headless` Session:

```bash title="In a notebook cell"
!rm -r ~/headless/results
```

Leave the notebook open for step 6.

## 3. Launch the script

Type this command in a terminal on your computer, or in a terminal of the notebook. It asks the CANFAR Server, which
runs all Sessions, to run your script:

```bash title="On your computer"
canfar create --name measure headless skaha/astroml:latest \
  -- python headless/measure.py
```

| Part of the command | What it means |
| --- | --- |
| `--name measure` | A name of your choice, by which you find the Session again. |
| `headless` | The kind of the Session: no browser and no screen. |
| `skaha/astroml:latest` | The Container Image, which holds the software. Take the image of your notebook, and the script finds the same packages. |
| `--` | The options of `canfar create` end here, and your own command begins. |
| `python headless/measure.py` | The command that runs your script. It starts in your home directory, which has the folder `headless`. |

!!! success "You should see"

    ```text
    Successfully created session 'measure' (ID: ikvp1jtp)
    ```

`ikvp1jtp` is the ID of the Session. Yours is different. Use it in the next steps in place of `SESSION_ID`.

The script now needs neither you nor your computer. You can close your laptop.

<span id="monitor-and-clean-up"></span>
<span id="monitor-and-troubleshoot"></span>
<span id="pending-means-waiting-not-running"></span>

## 4. See how far it is { #status }

```bash title="On your computer"
canfar ps --all --kind headless
```

!!! success "You should see"

    ``` { .text .canfar-wide }
     SESSION ID   NAME      KIND       STATUS      IMAGE                                    CREATED
    ──────────────────────────────────────────────────────────────────────────────────────────────────
     ikvp1jtp     measure   headless   Completed   images.canfar.net/skaha/astroml:latest   2 minutes
    ```

| Status | What it means | What you do |
| --- | --- | --- |
| `Pending` | The Session waits for free cores and memory, or the Server fetches the image. | Wait. If it takes long, [find out why](manage.md#events). |
| `Running` | Your script runs. | Nothing. Run `canfar ps` again later. |
| `Completed` | Your script reached its end and reported no error (exit code 0). | [Check the results](#6-open-the-results). |
| `Failed` | Your script ended with an error, or it still ran after 14 days, the default limit. | [Read the log](#log). |
| Not in the list | The script ended more than 1 hour ago, with or without an error. | [Check the results](#6-open-the-results), and [the output that you saved](#keep-log). |

## 5. Read what the script printed { #log }

```bash title="On your computer"
canfar logs SESSION_ID
```

The log holds everything that the script printed, here the same ten lines as in step 2. If the script failed, the
last lines name the error.

!!! warning "The log is gone 1 hour after the script ends"

    By default, the Server then removes the Session with its log and its events. For a run that ends while you are
    away, [save the output to a file](#keep-log).

## 6. Open the results

Go back to the notebook, and list the folder that you deleted in step 2:

```bash title="In a notebook cell"
!ls ~/headless/results
```

You should see ten files, `star-01.txt` to `star-10.txt`. The `headless` Session wrote them, and they stay after it
is gone.

The Server removes the `headless` Session by itself. The notebook runs on, so [delete it](manage.md#delete) when you
are done.

<span id="storage-rules"></span>

## Run your own script { #run-one-script }

Your own script goes through the same six steps. Save it and its data under `/arc`, for example in
`/arc/projects/PROJECT`, and replace `PROJECT` with the name of your project. Without a project, use
`/arc/home/USERNAME` instead.

### Prepare the script

Nobody watches a `headless` Session and nobody answers its questions. Change the script where it expects you:

| In a notebook, you | In a `headless` Session | Do this |
| --- | --- | --- |
| Run one cell after another | The Server runs a file from top to bottom. | Turn the notebook into a script with `!jupyter nbconvert --to script NOTEBOOK.ipynb`. Delete the lines with `get_ipython()`, which work only in a notebook. |
| Answer the question of `input()` | Nobody answers, and the script ends with `EOFError`. | Write the value into the script, or [pass it as an argument](../best-practices.md#make-commands-reproducible). |
| Look at a plot | Nobody sees it. | Save it: `plt.savefig("/arc/projects/PROJECT/plot.png")`. |
| Open files next to the notebook | The command starts in your home directory. | Use full paths, such as `/arc/projects/PROJECT/data`. |
| Watch the output | Python holds back what it prints, and the log stays empty for a while. | Start Python with `python -u`, or print with `flush=True`. |
| Start again after an error | The Server does not run a failed script again. | Save the result of each file at once, and skip the files that are done. |

This script is ready for a `headless` Session, but it only copies the files. Replace the marked line with your
reduction, and write the result to `partial`. With Astropy, use `hdus.writeto(partial, overwrite=True)`:

```python title="/arc/projects/PROJECT/reduce.py" hl_lines="11"
from pathlib import Path

folder = Path("/arc/projects/PROJECT")
files = sorted((folder / "data").glob("*.fits"))
for path in files:
    result = folder / "results" / path.name
    if result.exists():
        continue
    result.parent.mkdir(exist_ok=True)
    partial = result.with_suffix(".part")
    partial.write_bytes(path.read_bytes())
    partial.rename(result)
    print(f"{path.name} is done", flush=True)
print("Done")
```

You can start this script as often as you like, because it skips each file whose result exists. A result gets its
name only when it is complete, so a stop in the middle leaves no half-written file that looks like a result.

### Save the output to a file { #keep-log }

By default, the log is gone 1 hour after the script ends, and with it the error of a run that failed at night. Let a
short shell script start yours and save what it prints:

```bash title="In a notebook cell"
%%writefile /arc/projects/PROJECT/run.sh
#!/bin/bash
set -o pipefail

cd /arc/projects/PROJECT
python -u reduce.py 2>&1 | tee run.log
```

| Part of the file | What it does |
| --- | --- |
| `set -o pipefail` | The Session becomes `Failed` when your script fails. Without this line, it would be `Completed`. |
| `cd /arc/projects/PROJECT` | Goes to the folder of your script. |
| `python -u` | Prints each line at once. |
| `2>&1` | Adds the error messages to the output. |
| `tee run.log` | Writes the output to the file `run.log`, and still shows it in `canfar logs`. The next run replaces the file. |

The script above prints `Done` as its last line, so the file also shows whether the script reached its end.

### Test it with the same image

Start `run.sh` in a terminal of a [Notebook Session](notebook.md) that has the image you want for the `headless`
Session:

```bash title="In a terminal of JupyterLab"
bash /arc/projects/PROJECT/run.sh
```

When the first results are there, stop the test with **Ctrl+C** and look at them. If they are right, keep them, and
the `headless` Session skips these files. If they are wrong, correct the script and delete the folder `results`.

A `headless` Session has the same image, the same user, and the same files under `/arc` as this notebook. It differs
in three more points:

- The Server can [stop a running script](index.md#states) to make room for work with a higher priority. It starts the
  script again later, from the beginning and with an empty `/scratch`. A script that skips the files that are done
  then has only the others left to do.
- The Server sets only `OMP_NUM_THREADS`, and not the other [thread variables](limits.md#threads) of a notebook.
- It does not count towards your [number of Sessions](limits.md#number). By default, it waits behind interactive
  Sessions [in the queue](limits.md#scheduling).

<span id="submit-from-python"></span>
<span id="python-api"></span>
<span id="what-create-prints"></span>

### Launch it

=== "CLI"

    ```bash title="On your computer"
    canfar create --name reduce headless skaha/astroml:latest \
      -- bash /arc/projects/PROJECT/run.sh
    ```

    Everything after `--` is your command, so an option there belongs to your script. For example,
    `-- python reduce.py --debug` passes `--debug` to `reduce.py`. Put the options of `canfar create` before the `--`.

    Write the full path on CANFAR, and not `~`. Your computer replaces `~` with its own home directory before it
    sends the command. A path without a `/` at its start, as in step 3, begins in your home directory on CANFAR.

    The command prints the Session ID. For use in a program, add
    [`--output json`](../../cli/cli-help.md#machine-output) before the `--`. The command then prints only the list
    of IDs.

=== "Python"

    ```python title="On your computer"
    from canfar.sessions import Session

    with Session() as session:
        ids = session.create(
            name="reduce",
            image="skaha/astroml:latest",
            kind="headless",
            cmd="bash",
            args="/arc/projects/PROJECT/run.sh",
        )
    print(ids)  # ["ikvp1jtp"]
    ```

    `cmd` is the program, and `args` is one string with all its arguments.

`canfar image ls --kind headless` lists the images with the label `headless`. Other images of your test work too.

If the launch reports a failure, run `canfar ps --all` before you launch again. The Server
[may have accepted the Session](../../client/bug-reports.md#create-fails) although the client got no reply.

No command of the client waits for the end of a Session. A program can, as in
[Batch Processing in Python](../../client/advanced-examples.md#3-submit-and-monitor-an-attempt).

### Put several steps into a script file

The client joins the words after `--` with spaces, and the Server splits them again at every space, so quotes do not
survive. For example, `-- bash -c "python a.py && python b.py"` arrives as `bash` with six separate arguments, and
bash then runs only `python`. A command with several steps, a pipe, or a space in an argument therefore needs a file
such as `run.sh`:

```bash title="run.sh"
#!/bin/bash
set -euo pipefail

cd /arc/projects/PROJECT
{
  python -u calibrate.py "data/night 1"
  python -u stack.py "data/night 1"
} 2>&1 | tee run.log
```

`set -euo pipefail` ends the script at the first error. The Session then becomes `Failed` and not `Completed`. The
braces send the output of all steps to one file.

<span id="resource-guidance"></span>

### Set cores, memory, and variables

[Options of `canfar create`](manage.md#settings) set the size of the Session and its environment variables:

```bash title="On your computer"
canfar create --name reduce --cpu 4 --memory 16 --env MODE=test \
  headless skaha/astroml:latest -- bash /arc/projects/PROJECT/run.sh
```

Each option has its rules:

- Without `--cpu` and `--memory`, the Session is [flexible](limits.md#flexible-and-fixed). Set them when you have
  measured what the script needs. A larger request [does not start sooner](limits.md#scheduling).
- Repeat `--env KEY=VALUE` for each variable. You cannot set some names: the Server sets `HOME`, `PWD`,
  `OMP_NUM_THREADS`, and the names that start with `skaha_`, and the client sets `REPLICA_ID` and `REPLICA_COUNT`.
- `--env OMP_NUM_THREADS=4` therefore has no effect. To get 4 [threads](limits.md#threads), request 4 cores, or
  write `export OMP_NUM_THREADS=4` into `run.sh`.
- To request a GPU, add `--gpu 1` on a [Server with GPUs](limits.md#gpus).

<span id="private-images"></span>

For an image of a private project, save your credential with `canfar registry login`, add `--private`, and
[name the image with its registry](../containers/registry.md#private), such as
`images.canfar.net/PROJECT/IMAGE:TAG`.

## Run many copies { #replicas }

One Session processes your files one after another. With `--replicas`, several Sessions share the files and work at
the same time. Each copy is a `headless` Session of its own with the same command, and is called a replica.

Three replicas share the ten stars of the practice script like this:

--8<-- "docs/client/helpers.md:stripe"

Two lines of the script are different, and they are marked here. `distributed.stripe` gives each replica its own part
of the list:

```python title="In a notebook cell" hl_lines="5 12"
%%writefile ~/headless/measure.py
import statistics
from pathlib import Path

from canfar.helpers import distributed

folder = Path.home() / "headless"
results = folder / "results"
results.mkdir(exist_ok=True)

files = sorted((folder / "stars").glob("*.txt"))
for path in distributed.stripe(files):
    values = [float(line) for line in path.read_text().split()]
    mean = statistics.mean(values)
    spread = statistics.stdev(values)
    (results / path.name).write_text(f"{mean:.1f} {spread:.1f}\n")
    print(f"{path.stem}: mean {mean:.1f}, spread {spread:.1f}", flush=True)
```

In a notebook, `stripe` returns the whole list, so you can test the script there as before. Then delete the results
again, so that each file that you find later comes from a replica:

```bash title="In a notebook cell"
!rm -r ~/headless/results
```

Launch three replicas:

```bash title="On your computer"
canfar create --name measure --replicas 3 headless skaha/astroml:latest \
  -- python headless/measure.py
```

!!! success "You should see"

    ```text
    Successfully created 3 sessions named 'measure':
      - c6j3x8qd
      - z2f9r4ku
      - m4w9c2hz
    ```

The client names the Sessions `measure-1` to `measure-3`. When all three are `Completed`, the log of `measure-1` shows
the stars 1, 4, 7, and 10, and the folder `results` has the files of all ten stars.

### Share your own files

In [your script](#prepare-the-script), two lines change:

```python title="/arc/projects/PROJECT/reduce.py" hl_lines="1 4"
from canfar.helpers import distributed

files = sorted((folder / "data").glob("*.fits"))
for path in distributed.stripe(files):
    result = folder / "results" / path.name
    if result.exists():
        continue
    # The rest of the script stays the same.
```

Share the whole list, and skip the finished files inside the loop, as here. If a replica removes them from the list
first, it shares a shorter list than the replicas that started earlier, and some files are never reduced.

The client gives each replica two variables. `REPLICA_ID` is the number of the replica, from 1. `REPLICA_COUNT` is the
number of replicas. `stripe` reads them for you. [Its page](../../client/helpers.md) shows a second way to share a
list, `chunk`.

If your image does not have the client, read the two variables yourself. This loop takes the same files as `stripe`,
and in a notebook, where the variables are missing, it takes all of them:

```python
import os

replica = int(os.environ.get("REPLICA_ID", "1"))
count = int(os.environ.get("REPLICA_COUNT", "1"))

for path in files[replica - 1 :: count]:
    print(f"Replica {replica} of {count} reduces {path.name}")
```

Write `run.sh` again, so that each replica saves its output in a file of its own. In a notebook, where the variable is
missing, `:-1` stands for the number 1:

```bash title="In a notebook cell" hl_lines="6"
%%writefile /arc/projects/PROJECT/run.sh
#!/bin/bash
set -o pipefail

cd /arc/projects/PROJECT
python -u reduce.py 2>&1 | tee "run-${REPLICA_ID:-1}.log"
```

Launch two or three replicas first and check their results. Then launch as many as you need, at most 256 with one
command:

```bash title="On your computer"
canfar create --name reduce --replicas 100 \
  headless skaha/astroml:latest -- bash /arc/projects/PROJECT/run.sh
```

In Python, pass `replicas=100` to `create()`.

Check these points before you launch many replicas:

- Let [each replica write files of its own](../storage/index.md#concurrent).
- The launch returns the IDs that the Server accepted, which can be fewer than you asked for. `canfar create` then
  still exits with 0, and does not say that some are missing. Count the IDs, and run
  `canfar ps --all --kind headless` before you launch again, so that no part runs twice.

<span id="storage-and-cleanup"></span>
<span id="related-guides"></span>

## Save the results, then delete { #results }

Write results under `/arc/home/USERNAME/` or `/arc/projects/PROJECT/`. They stay when the Session ends.

`/scratch` is faster, but each Session has its own, and the Server deletes it with the Session. If the script
works in `/scratch`, let it [copy the results to `/arc`](../storage/transfers.md#scratch) as its last step.

The Server removes a finished `headless` Session by itself. To delete Sessions sooner, use `canfar prune`.

!!! danger "`canfar prune` asks no question"

    It deletes every Session that fits, with its logs. List the Sessions first with
    `canfar ps --all --kind headless`.

```bash title="On your computer"
canfar prune reduce- headless Completed
```

This command deletes your `Completed` `headless` Sessions whose names start with `reduce-`, such as the replicas
`reduce-1` to `reduce-100`. For the failed ones, write `Failed` in place of `Completed`. To delete one Session, also
when it still waits or runs, run `canfar delete SESSION_ID`.
[Delete many Sessions](manage.md#delete-many) has the Python form.

<span id="troubleshooting"></span>

## If something goes wrong

Read the log first. Then correct the script, test it in the notebook, and launch it again.

| What you see | Do this |
| --- | --- |
| `No such file or directory` | Check the path. The full path of a file on CANFAR starts with `/arc`, and not with a directory of your computer. |
| `ModuleNotFoundError` | The image does not have the package. [Install it under your home directory](notebook.md#packages) in a notebook with the same image, or choose another image. |
| `EOFError` | The script asks a question. [Prepare the script](#prepare-the-script) without `input()`. |
| `Killed` | The script needs more memory. [Request a fixed amount](#set-cores-memory-and-variables). |
| `Completed`, but a result is missing | Look for its path in the script. A file outside `/arc` was inside the container, and it is gone. |
| An empty log | `canfar events SESSION_ID` shows what the Server did with the Session. |
| No log and no Session | The script ended more than 1 hour ago. [Save the output to a file](#keep-log), and launch it again. |
| Something else | [Troubleshooting & Support](../support/index.md#failed) has more cases, and tells you how to get help. |
