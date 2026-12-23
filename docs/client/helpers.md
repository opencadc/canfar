# Helpers API

`stripe` and `chunk` share a list of work between the replicas of a `headless` Session. Each replica gets its own part
of the list, and together the replicas process every item once.

Call one of them in the script that the replicas run. The Container Image of the Session must have `canfar`
installed.

<span id="practical-examples"></span>
<span id="using-container-provided-environment-variables"></span>

## Share a list between replicas

Pass the whole list. The function returns the part of the replica that calls it:

```python title="reduce.py"
from canfar.helpers import distributed

names = [f"image-{number:03}.fits" for number in range(1, 101)]
for name in distributed.stripe(names):
    print(name)
```

The client gives each replica two variables: `REPLICA_ID`, its number from 1, and `REPLICA_COUNT`, the number of
replicas. Both functions read them, so your script passes only the list.

Every replica must build the same list in the same order. Sort the names of files, and do not leave out the files that
are done. [Skip them inside the loop](../platform/sessions/batch.md#share-your-own-files) instead.

Outside a `headless` Session, both functions return the whole list, and you can test the script in a notebook.
[Run many copies](../platform/sessions/batch.md#replicas) shows how to launch the replicas.

<span id="stripe-take-every-nth-item-with-an-offset"></span>

## `stripe` deals the list out in turn { #stripe }

Ten files and three replicas: replica 1 takes file 1, replica 2 takes file 2, replica 3 takes file 3, and then
replica 1 takes file 4. Read a row to see all files of one replica.

<!-- --8<-- [start:stripe] -->
<div class="canfar-tiles canfar-replicas" markdown>

| All files | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Replica 1 | 1 | | | 4 | | | 7 | | | 10 |
| Replica 2 | | 2 | | | 5 | | | 8 | | |
| Replica 3 | | | 3 | | | 6 | | | 9 | |

</div>
<!-- --8<-- [end:stripe] -->

Each replica takes every third file, from a start of its own. The parts differ by one file at most.

<span id="chunk-contiguous-chunks-of-roughly-equal-size"></span>

## `chunk` cuts the list into blocks { #chunk }

The same ten files and three replicas: each replica takes one block of files that are next to each other.

<div class="canfar-tiles canfar-replicas" markdown>

| All files | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Replica 1 | 1 | 2 | 3 | | | | | | | |
| Replica 2 | | | | 4 | 5 | 6 | | | | |
| Replica 3 | | | | | | | 7 | 8 | 9 | 10 |

</div>

The size of a block is the number of files divided by the number of replicas, rounded down, and the last replica also
takes the rest. For example, 50 files and 4 replicas give blocks of 12, 12, 12, and 14 files. With few files, the rest
is large: 7 files and 4 replicas give 1, 1, 1, and 4. With fewer files than replicas, the first replicas get one file
each, and the others get none.

## Choose between `stripe` and `chunk`

**Use `stripe` when you are not sure.** Your run ends when its slowest replica ends, and `stripe` spreads the slow
files over all replicas.

Suppose that file 1 takes 1 minute, file 2 takes 2 minutes, and so on. The wider a tile, the longer its file takes:

<div class="canfar-tiles canfar-replicas canfar-minutes">
<table>
<colgroup><col><col span="34"><col></colgroup>
<thead><tr><th class="off" colspan="36"><code>stripe</code>: the run ends after 22 minutes</th></tr></thead>
<tr><th>Replica 1</th><td>1</td><td colspan="4">4</td><td colspan="7">7</td><td colspan="10">10</td><td class="off" colspan="13"><b>22 min</b></td></tr>
<tr><th>Replica 2</th><td colspan="2">2</td><td colspan="5">5</td><td colspan="8">8</td><td class="off" colspan="20">15 min</td></tr>
<tr><th>Replica 3</th><td colspan="3">3</td><td colspan="6">6</td><td colspan="9">9</td><td class="off" colspan="17">18 min</td></tr>
</table>
<table>
<colgroup><col><col span="34"><col></colgroup>
<thead><tr><th class="off" colspan="36"><code>chunk</code>: the run ends after 34 minutes</th></tr></thead>
<tr><th>Replica 1</th><td>1</td><td colspan="2">2</td><td colspan="3">3</td><td class="off" colspan="29">6 min</td></tr>
<tr><th>Replica 2</th><td colspan="4">4</td><td colspan="5">5</td><td colspan="6">6</td><td class="off" colspan="20">15 min</td></tr>
<tr><th>Replica 3</th><td colspan="7">7</td><td colspan="8">8</td><td colspan="9">9</td><td colspan="10">10</td><td class="off"><b>34 min</b></td></tr>
</table>
</div>

With `chunk`, replica 3 gets all the slow files, while replica 1 has nothing more to do after 6 minutes.

**Use `chunk` when a replica needs files that follow each other,** such as the channels of a cube that it joins into
one piece. `chunk` counts files and does not know which of them belong together, so it can cut a night of exposures in
two. To keep each night whole, save its exposures in a folder of their own, and share the list of folders with
`stripe`.

To see the parts of your own list, pass `replica` and `total` yourself. This example prints the two pictures from
above:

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

<span id="validation-and-errors"></span>

The two functions treat a wrong `replica` differently. `chunk` raises `ValueError` unless `replica` is between 1
and `total`. `stripe` returns no items for such a `replica`. A `total` of 0 or less raises `ValueError` in both.

<span id="api-reference"></span>

::: canfar.helpers.distributed
