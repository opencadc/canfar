# Container Images API

`Images` lists the Container Images that a Server offers for a launch, by name or with their kinds and digests. The list holds only public images that have a label for a kind of Session.

A private image is not in the list, and you can still [launch it](<https://www.opencadc.org/canfar/edge/platform/containers/registry/index.md#private>).

[`fetch`](<https://www.opencadc.org/canfar/edge/client/images/index.md#canfar.images.Images.fetch> "            fetch") returns names such as `images.canfar.net/skaha/astroml:latest`. [`details`](<https://www.opencadc.org/canfar/edge/client/images/index.md#canfar.images.Images.details> "            details") returns an [`Image`](<https://www.opencadc.org/canfar/edge/client/models/containers/index.md#canfar.models.containers.Image> "            canfar.models.containers.Image") with `id`, `types`, and `digest` for each name. `Images` takes the credentials and settings of [`HTTPClient`](<https://www.opencadc.org/canfar/edge/client/client/index.md>).

A tag such as `latest` can move to a new build. To record the build that you use, save its digest when you launch. A Session does not report the digest later. By default, a launch pulls the newest build, but the Server reads the registry only every 30 minutes. If somebody pushed the tag since then, the digest is that of the build before.

```python
from canfar.images import Images

with Images() as images:
    digests = {image.id: image.digest for image in images.details()}
print(digests["images.canfar.net/skaha/astroml:latest"])
```

## canfar.images.Images

```python
Images(
    *,
    transport: BaseTransport | AsyncBaseTransport | None = None,
    **values: Any,
)
```

Bases: `HTTPClient`

List the Container Images that a Science Platform Server can launch.

Both methods can also raise [login errors](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#login-errors> "Login errors").

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `transport` | `BaseTransport \| AsyncBaseTransport \| None` | Your own `httpx2` transport for all requests, such as an `httpx2.MockTransport` in a test, or one connection pool for several clients. The client never closes it. It works with tokens only, and no environment variable can set it. | `None` |
| `**values` | `Any` | The fields in the table below. | `{}` |

Raises:

| Type | Description |
| --- | --- |
| `pydantic.ValidationError` | A value is out of range, `token` or `certificate` comes without `url`, `certificate` is not a certificate, or a value in your configuration file is wrong. |
| `FileNotFoundError` | The `certificate` file does not exist. |
| `PermissionError` | You may not read `certificate`, or your configuration file. |
| `canfar.config.migration.ConfigResetRequiredError` | Your configuration file is damaged, or comes from another version of CANFAR. |
| `pydantic_settings.SettingsError` | The `CANFAR_*` variable for a group of settings is not JSON. |
| `ValueError` | The client would use an X.509 certificate, which does not work with `transport`. Pass a `token` instead. |

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `token` | `SecretStr \| None` | Bearer token to use instead of a saved Authentication Record. It needs `url`. If you also set `certificate`, the client uses the token. An empty text counts as no token, so the client uses the saved record. | `None` |
| `certificate` | `Path \| None` | PEM file with an X.509 certificate and its key, to use instead of a saved Authentication Record. It needs `url`. | `None` |
| `url` | `AnyHttpUrl \| None` | Address of the Server with its API version, such as `https://ws-uv.canfar.net/skaha/v1`. `None` uses the active Server. | `None` |
| `authentication_idp` | `str \| None` | Identity Provider whose saved Authentication Record this client uses, such as `cadc`. `None` uses the active one. If it has no record, the client sends no credential, and the Server refuses most requests with HTTP status 401. | `None` |
| `timeout` | `int` | Seconds that a request waits while the Server connects, takes data or sends data. The whole request can take longer. An async request waits for a free connection without a limit. Limits: \> 0, ≤ 300. | `30` |
| `concurrency` | `int` | Largest number of connections that `asynclient` opens at the same time. `client` ignores it, and so does your own `transport`. Limits: ≥ 1, ≤ 128. | `32` |
| `raise_http_errors` | `bool` | Raise `httpx2.HTTPStatusError` for a 4xx or 5xx reply. With `False`, `Session.create()` returns the text of such a reply as an ID, and `Session.destroy()` reports `True`. Turn it off only to read replies from `client` or `asynclient` yourself. | `True` |
| `config` | `Configuration` | Saved Authentication Records, Servers and selections. The default reads your configuration file. | `Configuration()` |

Methods:

| Name | Description |
| --- | --- |
| `fetch` | List the names of the images. |
| `details` | List the images with their kinds and digests. |

### fetch

```python
fetch(kind: str | None = None) -> list[str]
```

List the names of the images.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `kind` | `str \| None` | Keep only images for this [kind](<https://www.opencadc.org/canfar/edge/client/models/types/index.md#canfar.models.types.Kind> "            canfar.models.types.Kind            module-attribute   ") of Session. `None` keeps them all. | `None` |

Returns:

| Type | Description |
| --- | --- |
| `list[str]` | Names with their host and tag, as `Session.create` takes them. |

Raises:

| Type | Description |
| --- | --- |
| `httpx2.HTTPError` | The request failed, or the Server refused it. |
| `json.JSONDecodeError` | The reply is not JSON. |

Examples:

```pycon
>>> from canfar.images import Images
>>> with Images() as images:
...     print(images.fetch(kind="headless"))
['images.canfar.net/skaha/astroml:latest']
```

### details

```python
details() -> list[Image]
```

List the images with their kinds and digests.

Returns:

| Type | Description |
| --- | --- |
| `list[Image]` | One [`Image`](<https://www.opencadc.org/canfar/edge/client/models/containers/index.md#canfar.models.containers.Image> "            canfar.models.containers.Image") for each name. |

Raises:

| Type | Description |
| --- | --- |
| `httpx2.HTTPError` | The request failed, or the Server refused it. |
| `json.JSONDecodeError` | The reply is not JSON. |
| `pydantic.ValidationError` | The Server sent an image without its name or digest. |

Examples:

```pycon
>>> from canfar.images import Images
>>> with Images() as images:
...     for image in images.details():
...         print(image.id, image.types)
images.canfar.net/skaha/astroml:latest ['headless', 'notebook']
```
