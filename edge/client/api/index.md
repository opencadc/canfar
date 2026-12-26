# Python API

Look up the classes and functions of the `canfar` package, with their arguments, results, and errors. [Common Tasks](<https://www.opencadc.org/canfar/edge/client/examples/index.md>) has complete examples.

| Class or module | Use it to |
| --- | --- |
| [`canfar.sessions.Session`](<https://www.opencadc.org/canfar/edge/client/session/index.md>) | Launch, find, open, renew, and delete Sessions, and read their events, their logs, and the load of the platform |
| [`canfar.sessions.AsyncSession`](<https://www.opencadc.org/canfar/edge/client/async_session/index.md>) | Do the same with `await`, and send many requests at the same time |
| [`canfar.helpers.distributed`](<https://www.opencadc.org/canfar/edge/client/helpers/index.md>) | Share a list of work between the replicas of a Session |
| [`canfar.images.Images`](<https://www.opencadc.org/canfar/edge/client/images/index.md>) | List Container Images, or read the details of one |
| [`canfar.context.Context`](<https://www.opencadc.org/canfar/edge/client/context/index.md>) | Read the limits of a Session that a Server reports |
| [`canfar.overview.Overview`](<https://www.opencadc.org/canfar/edge/client/overview/index.md>) | Check whether a Server is available |
| [`canfar.client.HTTPClient`](<https://www.opencadc.org/canfar/edge/client/client/index.md>) | Send your own requests to a Server, with or without async |
| [`canfar.authentication`](<https://www.opencadc.org/canfar/edge/client/authentication/index.md>) | Log in and manage saved logins |
| [`canfar.server`](<https://www.opencadc.org/canfar/edge/client/server/index.md>) | List the Servers of a login and select one |
| [`canfar.storage`](<https://www.opencadc.org/canfar/edge/client/storage/index.md>) | List Storage Identifiers and open them as fsspec file systems |
| [`canfar.exceptions`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md>) | Find the cause of an error, and what to do |
