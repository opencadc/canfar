---
icon: lucide/braces
---

# Data Models

The client describes what it sends, receives, and saves with [Pydantic](https://docs.pydantic.dev/latest/) models.
Look up their fields here, with the type, the default, and the limits of each one.

| Page | What it describes |
| --- | --- |
| [Session Requests](session.md) | The arguments of a launch, the filters for the list of Sessions, and the details of a Session |
| [Kinds & States](types.md) | The words that a Server uses for the kind and the status of a Session |
| [Container Images](containers.md) | An image with its kinds and its digest |
| [Servers](http.md) | A Science Platform Server, its storage, and its limits |
| [Authentication Records](auth.md) | A saved login with its certificate or its tokens |
| [Selection](active.md) | The login and the Server that new clients use |
| [Configuration](config.md) | The configuration file, and the editor that changes it |
| [Registries](registry.md) | The credential for private images, and the progress of the Server discovery |

The methods of [`Session`](../session.md) take plain arguments and return plain lists and dictionaries, so you rarely
create a model yourself. Two are useful in your own code.
[`CreateRequest`][canfar.models.session.CreateRequest] checks a launch before you send it, and
[`FetchResponse`][canfar.models.session.FetchResponse] turns the details of a Session into typed values.
