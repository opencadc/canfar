# Server Models

Science Platform Servers, their storage and their limits.

## canfar.models.http.LOCAL

```python
LOCAL = 'local'
```

Storage Identifier of the computer that runs the program.

## canfar.models.http.VOSpaceService

Bases: `BaseModel`

A storage of a Server, which `canfar.storage` can open.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `uri` | `AnyUrl` | Name in the registry of the International Virtual Observatory Alliance (IVOA), such as `ivo://cadc.nrc.ca/arc`. | *required* |
| `url` | `AnyHttpUrl` | Web address. | *required* |

## canfar.models.http.ResourceRange

Bases: `BaseModel`

The smallest and the largest amount.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `min` | `int` | Smallest value. Limits: ≥ 0. | *required* |
| `max` | `int` | Largest value. Limits: ≥ 0. | *required* |

## canfar.models.http.SessionResources

Bases: `BaseModel`

CPU and memory limits for one Session.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `cores` | `ResourceRange \| None` | CPU cores. `None` when the Server does not tell. | `None` |
| `ram` | `ResourceRange \| None` | Memory in GB. `None` when the Server does not tell. | `None` |

## canfar.models.http.ServerResources

Bases: `BaseModel`

What a Session can get on a Server.

`None` means that the Server does not tell.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `flexible` | `SessionResources` | Limits of a Session without `cores` and `ram`. `min` is the guaranteed share, and `max` is the most that it can use. | `SessionResources()` |
| `fixed` | `SessionResources` | Limits of a Session with `cores` and `ram`. `min` and `max` are the smallest and the largest amount that the Server accepts. | `SessionResources()` |
| `gpus` | `ResourceRange \| None` | GPUs that one Session can have. `min` and `max` are 0 when the Server has none. | `None` |
| `sessions` | `int \| None` | Number of interactive Sessions that you can have at the same time. `headless` Sessions do not count. Limits: ≥ 1. | `None` |

Methods:

| Name | Description |
| --- | --- |
| `from_context` | Read the limits from the reply of a Server. |

### from\_context

```python
from_context(payload: Mapping[str, Any]) -> Self
```

Read the limits from the reply of a Server.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `payload` | `Mapping[str, Any]` | What [`Context.resources`](<https://www.opencadc.org/canfar/edge/client/context/index.md#canfar.context.Context.resources> "            resources") returns. | *required* |

Returns:

| Type | Description |
| --- | --- |
| `Self` | The limits. A limit that is missing or unreadable is `None`. |

Raises:

| Type | Description |
| --- | --- |
| `ValueError` | `payload` has no limit that this client knows. |

Examples:

```pycon
>>> from canfar.models.http import ServerResources
>>> ServerResources.from_context(
...     {
...         "cores": {
...             "defaultRequest": 1,
...             "defaultLimit": 2,
...             "options": [1, 2, 4],
...         },
...         "gpus": {"options": []},
...     }
... ).fixed.cores
ResourceRange(min=1, max=4)
```

## canfar.models.http.Server

Bases: `BaseModel`

A Science Platform Server, as the configuration file saves it.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `name` | `str \| None` | Server Name, such as `canfar`. Limits: length ≥ 1, length ≤ 256. | `None` |
| `uri` | `AnyUrl \| None` | IVOA URI, such as `ivo://cadc.nrc.ca/skaha`. It stays the same when the address changes. | `None` |
| `url` | `AnyHttpUrl \| None` | Web address, without the API version. A client needs both, as in `https://ws-uv.canfar.net/skaha/v1`. | `None` |
| `version` | `str \| None` | API version, such as `v1`. Limits: length ≥ 2, length ≤ 8. | `None` |
| `auths` | `list[Annotated[str, Field(max_length=256)]] \| None` | Ways to log in that the Server accepts. | `None` |
| `idp` | `str \| None` | Identity Provider that the Server belongs to. Limits: length ≥ 1, length ≤ 64. | `None` |
| `storage` | `dict[str, VOSpaceService]` | Storage of the Server, by Storage Identifier. | `dict()` |
| `resources` | `ServerResources \| None` | What a Session can get. `None` when it is unknown. | `None` |
