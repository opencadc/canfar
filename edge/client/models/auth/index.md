# Login Models

Authentication Records, and the values that they hold.

## canfar.models.auth.AuthMode

```python
AuthMode = Literal['x509', 'oidc']
```

Way to log in, with a certificate or in the browser.

## canfar.models.auth.AuthenticationCredential

```python
AuthenticationCredential = Annotated[
    OIDCCredential | X509Credential, Field(discriminator="mode")
]
```

An Authentication Record of either kind. `mode` tells which.

## canfar.models.auth.Authentication

Bases: `BaseModel`

Summary of an Authentication Record, without its token or certificate.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `idp` | `str` | Identity Provider, such as `cadc`. | *required* |
| `name` | `str` | Full name of the Identity Provider. | *required* |
| `mode` | `AuthMode` | `x509` for a certificate, `oidc` for a login in the browser. | *required* |
| `expiry` | `float \| None` | When the certificate or the access token expires, in seconds since 1970. `None` when it is unknown. The client renews access tokens for you. | `None` |
| `active` | `bool` | Whether new clients use this record. | *required* |
| `server` | `str \| None` | Server Name of the active Server, if this record is active. | `None` |

## canfar.models.auth.Endpoint

Bases: `BaseModel`

Addresses of an Identity Provider that uses OpenID Connect (OIDC).

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `discovery` | `str \| None` | Address that lists the other addresses. | `None` |
| `device` | `str \| None` | Address that starts a login in the browser. | `None` |
| `registration` | `str \| None` | Address that registers this client. | `None` |
| `token` | `str \| None` | Address that issues and renews tokens. | `None` |

## canfar.models.auth.Client

Bases: `BaseModel`

This client, as the Identity Provider registered it.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `identity` | `str \| None` | Client ID. | `None` |
| `secret` | `SecretStr \| None` | Client secret. | `None` |
| `secret_expires_at` | `int \| None` | When the secret expires, in seconds since 1970. `0` means never, and `None` means that it is unknown. Limits: ≥ 0. | `None` |

### secret\_expired

```python
secret_expired: bool
```

Whether the secret is known to have expired.

## canfar.models.auth.Token

Bases: `BaseModel`

The tokens of a login in the browser.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `access` | `SecretStr \| None` | Token that the client sends with requests. | `None` |
| `refresh` | `SecretStr \| None` | Token that gets a new access token. | `None` |
| `token_type` | `str \| None` | Type, such as `Bearer`. | `None` |
| `scope` | `str \| None` | What the token gives access to. | `None` |

## canfar.models.auth.Expiry

Bases: `BaseModel`

When the tokens expire, in seconds since 1970.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `access` | `float \| None` | Expiry of the access token. | `None` |
| `refresh` | `float \| None` | Expiry of the refresh token. | `None` |

## canfar.models.auth.DeviceAuthorization

Bases: `BaseModel`

A login that waits for your approval in the browser.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `verification_uri` | `str` | Address where you enter the code. | *required* |
| `verification_uri_complete` | `str \| None` | Address that contains the code already. | `None` |
| `user_code` | `SecretStr` | Code that you enter. | *required* |
| `expires_in` | `int` | Seconds until the code expires. | *required* |
| `interval` | `int` | Seconds between two checks for your approval. | `5` |
| `device_code` | `SecretStr` | Secret that gets the tokens. | *required* |

## canfar.models.auth.RuntimeCredential

Bases: `BaseModel`

A credential that is ready for a request. Only one of the fields is set.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `token` | `str \| None` | Bearer token, not masked. | `None` |
| `certificate` | `str \| None` | Path of a valid certificate. | `None` |

## canfar.models.auth.X509Credential

Bases: `BaseModel`

Authentication Record with an X.509 certificate.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `idp` | `str` | Identity Provider, such as `cadc`. | *required* |
| `mode` | `Literal['x509']` | Always `x509`. | `'x509'` |
| `path` | `Path \| None` | PEM file with the certificate and its key. | `None` |
| `expiry` | `float` | When the certificate expires, in seconds since 1970. `0` means that nothing has read the file yet. | `0.0` |

### expired

```python
expired: bool
```

Whether the certificate has expired. With `expiry=0`, this reads the file.

Raises:

| Type | Description |
| --- | --- |
| `ValueError` | The file has no valid certificate, or an expired one. |

## canfar.models.auth.OIDCCredential

Bases: `BaseModel`

Authentication Record of a login in the browser.

Fields:

| Name | Type | Description | Default |
| --- | --- | --- | --- |
| `idp` | `str` | Identity Provider, such as `srcnet`. | *required* |
| `mode` | `Literal['oidc']` | Always `oidc`. | `'oidc'` |
| `endpoints` | `Endpoint` | Addresses of the Identity Provider. | `Endpoint()` |
| `client` | `Client` | This client, as the Identity Provider registered it. | `Client()` |
| `token` | `Token` | The tokens. | `Token()` |
| `expiry` | `Expiry` | When the tokens expire. | `Expiry()` |

### valid

```python
valid: bool
```

Whether the record holds everything that renews the access token.

### expired

```python
expired: bool
```

Whether the access token has expired, or its expiry is unknown.

### access\_usable

```python
access_usable: bool
```

Whether the access token works without a refresh.

### refreshable

```python
refreshable: bool
```

Whether the client can still renew the access token.
