# Exceptions

Find the exception that the Python client raised, what caused it, and what to do. The `canfar` commands show the
same problems as text, or as [one JSON object](../cli/cli-help.md#error-codes) with `-o json`.

| Exception | Cause | What to do |
| --- | --- | --- |
| [`AuthRequiredError`][canfar.exceptions.context.AuthRequiredError] | The saved certificate file does not exist, as on a new installation. Or the client can no longer renew the saved token. | [Log in](#login-errors). |
| [`AuthExpiredError`][canfar.exceptions.context.AuthExpiredError] | The saved certificate has expired, or is not valid yet. The client goes by the expiry time that it saved when you logged in. A file that another tool renewed therefore counts as expired too. | [Log in again](#login-errors). |
| [`AuthContextError`][canfar.exceptions.context.AuthContextError] | The file does not hold a valid certificate, or you may not read it. | [Log in again](#login-errors), or correct the file. |
| [`canfar.hooks.httpx.auth.AuthenticationError`][] | The client could not renew the saved token this time, for example because the Identity Provider did not answer. | Try again later. |
| [`ServerSelectorError`][canfar.server.ServerSelectorError] | You have selected no Server, or no Server has the name that you gave. | Select one with [`canfar.server.use`][]. |
| `httpx2.HTTPStatusError` | The Server refused the request. | Read `error.response.status_code` and `error.response.text`, and look up [the status](#request-errors). |
| `httpx2.TimeoutException` | The Server did not answer within `timeout` seconds. The request may have worked all the same. | After a launch, look for the name of the Session with [`fetch`][canfar.sessions.Session.fetch] before you launch again. |
| `httpx2.TransportError` | The connection failed. A `TimeoutException` is one of these too. | Check your network, and try again. |
| [`SessionRequestError`][canfar.exceptions.session.SessionRequestError] | Some requests of a method failed, and its `errors` policy is `"raise"`. | Read [`results` and `errors`](session.md#raise-on-failures) of the exception. |
| [`RegistryCredentialsRequired`][canfar.exceptions.session.RegistryCredentialsRequired] | A private launch has no credential for the registry of the image. | Run `canfar registry login HOST`. |
| [`canfar.authentication.AuthenticationError`][] | A login failed, or an Authentication Record is missing or protected. | Read `error.error.hint`. |
| [`ServerDiscoveryError`][canfar.server.ServerDiscoveryError], [`ServerFetchError`][canfar.server.ServerFetchError] | The discovery found no Server, or a Server did not answer. | Check your network, and try again later. |
| [`ServerSelectionRequiredError`][canfar.server.ServerSelectionRequiredError] | The Identity Provider has several Servers. | Name one of `error.servers`. |
| [`ConfigResetRequiredError`][canfar.config.migration.ConfigResetRequiredError] | The client [cannot use the configuration file](#errors-in-the-configuration-file). | [Recover the file](migration.md#recover-a-legacy-configuration). |
| `pydantic.ValidationError` | An argument, a `CANFAR_*` variable, or a setting in the configuration file has a value that the client does not accept. | Correct the value that the message names. |
| `json.JSONDecodeError` | A reply is not JSON, such as the maintenance page of a proxy. | Try again later. |

## Login errors

A client reads your saved Authentication Record when you first use its
[`client`][canfar.client.HTTPClient.client] or [`asynclient`][canfar.client.HTTPClient.asynclient], which the
first request does for you. When it cannot use the record, it sends nothing and raises one of the first five errors
of the table. [Credentials](client.md#credentials) says which check happens when.

To log in, run `canfar login cadc` or `canfar login srcnet` in a terminal. From Python, pass `force=True` to
[`canfar.authentication.login`][], which otherwise keeps a saved record, also an expired one. It logs in to
`srcnet`. For `cadc`, it only reads a certificate that the command has created.

`AuthRequiredError`, `AuthExpiredError`, and `AuthContextError` carry the name of the Identity Provider in `idp`:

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

When the Server refuses a request, or the network fails, you get an error of `httpx2`, the library that sends the
requests. All of them are subclasses of `httpx2.HTTPError`. These are the usual statuses of an
`httpx2.HTTPStatusError`:

| Status | What it means |
| --- | --- |
| 400 | The Server does not offer what you ask for, such as this image or this much memory. Or you have too many Sessions. Or the Session that you renew has ended, is deleted, or still waits in the queue. |
| 401 | It does not accept your token or certificate, or got none. |
| 403 | Your account may not use it. |
| 404 | It does not know this Session, or has deleted it. `logs` returns an empty text instead, `destroy` reports `True`, and `renew` gets status 400. |
| 500 and above | It has a problem itself. Try again later. |

`fetch`, `stats`, and `info` read JSON, so a page that is not JSON raises `json.JSONDecodeError`, which is a
`ValueError`. `create`, `logs`, `events`, `destroy`, and `renew` read text, so they cannot notice such a page when
it comes with a status of success. `create` then returns the page as a Session ID. `Overview.availability()`
reads XML. For such a page it returns `False`, or raises `xml.etree.ElementTree.ParseError`.

Methods of `Session` and `AsyncSession` that take `errors` do not raise an `httpx2.HTTPError` for a single
Session or replica. They leave it out, or raise a `SessionRequestError` that holds the errors. With the default,
`create` therefore returns `[]` for a token that the Server does not accept. Of these methods, only `destroy_with`
raises an `httpx2.HTTPError` itself, when it cannot list your Sessions.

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

In Python, a wrong value in an up-to-date `~/.canfar/config.yaml` raises `pydantic.ValidationError`.
A file that is not valid YAML, that has an unknown version, or that the client cannot upgrade raises
`ConfigResetRequiredError`. The `canfar` commands report both as `CANFAR config error`. See
[Recover a configuration file](migration.md#recover-a-legacy-configuration).

::: canfar.config.migration.ConfigResetRequiredError
    options:
      filters: ["!^_", "!^from_validation$"]
      heading_level: 3
      merge_init_into_class: false
