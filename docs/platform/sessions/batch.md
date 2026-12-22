---
icon: lucide/zap
---

# Batch processing

Run a script on CANFAR without a browser. A `headless` Session runs one command in a Container Image and ends when
the command ends. Launch one Session for one script, or many copies that share the work.

!!! note "Before you start"

    - [Install the client and log in](../../client/get-started.md). The Science Portal cannot launch or show
      `headless` Sessions.
    - Put your script and its data under `/arc`.

<span id="submit-from-the-cli"></span>
<span id="submit-a-headless-session"></span>

## Run one script { #run-one-script }

### Test the script in a notebook

Launch a [Notebook Session](notebook.md) with the image that you want for the batch run. Open a terminal in
JupyterLab and run the script on a small input:

```bash title="In your Session"
python /arc/projects/PROJECT/reduce.py
```

A `headless` Session has the same image, the same user, and the same files under `/arc` as this notebook. These
things differ:

- It has no window and no terminal, so the script must run without a question to you.
- The Server does not run a failed command again. It can stop a running command to make room for work with a higher
  priority. It then starts the command again later from the beginning, with an empty `/scratch`. Let the script cope
  with files of an earlier attempt.
- The Server sets only `OMP_NUM_THREADS`, and not the other [thread variables](limits.md#threads) of a notebook.
- It does not count towards your [number of Sessions](limits.md#number). By default, it waits behind interactive
  Sessions [in the queue](limits.md#scheduling).

The command starts in your home directory. Use full paths in the script.

<span id="submit-from-python"></span>
<span id="python-api"></span>
<span id="what-create-prints"></span>

### Launch the script

!!! warning "A command with spaces in an argument, pipes, or several steps needs a script file"

    The Server splits the command at every space. Put it into a
    [script file](#put-several-steps-into-a-script-file) and launch that file.

=== "CLI"

    ```bash
    canfar create --name reduce headless skaha/astroml:latest \
      -- python /arc/projects/PROJECT/reduce.py
    ```

    Everything after `--` is your command, so an option of your script, such as `--debug`, stays an option of your
    script. Put the options of `canfar create` before the `--`.

    The command prints the Session ID, which the next steps need:

    ```text
    Successfully created session 'reduce' (ID: ikvp1jtp)
    ```

    For a script, add [`--output json`](../../cli/cli-help.md#machine-output) before the `--`. The command then
    prints only the list of IDs.

=== "Python"

    ```python
    from canfar.sessions import Session

    with Session() as session:
        ids = session.create(
            name="reduce",
            image="skaha/astroml:latest",
            kind="headless",
            cmd="python",
            args="/arc/projects/PROJECT/reduce.py",
        )
    print(ids)  # ["ikvp1jtp"]
    ```

    `cmd` is the program, and `args` is one string with all its arguments.

Use the image of your test. `canfar image ls --kind headless` lists the images with the label `headless`.

If the launch reports a failure, run `canfar ps --all` before you launch again. The Server
[may have accepted the Session](../../client/bug-reports.md#create-fails) although the client got no reply.

<span id="monitor-and-clean-up"></span>
<span id="monitor-and-troubleshoot"></span>
<span id="pending-means-waiting-not-running"></span>

### See whether it worked

```bash
canfar ps --all --kind headless
```

| Status | Meaning |
| --- | --- |
| `Pending` | The Session waits. [Find out why](manage.md#events). |
| `Running` | Your command runs. |
| `Completed` | Your command ended with exit code 0. |
| `Failed` | Your command ended with an error, or it still ran after 14 days, the default limit. |

`Completed` says only that the command reported no error. Check that the result files exist.

No command of the client waits for the end of a Session. A program can, as in the
[batch pipeline in Python](../../client/advanced-examples.md#3-submit-and-monitor-an-attempt).

<span id="troubleshooting"></span>

### Read the logs within the hour

!!! warning "The Server removes a finished `headless` Session after 1 hour"

    By default, the Session, its logs, and its events are gone 1 hour after the command ends. `canfar ps --all` then
    does not list the Session any more. To keep the output, let the script write its own log file under `/arc`.

```bash
canfar logs SESSION_ID
```

The logs hold everything that your command printed. If they are empty, `canfar events SESSION_ID` shows what the
Server did with the Session.

### Put several steps into a script file

The client joins the words after `--` with spaces, and the Server splits them again at every space, so quotes do not
survive. For example, `-- bash -c "python a.py && python b.py"` arrives as `bash` with six separate arguments, and
bash then runs only `python`.

Save the steps as a file under `/arc` instead:

```bash title="run.sh"
#!/bin/bash
set -euo pipefail

cd /arc/projects/PROJECT
python reduce.py "data/night 1" results/night1.fits
python summary.py results/night1.fits | tee results/summary.txt
```

Then launch the file:

```bash
canfar create --name reduce headless skaha/astroml:latest \
  -- bash /arc/projects/PROJECT/run.sh
```

`set -euo pipefail` ends the script at the first error. The Session then becomes `Failed` and not `Completed`.

<span id="resource-guidance"></span>

### Set cores, memory, and variables

[Options of `canfar create`](manage.md#settings) set the size of the Session and its environment variables:

```bash
canfar create --name reduce --cpu 4 --memory 16 --env MODE=test \
  headless skaha/astroml:latest -- bash /arc/projects/PROJECT/run.sh
```

Each option has its rules:

- Without `--cpu` and `--memory`, the Session is [flexible](limits.md#flexible-and-fixed). Set them when you have
  measured what the script needs. A larger request [does not start sooner](limits.md#scheduling).
- Repeat `--env KEY=VALUE` for each variable. You cannot set some names: the Server sets `HOME`, `PWD`,
  `OMP_NUM_THREADS`, and the names that start with `skaha_`, and the client sets `REPLICA_ID` and `REPLICA_COUNT`.
- `--env OMP_NUM_THREADS=4` therefore has no effect. To get 4 [threads](limits.md#threads), request 4 cores, or
  write `export OMP_NUM_THREADS=4` into your script file.
- To request a GPU, add `--gpu 1` on a [Server with GPUs](limits.md#gpus).

<span id="private-images"></span>

For an image of a private project, save your credential with `canfar registry login`, add `--private`, and
[name the image with its registry](../containers/registry.md#private), such as
`images.canfar.net/PROJECT/IMAGE:TAG`.

## Run many copies { #replicas }

`--replicas` launches several Sessions with the same command. The client names them `NAME-1` to `NAME-N`, and gives
each of them two variables. `REPLICA_ID` is the number of the copy, from 1. `REPLICA_COUNT` is the number of copies.
Your script reads them and takes its own part of the work:

```python title="reduce.py"
import os
from pathlib import Path

replica = int(os.environ["REPLICA_ID"])
count = int(os.environ["REPLICA_COUNT"])

files = sorted(Path("/arc/projects/PROJECT/data").glob("*.fits"))
for path in files[replica - 1 :: count]:
    print(f"Replica {replica} of {count} reduces {path.name}")
```

Replace the `print` with your reduction. Then launch as many copies as you need, at most 256 with one command:

```bash
canfar create --name reduce --replicas 100 \
  headless skaha/astroml:latest -- python /arc/projects/PROJECT/reduce.py
```

The command prints the number of Sessions and the ID of each. In Python, pass `replicas=100` to `create()`.

Check these points before you launch many copies:

- Let [each copy write files of its own](../storage/index.md#concurrent).
- The launch returns the IDs that the Server accepted, which can be fewer than you asked for. `canfar create` then
  still exits with 0, and does not say that some are missing. Count the IDs, and run
  `canfar ps --all --kind headless` before you launch again, so that no part runs twice.
- If your image contains the client, [`stripe` and `chunk`](../../client/helpers.md) select the part for you.

<span id="storage-rules"></span>
<span id="storage-and-cleanup"></span>

## Save the results, then delete { #results }

Write results under `/arc/home/USERNAME/` or `/arc/projects/PROJECT/`. They stay when the Session ends.

`/scratch` is faster, but each Session has its own, and the Server deletes it with the Session. If the script
works in `/scratch`, let it [copy the results to `/arc`](../storage/transfers.md#scratch) as its last step.

If a result is missing after the run, read the logs and check the path in the script. A path outside `/arc` was
inside the container, and it is gone.

The Server removes a finished `headless` Session by itself. To delete Sessions sooner, use `canfar prune`.

!!! danger "`canfar prune` asks no question"

    It deletes every Session that fits, with its logs. List the Sessions first with
    `canfar ps --all --kind headless`.

```bash
canfar prune reduce- headless Completed
```

This command deletes your `Completed` `headless` Sessions whose names start with `reduce-`, such as the copies
`reduce-1` to `reduce-100`. For the failed ones, write `Failed` in place of `Completed`. To delete one Session, also
when it still waits or runs, run `canfar delete SESSION_ID`.
[Delete many Sessions](manage.md#delete-many) has the Python form.

<span id="related-guides"></span>

## Next steps

- [Common tasks in Python](../../client/examples.md): launch, wait, and handle failures from a program.
- [Batch pipeline in Python](../../client/advanced-examples.md): a complete run that checks its results and repeats
  the parts that failed.
