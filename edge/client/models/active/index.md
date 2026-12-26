# Selection Model

The Authentication Record and the Server that are active.

## canfar.models.active.ActiveConfig

Bases: `BaseModel`

The Authentication Record and the Server that new clients use.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `authentication` | `str` | Identity Provider of the active Authentication Record, such as `cadc`. | *required* |
| `server` | `str \| None` | Server Name of the active Server. `None` when none is active. | `None` |
| `servers` | `dict[str, str]` | Server Name that you used last, for each Identity Provider. | `dict()` |
