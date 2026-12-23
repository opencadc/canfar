"""Share work between the replicas of a Session.

Launch the replicas with ``Session.create(..., replicas=N)``, and call one of these
functions in the script that each replica runs. Every replica gets a different part,
and together they get every item once.

Both functions are generators, so an error appears when you read the first item.
"""

from __future__ import annotations

import itertools
import os
from typing import TYPE_CHECKING, TypeVar

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

T = TypeVar("T")


def stripe(
    iterable: Iterable[T],
    replica: int | None = None,
    total: int | None = None,
) -> Iterator[T]:
    """Yield every ``total``-th item, starting at the item of this replica.

    With 3 replicas, the first gets items 1, 4, 7 and so on, and the second gets
    items 2, 5, 8. Slow items that are next to each other go to different replicas.

    Args:
        iterable: The items to share. Every replica must see them in the same order.
        replica: Number of this replica, from 1. ``None`` reads ``REPLICA_ID``, or
            uses 1 outside a Session. A number below 1 or above ``total`` gets no
            items.
        total: Number of replicas. ``None`` reads ``REPLICA_COUNT``, or uses 1
            outside a Session.

    Yields:
        The items of this replica.

    Raises:
        ValueError: ``total`` is 0 or less, or ``REPLICA_ID`` or
            ``REPLICA_COUNT`` is not a whole number.

    Examples:
        >>> from canfar.helpers import distributed
        >>> list(distributed.stripe(range(10), replica=1, total=3))
        [0, 3, 6, 9]
        >>> list(distributed.stripe(range(10), replica=2, total=3))
        [1, 4, 7]
        >>> list(distributed.stripe(range(100), replica=1, total=10))
        [0, 10, 20, 30, 40, 50, 60, 70, 80, 90]
    """
    replica = int(os.environ.get("REPLICA_ID", "1")) if replica is None else replica
    total = int(os.environ.get("REPLICA_COUNT", "1")) if total is None else total

    if replica < 1 or 0 < total < replica:
        return
    yield from itertools.islice(iterable, replica - 1, None, total)


def chunk(
    iterable: Iterable[T],
    replica: int | None = None,
    total: int | None = None,
) -> Iterator[T]:
    """Yield one block of neighbouring items, a different one for each replica.

    All blocks have the same size, and the last replica also gets the rest. With fewer
    items than replicas, the first replicas get one item each and the others get none.
    This reads the whole iterable into memory first.

    Args:
        iterable: The items to share. Every replica must see them in the same order.
        replica: Number of this replica, from 1 to ``total``. ``None`` reads
            ``REPLICA_ID``, or uses 1 outside a Session.
        total: Number of replicas. ``None`` reads ``REPLICA_COUNT``, or uses 1
            outside a Session.

    Yields:
        The items of this replica.

    Raises:
        ValueError: ``total`` is 0 or less, ``replica`` is not between 1 and
            ``total``, or ``REPLICA_ID`` or ``REPLICA_COUNT`` is not a whole number.

    Examples:
        >>> from canfar.helpers import distributed
        >>> list(distributed.chunk(range(12), replica=1, total=3))
        [0, 1, 2, 3]
        >>> list(distributed.chunk(range(10), replica=4, total=4))
        [6, 7, 8, 9]
        >>> list(distributed.chunk([1, 2, 3], replica=2, total=5))
        [2]
    """
    replica = int(os.environ.get("REPLICA_ID", "1")) if replica is None else replica
    total = int(os.environ.get("REPLICA_COUNT", "1")) if total is None else total

    if total <= 0:
        msg = "total must be positive"
        raise ValueError(msg)
    if replica < 1:
        msg = "replica must be >= 1 (1-based indexing expected)"
        raise ValueError(msg)
    if replica > total:
        msg = "replica cannot exceed total"
        raise ValueError(msg)

    items = list(iterable)
    count = len(items)
    zero_based_replica = replica - 1

    if count < total:
        if zero_based_replica < count:
            yield items[zero_based_replica]
        return

    size = count // total
    start = zero_based_replica * size
    end = (zero_based_replica + 1) * size if zero_based_replica < total - 1 else count
    yield from items[start:end]
