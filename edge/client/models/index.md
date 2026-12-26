# Data Models

The client describes what it sends, receives, and saves with [Pydantic](<https://docs.pydantic.dev/latest/>) models. Look up their fields here, with the type, the default, and the limits of each one.

| Page | What it describes |
| --- | --- |
| [Session Requests](<https://www.opencadc.org/canfar/edge/client/models/session/index.md>) | The arguments of a launch, the filters for the list of Sessions, and the details of a Session |
| [Kinds & States](<https://www.opencadc.org/canfar/edge/client/models/types/index.md>) | The words that a Server uses for the kind and the status of a Session |
| [Container Images](<https://www.opencadc.org/canfar/edge/client/models/containers/index.md>) | An image with its kinds and its digest |
| [Servers](<https://www.opencadc.org/canfar/edge/client/models/http/index.md>) | A Science Platform Server, its storage, and its limits |
| [Authentication Records](<https://www.opencadc.org/canfar/edge/client/models/auth/index.md>) | A saved login with its certificate or its tokens |
| [Selection](<https://www.opencadc.org/canfar/edge/client/models/active/index.md>) | The login and the Server that new clients use |
| [Configuration](<https://www.opencadc.org/canfar/edge/client/models/config/index.md>) | The configuration file, and the editor that changes it |
| [Registries](<https://www.opencadc.org/canfar/edge/client/models/registry/index.md>) | The credential for private images, and the progress of the Server discovery |

The methods of [`Session`](<https://www.opencadc.org/canfar/edge/client/session/index.md>) take plain arguments and return plain lists and dictionaries, so you rarely create a model yourself. Two are useful in your own code. [`CreateRequest`](<https://www.opencadc.org/canfar/edge/client/models/session/index.md#canfar.models.session.CreateRequest> "            canfar.models.session.CreateRequest") checks a launch before you send it, and [`FetchResponse`](<https://www.opencadc.org/canfar/edge/client/models/session/index.md#canfar.models.session.FetchResponse> "            canfar.models.session.FetchResponse") turns the details of a Session into typed values.
