"""The configuration file, ``~/.canfar/config.yaml``."""

from __future__ import annotations

import logging
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

import yaml
from pydantic import (
    AnyHttpUrl,
    AnyUrl,
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    model_validator,
)

if TYPE_CHECKING:
    from pydantic.fields import FieldInfo
    from pydantic_settings.sources.types import Traversable

from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    YamlConfigSettingsSource,
)
from pydantic_settings.sources import EnvSettingsSource

from canfar import CONFIG_PATH
from canfar.config.editor import ConfigurationEditor as _ConfigurationEditor
from canfar.config.migration import ConfigResetRequiredError, schema_version, upgrade
from canfar.models.active import ActiveConfig
from canfar.models.auth import (
    AuthenticationCredential,
    X509Credential,
)
from canfar.models.http import Server, VOSpaceService
from canfar.models.registry import (
    RegistryCredential,
    RegistryHost,
    env_credential,
)

log = logging.getLogger(__name__)

CLIENT_TITLE = "CANFAR Client V2"
CONFIG_TITLE = "CANFAR Configuration"
_CADC_URI = AnyUrl("ivo://cadc.nrc.ca/skaha")

default_active = ActiveConfig(
    authentication="cadc",
    server="canfar",
)

default_authentication: dict[str, AuthenticationCredential] = {
    "cadc": X509Credential(
        idp="cadc",
        path=Path.home() / ".ssl" / "cadcproxy.pem",
        expiry=0.0,
    ),
}

default_servers: dict[str, Server] = {
    "canfar": Server(
        idp="cadc",
        uri=_CADC_URI,
        url=AnyHttpUrl("https://ws-uv.canfar.net/skaha"),
        version="v1",
        auths=["x509"],
        storage={
            "arc": VOSpaceService(
                uri=AnyUrl("ivo://cadc.nrc.ca/arc"),
                url=AnyHttpUrl("https://ws-uv.canfar.net/arc"),
            ),
            "vault": VOSpaceService(
                uri=AnyUrl("ivo://cadc.nrc.ca/vault"),
                url=AnyHttpUrl("https://cadc-west-01.canfar.net/vault"),
            ),
        },
    ),
}


def _check_key(label: str, key: str) -> None:
    """Reject a key that environment variables or dotted paths cannot name."""
    pattern = "^[A-Za-z][A-Za-z0-9_-]*$"
    if not re.match(pattern, key):
        msg = f"Invalid {label} '{key}': must match {pattern}"
        raise ValueError(msg)


class ConsoleConfig(BaseModel):
    """How the command line prints. Other settings in this section have no effect."""

    model_config = ConfigDict(extra="allow", str_strip_whitespace=True)

    width: int = Field(
        default=120,
        title="Console Width",
        description="Width of the output in characters.",
        ge=1,
    )
    banner: bool = Field(
        default=True,
        title="Console Banner",
        description="Name the active Server above the output.",
    )


