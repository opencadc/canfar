---
icon: lucide/workflow
---

<div id="advanced-examples"></div>

# Batch pipeline in Python

Run one script over many files in `headless` Sessions, check every result, and launch the missing work again until all
results exist. The pipeline survives a failed launch, a lost answer of the Server and a stopped script.

The example writes one JSON summary for each FITS file. Replace the step that reads the header with your own
reduction.

<span id="advanced-resource-allocation-strategies"></span>
<span id="mixed-resource-allocation"></span>
<span id="resource-allocation-guidelines-for-advanced-workflows"></span>
<span id="best-practices"></span>
<span id="before-you-start"></span>

!!! note "Before you start"
    - Work in a terminal of a notebook or desktop Session. The controller and the workers must see the same paths
      under `/arc`, which your laptop does not mount by default. A Server other than CANFAR can have another path,
      such as `/cavern`.
    - That Session needs the client and a login. On the CANFAR Server the login is there, because the Server gives
      each Session a [certificate](../cli/authentication-contexts.md#cadc). On another Server,
      [log in](get-started.md#log-in) first.
    - The [image](../platform/containers/index.md#choose) of the workers needs Python, `astropy` and `canfar`.
      `canfar image ls --kind headless` lists the images, and not the packages in them. Standard images such as
      `skaha/astroml` ship the client, which can be one or two releases behind. If the worker needs a recent feature,
      run `canfar version` in the image.

## 1. Record the inputs and run settings

Choose a new directory for the run in your project, and tell the scripts where it is. Replace `PROJECT`.

```bash title="In your Session"
export RUN_DIR=/arc/projects/PROJECT/runs/fits-summary-001
mkdir -p "$RUN_DIR"
```

For a first trial, save this script as `make_samples.py` and run it with `python make_samples.py`. It writes two
sample files into the run directory, each with only the FITS header that the worker reads. With your own data, leave
this script out.

```python title="make_samples.py"
import os
from pathlib import Path

folder = Path(os.environ["RUN_DIR"]) / "inputs"
folder.mkdir(exist_ok=True)
for name in ("M31", "M33"):
    cards = [
        "SIMPLE  =                    T",
        "BITPIX  =                    8",
        "NAXIS   =                    0",
        f"OBJECT  = '{name:<8}'",
        "END",
    ]
    header = "".join(card.ljust(80) for card in cards).ljust(2880)
    (folder / f"{name}.fits").write_text(header)
```

Save the next script as `prepare.py` and run it once with `python prepare.py`. It records the FITS files in
`$RUN_DIR/inputs`. For your own data, name their directory first, as in
`export INPUT_DIR=/arc/projects/PROJECT/observations`.

```python title="prepare.py" hl_lines="8 9 10 13"
import json
import os
from pathlib import Path

run = Path(os.environ["RUN_DIR"])
source = Path(os.environ.get("INPUT_DIR", run / "inputs"))
settings = {
    "name": "fits-summary",
    "image": "skaha/astroml:latest",
    "inputs": sorted(str(path.resolve()) for path in source.glob("*.fits")),
}
(run / "results").mkdir(exist_ok=True)
with (run / "run.json").open("x") as file:
    json.dump(settings, file, indent=2)
print(f"Recorded {len(settings['inputs'])} inputs in {run / 'run.json'}")
```

```text
Recorded 2 inputs in /arc/projects/PROJECT/runs/fits-summary-001/run.json
```

The file `run.json` now fixes the run:

- **`name`** starts the name of every Session of the run. Use letters, digits and hyphens, and a name of its own for
  each run directory.
- **`image`** is the image of the workers. For a run that you must be able to repeat, use a version tag instead of
  `latest`.
- **`inputs`** is the ordered list that every replica reads. If each worker listed the directory itself, the workers
  could see different orders or new files. The pattern `*.fits` leaves out compressed files such as `.fits.fz`.

The script refuses to write `run.json` a second time. Keep the inputs, the image and the worker unchanged within a
run. If one of them changes, start a new run directory, because the worker skips the results that exist.

<span id="distributed-processing-strategies"></span>
<span id="chunking-distributedchunk"></span>
<span id="striping-distributedstripe"></span>
<span id="real-world-example-processing-astronomical-data"></span>
<span id="partition-work-inside-a-container"></span>
<span id="when-to-use-each-strategy"></span>

## 2. Save and test the worker

Save the worker as `$RUN_DIR/summarize_fits.py`.

```python title="summarize_fits.py" hl_lines="10 12 13 24"
import json
import os
from pathlib import Path

from astropy.io import fits
from canfar.helpers.distributed import chunk

run = Path(os.environ["RUN_DIR"])
inputs = json.loads((run / "run.json").read_text())["inputs"]
for position, source in chunk(list(enumerate(inputs))):
    target = run / "results" / f"{position:06d}.json"
    if target.exists():
        continue
    header = fits.getheader(source)
    summary = {
        "input": source,
        "object": str(header.get("OBJECT", "")),
        "axes": [
            header.get(f"NAXIS{n}", 0) for n in range(1, header.get("NAXIS", 0) + 1)
        ],
    }
    temporary = target.with_suffix(".tmp")
    temporary.write_text(json.dumps(summary))
    temporary.replace(target)
    print(f"Wrote {target}", flush=True)
```

Three lines make the worker safe to run again:

- **`chunk()`** gives each replica one block of the list. It reads `REPLICA_ID`, which counts from 1, and
  `REPLICA_COUNT`, the number of replicas. The client sets both at each launch, even for one replica, and the Server
  does not add them. Without them, `chunk()` takes the whole list. [`stripe()`](helpers.md) gives each replica every
  Nth item instead.
- **The name of a result** is the position of its input in the list. Two inputs with the same file name do not
  overwrite each other. The worker skips an input whose result exists.
- **The worker writes a result under a temporary name** and renames it at the end. A result that exists is therefore
  complete.

Test the worker in your Session before you launch anything. There it processes the whole list, so begin with a few
files.

```bash title="In your Session"
python "$RUN_DIR/summarize_fits.py"
```

```text
Wrote /arc/projects/PROJECT/runs/fits-summary-001/results/000000.json
Wrote /arc/projects/PROJECT/runs/fits-summary-001/results/000001.json
```

Compare a result with the header of its input. Then delete the test results with `rm "$RUN_DIR"/results/*.json`, so
that the Sessions do the work in the next step.

<span id="process-a-vospace-service-in-each-replica"></span>
For inputs in remote storage, [copy the files](data.md#local-copy) first, or
[open them in the worker](data.md#open). Both helpers need the same ordered list in all workers.

<span id="massively-parallel-processing"></span>
<span id="large-scale-parallel-processing"></span>
<span id="replicated-headless-processing"></span>

## 3. Submit and monitor an attempt

Save the controller as `submit.py` and run it with `python submit.py`. Each run is one attempt with `REPLICAS`
Sessions. For the first attempt of a new pipeline, set `REPLICAS = 1`. Then launch two replicas, then more. Replicas
are separate requests, and they need not start together.

```python title="submit.py" hl_lines="9 20 21 22 23 27 28 46 47"
import json
import os
import re
import time
from pathlib import Path

from canfar.sessions import Session

REPLICAS = 2
ENDED = {"Completed", "Failed"}
run = Path(os.environ["RUN_DIR"])
settings = json.loads((run / "run.json").read_text())
record = run / "attempts.json"
state = {"attempts": 0, "ids": []}
if record.exists():
    state = json.loads(record.read_text())
ours = re.compile(rf"{re.escape(settings['name'].lower())}-a\d+(-\d+)?")

with Session(timeout=120) as session:
    listed = session.fetch(kind="headless")
    found = [item for item in listed if ours.fullmatch(item["name"])]
    state["ids"] = sorted({*state["ids"], *(item["id"] for item in found)})
    ids = [item["id"] for item in found if item["status"] not in ENDED]
    if ids:
        print(f"Sessions of this run are still active: {ids}")
    else:
        state["attempts"] += 1
        record.write_text(json.dumps(state, indent=2))
        ids = session.create(
            name=f"{settings['name']}-a{state['attempts']}",
            image=settings["image"],
            kind="headless",
            cmd="python",
            args=str(run / "summarize_fits.py"),
            env={"RUN_DIR": str(run)},
            replicas=REPLICAS,
        )
        print(f"Launched {len(ids)} of {REPLICAS} Sessions: {ids}")
    state["ids"] = sorted({*state["ids"], *ids})
    record.write_text(json.dumps(state, indent=2))

    deadline = time.monotonic() + 1800
    while ids and time.monotonic() < deadline:
        states = {item["id"]: item["status"] for item in session.info(ids)}
        print(states, flush=True)
        if all(states.get(each) in ENDED for each in ids):
            break
        time.sleep(10)

    diagnostics = {
        "details": session.info(ids),
        "events": session.events(ids),
        "logs": session.logs(ids),
    }
target = run / f"attempt-{state['attempts']}-diagnostics.json"
target.write_text(json.dumps(diagnostics, indent=2))
```

```text
Launched 2 of 2 Sessions: ['v3yig0sv', 'dkayll21']
{'v3yig0sv': 'Pending', 'dkayll21': 'Pending'}
{'v3yig0sv': 'Running', 'dkayll21': 'Running'}
{'v3yig0sv': 'Completed', 'dkayll21': 'Completed'}
```

The script does four things in this order:

1. **It looks for Sessions of the run** by their name, and records their IDs. If some are still active, it launches
   nothing and waits for them.
2. **It launches the replicas.** It saves the number of the attempt before the launch, and the IDs after it. The
   first attempt names its Sessions `fits-summary-a1-1` and `fits-summary-a1-2`.
3. **It waits until all Sessions are `Completed` or `Failed`**, for at most 30 minutes. A request that is under way at
   the limit can still take its own timeout, here 120 seconds.
4. **It saves the details, the events and the logs** of the Sessions in the run directory. By default, the Server
   removes them one hour after a Session ends.

Read the output with these rules:

- **An ID is not a result.** It means that the Server accepted the Session. Only step 4 says whether the work is done.
- **`Launched 1 of 2`** means that one launch failed. The log line above it names the error. After a timeout, the
  Server can still accept the Session. Wait some minutes, look at `canfar ps --all`, and run the script again.
  Otherwise go on with step 4, which finds the inputs that nobody processed.
- **A Session that is missing from a line of states** had a failed request. The script does not count it as finished.
- **The script stopped, or it stopped waiting.** Run it again while Sessions are active. If all of them have ended,
  go on with step 4. Another run would launch a new attempt and save no diagnostics of the old one.
- **`Pending` for a long time** has [a reason in the events](../platform/sessions/manage.md#events).

Run only one `submit.py` at a time. Two attempts that run together can damage a result, because they write the same
files.

The Server splits the arguments of the worker at each space, and quotes do not help. Use a run directory without
spaces in its path.

<span id="common-issues"></span>

## 4. Verify outputs and recover missing work

Save this script as `verify.py`. Run it when the attempt has ended.

```python title="verify.py" hl_lines="10 11 12"
import json
import os
from pathlib import Path

run = Path(os.environ["RUN_DIR"])
inputs = json.loads((run / "run.json").read_text())["inputs"]
missing = []
for position, source in enumerate(inputs):
    target = run / "results" / f"{position:06d}.json"
    if not target.exists():
        missing.append(source)
    elif json.loads(target.read_text())["input"] != source:
        msg = f"{target} does not belong to {source}"
        raise RuntimeError(msg)
(run / "missing.json").write_text(json.dumps(missing, indent=2))
print(f"{len(inputs) - len(missing)} of {len(inputs)} results exist")
```

```text
2 of 2 results exist
```

If results are missing, `missing.json` lists their inputs. Recover in this order:

1. Read `attempt-1-diagnostics.json` for the logs and the events, and fix the cause.
2. Run `python submit.py` again. The new attempt gets the next number. Its replicas skip the results that exist and
   process the rest.
3. Run `python verify.py` again.

A result that is damaged, or that does not belong to its input, raises an error. The scripts never replace it. Keep
it until you know the cause, then delete that one file. A result that exists only proves that the worker wrote it.
Check the science of your own reduction yourself.

<span id="cleanup-a-batch"></span>

## 5. Save results and clean up

All files of the run are already under `/arc`, so they stay when the Sessions end. Record the version of the worker
with the run, and check that another Session can read the results before you delete anything.

Save this script as `cleanup.py`. It deletes only the Sessions that `submit.py` recorded, and only those that ended.

```python title="cleanup.py"
import json
import os
from pathlib import Path

from canfar.sessions import Session

run = Path(os.environ["RUN_DIR"])
ids = json.loads((run / "attempts.json").read_text())["ids"]
with Session() as session:
    ended = [
        item["id"]
        for item in session.fetch(kind="headless")
        if item["id"] in ids and item["status"] in {"Completed", "Failed"}
    ]
    print(session.destroy(ended))
    left = [item["id"] for item in session.fetch(kind="headless") if item["id"] in ids]
print("Still listed:", left)
```

```text
{'v3yig0sv': True, 'dkayll21': True}
Still listed: []
```

`True` means only that the Server accepted the request. The second line is the proof: the Server lists none of the
recorded Sessions. An ID that stays in the list belongs to a Session that has not ended. Run
`python submit.py` to wait for it. `canfar ps --all --kind headless` shows every Session of the run that the Server
still lists, even one whose launch timed out. By default, a finished one stays in the list for 1 hour. Do not delete by a short start of a name here, because it can match Sessions of another run.

<span id="related-guides"></span>

## Next steps

- [Common tasks in Python](examples.md#handle-failures) has the single recipes, for `Session` and `AsyncSession`.
- [Batch processing](../platform/sessions/batch.md#replicas) explains replicas, their limits and their results.
- [Remote files in Python](data.md) reads inputs that are not under `/arc`.
