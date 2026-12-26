# Server API

Use `canfar.server` to find the Science Platform Servers of your Identity Provider, and to select the one that new clients use.

[Select a Server](<https://www.opencadc.org/canfar/edge/cli/authentication-contexts/index.md#select-a-server>) explains when you need that. The errors are on the page [Exceptions](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#errors-when-you-log-in-or-select-a-server>).

Find Science Platform Servers, and choose the one that new clients use.

A Server belongs to one Identity Provider. It has a Server Name, such as `canfar`, and an IVOA URI, such as `ivo://cadc.nrc.ca/skaha`. The URI is its name in the registry of the International Virtual Observatory Alliance (IVOA). For everyday use, [`list_servers`](<https://www.opencadc.org/canfar/edge/client/server/index.md#canfar.server.list_servers> "            canfar.server.list_servers") and [`use`](<https://www.opencadc.org/canfar/edge/client/server/index.md#canfar.server.use> "            canfar.server.use") are enough.

[`discover`](<https://www.opencadc.org/canfar/edge/client/server/index.md#canfar.server.discover> "            canfar.server.discover"), [`activate`](<https://www.opencadc.org/canfar/edge/client/server/index.md#canfar.server.activate> "            canfar.server.activate") and [`use`](<https://www.opencadc.org/canfar/edge/client/server/index.md#canfar.server.use> "            canfar.server.use") start an event loop, and so does `list_servers` when no Server is saved. That fails where one runs already, as in a notebook. There, use `await asyncio.to_thread(server.use, "canfar")`.

Functions:

| Name | Description |
| --- | --- |
| `discover` | Look for the Servers of an Identity Provider, and add them to the saved ones. |
| `enrich` | Ask one Server for its version and its ways to log in. |
| `activate` | Make an Identity Provider and one of its Servers active, and save that. |
| `activate_authentication` | Make an Authentication Record and its last used Server active. |
| `list_servers` | List the saved Servers of the active Identity Provider. |
| `use` | Make one Server of the active Identity Provider the active one. |

## canfar.server.ServerActivation

Bases: `BaseModel`

The Server that [`activate`](<https://www.opencadc.org/canfar/edge/client/server/index.md#canfar.server.activate> "            canfar.server.activate") chose, and why.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `server` | `Server` | The Server that is active now. | *required* |
| `reason` | `Literal['active', 'remembered', 'single', 'selected']` | Why this Server is active. `active` means that it was active before, and `remembered` that you used it last with this Identity Provider. `single` means that there is no other one, and `selected` that you named it. | *required* |

## canfar.server.discover

```python
discover(
    idp: str,
    *,
    config: Configuration | None = None,
    dev: bool = False,
    timeout: int = 2,
    save: bool = True,
    on_probe: Callable[[ServerProbe], None] | None = None,
) -> list[Server]
```

Look for the Servers of an Identity Provider, and add them to the saved ones.

The registry of the Identity Provider lists the Servers. This asks each of them for its version, its ways to log in and its Session limits. It updates saved Servers, and never removes one.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `idp` | `str` | Identity Provider, `"cadc"` or `"srcnet"`. | *required* |
| `config` | `Configuration \| None` | Configuration to change. `None` reads your configuration file. | `None` |
| `dev` | `bool` | Look for development Servers too. | `False` |
| `timeout` | `int` | Seconds that each request may wait for a registry or Server. | `2` |
| `save` | `bool` | Write the configuration file afterwards. | `True` |
| `on_probe` | `Callable[[ServerProbe], None] \| None` | Function to call with a [`ServerProbe`](<https://www.opencadc.org/canfar/edge/client/models/registry/index.md#canfar.models.registry.ServerProbe> "            canfar.models.registry.ServerProbe") when the registry lists a Server, and again when the answer of the Server is known. | `None` |

Returns:

| Type | Description |
| --- | --- |
| `list[Server]` | The new and updated Servers, sorted by name. |

Raises:

| Type | Description |
| --- | --- |
| `canfar.server.ServerDiscoveryError` | No registry answered, or none of the Servers did. |
| `KeyError` | `idp` is not a known Identity Provider. |
| `pydantic.ValidationError` | A `CANFAR_*` variable has an invalid value. |
| `FileNotFoundError` | `CANFAR_CERTIFICATE` names a file that does not exist, and one of the Servers is at `CANFAR_URL`. |

Examples:

```pycon
>>> from canfar import server
>>> [found.name for found in server.discover("cadc")]
['canfar']
```

## canfar.server.enrich

```python
enrich(
    server: Server,
    *,
    config: Configuration | None = None,
    authentication_idp: str | None = None,
    token: str | None = None,
    certificate: Path | None = None,
    strict: bool = True,
    timeout: int = 2,
    storage_resource: RegistryResource | _Unset | None = _Unset.UNSET,
) -> Server
```

Ask one Server for its version and its ways to log in.

This saves nothing. [`use`](<https://www.opencadc.org/canfar/edge/client/server/index.md#canfar.server.use> "            canfar.server.use") and [`activate`](<https://www.opencadc.org/canfar/edge/client/server/index.md#canfar.server.activate> "            canfar.server.activate") call it for you.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `server` | `Server` | The Server to ask. It needs a `url`. | *required* |
| `config` | `Configuration \| None` | Saved Authentication Records for the request. `None` reads your configuration file. | `None` |
| `authentication_idp` | `str \| None` | Identity Provider whose record the request uses. `None` uses the one of the Server, or else the active one. | `None` |
| `token` | `str \| None` | Bearer token to use instead of a saved record. | `None` |
| `certificate` | `Path \| None` | PEM file to use instead of a saved record. | `None` |
| `strict` | `bool` | `False` raises no error when the Server does not answer as expected. The result then keeps what `server` already holds. | `True` |
| `timeout` | `int` | Seconds that each request may wait for the Server. | `2` |
| `storage_resource` | `RegistryResource \| _Unset \| None` | Registry record of the Server's VOSpace Service, to check and add as well. Without it, `storage` stays as it is. | `_Unset.UNSET` |

Returns:

| Type | Description |
| --- | --- |
| `Server` | A copy of `server` with `version` and `auths` filled in. |

Raises:

| Type | Description |
| --- | --- |
| `canfar.server.ServerFetchError` | `server` has no `url`. Or `strict` is `True`, and the Server does not answer as expected. |

## canfar.server.activate

```python
activate(
    idp: str,
    selector: str | None = None,
    *,
    config: Configuration | None = None,
    dev: bool = False,
    timeout: int = 2,
) -> ServerActivation
```

Make an Identity Provider and one of its Servers active, and save that.

Without `selector`, this takes the active Server if it belongs to `idp`, or else the one that you last used with `idp`, or else the only one.

This asks the Server for its version and limits before it saves anything. It does not ask when it keeps the active Server because `selector` is `None`.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `idp` | `str` | Identity Provider, `"cadc"` or `"srcnet"`. | *required* |
| `selector` | `str \| None` | Server Name or IVOA URI. `None` chooses as described above. | `None` |
| `config` | `Configuration \| None` | Configuration to change and save. `None` reads your configuration file. | `None` |
| `dev` | `bool` | Look for development Servers too. | `False` |
| `timeout` | `int` | Seconds that each request may wait for the Server. | `2` |

Returns:

| Type | Description |
| --- | --- |
| `ServerActivation` | The Server that is active now, and the reason for this choice. |

Raises:

| Type | Description |
| --- | --- |
| `canfar.server.ServerSelectionRequiredError` | `selector` is `None`, and there are several Servers. `servers` lists them. |
| `canfar.server.ServerSelectorError` | No Server matches `selector`, even after a new discovery. |
| `canfar.server.ServerDiscoveryError` | No Server matches, and the discovery failed. |
| `canfar.server.ServerFetchError` | The Server did not answer as expected. The selection stays as it was. |
| `KeyError` | `idp` is not a known Identity Provider. |
| `pydantic.ValidationError` | There is no Authentication Record for `idp`. |

Examples:

```pycon
>>> from canfar import server
>>> activation = server.activate("cadc")
>>> print(activation.server.name, activation.reason)
canfar active
```

## canfar.server.activate\_authentication

```python
activate_authentication(
    idp: str, *, config: Configuration | None = None
) -> None
```

Make an Authentication Record and its last used Server active.

[`canfar.authentication.use`](<https://www.opencadc.org/canfar/edge/client/authentication/index.md#canfar.authentication.use> "            canfar.authentication.use") does the same, but raises an `AuthenticationError` that tells what to do.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `idp` | `str` | Identity Provider, `"cadc"` or `"srcnet"`. | *required* |
| `config` | `Configuration \| None` | Configuration to change and save. `None` reads your configuration file. | `None` |

Raises:

| Type | Description |
| --- | --- |
| `KeyError` | There is no Authentication Record for `idp`. |

## canfar.server.list\_servers

```python
list_servers(
    *, discover_if_empty: bool = True, dev: bool = False, timeout: int = 2
) -> list[Server]
```

List the saved Servers of the active Identity Provider.

This does not contact them. Use [`discover`](<https://www.opencadc.org/canfar/edge/client/server/index.md#canfar.server.discover> "            canfar.server.discover") to look for new ones.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `discover_if_empty` | `bool` | Discover and save Servers when none are saved. | `True` |
| `dev` | `bool` | Look for development Servers too. | `False` |
| `timeout` | `int` | Seconds that each request may wait for the Server. | `2` |

Returns:

| Type | Description |
| --- | --- |
| `list[Server]` | One [`Server`](<https://www.opencadc.org/canfar/edge/client/models/http/index.md#canfar.models.http.Server> "            canfar.models.http.Server") for each, or an empty list. |

Raises:

| Type | Description |
| --- | --- |
| `canfar.server.ServerDiscoveryError` | No Servers are saved, and the discovery failed or found none. |

Examples:

```pycon
>>> from canfar import server
>>> [known.name for known in server.list_servers()]
['canfar']
```

## canfar.server.use

```python
use(selector: str, *, dev: bool = False, timeout: int = 2) -> None
```

Make one Server of the active Identity Provider the active one.

This asks the Server for its version and limits, and saves them. If no saved Server matches, it runs one discovery first. When it raises an error, the selection stays as it was.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `selector` | `str` | Server Name, such as `"canfar"`, or IVOA URI. | *required* |
| `dev` | `bool` | Look for development Servers too. | `False` |
| `timeout` | `int` | Seconds that each request may wait for the Server. | `2` |

Raises:

| Type | Description |
| --- | --- |
| `canfar.server.ServerSelectorError` | No Server matches `selector`. |
| `canfar.server.ServerDiscoveryError` | No saved Server matches, and the discovery failed. |
| `canfar.server.ServerFetchError` | The Server did not answer as expected. |

Examples:

```pycon
>>> from canfar import server
>>> server.use("canfar")
```
