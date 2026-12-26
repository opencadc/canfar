# Authentication API

Use `canfar.authentication` to log in to an Identity Provider from a script or a notebook, and to list, select, and remove your saved Authentication Records.

[Log in](<https://www.opencadc.org/canfar/edge/client/get-started/index.md#log-in>) walks you through a first login, and [Log in from Python](<https://www.opencadc.org/canfar/edge/cli/authentication-contexts/index.md#python>) shows the calls in order. The errors are on the page [Exceptions](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#errors-when-you-log-in-or-select-a-server>).

Log in to an Identity Provider, and manage your Authentication Records.

An Identity Provider (IDP) is the organization that manages your account. You can use `cadc`, the Canadian Astronomy Data Centre, or `srcnet`, the SKA Regional Centre Network. When you log in to one of them, CANFAR saves an Authentication Record.

These functions change the configuration file. A client that is already open keeps the settings that it started with.

Functions:

| Name | Description |
| --- | --- |
| `login` | Log in to an Identity Provider, and save an Authentication Record. |
| `alogin` | Log in as `login` does, without blocking a running event loop. |
| `use` | Make an Authentication Record the active one, which new clients use. |
| `list` | List your Authentication Records. |
| `remove` | Delete an Authentication Record and the Servers of its Identity Provider. |
| `purge` | Reset all Authentication Records and Servers to those of a new installation. |
| `show` | Get the active Authentication Record. |

## canfar.authentication.login

```python
login(idp: str, force: bool = False) -> bool
```

Log in to an Identity Provider, and save an Authentication Record.

This also saves the Servers of the Identity Provider, and prints its progress to standard output. `canfar.login` is the same function. In a notebook, use [`alogin`](<https://www.opencadc.org/canfar/edge/client/authentication/index.md#canfar.authentication.alogin> "            canfar.authentication.alogin            async   ").

- For `srcnet`, it prints a web address and a code, and waits until you approve the login in a browser.
- For `cadc`, it reads the X.509 certificate in `~/.ssl/cadcproxy.pem`. The command `canfar login cadc` asks for your password and creates that file.

A new installation already has a record for `cadc`. Your first login there therefore needs `force=True`. Without it, this function checks nothing.

This does not change which record is active. Select one with [`use`](<https://www.opencadc.org/canfar/edge/client/authentication/index.md#canfar.authentication.use> "            canfar.authentication.use"), and then a Server with [`canfar.server.use`](<https://www.opencadc.org/canfar/edge/client/server/index.md#canfar.server.use> "            canfar.server.use").

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `idp` | `str` | Identity Provider, `"cadc"` or `"srcnet"`. | *required* |
| `force` | `bool` | Log in again even when a record exists. | `False` |

Returns:

| Type | Description |
| --- | --- |
| `bool` | Always `True`, even when this keeps an old record without checking it. A login that fails raises an error. |

Raises:

| Type | Description |
| --- | --- |
| `KeyError` | `idp` is not a known Identity Provider. |
| `canfar.authentication.AuthenticationError` | There is no valid certificate, you did not approve the login in time, or the login was refused. Nothing was saved. |
| `canfar.server.ServerDiscoveryError` | The discovery found no Server. Nothing was saved. |

Examples:

```pycon
>>> import canfar
>>> from canfar import authentication, server
>>> canfar.login("cadc", force=True)
Discovering servers for 'cadc'.
Authenticated for 'cadc'.
True
>>> authentication.use("cadc")
>>> server.use("canfar")
```

## canfar.authentication.alogin

```python
alogin(idp: str, force: bool = False) -> bool
```

Log in as `login` does, without blocking a running event loop.

`canfar.alogin` is the same function. Use it in a notebook, or in a program that uses `asyncio`. [`login`](<https://www.opencadc.org/canfar/edge/client/authentication/index.md#canfar.authentication.login> "            canfar.authentication.login") describes what it does and what it leaves to you.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `idp` | `str` | Identity Provider, `"cadc"` or `"srcnet"`. | *required* |
| `force` | `bool` | Log in again even when a record exists. | `False` |

Returns:

| Type | Description |
| --- | --- |
| `bool` | Always `True`, even when this keeps an old record without checking it. A login that fails raises an error. |

Raises:

| Type | Description |
| --- | --- |
| `KeyError` | `idp` is not a known Identity Provider. |
| `canfar.authentication.AuthenticationError` | There is no valid certificate, you did not approve the login in time, or the login was refused. Nothing was saved. |
| `canfar.server.ServerDiscoveryError` | The discovery found no Server. Nothing was saved. |

Examples:

```pycon
>>> import canfar
>>> await canfar.alogin("srcnet")
Verification URL: https://idp.example/device
Device code: ABC123
Waiting for approval.
Discovering servers for 'srcnet'.
Authenticated for 'srcnet'.
True
```

## canfar.authentication.use

```python
use(idp: str) -> None
```

Make an Authentication Record the active one, which new clients use.

The Server that you last used with it becomes active too. Without one, no Server is active until you call [`canfar.server.use`](<https://www.opencadc.org/canfar/edge/client/server/index.md#canfar.server.use> "            canfar.server.use").

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `idp` | `str` | Identity Provider, `"cadc"` or `"srcnet"`. | *required* |

Raises:

| Type | Description |
| --- | --- |
| `KeyError` | `idp` is not a known Identity Provider. |
| `canfar.authentication.AuthenticationError` | There is no record for `idp`. |

Examples:

```pycon
>>> from canfar import authentication
>>> authentication.use("srcnet")
>>> authentication.show().idp
'srcnet'
```

## canfar.authentication.list

```python
list() -> builtins.list[Authentication]
```

List your Authentication Records.

Returns:

| Type | Description |
| --- | --- |
| `builtins.list[Authentication]` | One [`Authentication`](<https://www.opencadc.org/canfar/edge/client/models/auth/index.md#canfar.models.auth.Authentication> "            canfar.models.auth.Authentication") for each Identity Provider, without its token or certificate. |

Examples:

```pycon
>>> from canfar import authentication
>>> for record in authentication.list():
...     print(record.idp, record.mode, record.active)
cadc x509 True
srcnet oidc False
```

## canfar.authentication.remove

```python
remove(idp: str, *, force: bool = False) -> None
```

Delete an Authentication Record and the Servers of its Identity Provider.

If it was the active record, another one becomes active, without a Server. If it was the only record, this resets everything as [`purge`](<https://www.opencadc.org/canfar/edge/client/authentication/index.md#canfar.authentication.purge> "            canfar.authentication.purge") does. The certificate file stays.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `idp` | `str` | Identity Provider, `"cadc"` or `"srcnet"`. | *required* |
| `force` | `bool` | Delete the record even when it is the active one. | `False` |

Raises:

| Type | Description |
| --- | --- |
| `KeyError` | `idp` is not a known Identity Provider. |
| `canfar.authentication.AuthenticationError` | There is no record for `idp`, or it is the active one and `force` is `False`. |

Examples:

```pycon
>>> from canfar import authentication
>>> authentication.remove("srcnet")
```

## canfar.authentication.purge

```python
purge(*, force: bool = False) -> None
```

Reset all Authentication Records and Servers to those of a new installation.

Container Registry credentials, console settings and certificate files stay.

Parameters:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `force` | `bool` | Must be `True`, so that you cannot do this by accident. | `False` |

Raises:

| Type | Description |
| --- | --- |
| `canfar.authentication.AuthenticationError` | `force` is `False`. |

Examples:

```pycon
>>> from canfar import authentication
>>> authentication.purge(force=True)
```

## canfar.authentication.show

```python
show() -> Authentication
```

Get the active Authentication Record.

A new installation reports `cadc` without an expiry, so a result does not prove that you have logged in.

Returns:

| Type | Description |
| --- | --- |
| `Authentication` | The [`Authentication`](<https://www.opencadc.org/canfar/edge/client/models/auth/index.md#canfar.models.auth.Authentication> "            canfar.models.auth.Authentication"), without its token or certificate. `expiry` is in seconds since 1970, or `None` when it is unknown. |

Examples:

```pycon
>>> from canfar import authentication
>>> record = authentication.show()
>>> print(record.idp, record.server)
cadc canfar
```
