"""Read, change and save settings by their dotted path."""

from __future__ import annotations

import os
import tempfile
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

import yaml
from pydantic import ValidationError

from canfar.models.auth import OIDCCredential

if TYPE_CHECKING:
    from canfar.models.config import Configuration


def _parse_dotted_path(path: str) -> list[str]:
    segments = path.split(".")
    for segment in segments:
        if not segment:
            msg = f"Invalid path {path!r}: empty segment"
            raise ValueError(msg)
        if segment.isdigit():
            msg = "List indices are not supported in configuration paths"
            raise ValueError(msg)
    return segments


def get_value(config: Configuration, path: str) -> Any:
    """Return the setting at a dotted path."""
    value: Any = config.model_dump(mode="json", exclude_none=False)
    for segment in _parse_dotted_path(path):
        if not isinstance(value, dict):
            msg = f"Expected mapping for key {segment!r}"
            raise KeyError(msg)
        value = value[segment]
    return value


def _validated_copy(config: Configuration, **updates: Any) -> Configuration:
    """Return a checked copy with ``updates``. This reads no file and no environment."""
    return config.from_document({**config.model_dump(mode="python"), **updates})


def _updated_data(config: Configuration, path: str, value: Any) -> dict[str, Any]:
    """Return the configuration as a dictionary, with one setting changed."""
    *parents, leaf = _parse_dotted_path(path)
    data = config.model_dump(mode="python")
    cursor: Any = data
    for segment in parents:
        if cursor.get(segment) is None:
            cursor[segment] = {}
        cursor = cursor[segment]
        if not isinstance(cursor, dict):
            msg = f"Expected mapping below key {segment!r}"
            raise TypeError(msg)
    cursor[leaf] = value
    return data


def _restore_secrets(config: Configuration, data: dict[str, Any]) -> None:
    """Replace the asterisks in ``data`` with the secrets, which the file needs."""
    for host, registry in config.registries.items():
        data["registries"][host]["secret"] = registry.secret.get_secret_value()
    for idp, credential in config.authentication.items():
        if not isinstance(credential, OIDCCredential):
            continue
        record = data["authentication"][idp]
        for section, field, secret in (
            ("client", "secret", credential.client.secret),
            ("token", "access", credential.token.access),
            ("token", "refresh", credential.token.refresh),
        ):
            if secret is not None:
                record[section][field] = secret.get_secret_value()


def _save_config(config: Configuration) -> None:
    """Write the configuration to a temporary file, and move it over the old one."""
    # Resolved at call time so tests can isolate the configuration path.
    from canfar.models.config import CONFIG_PATH  # noqa: PLC0415

    target = CONFIG_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    try:
        candidate = _validated_copy(config)
        data = candidate.model_dump(mode="json", exclude_none=True)
        _restore_secrets(candidate, data)
        serialized = yaml.dump(data, default_flow_style=False, sort_keys=True, indent=2)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=target.parent,
            prefix=f".{target.name}.",
            delete=False,
        ) as handle:
            temporary = Path(handle.name)
            handle.write(serialized)
            handle.flush()
            os.fsync(handle.fileno())
        temporary.replace(target)
    except (OSError, TypeError, ValidationError) as exc:
        if temporary is not None:
            with suppress(OSError):
                temporary.unlink(missing_ok=True)
        msg = f"Failed to save configuration to {target}: {exc}"
        raise OSError(msg) from exc


@dataclass(slots=True)
class ConfigurationEditor:
    """Editor that reads and changes single settings, and saves them.

    You get one as ``Configuration().editor``. Name a setting by its path, with dots
    between the parts.

    Examples:
        >>> from canfar.models.config import Configuration
        >>> config = Configuration()
        >>> config.editor.get("console.width")
        120
        >>> changed = config.editor.set("console.width", 100)
        >>> config.editor.save()
    """

    _config: Configuration

    def get(self, key: str) -> Any:
        """Read one setting.

        Args:
            key: Path of the setting, such as ``"active.server"``.

        Returns:
            The value, or a dictionary when ``key`` names a group. Asterisks replace
                secrets.

        Raises:
            KeyError: There is no such setting.
            ValueError: ``key`` has an empty part, or a number as a part.
        """
        return get_value(self._config, key)

    def set(self, key: str, value: Any) -> Configuration:
        """Change one setting of this configuration, without saving it.

        Args:
            key: Path of the setting, such as ``"active.server"``.
            value: The new value.

        Returns:
            The same configuration, changed.

        Raises:
            pydantic.ValidationError: The value is not allowed here. Nothing changed.
            TypeError: A part of ``key`` other than the last is not a group.
            ValueError: ``key`` has an empty part, or a number as a part.
        """
        return self.update(**_updated_data(self._config, key, value))

    def update(self, **updates: Any) -> Configuration:
        """Change several settings together, without saving them.

        Use this when one change is valid only with the other, such as a new Server and
        its selection.

        Args:
            **updates: New values of whole top-level settings, such as ``active`` and
                ``servers``.

        Returns:
            The same configuration, changed.

        Raises:
            pydantic.ValidationError: A value is not allowed here. Nothing changed.
        """
        updated = _validated_copy(self._config, **updates)
        self._config.__dict__ = updated.__dict__.copy()
        self._config.__pydantic_fields_set__ = updated.__pydantic_fields_set__.copy()
        return self._config

    def save(self) -> None:
        """Write this configuration to the file.

        This also saves settings that come from environment variables.

        Raises:
            OSError: Writing the file failed. The old file stays as it was.
        """
        _save_config(self._config)
