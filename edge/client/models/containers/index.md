# Container Image Models

Container Images that a Server offers.

## canfar.models.containers.Image

Bases: `BaseModel`

A Container Image that you can launch.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `id` | `str` | Full name, such as `images.canfar.net/skaha/astroml:latest`. | *required* |
| `types` | `list[str]` | Kinds of Session that it works for. | `list()` |
| `digest` | `str` | Checksum of this version of the image. A tag can move to another version. | *required* |