class Configuration(BaseSettings):
    """Saved Authentication Records, Servers and settings.

    ``Configuration()`` reads the configuration file, and uses the defaults of a new
    installation for what is missing. An environment variable replaces a value of the
    file. For example, ``CANFAR_CONSOLE__WIDTH`` replaces ``console.width``. An argument
    wins over both, and a dictionary merges with the one in the file.

    To save a change, call ``save()`` of ``editor``.

    Raises:
        pydantic.ValidationError: A value is not allowed, or ``active`` names an
            Authentication Record or Server that does not exist.
        canfar.config.migration.ConfigResetRequiredError: The file is damaged, or comes
            from another version of CANFAR.
        PermissionError: You may not read the file.
        pydantic_settings.SettingsError: The variable for a group of settings is not
            JSON.

    Examples:
        >>> from canfar.models.config import Configuration
        >>> config = Configuration()
        >>> print(config.active.authentication, config.active.server)
        cadc canfar
    """

    model_config = SettingsConfigDict(
        title=CONFIG_TITLE,
        env_prefix="CANFAR_",
        env_nested_delimiter="__",
        env_ignore_empty=True,
        case_sensitive=False,
        extra="forbid",
        json_schema_mode_override="serialization",
        str_strip_whitespace=True,
    )

    version: Literal[3] = Field(
        default=3,
        description="Version of the file format.",
    )
    # Pydantic deep-copies these mutable defaults for each instance.
    active: ActiveConfig = Field(
        default=default_active,
        description=(
            "The Authentication Record and the Server that new clients use. A new "
            "installation uses `cadc` and `canfar`."
        ),
    )
    authentication: dict[str, AuthenticationCredential] = Field(
        default=default_authentication,
        description=(
            "Saved Authentication Records, by Identity Provider. A new installation "
            "expects the certificate for `cadc` in `~/.ssl/cadcproxy.pem`."
        ),
    )
    servers: dict[str, Server] = Field(
        default=default_servers,
        description="Saved Servers, by Server Name. "
        "A new installation has `canfar`, with the storage `arc` and `vault`.",
    )
    registries: dict[RegistryHost, RegistryCredential] = Field(
        default_factory=dict,
        description="Credentials for private Container Images, by registry host.",
    )
    console: ConsoleConfig = Field(
        default_factory=ConsoleConfig,
        description="How the command line prints.",
    )

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,  # noqa: ARG003
        dotenv_settings: PydanticBaseSettingsSource,  # noqa: ARG003
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        """Use arguments before environment variables, and both before the file."""
        return (
            init_settings,
            _CanfarEnvSettingsSource(settings_cls),
            _CheckedYamlConfigSettingsSource(settings_cls, yaml_file=CONFIG_PATH),
            file_secret_settings,
        )

    @classmethod
    def from_document(cls, data: dict[str, Any]) -> Configuration:
        """Check a complete configuration without reading the file or environment.

        Args:
            data: The configuration, as in the file.

        Returns:
            The configuration. This does not save it.

        Raises:
            pydantic.ValidationError: A value is not allowed.
        """
        config = cls.model_construct()
        cls.__pydantic_validator__.validate_python(data, self_instance=config)
        return config

    def registry_credential(self, host: str) -> RegistryCredential | None:
        """Find the credential for private images of a Container Registry.

        Args:
            host: The registry, as ``host`` or ``host:port``.

        Returns:
            The saved credential for this host, or else the one in
                ``CANFAR_REGISTRY__USERNAME`` and ``CANFAR_REGISTRY__SECRET``, or
                ``None``.
        """
        if saved := self.registries.get(host):
            return saved
        found = env_credential()
        if found is None:
            return None
        log.debug(
            "No saved registry credential for %s; using "
            "CANFAR_REGISTRY__USERNAME and CANFAR_REGISTRY__SECRET",
            host,
        )
        return found

    @model_validator(mode="after")
    def _normalize_and_validate_servers(self) -> Configuration:
        """Set each Server Name to its key, and reject repeated Storage Identifiers."""
        updated: dict[str, Server] = {}
        server_by_identifier: dict[str, str] = {}
        for name, server in self.servers.items():
            _check_key("server name", name)
            for identifier in server.storage:
                if previous_server_name := server_by_identifier.get(identifier):
                    msg = (
                        f"Duplicate Storage Identifier '{identifier}' in "
                        "Science Platform "
                        f"Servers '{previous_server_name}' and '{name}'."
                    )
                    raise ValueError(msg)
                server_by_identifier[identifier] = name
            updated[name] = server.model_copy(update={"name": name}, deep=True)
        self.servers = updated
        return self

    @model_validator(mode="before")
    @classmethod
    def _seed_credential_idps(cls, data: Any) -> Any:
        """Fill in a missing ``idp`` from the key, because each record needs one."""
        if isinstance(data, dict) and isinstance(data.get("authentication"), dict):
            records = {
                idp: {"idp": idp, **record} if isinstance(record, dict) else record
                for idp, record in data["authentication"].items()
            }
            data = {**data, "authentication": records}
        return data

    @model_validator(mode="after")
    def _inject_credential_idps(self) -> Configuration:
        """Set the ``idp`` of each record to its key, and check the key."""
        updated: dict[str, AuthenticationCredential] = {}
        for idp, credential in self.authentication.items():
            _check_key("IDP key", idp)
            updated[idp] = credential.model_copy(update={"idp": idp}, deep=True)
        self.authentication = updated
        return self

    @model_validator(mode="after")
    def _validate_active_references(self) -> Configuration:
        """Check that every selected record and Server exists."""
        auth_idps = set(self.authentication)
        if self.active.authentication not in auth_idps:
            msg = (
                f"Active authentication '{self.active.authentication}' "
                "not found in authentication list."
            )
            raise ValueError(msg)

        if self.active.server is not None and self.active.server not in self.servers:
            msg = f"Active server '{self.active.server}' not found in servers mapping."
            raise ValueError(msg)

        for idp, name in self.active.servers.items():
            if idp not in auth_idps:
                msg = (
                    f"Remembered server authentication '{idp}' "
                    "not found in authentication list."
                )
                raise ValueError(msg)
            try:
                server = self.servers[name]
            except KeyError as exc:
                msg = f"Remembered server '{name}' not found in servers mapping."
                raise ValueError(msg) from exc
            if server.idp != idp:
                msg = f"Remembered server '{name}' does not belong to IDP '{idp}'."
                raise ValueError(msg)

        return self

    @property
    def editor(self) -> _ConfigurationEditor:
        """Editor that changes single settings and saves them."""
        return _ConfigurationEditor(self, CONFIG_PATH)


