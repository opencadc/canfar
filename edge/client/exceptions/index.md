# Exceptions

Find the exception that the Python client raised, what caused it, and what to do. The `canfar` commands show the same problems as text, or as [one JSON object](<https://www.opencadc.org/canfar/edge/cli/cli-help/index.md#error-codes>) with `-o json`.

| Exception | Cause | What to do |
| --- | --- | --- |
| [`AuthRequiredError`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.exceptions.context.AuthRequiredError> "            canfar.exceptions.context.AuthRequiredError") | The saved certificate file does not exist, as on a new installation. Or the client can no longer renew the saved token. | [Log in](<#login-errors>). |
| [`AuthExpiredError`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.exceptions.context.AuthExpiredError> "            canfar.exceptions.context.AuthExpiredError") | The saved certificate has expired, or is not valid yet. | [Log in again](<#login-errors>). |
| [`AuthContextError`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.exceptions.context.AuthContextError> "            canfar.exceptions.context.AuthContextError") | The file does not hold a valid certificate, or you may not read it. | [Log in again](<#login-errors>), or correct the file. |
| [`canfar.hooks.httpx.auth.AuthenticationError`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.hooks.httpx.auth.AuthenticationError> "            canfar.hooks.httpx.auth.AuthenticationError") | The client could not renew the saved token this time, for example because the Identity Provider did not answer. | Try again later. |
| [`ServerSelectorError`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.server.ServerSelectorError> "            canfar.server.ServerSelectorError") | You have selected no Server, or no Server has the name that you gave. | Select one with [`canfar.server.use`](<https://www.opencadc.org/canfar/edge/client/server/index.md#canfar.server.use> "            canfar.server.use"). |
| `httpx2.HTTPStatusError` | The Server refused the request. | Read `error.response.status_code` and `error.response.text`, and look up [the status](<#request-errors>). |
| `httpx2.TimeoutException` | The Server did not answer within `timeout` seconds. The request may have worked all the same. | After a launch, look for the name of the Session with [`fetch`](<https://www.opencadc.org/canfar/edge/client/session/index.md#canfar.sessions.Session.fetch> "            fetch") before you launch again. |
| `httpx2.TransportError` | The connection failed. A `TimeoutException` is one of these too. | Check your network, and try again. |
| [`SessionRequestError`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.exceptions.session.SessionRequestError> "            canfar.exceptions.session.SessionRequestError") | Some requests of a method failed, and its `errors` policy is `"raise"`. | Read [`results` and `errors`](<https://www.opencadc.org/canfar/edge/client/session/index.md#raise-on-failures>) of the exception. |
| [`RegistryCredentialsRequired`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.exceptions.session.RegistryCredentialsRequired> "            canfar.exceptions.session.RegistryCredentialsRequired") | A private launch has no credential for the registry of the image. | Run `canfar registry login HOST`. |
| [`canfar.authentication.AuthenticationError`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.authentication.AuthenticationError> "            canfar.authentication.AuthenticationError") | A login failed, or an Authentication Record is missing or protected. | Read `error.error.hint`. |
| [`ServerDiscoveryError`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.server.ServerDiscoveryError> "            canfar.server.ServerDiscoveryError"), [`ServerFetchError`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.server.ServerFetchError> "            canfar.server.ServerFetchError") | The discovery found no Server, or a Server did not answer. | Check your network, and try again later. |
| [`ServerSelectionRequiredError`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.server.ServerSelectionRequiredError> "            canfar.server.ServerSelectionRequiredError") | The Identity Provider has several Servers. | Name one of `error.servers`. |
| [`ConfigResetRequiredError`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.config.migration.ConfigResetRequiredError> "            canfar.config.migration.ConfigResetRequiredError") | The client [cannot use the configuration file](<#errors-in-the-configuration-file>). | [Recover the file](<https://www.opencadc.org/canfar/edge/client/migration/index.md#recover-a-legacy-configuration>). |
| `pydantic.ValidationError`, `pydantic_settings.SettingsError` | An argument, a `CANFAR_*` variable, or a setting in the configuration file has a value that the client does not accept. | Correct the value that the message names. |
| `json.JSONDecodeError` | A reply is not JSON, such as the maintenance page of a proxy. | Try again later. |

## Login errors

A client reads your saved Authentication Record when you first use its [`client`](<https://www.opencadc.org/canfar/edge/client/client/index.md#canfar.client.HTTPClient.client> "            client            property   ") or [`asynclient`](<https://www.opencadc.org/canfar/edge/client/client/index.md#canfar.client.HTTPClient.asynclient> "            asynclient            property   "), which the first request does for you. When it cannot use the record, it sends nothing and raises one of the first five errors of the table. [Credentials](<https://www.opencadc.org/canfar/edge/client/client/index.md#credentials>) says which check happens when.

To log in, run `canfar login cadc` or `canfar login srcnet` in a terminal. From Python, pass `force=True` to [`canfar.authentication.login`](<https://www.opencadc.org/canfar/edge/client/authentication/index.md#canfar.authentication.login> "            canfar.authentication.login"), which otherwise keeps a saved record, even an expired one. It logs in to `srcnet`. For `cadc`, it only reads a certificate that the command has created.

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

Errors for an Authentication Record that a client cannot use.

### canfar.exceptions.context.AuthContextError

The client cannot read the saved certificate, or it is not a certificate.

Attributes:

| Name | Type | Description |
| --- | --- | --- |
| `idp` | `str` | Identity Provider of the Authentication Record. |
| `message` | `str` | What is wrong. It is also the text of the error. |

### canfar.exceptions.context.AuthRequiredError

The certificate file is missing, or the client cannot renew the saved token.

`except AuthContextError` catches this error too.

Attributes:

| Name | Type | Description |
| --- | --- | --- |
| `idp` | `str` | Identity Provider of the Authentication Record. |
| `message` | `str` | What is wrong. It is also the text of the error. |

### canfar.exceptions.context.AuthExpiredError

The saved certificate has expired.

`except AuthContextError` does not catch this error.

Attributes:

| Name | Type | Description |
| --- | --- | --- |
| `idp` | `str` | Identity Provider of the Authentication Record. |
| `message` | `str` | What is wrong. It is also the text of the error. |

### canfar.hooks.httpx.auth.AuthenticationError

The client could not renew a saved token.

The Identity Provider gave no usable reply, or the client could not write your configuration file. Try again later. You need a new login only when the client raises [`AuthRequiredError`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.exceptions.context.AuthRequiredError> "            canfar.exceptions.context.AuthRequiredError").

This is not the error of the same name in [`canfar.authentication`](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#canfar.authentication.AuthenticationError> "            canfar.authentication.AuthenticationError").

## Request errors

When the Server refuses a request, or the network fails, you get an error of `httpx2`, the library that sends the requests. All of them are subclasses of `httpx2.HTTPError`. These are the usual statuses of an `httpx2.HTTPStatusError`:

| Status | What it means |
| --- | --- |
| 400 | The Server does not offer what you ask for, such as this image or this much memory. Or you have too many Sessions. Or the Session that you renew has ended, is deleted, or still waits in the queue. |
| 401 | It does not accept your token or certificate, or got none. |
| 403 | Your account may not use it. |
| 404 | It does not know this Session, or has deleted it. `logs` returns an empty text instead, `destroy` reports `True`, and `renew` gets status 400. |
| 500 and above | It has a problem itself. Try again later. |

`fetch`, `stats`, and `info` read JSON, so a page that is not JSON raises `json.JSONDecodeError`, which is a `ValueError`. `create`, `logs`, `events`, `destroy`, and `renew` read text, so they cannot notice such a page when it comes with a status of success. `create` then returns the page as a Session ID. `Overview.availability()` reads XML. For such a page it returns `False`, or raises `xml.etree.ElementTree.ParseError`.

Methods of `Session` and `AsyncSession` that take `errors` do not raise an `httpx2.HTTPError` for a single Session or replica. They leave it out, or raise a `SessionRequestError` that holds the errors. With the default, `create` therefore returns `[]` for a token that the Server does not accept. Of these methods, only `destroy_with` raises an `httpx2.HTTPError` itself, when it cannot list your Sessions.

Errors of the Session clients.

### canfar.exceptions.session.RegistryCredentialsRequired

Bases: `Exception`

A private launch needs a credential for the Container Registry of the image.

Nothing was sent. Save a credential with `canfar registry login HOST`, or set `CANFAR_REGISTRY__USERNAME` and `CANFAR_REGISTRY__SECRET`.

Attributes:

| Name | Type | Description |
| --- | --- | --- |
| `host` | `str` | The Container Registry, as `host` or `host:port`. |

### canfar.exceptions.session.SessionRequestError

Bases: `Exception`

Some requests of a method failed, and its `errors` policy is `"raise"`.

The method sent all its requests, so `results` holds what worked. If `create` raises this, use `results` to find and delete the Sessions that did start.

Attributes:

| Name | Type | Description |
| --- | --- | --- |
| `operation` | `str` | The method, such as `"create"`. It is `"destroy"` for `destroy_with`, and `"info"` for `connect`. |
| `results` | `Any` | What the method returns with `errors="ignore"`. |
| `errors` | `dict[str \| int, httpx2.HTTPError]` | The error of each request that failed, by Session ID, or by replica number from 1 for `create`. |

Examples:

```pycon
>>> from canfar.exceptions.session import SessionRequestError
>>> from canfar.sessions import Session
>>> with Session() as session:
...     try:
...         session.create(
...             "analysis", "skaha/astroml:latest", replicas=3, errors="raise"
...         )
...     except SessionRequestError as failed:
...         print("Started:", failed.results)
...         print("Failed:", list(failed.errors))
Started: ['mrjdtbn9', 'ov6doae7']
Failed: [3]
```

## Errors when you log in or select a Server

### canfar.authentication.AuthenticationError

Bases: `Exception`

A login failed, or an Authentication Record is missing or protected.

Attributes:

| Name | Type | Description |
| --- | --- | --- |
| `error` | `StructuredError` | What happened and what to do. Its `code` is `"authentication.credential_missing"` when a login failed, and `"authentication.required"` otherwise. |

### canfar.server.ServerSelectorError

Bases: `ValueError`

No Server has this name or URI, or no Server is selected.

Attributes:

| Name | Type | Description |
| --- | --- | --- |
| `hint` | `str \| None` | What to do about it. |

### canfar.server.ServerSelectionRequiredError

Bases: `RuntimeError`

There are several Servers, so you have to name one.

Attributes:

| Name | Type | Description |
| --- | --- | --- |
| `idp` | `str` | Identity Provider of the Servers. |
| `servers` | `list[Server]` | The Servers to choose from. |

### canfar.server.ServerDiscoveryError

Bases: `RuntimeError`

The discovery found no Server for an Identity Provider.

Attributes:

| Name | Type | Description |
| --- | --- | --- |
| `code` | `str` | `"server.none_available"` when there is no Server that answers, or `"server.discovery_failed"` when no registry answered. |

### canfar.server.ServerFetchError

Bases: `RuntimeError`

A Server did not answer, or its answer was not as expected.

Attributes:

| Name | Type | Description |
| --- | --- | --- |
| `code` | `str` | Always `"transport.failure"`. |

### canfar.errors.StructuredError

Bases: `BaseModel`

What went wrong, in a form that programs can read.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `code` | `str` | Name of the error, such as `authentication.required`. It never changes, so compare this and not the message. | *required* |
| `message` | `str` | What happened, for people to read. | *required* |
| `hint` | `str \| None` | What to do about it. | `None` |

## Errors in the configuration file

In Python, a wrong value in an up-to-date `~/.canfar/config.yaml` raises `pydantic.ValidationError`. A file that is not valid YAML, that has an unknown version, or that the client cannot upgrade raises `ConfigResetRequiredError`. The `canfar` commands report both as `CANFAR config error`. See [Recover a configuration file](<https://www.opencadc.org/canfar/edge/client/migration/index.md#recover-a-legacy-configuration>).

### canfar.config.migration.ConfigResetRequiredError

Bases: `Exception`

The configuration file is damaged, or comes from another version of CANFAR.

Attributes:

| Name | Type | Description |
| --- | --- | --- |
| `hint` | `str` | How to start again with a new file. That deletes your saved Authentication Records. |
| `message` | `str` | The problems, one in each line. It is also the text of the error. |
| `code` | `str` | Always `"config.invalid"`. |
