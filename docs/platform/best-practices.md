---
icon: lucide/list-checks
---

<div id="best-practices-for-astronomy-pipelines-on-canfar-science-platform"></div>

# Best practices for research workflows

Build a workflow that you and your colleagues can run again with the same result. Develop in an interactive Session,
check the command on a small input, and run the same command in a `headless` Session.

## Make commands reproducible

A command that runs without you has these properties:

- **Paths come from outside.** The command accepts input and output paths as arguments or environment variables.
  Only a `headless` Session accepts `--env`.
- **Nothing asks.** The command has no prompt and no step that needs a window.
- **No directory is assumed.** A `headless` command starts in your home directory. Give complete paths.
- **Each run has a record.** Record the Container Image, the resource request, the inputs, and the revision of the
  code.
- **Progress goes to the log.** Print progress and errors, so that `canfar logs` shows them. Write what you need
  later to a file under `/arc`.
- **Replicas do not overlap.** Give each replica its own output names, and its own inputs with `REPLICA_ID` and
  `REPLICA_COUNT` or with the [distributed helpers](../client/helpers.md). `REPLICA_ID` starts at 1.

This script has these properties. It also skips an output that exists, and it writes to a partial file first, so that
a run that stops leaves no half-written output.

```python title="/arc/projects/PROJECT/reduce.py"
import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("input", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()

if args.output.exists():
    print(f"skip {args.input}: {args.output} exists", flush=True)
    raise SystemExit

print(f"reduce {args.input}", flush=True)
result = args.input.read_bytes()  # Replace this line with your analysis.

args.output.parent.mkdir(parents=True, exist_ok=True)
partial = args.output.with_name(args.output.name + ".part")
partial.write_bytes(result)
partial.rename(args.output)
print(f"wrote {args.output}", flush=True)
```

Run it in a terminal of an interactive Session first. Then
[launch the same command without a browser](sessions/batch.md):

```bash title="On your computer"
canfar create --cpu 4 --memory 16 headless skaha/astroml:latest \
  -- python /arc/projects/PROJECT/reduce.py \
  /arc/projects/PROJECT/raw/a.fits /arc/projects/PROJECT/reduced/a.fits
```

<span id="memory-and-io-efficiency"></span>
<span id="scaling-out-vs-scaling-up"></span>

## Request measured resources

Start with a flexible request while you test. When you have
[measured the workload](sessions/limits.md#measure), ask for the cores, the memory, and the GPUs that it uses. A
fixed request reserves the full amount, so an oversized one can wait for capacity.

Many small requests do not always finish before one large request. Measure the workload, and count the time in the
queue, the startup, the data movement, and the work to combine the results.

Threaded libraries read the number of threads from variables that the Server sets to the number of cores that you
asked for. With a flexible request, the value is 1 by default. In a `headless` Session, the option
`--env OMP_NUM_THREADS=4` has no effect, because the value of the Server wins.
[Threads](sessions/limits.md#threads) lists the ways that work.

<span id="writing-scalable-and-batch-friendly-code"></span>
<span id="headless-processing-vs-gui-tools"></span>

## Separate interactive and batch work

Use a notebook, a desktop, CARTA, or Firefly to explore and to look at data. Use `headless` for reductions and
parameter sweeps that need no attention. Save a small sample of the output, and check it by eye in an interactive
Session.

## Plan data movement

Decide where each file is before the run starts:

- **Data under `/arc`.** Read it at its normal path. Do not copy it.
- **Remote data.** [Copy it once to `/scratch`](storage/transfers.md#scratch) when a program needs a local file, or
  reads the data many times.
- **A cache.** Use a [cache of `fsspec`](../client/data.md#cache) under `/scratch` only when the reuse is worth it.
- **Results.** Write products, checkpoints, and logs that must stay to
  [`/arc` or to a VOSpace Service](storage/index.md#locations).

<span id="managing-dependencies-and-python-environments"></span>
<span id="container-packaging"></span>
<span id="keep-containers-lean"></span>

## Keep environments reproducible

Declare the Python packages in the Container Image or in an environment file with versions. Test the imports and the
command before you launch many replicas.

A package that you install in a running Session
[stays only under your home directory or a project directory](containers/index.md#add-software). If you install at
run time, record exactly what you installed, and move stable packages into a new image for the next run.

When you [build your own image](containers/build.md), follow these rules:

- Start from a documented image in your Container Registry.
- Pin the versions of the important packages and of the base image.
- Keep credentials and large data out of the image.
- Remove the caches of the package manager and temporary files of the build.
- Make the image work without administrator rights. The Server always runs the command as your user.

<span id="saving-results"></span>

## Checkpoint long workflows

For a reduction that runs for hours, split the work into stages, and write a checkpoint after each stage. Make a
second run safe. Do not overwrite a valid output unless the command asks for it, and record which inputs are
complete. By default, the Server ends a `headless` Session after 14 days.

When a Session ends before you expect it, read its events and its log soon. By default, the Server removes both
1 hour after the end of a `headless` Session.

```bash title="On your computer"
canfar events SESSION_ID
canfar logs SESSION_ID
```

<span id="related-guides"></span>

## Next steps

- [Batch processing](sessions/batch.md): run the command on many inputs with replicas.
- [Resources and limits](sessions/limits.md): see what you can ask for, and how the Server schedules it.
- [A Session failed](support/index.md#failed): find the cause when a run ends early.
