"""Python client for the CANFAR Science Platform."""

from importlib import import_module
from pathlib import Path
from typing import TYPE_CHECKING, Any

from .utils.logging import (
    configure_logging,
    get_logger,
)

CONFIG_DIR: Path = Path.home() / ".canfar"
CONFIG_PATH: Path = CONFIG_DIR / "config.yaml"

CERT_PATH: Path = Path.home() / ".ssl" / "cadcproxy.pem"

if TYPE_CHECKING:
    from . import authentication, server
    from .authentication import alogin, login

# Kept in sync with pyproject.toml by release-please
# DO NOT EDIT MANUALLY
__version__: str = "1.6.0"  # x-release-please-version

__all__ = [
    "CONFIG_DIR",
    "CONFIG_PATH",
    "__version__",
    "alogin",
    "authentication",
    "configure_logging",
    "get_logger",
    "login",
    "server",
]


def __getattr__(name: str) -> Any:
    """Import the authentication and server modules on first use.

    A program or CLI command that imports ``canfar`` therefore loads the HTTP
    libraries only when it needs them.
    """
    if name in {"authentication", "server"}:
        return import_module(f"{__name__}.{name}")
    if name in {"login", "alogin"}:
        return getattr(import_module(f"{__name__}.authentication"), name)
    msg = f"module {__name__!r} has no attribute {name!r}"
    raise AttributeError(msg)
