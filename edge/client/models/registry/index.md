# Registry Models

Credentials for a Container Registry, and records of the discovery.

## canfar.models.registry.DEFAULT\_REGISTRY\_HOST

```python
DEFAULT_REGISTRY_HOST = 'images.canfar.net'
```

Container Registry of images that name none.

## canfar.models.registry.ProbeStatus

```python
ProbeStatus = Literal["pending", "connected", "timeout", "unreachable", "error"]
```

Progress of the discovery for one Server. All but `pending` are final.

## canfar.models.registry.RegistryHost

```python
RegistryHost = Annotated[str, BeforeValidator(parse_host)]
```

A Container Registry, as `host` or `host:port`. A web address works too.

## canfar.models.registry.IVOARegistry

Bases: `BaseModel`

The answer of a registry. Only the discovery uses it.

Registries of the International Virtual Observatory Alliance (IVOA) list services.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `name` | `str` | Name of the registry. | *required* |
| `content` | `str` | The answer, one service in each line. | *required* |
| `source` | `str \| None` | Web address of the registry. | `None` |
| `development` | `bool` | Whether it is a test registry. | `False` |
| `success` | `bool` | Whether it answered. | `True` |
| `error` | `str \| None` | Why it did not answer. | `None` |

## canfar.models.registry.Server

Bases: `BaseModel`

A service that an IVOA registry lists. Only the discovery uses it.

Saved Servers are [`canfar.models.http.Server`](<https://www.opencadc.org/canfar/edge/client/models/http/index.md#canfar.models.http.Server> "            canfar.models.http.Server").

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `registry` | `str` | Web address of the registry, or its name. | *required* |
| `development` | `bool` | Whether it is a test service. | `False` |
| `uri` | `str` | IVOA URI. | *required* |
| `url` | `str` | Web address. | *required* |
| `status` | `int \| None` | HTTP status, if it answered. | `None` |
| `failure` | `Literal['timeout', 'unreachable'] \| None` | Why it did not answer. | `None` |
| `name` | `str \| None` | Server Name, if it is known. | `None` |

## canfar.models.registry.ServerProbe

Bases: `BaseModel`

Progress of the discovery for one Server.

[`canfar.server.discover`](<https://www.opencadc.org/canfar/edge/client/server/index.md#canfar.server.discover> "            canfar.server.discover") passes these to `on_probe`: one when a registry lists the Server, and one when the answer is known.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `name` | `str` | Server Name. | *required* |
| `uri` | `str` | IVOA URI. | *required* |
| `url` | `str` | Web address. | *required* |
| `status` | `ProbeStatus` | `pending` until the Server answers, and then `connected`. You cannot use a Server with the status `timeout`, `unreachable` or `error`. | *required* |
| `detail` | `str \| None` | What went wrong. | `None` |

## canfar.models.registry.RegistryCredential

Bases: `BaseModel`

Name and secret for the private images of one Container Registry.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `username` | `str` | Your name in the registry. Limits: length ≥ 1, length ≤ 255. | *required* |
| `secret` | `SecretStr` | Your secret, such as the CLI secret in your Harbor profile. Limits: length ≥ 1, length ≤ 255. | *required* |

Methods:

| Name | Description |
| --- | --- |
| `header` | Encode the credential for a request. The result is not encrypted. |

### header

```python
header() -> str
```

Encode the credential for a request. The result is not encrypted.

Returns:

| Type | Description |
| --- | --- |
| `str` | Value of the `X-Skaha-Registry-Auth` header. |
