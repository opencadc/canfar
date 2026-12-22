---
title: Overview API
---

# Overview API

`Overview` checks whether a Science Platform Server reports itself as
available. It inherits `HTTPClient` and uses the selected or explicitly supplied
credentials.

```python
from canfar.overview import Overview

with Overview() as overview:
    if overview.availability():
        print("Science Platform Server is available")
```

`availability()` reads the availability document of the Virtual Observatory
Support Interfaces (VOSI). It returns `True` only when the document says that the
Server is available. A reply that is empty or does not say returns `False` and is
logged. A failed request, and a reply that is not valid XML, raise an error.

::: canfar.overview.Overview
