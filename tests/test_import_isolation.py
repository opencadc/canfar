"""Tests for what importing canfar, and running its tests, may touch."""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

_PROBE = """
import os
from pathlib import Path


def test_home():
    worker = os.environ.get("PYTEST_XDIST_WORKER", "master")
    output = Path(os.environ["PROBE_OUTPUT_DIR"], f"{Path(__file__).stem}-{worker}")
    output.write_text(f"{os.environ['HOME']}\\n{os.environ['CANFAR_TEST_HOME']}")
"""

_IMPORTS = """
import importlib, logging, os, pkgutil, sys

os.environ["HOME"] = sys.argv[1]
excepthook = sys.excepthook
import canfar
import canfar.cli

for package in (canfar, canfar.cli):
    for module in pkgutil.iter_modules(package.__path__, f"{package.__name__}."):
        importlib.import_module(module.name)
import canfar.auth.oidc

logger = logging.getLogger("canfar")
assert (logger.handlers, logger.level, logger.propagate) == ([], logging.NOTSET, True)
assert logging.getLogger().handlers == []
assert sys.excepthook is excepthook
assert not {"logfire", "opentelemetry"} & set(sys.modules)
"""

_STALE_LISTS = """
version: 1
active: {authentication: cadc, server: ivo://cadc.nrc.ca/skaha}
authentication: [{idp: cadc, mode: x509, path: /tmp/cert.pem, expiry: 0}]
server:
  - {idp: cadc, name: canfar, uri: ivo://cadc.nrc.ca/skaha, version: v1}
"""
_NO_ACTIVE_SERVER = """
version: 3
active: {authentication: cadc, server: null}
authentication: {cadc: {mode: x509, path: /saved/cadc.pem, expiry: 123.0}}
"""


def _homes(directory: Path, home: str | None = None) -> list[tuple[str, str]]:
    """Return ``HOME`` and ``CANFAR_TEST_HOME`` of two tests run by two workers."""
    probes, output = directory / "probe", directory / "output"
    probes.mkdir(parents=True)
    output.mkdir()
    for name in ("one", "two"):
        (probes / f"test_probe_{name}.py").write_text(_PROBE)
    environment = {**os.environ, "PROBE_OUTPUT_DIR": str(output)}
    del environment["CANFAR_TEST_HOME"]
    if home is not None:
        environment["CANFAR_TEST_HOME"] = home
    options = ("-p", "tests.conftest", "-n2", "--no-cov", "-q")
    result = subprocess.run(  # noqa: S603
        [sys.executable, "-m", "pytest", str(probes), *options],
        capture_output=True,
        check=False,
        env=environment,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    return [tuple(path.read_text().splitlines()) for path in output.iterdir()]


def test_every_run_shares_one_fresh_or_the_requested_home(tmp_path):
    [(home, test_home), other] = _homes(tmp_path / "fresh")
    requested = f"{tmp_path / 'requested'}/"

    assert other == (home, test_home) == (home, home)
    assert home != os.environ["HOME"]
    assert _homes(tmp_path / "again", requested) == [(requested, requested)] * 2


@pytest.mark.parametrize("content", [_STALE_LISTS, _NO_ACTIVE_SERVER])
def test_imports_ignore_saved_configuration_and_global_state(tmp_path, content):
    (tmp_path / ".canfar").mkdir()
    (tmp_path / ".canfar/config.yaml").write_text(content)

    result = subprocess.run(  # noqa: S603
        [sys.executable, "-c", _IMPORTS, str(tmp_path)],
        capture_output=True,
        check=False,
        text=True,
    )

    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")


def test_config_package_does_not_need_the_configuration_model():
    package = Path(__file__).parents[1] / "canfar"
    source = (package / "models/config.py").read_text(encoding="utf-8")
    assert not re.search(
        r"^\s+(from|import) canfar\.config\.editor", source, re.MULTILINE
    )

    script = "import canfar.config, canfar.models.config"
    subprocess.run([sys.executable, "-c", script], check=True)  # noqa: S603


def test_release_please_can_update_the_version():
    """It rewrites only ``__version__ = "X.Y.Z"``, without a type annotation."""
    source = (Path(__file__).parents[1] / "canfar/__init__.py").read_text()
    assert re.search(r'^__version__ = "\d+\.\d+\.\d+"$', source, re.MULTILINE)
