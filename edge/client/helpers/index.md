# Helpers API

`stripe` and `chunk` share a list of work between the replicas of a `headless` Session. Each replica gets its own part of the list, and together the replicas process every item once.

Call one of them in the script that the replicas run. The Container Image of the Session must have `canfar` installed.

## Share a list between replicas

Pass the whole list. The function returns the part of the replica that calls it:

reduce.py

```python
from canfar.helpers import distributed

names = [f"image-{number:03}.fits" for number in range(1, 101)]
for name in distributed.stripe(names):
    print(name)
```

The client gives each replica two variables: `REPLICA_ID`, its number from 1, and `REPLICA_COUNT`, the number of replicas. Both functions read them, so your script passes only the list.

Every replica must build the same list in the same order. Sort the names of files, and do not leave out the files that are done. [Skip them inside the loop](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md#share-your-own-files>) instead.

Outside a `headless` Session, both functions return the whole list, and you can test the script in a notebook. [Run many copies](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md#replicas>) shows how to launch the replicas.

## `stripe` deals the list out in turn

Ten files and three replicas: replica 1 takes file 1, replica 2 takes file 2, replica 3 takes file 3, and then replica 1 takes file 4. Read a row to see all files of one replica.

| All files | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Replica 1 | 1 |  |  | 4 |  |  | 7 |  |  | 10 |
| Replica 2 |  | 2 |  |  | 5 |  |  | 8 |  |  |
| Replica 3 |  |  | 3 |  |  | 6 |  |  | 9 |  |

Each replica takes every third file, from a start of its own. The parts differ by one file at most.

## `chunk` cuts the list into blocks

The same ten files and three replicas: each replica takes one block of files that are next to each other.

| All files | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Replica 1 | 1 | 2 | 3 |  |  |  |  |  |  |  |
| Replica 2 |  |  |  | 4 | 5 | 6 |  |  |  |  |
| Replica 3 |  |  |  |  |  |  | 7 | 8 | 9 | 10 |

The size of a block is the number of files divided by the number of replicas, rounded down, and the last replica also takes the rest. For example, 50 files and 4 replicas give blocks of 12, 12, 12, and 14 files. With few files, the rest is large: 7 files and 4 replicas give 1, 1, 1, and 4. With fewer files than replicas, the first replicas get one file each, and the others get none.

## Choose between `stripe` and `chunk`

**Use `stripe` when you are not sure.** Your run ends when its slowest replica ends, and `stripe` spreads the slow files over all replicas.

Suppose that file 1 takes 1 minute, file 2 takes 2 minutes, and so on. The wider a tile, the longer its file takes:

<table> <colgroup><col><col span="34"><col></colgroup> <thead><tr><th class="off" colspan="36"><code>stripe</code>: the run ends after 22 minutes</th></tr></thead> <tr><th>Replica 1</th><td>1</td><td colspan="4">4</td><td colspan="7">7</td><td colspan="10">10</td><td class="off" colspan="13"><b>22 min</b></td></tr> <tr><th>Replica 2</th><td colspan="2">2</td><td colspan="5">5</td><td colspan="8">8</td><td class="off" colspan="20">15 min</td></tr> <tr><th>Replica 3</th><td colspan="3">3</td><td colspan="6">6</td><td colspan="9">9</td><td class="off" colspan="17">18 min</td></tr> </table>

<table> <colgroup><col><col span="34"><col></colgroup> <thead><tr><th class="off" colspan="36"><code>chunk</code>: the run ends after 34 minutes</th></tr></thead> <tr><th>Replica 1</th><td>1</td><td colspan="2">2</td><td colspan="3">3</td><td class="off" colspan="29">6 min</td></tr> <tr><th>Replica 2</th><td colspan="4">4</td><td colspan="5">5</td><td colspan="6">6</td><td class="off" colspan="20">15 min</td></tr> <tr><th>Replica 3</th><td colspan="7">7</td><td colspan="8">8</td><td colspan="9">9</td><td colspan="10">10</td><td class="off"><b>34 min</b></td></tr> </table>

With `chunk`, replica 3 gets all the slow files, while replica 1 has nothing more to do after 6 minutes.

**Use `chunk` when a replica needs files that follow each other,** such as the channels of a cube that it joins into one piece. `chunk` counts files and does not know which of them belong together, so it can cut a night of exposures in two. To keep each night whole, save its exposures in a folder of their own, and share the list of folders with `stripe`.

To see the parts of your own list, pass `replica` and `total` yourself. This example prints the two pictures from above:

```python
from canfar.helpers import distributed

files = range(1, 11)
for replica in (1, 2, 3):
    striped = list(distributed.stripe(files, replica=replica, total=3))
    chunked = list(distributed.chunk(files, replica=replica, total=3))
    print(replica, striped, chunked)
```

```text
1 [1, 4, 7, 10] [1, 2, 3]
2 [2, 5, 8] [4, 5, 6]
3 [3, 6, 9] [7, 8, 9, 10]
```

## canfar.helpers.distributed

Share work between the replicas of a Session.

Launch the replicas with `Session.create(..., replicas=N)`, and call one of these functions in the script that each replica runs. Every replica gets a different part, and together they get every item once.

Both functions are generators, so an error appears when you read the first item.

Functions:

| Name | Description |
| --- | --- |
| `stripe` | Yield every `total`-th item, starting at the item of this replica. |
| `chunk` | Yield one block of neighbouring items, a different one for each replica. |

### stripe

```python
stripe(
    iterable: Iterable[T],
    replica: int | None = None,
    total: int | None = None,
) -> Iterator[T]
```

Yield every `total`-th item, starting at the item of this replica.

With 3 replicas, the first gets items 1, 4, 7 and so on, and the second gets items 2, 5, 8. Slow items that are next to each other go to different replicas.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `iterable` | `Iterable[T]` | The items to share. Every replica must see them in the same order. | *required* |
| `replica` | `int \| None` | Number of this replica, from 1. `None` reads `REPLICA_ID`, or uses 1 outside a Session. A number below 1 or above `total` gets no items. | `None` |
| `total` | `int \| None` | Number of replicas. `None` reads `REPLICA_COUNT`, or uses 1 outside a Session. | `None` |

Yields:

| Type | Description |
| --- | --- |
| `T` | The items of this replica. |

Raises:

| Type | Description |
| --- | --- |
| `ValueError` | `total` is 0 or less, or `REPLICA_ID` or `REPLICA_COUNT` is not a whole number. |

Examples:

```pycon
>>> from canfar.helpers import distributed
>>> list(distributed.stripe(range(10), replica=1, total=3))
[0, 3, 6, 9]
>>> list(distributed.stripe(range(10), replica=2, total=3))
[1, 4, 7]
>>> list(distributed.stripe(range(100), replica=1, total=10))
[0, 10, 20, 30, 40, 50, 60, 70, 80, 90]
```

### chunk

```python
chunk(
    iterable: Iterable[T],
    replica: int | None = None,
    total: int | None = None,
) -> Iterator[T]
```

Yield one block of neighbouring items, a different one for each replica.

All blocks have the same size, and the last replica also gets the rest. With fewer items than replicas, the first replicas get one item each and the others get none. This reads the whole iterable into memory first.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `iterable` | `Iterable[T]` | The items to share. Every replica must see them in the same order. | *required* |
| `replica` | `int \| None` | Number of this replica, from 1 to `total`. `None` reads `REPLICA_ID`, or uses 1 outside a Session. | `None` |
| `total` | `int \| None` | Number of replicas. `None` reads `REPLICA_COUNT`, or uses 1 outside a Session. | `None` |

Yields:

| Type | Description |
| --- | --- |
| `T` | The items of this replica. |

Raises:

| Type | Description |
| --- | --- |
| `ValueError` | `total` is 0 or less, `replica` is not between 1 and `total`, or `REPLICA_ID` or `REPLICA_COUNT` is not a whole number. |

Examples:

```pycon
>>> from canfar.helpers import distributed
>>> list(distributed.chunk(range(12), replica=1, total=3))
[0, 1, 2, 3]
>>> list(distributed.chunk(range(10), replica=4, total=4))
[6, 7, 8, 9]
>>> list(distributed.chunk([1, 2, 3], replica=2, total=5))
[2]
```
