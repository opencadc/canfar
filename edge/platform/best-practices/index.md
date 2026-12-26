# Best Practices for Research Workflows

Build a workflow that you and your colleagues can run again with the same result. Develop in an [interactive Session](<https://www.opencadc.org/canfar/edge/platform/sessions/index.md#kinds>), check the command on a small input, and run the same command in a `headless` Session.

## Make commands reproducible

A command that runs without you has these properties:

- **Paths come from outside.** The command accepts input and output paths as arguments or environment variables. Only a `headless` Session accepts `--env`.
- **Nothing asks.** The command has no prompt and no step that needs a window.
- **No directory is assumed.** A `headless` command starts in your home directory. Give complete paths.
- **Each run has a record.** Record the Container Image, the resource request, the inputs, and the revision of the code.
- **Progress goes to the log.** Print progress and errors, so that `canfar logs` shows them. If you need the log later, [save it to a file](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md#keep-log>).
- **Replicas do not overlap.** Give each replica its own output names, and its own inputs with `REPLICA_ID` and `REPLICA_COUNT` or with the [distributed helpers](<https://www.opencadc.org/canfar/edge/client/helpers/index.md>). `REPLICA_ID` starts at 1.

This script has these properties. It also skips an output that exists, and it writes to a partial file first, so that a run that stops leaves no half-written output.

/arc/projects/PROJECT/reduce.py

```python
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

Run it in a terminal of an interactive Session first. Then [launch the same command without a browser](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md>):

On your computer

```bash
canfar create --cpu 4 --memory 16 headless skaha/astroml:latest \
  -- python /arc/projects/PROJECT/reduce.py \
  /arc/projects/PROJECT/raw/a.fits /arc/projects/PROJECT/reduced/a.fits
```

## Request measured resources

Start with a flexible request while you test. When you have [measured the workload](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#measure>), request the cores, the memory, and the GPUs that it uses. [A larger request](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#scheduling>) can wait longer. With a flexible request, numerical libraries start [only one thread](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#threads>).

Many small requests do not always finish before one large request. Count the time in the queue, the startup, the data movement, and the work to combine the results.

## Plan data movement

Read data under `/arc` at its normal path. [Copy remote data once to `/scratch`](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md#scratch>) when a program needs a local file, or reads the data many times. Write products, checkpoints, and logs that must stay to [`/arc` or to a VOSpace Service](<https://www.opencadc.org/canfar/edge/platform/storage/index.md#locations>).

## Keep environments reproducible

Declare the Python packages in the Container Image, or in a lock file or another environment file with versions. Test the imports and the command before you launch many replicas.

If you [install a package at run time](<https://www.opencadc.org/canfar/edge/platform/containers/index.md#add-software>), record exactly what you installed, and move stable packages into [an image of your own](<https://www.opencadc.org/canfar/edge/platform/containers/build/index.md#keep-the-image-reproducible>) for the next run.

## Checkpoint long workflows

For a reduction that runs for hours, split the work into stages, and write a checkpoint after each stage. Make a second run safe. Do not overwrite a valid output unless the command asks for it, and record which inputs are complete. Check a small sample of the output by eye in an interactive Session.

The Server ends each Session after [its lifetime](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#lifetime>) and then removes the log, so [save the output to a file](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md#keep-log>). If a run ends early, [find out why](<https://www.opencadc.org/canfar/edge/platform/support/index.md#failed>).
