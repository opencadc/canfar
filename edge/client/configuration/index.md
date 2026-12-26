# Settings & Environment Variables

The client takes its settings from `CANFAR_*` environment variables, from one YAML file, and from the arguments of the Python clients.

## Environment variables

The Python clients read these variables, and so do the `canfar` commands for Sessions and images. The names are not case-sensitive. In Python, each one is also an argument of the client: drop `CANFAR_` and write the rest in lower case, as in `Session(timeout=120)`. An empty variable counts as not set.

| Variable | Default | Meaning |
| --- | --- | --- |
| `CANFAR_TOKEN` | none | Bearer token to use instead of a saved login. It needs `CANFAR_URL`. |
| `CANFAR_CERTIFICATE` | none | Path of a PEM file with an X.509 certificate and its key, to use instead of a saved login. It needs `CANFAR_URL`. |
| `CANFAR_URL` | none | Address of the Server with its API version, such as `https://ws-uv.canfar.net/skaha/v1`. Without it, the client uses the active Server. |
| `CANFAR_AUTHENTICATION_IDP` | none | Identity Provider (IDP) whose saved login the client uses, such as `cadc`. Without it, the client uses the active login. If that IDP has no saved login, the client sends no credential. |
| `CANFAR_TIMEOUT` | `30` | Seconds that a request waits each time the Server connects, takes data or sends data. A whole number from 1 to 300. The whole request can take longer. Before you launch again after a timeout, read [Timeouts](<https://www.opencadc.org/canfar/edge/client/bug-reports/index.md#timeouts>). |
| `CANFAR_CONCURRENCY` | `32` | Largest number of connections that an async client opens at the same time, from 1 to 128. |
| `CANFAR_RAISE_HTTP_ERRORS` | `true` | Treat a reply with the HTTP status 4xx or 5xx as an error. With `false`, a launch reports the text of such a reply as a Session ID. |
| `CANFAR_ERRORS` | `ignore` | What `Session` and `AsyncSession` do with a failed request. `ignore` logs it and returns the other results. `raise` raises `SessionRequestError` after the last request. The `canfar` commands always use `ignore`. |

Of these variables, `canfar data` uses only `CANFAR_TOKEN` and `CANFAR_CERTIFICATE`, for each storage and without `CANFAR_URL`. An invalid `CANFAR_TIMEOUT`, `CANFAR_CONCURRENCY` or `CANFAR_RAISE_HTTP_ERRORS` stops it with `Credential cannot be used.`

To use a token instead of a saved login, see [Give a program a token](<https://www.opencadc.org/canfar/edge/cli/authentication-contexts/index.md#token>).

When you log in, or list or select Servers, the client sends the token or the certificate only to addresses with the scheme, host and port of `CANFAR_URL`. Every other address gets your saved login. Up to v1.6.0, [every Server gets the variables](<https://www.opencadc.org/canfar/edge/client/updates/index.md#after-v160>).

These variables have no argument in Python:

| Variable | Default | Meaning |
| --- | --- | --- |
| `CANFAR_LOGLEVEL` | `critical` | [Log level](<https://www.opencadc.org/canfar/edge/cli/logging/index.md>) of a `canfar` command, when no root option sets it. |
| `CANFAR_REGISTRY__USERNAME` | none | Username for private images on each registry host that has no saved credential. |
| `CANFAR_REGISTRY__SECRET` | none | Secret that belongs to it. |
| `CANFAR_CONSOLE__WIDTH` | `120` | Replaces the key `console.width`. |
| `CANFAR_CONSOLE__BANNER` | `true` | Replaces the key `console.banner`. |

Every key of the [configuration file](<#file>) except `registries` and `version` has such a variable. Its name is `CANFAR_`, then the path of the key in capitals, with `__` between the parts. `CANFAR_ACTIVE__SERVER`, for example, selects a Server for one command. It must name a saved Server, and it works only when the configuration file exists.

An invalid value, such as a timeout above 300, stops the command with exit code 1 and names the setting. For a variable that replaces a key, the message can be `CANFAR config error:`. Correct the variable, and keep the file. Up to v1.6.0, each invalid value gives a Python traceback.

### Variables inside a Session

The client sends two variables with every launch, and only `headless` Sessions receive them. They replace your own `--env` values of the same names. See [Run many copies](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md#replicas>) for their use, and [Threads](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#threads>) for the variables that the Server sets.

| Variable | Value |
| --- | --- |
| `REPLICA_ID` | Number of this replica, counted from 1. |
| `REPLICA_COUNT` | Number of replicas of the launch. |

## Which value wins

The client takes the first value that it finds in this order: an argument in Python, an environment variable, the configuration file, the default.

- **Client settings**, such as the timeout, have no key in the file. Set them with a variable or an argument.
- **Credentials.** A token always wins over a certificate, so `CANFAR_TOKEN` wins even over a `certificate` argument. Both win over every saved login. Next comes the login of `CANFAR_AUTHENTICATION_IDP`, and last the active login. When you log in or select a Server, the variables count [only for `CANFAR_URL`](<#variables>).
- **Registry credentials** are the exception. A credential that `canfar registry login` saved for the host of the image wins over the two variables.

## The configuration file

The file is `~/.canfar/config.yaml`. `canfar config path` prints the path on your computer. A new installation has no file and works with the [defaults](<#keys>). The client creates the file when it first saves something, for example at `canfar login`.

This is the file after `canfar login cadc` and `canfar registry login`, without the `resources` of the Server, which [Limits for a program](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#limits-for-a-program>) shows. The client sorts the keys by name.

\~/.canfar/config.yaml

```yaml
active:
  authentication: cadc
  server: canfar
  servers:
    cadc: canfar
authentication:
  cadc:
    expiry: 1801526400.0
    idp: cadc
    mode: x509
    path: /home/USERNAME/.ssl/cadcproxy.pem
console:
  banner: true
  width: 120
registries:
  images.canfar.net:
    secret: SECRET
    username: USERNAME
servers:
  canfar:
    auths:
    - x509
    idp: cadc
    name: canfar
    storage:
      arc:
        uri: ivo://cadc.nrc.ca/arc
        url: https://ws-uv.canfar.net/arc
      canfar:
        uri: ivo://cadc.nrc.ca/arc
        url: https://ws-uv.canfar.net/arc
      vault:
        uri: ivo://cadc.nrc.ca/vault
        url: https://cadc-west-01.canfar.net/vault
    uri: ivo://cadc.nrc.ca/skaha
    url: https://ws-uv.canfar.net/skaha
    version: v1
version: 3
```

> [!CAUTION]
>
> **The file holds secrets as plain text**
>
> The secret of each registry credential and the tokens of an SRCNet login stand in the file as plain text. Do not share the file, and do not put it under version control.

### What the client saves

The client saves your logins, Servers, registry credentials and console settings under the [keys](<#keys>) of the file. These values are the exceptions:

| Value | Where |
| --- | --- |
| CADC certificate | The file `~/.ssl/cadcproxy.pem`. The configuration holds its path and its expiry. |
| Token, certificate and the other client settings from a variable or an argument | Never saved |
| Log level, and the two registry variables | Never saved |
| Another `CANFAR_*` variable that replaces a key | Saved with the next change. See [Change a setting](<#edit>). |

### Files of older clients

The client upgrades an older file when it first reads it, and an older client cannot read the new file. The [Upgrade Guide](<https://www.opencadc.org/canfar/edge/client/migration/index.md#upgrade-from-v15-to-v16>) says what the upgrade keeps and removes.

## Keys

| Key | Default | Meaning |
| --- | --- | --- |
| `version` | `3` | Version of the file format. The client sets it. |
| `active.authentication` | `cadc` | IDP of the active login. |
| `active.server` | `canfar` | Server Name of the active Server. Empty when none is active. |
| `active.servers` | empty | Server Name that you used last, for each IDP. |
| `authentication.IDP` | a record for `cadc` | One saved login. A CADC record is in the [example](<#file>). An SRCNet record holds `mode: oidc` with `endpoints`, `client`, `token` and `expiry`. |
| `servers.SERVER_NAME` | the Server `canfar` | One Server, as in the example. Its `url` has no API version. |
| `servers.SERVER_NAME.resources` | none | Limits that the Server reported. The key is absent until the client has asked the Server. |
| `registries.HOST` | none | `username` and `secret` for the private images of one registry host. One credential serves every Server. |
| `console.width` | `120` | Width of the output in characters, at least 1. |
| `console.banner` | `true` | Print a line with the active Server, such as `@canfar`, above the output of a command. |

- **Names.** An IDP key and a Server Name start with a letter. They hold letters, digits, `-` and `_`.
- **Unknown keys.** An unknown key at the top level or in a Server makes the file invalid. Every command except `canfar feedback` then stops with [`CANFAR config error`](<https://www.opencadc.org/canfar/edge/client/bug-reports/index.md>). Under `active`, `console`, a login or a registry host, the client ignores an unknown key without a message, so check your spelling there.
- **Who changes what.** Change `console` yourself. Leave the other keys to their commands: `canfar login`, `canfar auth use`, `canfar server use` and `canfar registry login`.

## Change a setting

```bash
canfar config get console.width
canfar config set console.width 132
```

The client reads the value as YAML, so `false` is a boolean and `132` is a number. `canfar config show` prints the whole configuration.

```python
from canfar.models.config import Configuration

config = Configuration()
print(config.editor.get("console.width"))
config.editor.set("console.width", 132)
config.editor.save()
```

`set()` changes only the object. `save()` writes the file.

Both ways follow the same rules:

- **Paths.** A key is a path with dots. A path cannot reach one item of a list, or a key that contains a dot, such as a registry host.
- **Checks.** The client checks a value first, and an invalid value changes nothing.
- **Secrets.** Every read shows a secret as `**********`.
- **Safe write.** A failed write leaves the old file as it was, because the client writes a temporary file first.
- **Variables end up in the file.** A save also writes the value of each `CANFAR_*` variable that replaces a key at that moment. After `CANFAR_CONSOLE__BANNER=false canfar config set console.width 132`, the file holds `banner: false`.
