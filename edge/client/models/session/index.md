# Session Models

What you send to launch or list Sessions, and what comes back.

## canfar.models.session.CreateRequest

Bases: `BaseModel`

The arguments of `create`, checked before the client sends anything.

[`Session.create`](<https://www.opencadc.org/canfar/edge/client/session/index.md#canfar.sessions.Session.create> "            create") takes one instead of its other arguments. The field for its argument `gpu` is `gpus`.

Raises:

| Type | Description |
| --- | --- |
| `pydantic.ValidationError` | A value is out of range, or not allowed for this `kind`. |

Examples:

```pycon
>>> from canfar.models.session import CreateRequest
>>> launch = CreateRequest(
...     name="explore-m31", image="skaha/astroml:latest", kind="notebook"
... )
>>> launch.image
'images.canfar.net/skaha/astroml:latest'
```

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `name` | `str` | Name of the Session, made of letters, digits and hyphens. The Server stores it in lower case. | *required* |
| `private` | `bool` | Send your credential for the Container Registry of `image`, which must then name its host. | `False` |
| `image` | `str` | Container Image. Without a host it comes from `images.canfar.net`, and without a tag it is `latest`. | *required* |
| `cores` | `int \| None` | CPU cores to reserve. Limits: ≥ 1, ≤ 256. | `None` |
| `ram` | `int \| None` | Memory to reserve in GB. Limits: ≥ 1, ≤ 512. | `None` |
| `kind` | `Kind` | Kind of Session. | *required* |
| `gpus` | `int \| None` | GPUs to reserve. Limits: ≥ 1, ≤ 28. | `None` |
| `cmd` | `str \| None` | Command that a `headless` Session runs. | `None` |
| `args` | `str \| None` | Arguments for `cmd`, as one string. | `None` |
| `env` | `dict[str, Any] \| None` | Environment variables for a `headless` Session. | `None` |
| `replicas` | `int` | Number of Sessions to create. `desktop` and `firefly` allow only one. Limits: ≥ 1, ≤ 256. | `1` |

### registry\_host

```python
registry_host: str
```

Container Registry of `image`, as `host` or `host:port`.

## canfar.models.session.FetchRequest

Bases: `BaseModel`

A filter for the list of Sessions.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `kind` | `Kind \| None` | Keep only this kind of Session. | `None` |
| `status` | `Status \| None` | Keep only Sessions with this status. | `None` |

## canfar.models.session.FetchResponse

Bases: `BaseModel`

The details of one Session.

[`Session.fetch`](<https://www.opencadc.org/canfar/edge/client/session/index.md#canfar.sessions.Session.fetch> "            fetch") and [`Session.info`](<https://www.opencadc.org/canfar/edge/client/session/index.md#canfar.sessions.Session.info> "            info") return dictionaries with these keys. All values are text, except `supplementalGroups` and `isFixedResources`. The Server can leave out keys, or send others. This model fills the gaps, turns times into `datetime`, and keeps the other keys.

Examples:

```pycon
>>> from canfar.models.session import FetchResponse
>>> record = {
...     "id": "ikvp1jtp",
...     "userid": "astronomer",
...     "runAsUID": "10024",
...     "runAsGID": "10024",
...     "supplementalGroups": [34241],
...     "image": "images.canfar.net/skaha/astroml:latest",
...     "type": "headless",
...     "status": "Running",
...     "name": "fit-m31",
...     "startTime": "2026-12-21T17:04:31Z",
...     "expiryTime": "2027-01-04T17:04:31Z",
...     "connectURL": "",
...     "requestedRAM": "8.59",
...     "requestedCPUCores": "2",
...     "requestedGPUCores": "0",
...     "ramInUse": "0.42",
...     "cpuCoresInUse": "0.125",
...     "isFixedResources": True,
... }
>>> session = FetchResponse.model_validate(record)
>>> print(session.expiryTime - session.startTime)
14 days, 0:00:00
```

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `id` | `str` | Session ID. | `'Unknown'` |
| `userid` | `str \| None` | Name of the user who launched it. | `None` |
| `runAsUID` | `str \| None` | Numeric ID of that user. | `None` |
| `runAsGID` | `str \| None` | Numeric ID of the main group. | `None` |
| `supplementalGroups` | `list[int]` | Numeric IDs of the other groups. | `list()` |
| `appid` | `str \| None` | ID of the program, if it runs inside a desktop. | `None` |
| `image` | `str \| None` | Container Image that it runs. | `None` |
| `type` | `Kind` | Kind. An unknown one is `headless`. | `'headless'` |
| `status` | `str` | State of the Session. `Unknown` when it is missing. | `'Unknown'` |
| `name` | `str` | Name of the Session, in lower case. | `'Unknown'` |
| `startTime` | `datetime \| None` | When it started, in UTC. | `None` |
| `expiryTime` | `datetime \| None` | When the Server will stop it, in UTC. | `None` |
| `connectURL` | `str \| None` | Address to open in a browser. | `None` |
| `requestedRAM` | `str \| None` | Reserved memory in GB of `10**9` bytes, so `ram=8` becomes `8.59`. | `None` |
| `requestedCPUCores` | `str \| None` | Reserved CPU cores. | `None` |
| `requestedGPUCores` | `str \| None` | Reserved GPUs. | `None` |
| `ramInUse` | `str \| None` | Memory in use, in GB of `10**9` bytes. | `None` |
| `gpuRAMInUse` | `str \| None` | GPU memory in use. | `None` |
| `cpuCoresInUse` | `str \| None` | CPU cores in use. | `None` |
| `gpuUtilization` | `str \| None` | GPU load. | `None` |
| `isFixedResources` | `bool` | `True` when the Session has reserved memory, `False` when it is flexible. | `True` |
| `anomalies` | `list[str]` | Notes on values that were missing or unreadable. | `list()` |
