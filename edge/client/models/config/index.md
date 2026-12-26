# Configuration Models

These models describe every key of your configuration file, and `ConfigurationEditor` changes and saves it. [Change a setting](<https://www.opencadc.org/canfar/edge/client/configuration/index.md#edit>) shows how, and [Keys](<https://www.opencadc.org/canfar/edge/client/configuration/index.md#keys>) explains each key.

The configuration file, `~/.canfar/config.yaml`.

## canfar.models.config.ConsoleConfig

Bases: `BaseModel`

How the command line prints. Other settings in this section have no effect.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `width` | `int` | Width of the output in characters. Limits: ≥ 1. | `120` |
| `banner` | `bool` | Name the active Server above the output. | `True` |

## canfar.models.config.Configuration

Bases: `BaseSettings`

Saved Authentication Records, Servers and settings.

`Configuration()` reads the configuration file, and uses the defaults of a new installation for what is missing. An environment variable replaces a value of the file. For example, `CANFAR_CONSOLE__WIDTH` replaces `console.width`. An argument wins over both, and a dictionary merges with the one in the file.

To save a change, call `save()` of `editor`.

Raises:

| Type | Description |
| --- | --- |
| `pydantic.ValidationError` | A value is not allowed, or `active` names an Authentication Record or Server that does not exist. |
| `canfar.config.migration.ConfigResetRequiredError` | The file is damaged, or comes from another version of CANFAR. |
| `PermissionError` | You may not read the file. |
| `pydantic_settings.SettingsError` | The variable for a group of settings is not JSON. |

Examples:

```pycon
>>> from canfar.models.config import Configuration
>>> config = Configuration()
>>> print(config.active.authentication, config.active.server)
cadc canfar
```

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `version` | `Literal[3]` | Version of the file format. | `3` |
| `active` | `ActiveConfig` | The Authentication Record and the Server that new clients use. A new installation uses `cadc` and `canfar`. | `default_active` |
| `authentication` | `dict[str, AuthenticationCredential]` | Saved Authentication Records, by Identity Provider. A new installation expects the certificate for `cadc` in `~/.ssl/cadcproxy.pem`. | `default_authentication` |
| `servers` | `dict[str, Server]` | Saved Servers, by Server Name. A new installation has `canfar`, with the storage `arc` and `vault`. | `default_servers` |
| `registries` | `dict[RegistryHost, RegistryCredential]` | Credentials for private Container Images, by registry host. | `dict()` |
| `console` | `ConsoleConfig` | How the command line prints. | `ConsoleConfig()` |

Methods:

| Name | Description |
| --- | --- |
| `from_document` | Check a complete configuration without reading the file or environment. |
| `registry_credential` | Find the credential for private images of a Container Registry. |

### editor

```python
editor: _ConfigurationEditor
```

Editor that changes single settings and saves them.

### from\_document

```python
from_document(data: dict[str, Any]) -> Configuration
```

Check a complete configuration without reading the file or environment.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `data` | `dict[str, Any]` | The configuration, as in the file. | *required* |

Returns:

| Type | Description |
| --- | --- |
| `Configuration` | The configuration. This does not save it. |

Raises:

| Type | Description |
| --- | --- |
| `pydantic.ValidationError` | A value is not allowed. |

### registry\_credential

```python
registry_credential(host: str) -> RegistryCredential | None
```

Find the credential for private images of a Container Registry.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `host` | `str` | The registry, as `host` or `host:port`. | *required* |

Returns:

| Type | Description |
| --- | --- |
| `RegistryCredential \| None` | The saved credential for this host, or else the one in `CANFAR_REGISTRY__USERNAME` and `CANFAR_REGISTRY__SECRET`, or `None`. |

## canfar.models.config.saved\_configuration

```python
saved_configuration() -> Configuration
```

Read the file without environment variables, so that a save does not add them.

## canfar.config.editor.ConfigurationEditor

Editor that reads and changes single settings, and saves them.

You get one as `Configuration().editor`. Name a setting by its path, with dots between the parts.

Examples:

```pycon
>>> from canfar.models.config import Configuration
>>> config = Configuration()
>>> config.editor.get("console.width")
120
>>> changed = config.editor.set("console.width", 100)
>>> config.editor.save()
```

Methods:

| Name | Description |
| --- | --- |
| `get` | Read one setting. |
| `set` | Change one setting of this configuration, without saving it. |
| `update` | Change several settings together, without saving them. |
| `save` | Write this configuration to the file. |

### get

```python
get(key: str) -> Any
```

Read one setting.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `key` | `str` | Path of the setting, such as `"active.server"`. | *required* |

Returns:

| Type | Description |
| --- | --- |
| `Any` | The value, or a dictionary when `key` names a group. Asterisks replace secrets. |

Raises:

| Type | Description |
| --- | --- |
| `KeyError` | There is no such setting. |
| `ValueError` | `key` has an empty part, or a number as a part. |

### set

```python
set(key: str, value: Any) -> Configuration
```

Change one setting of this configuration, without saving it.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `key` | `str` | Path of the setting, such as `"active.server"`. | *required* |
| `value` | `Any` | The new value. | *required* |

Returns:

| Type | Description |
| --- | --- |
| `Configuration` | The same configuration, changed. |

Raises:

| Type | Description |
| --- | --- |
| `pydantic.ValidationError` | The value is not allowed here. Nothing changed. |
| `TypeError` | A part of `key` other than the last is not a group. |
| `ValueError` | `key` has an empty part, or a number as a part. |

### update

```python
update(**updates: Any) -> Configuration
```

Change several settings together, without saving them.

Use this when one change is valid only with the other, such as a new Server and its selection.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `**updates` | `Any` | New values of whole top-level settings, such as `active` and `servers`. | `{}` |

Returns:

| Type | Description |
| --- | --- |
| `Configuration` | The same configuration, changed. |

Raises:

| Type | Description |
| --- | --- |
| `pydantic.ValidationError` | A value is not allowed here. Nothing changed. |

### save

```python
save() -> None
```

Write this configuration to the file.

This also saves settings that come from environment variables.

Raises:

| Type | Description |
| --- | --- |
| `OSError` | Writing the file failed. The old file stays as it was. |
