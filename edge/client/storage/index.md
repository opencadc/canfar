# Storage API

Use `canfar.storage` to open a CANFAR storage in Python and to list, read, and copy its files, without the `canfar data` commands. [Remote Files in Python](<https://www.opencadc.org/canfar/edge/client/data/index.md>) shows what you can do with a storage once it is open.

Open CANFAR storage as a filesystem in Python.

Each storage has a short name, its Storage Identifier. A new installation has `arc` and `vault`. `local` is the computer that runs your program.

This module and the `canfar data` commands are in beta.

Functions:

| Name | Description |
| --- | --- |
| `identifiers` | List the names that [`filesystem`](<https://www.opencadc.org/canfar/edge/client/storage/index.md#canfar.storage.filesystem> "            canfar.storage.filesystem") can open. |
| `filesystem` | Open one storage. |

## canfar.storage.identifiers

```python
identifiers() -> list[str]
```

List the names that [`filesystem`](<https://www.opencadc.org/canfar/edge/client/storage/index.md#canfar.storage.filesystem> "            canfar.storage.filesystem") can open.

Returns:

| Type | Description |
| --- | --- |
| `list[str]` | The Storage Identifiers of all saved Servers, sorted, and then `"local"`. |

Examples:

```pycon
>>> from canfar import storage
>>> storage.identifiers()
['arc', 'vault', 'local']
```

## canfar.storage.filesystem

```python
filesystem(
    identifier: str,
    *,
    token: str | SecretStr | None = None,
    certificate: Path | str | None = None,
) -> AbstractFileSystem
```

Open one storage.

This uses the Authentication Record of the Server that owns the storage, whichever record is active. `arc` and `vault` therefore need one for `cadc`, unless you pass a credential or set `CANFAR_TOKEN` or `CANFAR_CERTIFICATE`. The first read or write contacts the storage. This call does not.

Paths start at the top of the storage. A file that your Sessions find at `/arc/home/astronomer/fit.py` is `/home/astronomer/fit.py` in `arc`.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `identifier` | `str` | Storage Identifier, such as `"arc"`, or `"local"`. | *required* |
| `token` | `str \| SecretStr \| None` | Bearer token to use instead of the saved record. If you also pass `certificate`, this uses the token. | `None` |
| `certificate` | `Path \| str \| None` | PEM file with an X.509 certificate and its key, to use instead of the saved record. | `None` |

Returns:

| Type | Description |
| --- | --- |
| `AbstractFileSystem` | A filesystem with the methods of [fsspec](<https://filesystem-spec.readthedocs.io/>), such as `ls`, `open`, `get_file` and `put_file`. Close it with `close()`, except `"local"`. |

Raises:

| Type | Description |
| --- | --- |
| `KeyError` | `identifier` is not configured. |
| `ValueError` | The Server that owns the storage has no Identity Provider. |
| `canfar.exceptions.context.AuthContextError` | The saved record or `certificate` is missing, has expired, or does not work. The message names the `canfar login` command to run, and never shows the credential. |
| `canfar.hooks.httpx.auth.AuthenticationError` | The client could not renew the saved token. |

Examples:

```pycon
>>> from canfar import storage
>>> arc = storage.filesystem("arc")
>>> arc.ls("/home/astronomer", detail=False)
['/home/astronomer/catalogue.fits']
>>> arc.close()
```
