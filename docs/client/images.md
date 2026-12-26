<div id="images-api"></div>

# Container Images API

`Images` lists the Container Images that a Server offers for a launch, by name or with their kinds and digests.
The list holds only public images that have a label for a kind of Session.

A private image is not in the list, and you can still [launch it](../platform/containers/registry.md#private).

<span id="image-identifiers"></span>
<span id="getting-image-information"></span>
<span id="parsed-image-details"></span>

[`fetch`][canfar.images.Images.fetch] returns names such as `images.canfar.net/skaha/astroml:latest`.
[`details`][canfar.images.Images.details] returns an [`Image`][canfar.models.containers.Image] with `id`,
`types`, and `digest` for each name. `Images` takes the credentials and settings of [`HTTPClient`](client.md).

A tag such as `latest` can move to a new build. To record the build that you use, save its digest when you launch. A
Session does not report the digest later. By default, a launch pulls the newest build, but the Server reads the
registry only every 30 minutes. If somebody pushed the tag since then, the digest is that of the build before.

```python
from canfar.images import Images

with Images() as images:
    digests = {image.id: image.digest for image in images.details()}
print(digests["images.canfar.net/skaha/astroml:latest"])
```

<span id="api-reference"></span>

::: canfar.images.Images
