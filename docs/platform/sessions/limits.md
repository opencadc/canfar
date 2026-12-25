---
icon: lucide/gauge
---

<div id="session-limits-and-resources"></div>

# Resources & Limits

Each Science Platform Server limits the cores, the memory, and the GPUs of a Session. It also limits how long a
Session lives and how many Sessions you can have. The values here are the defaults of the open-source
[Science Platform](https://github.com/opencadc/science-platform).

<span id="what-the-server-enforces"></span>

## Defaults

| Limit | Default |
| --- | --- |
| Flexible Session | 1 core and 4 GB guaranteed, up to 8 cores and 32 GB |
| Fixed Session | Up to 16 cores and 192 GB |
| `desktop` and `firefly` Session | Up to 1 core and 4 GB, set by the Server |
| Lifetime of an interactive Session | 4 days from its start |
| Lifetime of a `headless` Session | 14 days from its start |
| Time that a finished Session stays listed | 1 day, and 1 hour for `headless` |
| Interactive Sessions at the same time | 5, and 3 in the Science Portal |
| Temporary storage of a Session | 20 GB guaranteed, up to 200 GB |

The operator of a Server can change most of these values. CANFAR runs at the CADC and at regional centres of the
SKA Regional Centre Network (SRCNet), so the limits differ from Server to Server.
[`canfar server ls`](#server-limits) shows the cores, the memory, the GPUs, and the number of Sessions of your
Server. It does not show the lifetimes or the temporary storage.

## Flexible and fixed resources { #flexible-and-fixed }

The Server treats cores and memory separately, so a Session with `--cpu 4` and no `--memory` has 4 fixed cores and
flexible memory.

| | Flexible | Fixed |
| --- | --- | --- |
| How you ask | Leave out the cores and the memory. | Give the cores and the memory, or select **Fixed** in the portal. |
| What you get | A small guaranteed baseline. The Session uses more, up to a ceiling, when the node has it free. | Exactly what you request. The request is also the limit. |
| [Waiting](#scheduling) | Often shorter. | Can be longer. |
| Use it for | Exploration, development, and prototypes. | Runs whose needs you have measured. |

A fixed value must be one of [the sizes that the Server offers](#limits-for-a-program). By default, 32 GB and 36 GB
are sizes, and 34 GB is not.

<span id="what-your-server-offers"></span>
<span id="check-limits-with-the-cli"></span>

## Limits of your Server { #server-limits }

```bash
canfar server ls
```

```text { .canfar-wide }
                                          Known Servers

  Name     URI / URL                        Version   Flexible     Fixed        GPUs   Sessions
 ───────────────────────────────────────────────────────────────────────────────────────────────
  canfar   ivo://cadc.nrc.ca/skaha          v1        1-16 cores   1-16 cores   1-28   5
           https://ws-uv.canfar.net/skaha             4-32 GB      1-192 GB

Flexible resources allow dynamic allocation based on availability.
Fixed resources guarantee allocation.
Sessions limit per user.
```

The command lists each Server of the active Identity Provider. In this example, a flexible Session on the Server
`canfar` can reach 16 cores, not the default of 8.

| Column | Meaning |
| --- | --- |
| **Flexible** | The guaranteed baseline and the ceiling of a flexible Session. |
| **Fixed** | The smallest and the largest fixed request. The Server does not accept every value between them. |
| **GPUs** | The numbers of GPUs that you can request, or `none`. |
| **Sessions** | The largest number of interactive Sessions for each user. |

`unknown` in a column means that the Server did not tell the client.

`canfar server ls` shows a saved copy, which the client reads when you log in and when you select a Server. To read
the limits again, select the Server again:

```bash
canfar server use SERVER_NAME
```

`canfar create --help` shows the same limits as the ranges of `--cpu`, `--memory`, and `--gpu`. For cores and
memory, it shows the ceiling of a flexible Session as the default.

<span id="inspect-structured-metadata"></span>

### Limits for a program

`canfar server ls --output yaml` prints the saved limits of each Server as a `resources` block. A limit that the
client does not know is `null`.

```yaml
resources:
  flexible:
    cores:
      min: 1
      max: 16
    ram:
      min: 4
      max: 32
  fixed:
    cores:
      min: 1
      max: 16
    ram:
      min: 1
      max: 192
  gpus:
    min: 1
    max: 28
  sessions: 5
```

In Python, `Context().resources()` asks the active Server and returns its reply, with every size that a fixed
request may use:

```python
from canfar.context import Context

with Context() as context:
    limits = context.resources()

print(limits["cores"]["options"])  # [1, 2, 3, ...]
print(limits["memoryGB"]["options"])  # [1, 2, 4, 6, ...]
print(limits["maxInteractiveSessions"])  # 5
```

The reply has these keys for `cores` and `memoryGB`:

| Key | Meaning |
| --- | --- |
| `defaultRequest` | The guaranteed baseline of a flexible Session. A Server can set another baseline for one kind, which the reply does not show. |
| `defaultLimit` | The ceiling of a flexible Session. |
| `options` | The values that a fixed request may use. |

<span id="what-the-client-accepts"></span>

## What the client checks { #client-limits }

The client checks a request before it contacts the Server. These ranges are the same for every Server:

| Setting | The client accepts |
| --- | --- |
| Cores | 1 to 256 |
| Memory | 1 to 512 GB |
| GPUs | 1 to 28 |
| Replicas | 1 to 256, and only 1 for `desktop` and `firefly` |
| `--env`, the command, and its arguments | Only for `headless` |
| Name | Any text. The Server then refuses a name that has more than letters, digits, and hyphens. It stores the name in lower case. |

`canfar create` also narrows `--cpu`, `--memory`, and `--gpu` to the saved limits of the active Server. A value
outside them ends the command with exit code 2, before any request.

The Server can still reject a request that passed these checks. Two examples are a memory value that is not one of
its sizes, and a name with the character `_`. [The launch then fails](../../client/bug-reports.md#create-fails).

To test a request without a launch, add `--dry-run`. It runs the checks of the client and prints the request, and
does not ask the Server.

```bash
canfar create --cpu 8 --memory 32 --replicas 100 --dry-run \
  headless skaha/astroml:latest
```

For `desktop` and `firefly`, the Server sets the size. The portal offers no fixed resources for these kinds, and
`--cpu` and `--memory` do not change it. Leave them out. The client only prints a warning and sends them, and the
Server still refuses a value that it does not offer.

With `--replicas`, the client sends one request for each Session. Only `headless` Sessions receive
[`REPLICA_ID` and `REPLICA_COUNT`](batch.md#replicas).

## Lifetime { #lifetime }

By default, an interactive Session ends 4 days after it started, not after the launch, so time in the queue does
not count. `canfar info SESSION_ID` shows the remaining time in the row **Expiry Time**.

[Renew the Session](manage.md#renew) to move its end to 4 days from that moment, as often as you need. `canfar renew`
and `Session.renew()` need client v1.5.0 or later.

A `headless` Session ends when its command ends. If the command still runs after 14 days, the Server stops it, and
the Session becomes `Failed`. The Server does not run a failed command again.

If your command needs longer than 14 days, renew the Session in its last 4 days, and then at least every 4 days. An
earlier renewal does not move the end. It only writes a new
[7-day certificate](../../cli/authentication-contexts.md#cadc), which a script needs if it uses the client. Let the
command save its state under `/arc`, so that a stop does not cost you the whole run.

By default, the Server keeps a finished Session for 1 day, and a `headless` one for 1 hour. Then the Session, its
logs, and its events are gone, and `canfar ps --all` does not list it any more. If the Server stops a Session at the
end of its lifetime, the logs are gone at once. Let a long command
[write its log under `/arc`](batch.md#keep-log).

<span id="managing-your-active-session-quota"></span>

## Number of Sessions { #number }

By default, you can have 5 interactive Sessions that are `Pending` or `Running`. The Server refuses a launch above
the limit. [`canfar -vv create`](../../client/bug-reports.md#create-fails) shows its reason:

```text
User USERNAME has reached the maximum of 5 active sessions.
```

`headless` Sessions, applications that you start inside a Desktop Session, and finished Sessions do not count
towards the limit of the Server.

The Science Portal has a limit of its own. It stops at 3 interactive Sessions, whatever the Server allows, and it also
counts finished ones that it still lists.

To make room, list your Sessions with `canfar ps` and [delete one](manage.md#delete). In the portal, delete finished
Sessions too.

<span id="threads-follow-the-request"></span>

## Threads { #threads }

Numerical libraries read variables such as `OMP_NUM_THREADS` to decide how many threads they start. The Server sets
these variables to the number of cores that you request, and to 1 when you request none.

The libraries of a flexible Session therefore start 1 thread, although the Session can use more cores.

| Kind | Variables that the Server sets |
| --- | --- |
| `notebook`, `contributed`, `firefly` | `OMP_NUM_THREADS`, `MKL_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `JULIA_NUM_THREADS` |
| `headless`, `carta`, applications in a Desktop | `OMP_NUM_THREADS` |
| `desktop` | None |

To get more threads, request cores: `--cpu 4` sets the variables to 4. To change the number without a fixed request,
set the variables yourself:

- **In a notebook.** Set them before you import a numerical library.

    ```python
    import os

    os.environ["OMP_NUM_THREADS"] = "4"
    os.environ["OPENBLAS_NUM_THREADS"] = "4"

    import numpy as np
    ```

- **In a `headless` Session.** `--env OMP_NUM_THREADS=4` has no effect. Write `export OMP_NUM_THREADS=4` into your
  [script file](batch.md#put-several-steps-into-a-script-file), or start the command through `env`, as in
  `-- env OMP_NUM_THREADS=4 python /arc/projects/PROJECT/reduce.py`. The other three variables work with `--env`.

## GPUs { #gpus }

The column **GPUs** of [`canfar server ls`](#server-limits) shows how many GPUs you can request for one Session. It
does not prove that the Server has any. A Server without GPUs can show `1-28` too, and then launches your Session
without a GPU and without an error.

To request a GPU, add `--gpu 1` to `canfar create`, pass `gpu=1` in Python, or select **Request a GPU** in the
portal. The portal offers it only with **Fixed** resources, and always requests one GPU.

```bash
canfar create --name train --cpu 4 --memory 16 --gpu 1 \
  headless skaha/astroml:latest -- bash /arc/projects/PROJECT/train.sh
```

Use an image that is built for the GPUs of the Server. To check that you got one, run `nvidia-smi` in the Session, or
at the start of your script. It lists the GPU and how much your programs use it. If the command is missing, the
Session has no GPU, or the image lacks the NVIDIA tools. The row **GPU Usage** of `canfar info` does not measure the
GPU.

## Temporary storage

`/scratch`, the logs, and every file that a program writes inside the container share the temporary storage of the
Session. By default, the Server guarantees 20 GB, and the limit is 200 GB. A `desktop` Session has 2 GB and a
limit of 10 GB.

`/scratch` has no limit of its own, and a program gets no error at the limit. When a Session uses more than the
limit, the Server removes its container. A `headless` Session then becomes `Failed`, and an interactive Session can
start again, with an empty `/scratch`. For the message `No space left on device`, see
[`/scratch` is full or empty](../support/index.md#scratch-full).

In an interactive Session, `/scratch` survives a restart of the container. It does not survive the end of the
Session, a stop at the limit above, or [a stop for work with a higher priority](index.md#states). Files in `/dev/shm`
are in memory and count towards the memory of the Session.

<span id="what-a-running-session-really-has"></span>

## Measure what a Session has { #measure }

Inside a Session, these commands show its real limits and its use:

| To see | Run in the Session |
| --- | --- |
| The limit of cores | `cat /sys/fs/cgroup/cpu.max`. Divide the first number by the second. |
| The limit of memory, in bytes | `cat /sys/fs/cgroup/memory.max` |
| Your use of `/scratch` | `du -sh /scratch` |
| The number of threads | `echo $OMP_NUM_THREADS` |
| The GPU | `nvidia-smi` |

On a node with an older kernel, the memory limit is in `/sys/fs/cgroup/memory/memory.limit_in_bytes`.

!!! warning "`nproc`, `free -h`, and `df -h` do not show your limits"

    They show the cores, the memory, and the disk of the whole node. A program that sizes itself with them can ask
    for more than the Session may use.

From outside, `canfar info SESSION_ID` shows the use of cores and memory in the rows **CPU Usage** and
**RAM Usage**. For a Session with fixed memory, it shows the use as a share of the request. `canfar stats` shows the
load of the whole Server and the largest requests that it accepts.

<span id="scheduling-and-queue-times"></span>

## Scheduling { #scheduling }

A Session is `Pending` until the Server has room for it. How long it waits depends on the request:

- A flexible Session waits for its baseline only.
- A fixed Session waits until one node has all its cores and memory free at the same time. A larger request does
  not start sooner, and usually waits longer.
- By default, interactive Sessions go before `headless` Sessions. The operator of a Server can change this order,
  even for one group of users.
- A Session with a GPU waits for a node with a free GPU.

[`canfar events SESSION_ID`](manage.md#events) shows what a Session waits for.
[A Session stays `Pending`](../support/index.md#pending) has the common reasons.

<span id="read-the-symptom"></span>
<span id="related-guides"></span>

For a symptom such as `Killed`, a full `/scratch`, or a refused launch, see
[Troubleshooting & Support](../support/index.md).
