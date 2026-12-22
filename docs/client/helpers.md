# Helpers API

`stripe` and `chunk` give each replica of a `headless` Session its own part of a list, so that together the
replicas process every item once.

Call one of them in the script that the replicas run. The Container Image of the Session must have `canfar`
installed.

<span id="practical-examples"></span>
<span id="using-container-provided-environment-variables"></span>

## Share a list between replicas

The client gives each replica of a `headless` Session two variables: `REPLICA_ID`, its number from 1, and
`REPLICA_COUNT`, the number of replicas. Both functions read them, so your script passes only the list:

```python title="reduce.py"
from canfar.helpers import distributed

names = [f"image-{number:03}.fits" for number in range(1, 101)]
for name in distributed.chunk(names):
    print(name)
```

Every replica must build the list in the same order. Outside a Session, both functions act as the only
replica, and the script gets every item. [Run many copies](../platform/sessions/batch.md#replicas) shows how to
launch the replicas.

<span id="stripe-take-every-nth-item-with-an-offset"></span>
<span id="chunk-contiguous-chunks-of-roughly-equal-size"></span>

## Choose between `stripe` and `chunk`

To see what each replica gets, pass `replica` and `total` yourself:

```python
from canfar.helpers import distributed

items = list(range(10))
for replica in range(1, 5):
    striped = list(distributed.stripe(items, replica=replica, total=4))
    chunked = list(distributed.chunk(items, replica=replica, total=4))
    print(replica, striped, chunked)
```

```text
1 [0, 4, 8] [0, 1]
2 [1, 5, 9] [2, 3]
3 [2, 6] [4, 5]
4 [3, 7] [6, 7, 8, 9]
```

- **`stripe`** deals the items out in turn, so the parts differ by one item at most.
- **`chunk`** keeps neighbours together. All blocks have the same size, and the last replica also takes the rest.
  With 7 items and 4 replicas, the replicas get 1, 1, 1, and 4 items. With 2 items, the first two get one each.

<span id="validation-and-errors"></span>

The two functions treat a wrong `replica` differently. `chunk` raises `ValueError` unless `replica` is between 1
and `total`. `stripe` returns no items for such a `replica`. A `total` of 0 or less raises `ValueError` in both.

<span id="api-reference"></span>

::: canfar.helpers.distributed
