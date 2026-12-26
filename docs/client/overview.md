---
title: Overview API
---

# Overview API

`Overview` asks a Server whether it reports itself as available. Use it to check a Server before you send other
requests.

`availability()` reads the availability document of the Virtual Observatory Support Interfaces (VOSI). When the
reply is empty or does not say, it returns `False` and logs a message. `Overview` takes the credentials and
settings of [`HTTPClient`](client.md).

This script stops when the Server is down:

```python
import sys

from canfar.overview import Overview

with Overview() as overview:
    if not overview.availability():
        sys.exit("The Server is not available.")
```

If the Server does not answer at all, `availability()` raises an `httpx2.HTTPError`, which also ends the script.

[Up to v1.6.0](updates.md#after-v160), `Overview` ignores the `transport` that you pass and sends real requests.

::: canfar.overview.Overview