__all__ = ["CONFIG_PATH", "Configuration", "ConsoleConfig"]


class _CanfarEnvSettingsSource(EnvSettingsSource):
    """Environment variables without those that are not settings.

    ``CANFAR_VERSION`` often names a release, and not the version of the file format.
    Old releases used ``CANFAR_ACTIVE`` for a plain name. ``env_credential`` reads
    ``CANFAR_REGISTRY__*`` at launch. It is not a settings field, so a save cannot copy
    it into the file.
    """

    def get_field_value(
        self, field: FieldInfo, field_name: str
    ) -> tuple[Any, str, bool]:
        env_val, field_key, value_is_complex = super().get_field_value(
            field, field_name
        )
        if field_name in {"registries", "version"}:
            return None, field_key, False
        if (
            field_name == "active"
            and isinstance(env_val, str)
            and not env_val.lstrip().startswith(("{", "["))
        ):
            return None, field_key, value_is_complex
        return env_val, field_key, value_is_complex


class _CheckedYamlConfigSettingsSource(YamlConfigSettingsSource):
    """The configuration file, upgraded if an older version of CANFAR wrote it.

    Only this class sees the file without environment variables and arguments. It
    therefore writes the upgraded file, and a model validator does not.
    """

    def __init__(self, settings_cls: type[BaseSettings], *, yaml_file: Path) -> None:
        self._config_path = yaml_file
        super().__init__(settings_cls, yaml_file=yaml_file)

    def _read_file(self, file_path: Path | Traversable) -> dict[str, Any]:
        """Read the file, and upgrade it on disk when its schema version is older."""
        try:
            data = super()._read_file(file_path)
        except (yaml.YAMLError, UnicodeDecodeError) as err:
            problem = f"invalid YAML: {' '.join(str(err).split())}"
            raise ConfigResetRequiredError(self._config_path, [problem]) from err

        current = Configuration.model_fields["version"].default
        version = schema_version(self._config_path, data, current)
        if version == current:
            data["version"] = current
            return data

        defaults = Configuration.model_construct().model_dump(
            mode="json", exclude_none=True
        )
        data = upgrade(data, version, defaults)
        try:
            config = Configuration.from_document(data)
        except ValidationError as exc:
            raise ConfigResetRequiredError.from_validation(
                self._config_path, exc
            ) from exc
        config.editor.save()
        sys.stderr.write(f"Migrating canfar client config v{version} → v{current}\n")
        return data


def saved_configuration() -> Configuration:
    """Read the file without environment variables, so that a save does not add them."""
    source = _CheckedYamlConfigSettingsSource(Configuration, yaml_file=CONFIG_PATH)
    return Configuration.from_document(source())
