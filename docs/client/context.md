# Context API

`Context` reads what a Server offers to Sessions: cores, memory, GPUs, and the number of interactive Sessions.
Use it to choose `cores`, `ram`, and `gpu` for `Session.create()`.

A fixed amount must be one of the `options` in the reply, or the Server refuses the launch.

<span id="canfar.models.http.ServerResources"></span>
<span id="canfar.models.http.ServerResources.from_context"></span>

## Read the limits as ranges

[`ServerResources.from_context()`][canfar.models.http.ServerResources.from_context] turns the reply into ranges.
The discovery of Servers does the same, and saves the result as the `resources` of each Server:

```python
from canfar.context import Context
from canfar.models.http import ServerResources

with Context() as context:
    reply = context.resources()
limits = ServerResources.from_context(reply)
print(limits.flexible.cores)
print(limits.fixed.ram)
print(reply["memoryGB"]["options"][:5])
```

A Server with the default limits prints:

```text
1-8
1-192
[1, 2, 4, 6, 8]
```

`flexible.cores` runs from the guaranteed share to the limit of a flexible Session. `fixed.ram` runs from the
smallest to the largest option in GB, and the Server can refuse an amount between them. In this example, 3 GB is
not an option.

A limit that the Server does not advertise is `None`. `from_context()` raises `ValueError` when the reply holds
no limit that it recognizes, as from older platform versions.

::: canfar.context.Context
