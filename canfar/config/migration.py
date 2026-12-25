"""Upgrade configuration files of older versions, and report damaged ones."""

from __future__ import annotations

import reprlib
from typing import TYPE_CHECKING, Any

from canfar.errors import ErrorCode

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable
    from pathlib import Path

    from pydantic import ValidationError

_SECRET_SECTIONS = ("authentication", "registries")
"""Top-level sections that can hold credentials. Errors never print their values."""


class ConfigResetRequiredError(Exception):
    """The configuration file is damaged, or comes from another version of CANFAR.

    Attributes:
        hint (str): How to start again with a new file. That deletes your saved
            Authentication Records.
        message (str): The problems, one in each line. It is also the text of the error.
        code (str): Always ``"config.invalid"``.
    """

    def __init__(self, config_path: Path, problems: Iterable[str]) -> None:
        self.code = ErrorCode.CONFIG_INVALID.value
        self.message = "\n".join(
            ["CANFAR config error:", *(f"  {problem}" for problem in problems)]
        )
        self.hint = (
            "If you recently updated canfar, reset the configuration with "
            f"`rm {config_path}`, then run `canfar login` and try again."
        )
        super().__init__(self.message)

    @classmethod
    def from_validation(
        cls, config_path: Path, error: ValidationError
    ) -> ConfigResetRequiredError:
        """List each invalid field as ``key = value (reason)``, without credentials."""
        problems = []
        for item in error.errors():
            loc = item["loc"]
            if not loc:  # The input is the whole configuration, with its secrets.
                problems.append(item["msg"])
                continue
            key = ".".join(str(part) for part in loc)
            secret = loc[0] in _SECRET_SECTIONS
            value = "<hidden>" if secret else reprlib.repr(item["input"])
            problems.append(f"{key} = {value} ({item['msg']})")
        return cls(config_path, problems)


def _v1_to_v2(data: dict[str, Any]) -> dict[str, Any]:
    """Drop the Server limits and the console file of v1.4.1.

    ``resources`` replaces the limits.
    """
    servers = data.get("servers")
    if isinstance(servers, dict):
        for server in servers.values():
            if isinstance(server, dict):
                for field in ("cores", "ram", "gpus", "status"):
                    server.pop(field, None)
    console = data.get("console")
    if isinstance(console, dict):
        console.pop("file", None)
    return data


def _v2_to_v3(data: dict[str, Any]) -> dict[str, Any]:
    """Drop the ``registry`` block. ``canfar registry login`` saves a credential now."""
    data.pop("registry", None)
    return data


UPGRADES: dict[int, Callable[[dict[str, Any]], dict[str, Any]]] = {
    1: _v1_to_v2,
    2: _v2_to_v3,
}


def schema_version(config_path: Path, data: Any, current: int) -> int:
    """Return the version of a file that this client can load or upgrade.

    Raises:
        ConfigResetRequiredError: The file is not a mapping, or this client cannot
            upgrade its version to ``current``.
    """
    if not isinstance(data, dict):
        problem = f"{reprlib.repr(data)} (expected a mapping of settings)"
        raise ConfigResetRequiredError(config_path, [problem])
    version = data.get("version")
    if isinstance(version, str) and version.isdecimal():
        version = int(version)
    if version == current or version in UPGRADES:
        return version
    shown = reprlib.repr(data["version"]) if "version" in data else "<missing>"
    problem = f"version = {shown} (expected {current})"
    raise ConfigResetRequiredError(config_path, [problem])


def upgrade(
    data: dict[str, Any], version: int, defaults: dict[str, Any]
) -> dict[str, Any]:
    """Upgrade ``data`` to the version of ``defaults``, and add what is missing.

    The result keeps all values that the new version still has. This also changes
    ``data``.
    """
    data.pop("version", None)
    for step in range(version, defaults["version"]):
        data = UPGRADES[step](data)
    return _deep_merge(defaults, data)


def _deep_merge(base: dict[str, Any], overlay: dict[str, Any]) -> dict[str, Any]:
    """Return ``base`` with the values of ``overlay``.

    Nested mappings merge. Every other value replaces the one in ``base``.
    """
    merged = dict(base)
    for key, value in overlay.items():
        current = merged.get(key)
        if isinstance(current, dict) and isinstance(value, dict):
            merged[key] = _deep_merge(current, value)
        else:
            merged[key] = value
    return merged
