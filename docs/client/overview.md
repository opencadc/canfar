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

After v1.6.0, `Overview` uses the `transport` that you pass, so you can
[test it without a Server](client.md#test-without-a-server). Up to v1.6.0, it replaces your transport and sends
real requests.

::: canfar.overview.Overview
