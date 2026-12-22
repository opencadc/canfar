# Exceptions

This page lists the errors that you can get from the Python client, what they mean, and
what to do about them. `canfar` commands show the same problems as text.

## Login errors

When you log in, CANFAR saves an Authentication Record. A client reads it for its first
request, or when you first use its [`client`][canfar.client.HTTPClient.client] or
[`asynclient`][canfar.client.HTTPClient.asynclient]. When it cannot use the record, it
sends nothing and raises one of these errors:

| Error | What it means | What to do |
| --- | --- | --- |
| [`AuthRequiredError`][canfar.exceptions.context.AuthRequiredError] | The saved certificate does not exist, as on a new installation. Or the client can no longer renew the saved token. | Log in. |
| [`AuthExpiredError`][canfar.exceptions.context.AuthExpiredError] | The saved certificate has expired. | Log in again. |
| [`AuthContextError`][canfar.exceptions.context.AuthContextError] | The certificate file is damaged, or you may not read it. | Log in again, or correct the file. |
| [`canfar.hooks.httpx.auth.AuthenticationError`][] | The client could not renew the saved token, for example because the Identity Provider did not answer. | Try again later. |
| [`ServerSelectorError`][canfar.server.ServerSelectorError] | No Server is selected. | Select one with [`canfar.server.use`][]. |

To log in, run `canfar login cadc` or `canfar login srcnet` in a terminal, or call
[`canfar.authentication.login`][]. The errors carry the name of the Identity Provider:

```python
from canfar.exceptions.context import AuthContextError, AuthExpiredError
from canfar.sessions import Session

try:
    with Session() as session:
        print(session.fetch())
except (AuthContextError, AuthExpiredError) as error:
    print(error)
    print(f"Run: canfar login {error.idp}")
```

::: canfar.exceptions.context
    options:
      heading_level: 3
      inherited_members: false
      merge_init_into_class: false
      show_bases: false
      show_root_heading: false
      show_root_members_full_path: true

::: canfar.hooks.httpx.auth.AuthenticationError
    options:
      heading_level: 3
      show_bases: false

## Request errors

When the Server refuses a request, or the network fails, you get an error of `httpx2`,
the library that sends the requests. All of them are subclasses of `httpx2.HTTPError`:

| Error | What it means |
| --- | --- |
| `httpx2.HTTPStatusError` | The Server refused the request. `error.response.status_code` holds the status, and `error.response.text` the reason. |
| `httpx2.TimeoutException` | The Server did not answer within `timeout` seconds. The request may have worked all the same. After a launch, look for the name of the Session with [`fetch`][canfar.sessions.Session.fetch]. |
| `httpx2.TransportError` | The connection failed. A `TimeoutException` is one of these too. |

These are the usual statuses:

| Status | What it means |
| --- | --- |
| 400 | The Server does not offer what you ask for, such as this image or this much memory. Or you have too many Sessions. |
| 401 | It does not accept your token or certificate, or got none. |
| 403 | Your account may not use it. |
| 404 | It does not know this Session, or has deleted it. Only `logs` returns an empty text instead, and `destroy` reports `True`. |
| 500 and above | It has a problem itself. Try again later. |

A reply that is not JSON, such as the maintenance page of a proxy, raises
`json.JSONDecodeError`, which is a `ValueError`. `create`, `logs`, `events`, `destroy`
and `renew` do not read JSON, so they cannot notice such a page when it comes with a
status of success.

Methods of `Session` and `AsyncSession` that take `errors` do not raise an
`httpx2.HTTPError` for a single Session or replica. They leave it out, or raise a
[`SessionRequestError`][canfar.exceptions.session.SessionRequestError] that holds the
errors. With the default, a token that the Server does not accept therefore looks like an
empty result: `create` returns `[]`. Of these methods, only `destroy_with` raises an
`httpx2.HTTPError` itself, when it cannot list your Sessions.

::: canfar.exceptions.session
    options:
      heading_level: 3
      merge_init_into_class: false
      show_root_heading: false
      show_root_members_full_path: true

## Errors when you log in or select a Server

::: canfar.authentication.AuthenticationError
    options:
      heading_level: 3
      merge_init_into_class: false

::: canfar.server.ServerSelectorError
    options:
      heading_level: 3
      merge_init_into_class: false

::: canfar.server.ServerSelectionRequiredError
    options:
      heading_level: 3
      merge_init_into_class: false

::: canfar.server.ServerDiscoveryError
    options:
      heading_level: 3
      merge_init_into_class: false

::: canfar.server.ServerFetchError
    options:
      heading_level: 3
      merge_init_into_class: false

::: canfar.errors.StructuredError
    options:
      heading_level: 3

## Errors in the configuration file

A value in `~/.canfar/config.yaml` that is not allowed raises
`pydantic.ValidationError`. A file that cannot be used at all raises this error:

::: canfar.config.migration.ConfigResetRequiredError
    options:
      filters: ["!^_", "!^from_validation$"]
      heading_level: 3
      merge_init_into_class: false
