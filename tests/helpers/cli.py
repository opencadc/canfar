"""Run ``canfar`` command lines in tests."""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from rich.text import Text
from typer.testing import CliRunner

from canfar.cli.main import cli

if TYPE_CHECKING:
    from click.testing import Result

machine_output = pytest.mark.parametrize(
    ("flags", "load"),
    [(("-o", "json"), json.loads), (("--output", "yaml"), yaml.safe_load)],
    ids=["json", "yaml"],
)
"""Run a test with the options and the parser of each machine output format."""


def run(*arguments: str, **options: Any) -> Result:
    """Run one ``canfar`` command line."""
    return CliRunner().invoke(cli, arguments, **options)


def plain(text: str) -> str:
    """Return terminal text without colours, borders, and line wrapping."""
    return " ".join(re.sub("[\u2500-\u257f]", " ", Text.from_ansi(text).plain).split())
