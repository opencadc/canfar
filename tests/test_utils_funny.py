"""Tests for random Session names."""

from __future__ import annotations

import re

from canfar.utils import funny


def test_names_are_surnames_that_sessions_can_use():
    surnames = funny._load_wordlist()  # noqa: SLF001

    assert len(surnames) == len(set(surnames)) == 256
    assert all(re.fullmatch("[a-z]{2,16}", surname) for surname in surnames)
    names = {funny.name() for _ in range(50)}
    assert len(names) > 1
    assert names <= set(surnames)
