---
icon: material/language-python
---

# Python API

Look up the classes and functions of the `canfar` package, with their arguments, results, and errors.
[Common Tasks](../examples.md) has complete examples.

| Class or module | Use it to |
| --- | --- |
| [`canfar.sessions.Session`](../session.md) | Launch, find, open, renew, and delete Sessions, and read their events, their logs, and the load of the platform |
| [`canfar.sessions.AsyncSession`](../async_session.md) | Do the same with `await`, and send many requests at the same time |
| [`canfar.helpers.distributed`](../helpers.md) | Share a list of work between the replicas of a Session |
| [`canfar.images.Images`](../images.md) | List Container Images, or read the details of one |
| [`canfar.context.Context`](../context.md) | Read the limits of a Session that a Server reports |
| [`canfar.overview.Overview`](../overview.md) | Check whether a Server is available |
| [`canfar.client.HTTPClient`](../client.md) | Send your own requests to a Server, with or without async |
| [`canfar.authentication`](../authentication.md) | Log in and manage saved logins |
| [`canfar.server`](../server.md) | List the Servers of a login and select one |
| [`canfar.storage`](../storage.md) | List Storage Identifiers and open them as fsspec file systems |
| [`canfar.exceptions`](../exceptions.md) | Find the cause of an error, and what to do |
