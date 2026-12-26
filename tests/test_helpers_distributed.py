"""Tests for sharing work between the replicas of a Session."""

from __future__ import annotations

import pytest

from canfar.helpers.distributed import chunk, stripe


@pytest.mark.parametrize(
    ("items", "chunks", "stripes"),
    [
        ([], [[], [], []], [[], [], []]),
        ([0, 1, 2], [[0], [1], [2], [], []], [[0], [1], [2], [], []]),
        (range(8), [[0, 1], [2, 3], [4, 5], [6, 7]], [[0, 4], [1, 5], [2, 6], [3, 7]]),
        (
            range(10),
            [[0, 1], [2, 3], [4, 5], [6, 7, 8, 9]],
            [[0, 4, 8], [1, 5, 9], [2, 6], [3, 7]],
        ),
        (range(12), [[0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11]], None),
        (range(100), None, [list(range(start, 100, 10)) for start in range(10)]),
    ],
    ids=["empty", "sparse", "even", "uneven", "chunk-example", "stripe-example"],
)
def test_every_item_goes_to_one_replica(items, chunks, stripes):
    for divide, expected in ((chunk, chunks), (stripe, stripes)):
        total = len(expected or [])
        shares = [list(divide(iter(items), n, total)) for n in range(1, total + 1)]
        assert shares == (expected or [])


@pytest.mark.parametrize(
    ("divide", "second_of_three"), [(chunk, [3, 4, 5]), (stripe, [1, 4, 7])]
)
def test_replica_comes_from_the_environment(monkeypatch, divide, second_of_three):
    monkeypatch.delenv("REPLICA_ID", raising=False)
    monkeypatch.delenv("REPLICA_COUNT", raising=False)
    assert list(divide(range(5))) == [0, 1, 2, 3, 4]

    monkeypatch.setenv("REPLICA_ID", "2")
    monkeypatch.setenv("REPLICA_COUNT", "3")
    assert list(divide(range(10))) == second_of_three

    monkeypatch.setenv("REPLICA_ID", "not-an-integer")
    monkeypatch.setenv("REPLICA_COUNT", "not-an-integer")
    assert list(divide(range(10), 2, 3)) == second_of_three


@pytest.mark.parametrize(
    ("replica", "total", "error"),
    [
        (1, 0, "total must be positive"),
        (1, -1, "total must be positive"),
        (0, 3, "replica must be >= 1"),
        (4, 3, "replica cannot exceed total"),
    ],
)
def test_chunk_rejects_impossible_replicas(replica, total, error):
    with pytest.raises(ValueError, match=error):
        list(chunk(range(3), replica, total))


def test_stripe_gives_impossible_replicas_nothing():
    for replica in (0, -1, 4):
        assert list(stripe(range(3), replica, 3)) == []
    for total in (0, -1):
        with pytest.raises(ValueError, match="positive integer"):
            list(stripe(range(3), 1, total))
