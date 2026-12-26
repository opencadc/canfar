# Upgrade the CANFAR Client

Move your commands, scripts, and configuration file from an older release to the newest one. Run `canfar version` to see which release you have, then follow the sections for it.

| You have | Follow |
| --- | --- |
| v1.5 | [Upgrade from v1.5 to v1.6](<#upgrade-from-v15-to-v16>) |
| v1.4 | [Upgrade from v1.5 to v1.6](<#upgrade-from-v15-to-v16>), then [Upgrade from v1.4.1](<#upgrade-from-v141>) for your scripts |
| v1.0 to v1.3 | [Replace the configuration file](<#recover-a-legacy-configuration>), which the new client refuses, then the row for v1.4 |
| The package `skaha` | [Migrate from the older skaha package](<#migrate-from-the-older-skaha-package>), then the row for v1.4 |

[What's New](<https://www.opencadc.org/canfar/edge/client/updates/index.md>) explains the changes that concern you, including those that no release has yet.

## Upgrade from v1.5 to v1.6

> [!CAUTION]
>
> **The first run deletes your saved registry credential**
>
> The new client rewrites `~/.canfar/config.yaml` the first time that it runs, and keeps no backup. It deletes the `registry` block with your username and secret. Copy the file first.

Follow these steps in order:

1. Move your environment to Python 3.11 or later, because v1.6.0 does not install on Python 3.10.
2. Copy your configuration file. The copy holds your logins, so keep it private:

   ```bash
   cp -p ~/.canfar/config.yaml ~/.canfar/config-v1.5.yaml
   ```
3. [Upgrade the client](<https://www.opencadc.org/canfar/edge/client/updates/index.md#upgrade>), and run a command:

   ```bash
   canfar version
   ```

   The first command, or the first client in Python, prints `Migrating canfar client config v2 → v3` on standard error and rewrites the file as schema version 3. Your logins, Servers, and display settings stay. The client also adds the defaults that the file lacks, such as the storage `arc` and `vault` of the shipped Server. A shipped Server that you had removed comes back.
4. If you launch private images, [save a credential and change each launch](<#launch-private-images-with-a-saved-credential>).

Do not go back to v1.5 with the same file. An older client cannot read schema version 3, and asks you to reset the file.

### Launch private images with a saved credential

| v1.5 | v1.6 |
| --- | --- |
| A `registry` block with `username` and `secret` in the configuration file | `canfar registry login HOST -u USERNAME`, once for each registry host |
| `CANFAR_REGISTRY__USERNAME` and `CANFAR_REGISTRY__SECRET` | The same variables, if the host has no saved credential |
| The client sends the credential with every request | The client sends it only with a launch that has `--private` or `private=True` |
| `canfar create notebook PROJECT/IMAGE:TAG` | `canfar create notebook images.canfar.net/PROJECT/IMAGE:TAG --private` |

[`canfar registry login`](<https://www.opencadc.org/canfar/edge/platform/containers/registry/index.md#credentials>) asks for the secret. Do not save a credential with `canfar config set`, because the secret then stays in the history of your shell.

## Upgrade from v1.4.1

Follow [Upgrade from v1.5 to v1.6](<#upgrade-from-v15-to-v16>) first. Its warning and its steps hold for a v1.4.1 file too, and the first run prints `Migrating canfar client config v1 → v3`. Then change your scripts as the sections below say.

### Update command lines

| v1.4.1 | Now |
| --- | --- |
| `canfar ps --json` | `canfar ps -o json` |
| `canfar auth show --yaml` | `canfar auth show -o yaml` |
| `canfar authentication …` | `canfar auth …` |
| `canfar run …` or `canfar launch …` | `canfar create …` |
| `canfar del SESSION_ID` | `canfar delete SESSION_ID` |
| `canfar auth login IDP` | `canfar login IDP` |
| `canfar server list` | `canfar server ls` |
| `canfar context …` from older clients | `canfar auth` for logins, and `canfar server` to select a Server |
| The `--debug` of a command, to see log messages | `--log-level debug` before the command |

`-o` belongs to the command, not to `canfar` itself. These commands take it: `auth`, `auth show`, `auth ls`, `server ls`, `create`, `ps`, `registry ls`, `config show`, and `config get`.

Standard output then holds only the data, and logs and errors go to standard error. Put the logging options before the command:

```bash
canfar --log-level debug ps --all -o json > sessions.json
```

`create`, `info`, `ps`, and `version` keep a [`--debug` that shows details of their own](<https://www.opencadc.org/canfar/edge/cli/logging/index.md#debug>).

### Update Python configuration edits

| v1.4.1 | Now |
| --- | --- |
| `config.get_value("console.width")` | `config.editor.get("console.width")` |
| `config.set_value("console.width", 132)` | `config.editor.set("console.width", 132)` |
| `config.save()` | `config.editor.save()` |
| A method of `Configuration` that selects a login or a Server | A function of [`canfar.authentication`](<https://www.opencadc.org/canfar/edge/client/authentication/index.md>) or [`canfar.server`](<https://www.opencadc.org/canfar/edge/client/server/index.md>) |

`set()` checks the value and then changes `config` itself, while the old `set_value()` returned a new object. `save()` replaces the file in one step. It also [writes the values that come from `CANFAR_*` environment variables](<https://www.opencadc.org/canfar/edge/client/configuration/index.md#edit>).

### Update HTTP client imports

| v1.4.1 | Now |
| --- | --- |
| `from httpx import HTTPStatusError` | `from httpx2 import HTTPStatusError` |
| `from httpx import MockTransport` | `from httpx2 import MockTransport` |

The client sends its requests with `httpx2`, so an `except` clause with a class of `httpx` no longer catches [its errors](<https://www.opencadc.org/canfar/edge/client/exceptions/index.md#request-errors>).

### Update storage imports from main checkouts

Only a development branch before v1.5.0 had these names. The storage module came after v1.4.1.

| Development branch before v1.5.0 | Now |
| --- | --- |
| `from canfar.storage import vault` | `vault = canfar.storage.filesystem("vault")` |
| `canfar.storage.sources()` | Not public any more. `identifiers()` lists the Storage Identifiers. |

`vault` and `arc` are Storage Identifiers of your configuration, not fsspec protocols such as `vault://`. [Pass the path inside the storage](<https://www.opencadc.org/canfar/edge/client/data/index.md#open>) to the methods of the filesystem. On the command line, write `vault:/project/input.fits`.

### Select a Server after Python login

`canfar.login()` and `canfar.alogin()` save the login and the Servers, and do not change the active selection. Before you create a `Session()`, call `canfar.authentication.use(IDP)`, look at `canfar.server.list_servers()`, and call `canfar.server.use(SERVER_NAME)`, as [Log in from Python](<https://www.opencadc.org/canfar/edge/cli/authentication-contexts/index.md#python>) shows.

A new installation already holds a record for `cadc`. The first `canfar.login("cadc")` therefore needs `force=True`, and a certificate that `canfar login cadc` created.

### Read Server limits from `resources`

| v1.4.1 field of a Server | Now |
| --- | --- |
| `cores` | `resources.flexible.cores.max` |
| `ram` | `resources.flexible.ram.max` |
| `gpus` | `resources.gpus.max` |
| `status` | Removed, and gone from `canfar server ls -o json` too |

The old fields showed `2`, `16`, and `0` when the Server had never reported its limits. [`resources` holds everything that the Server advertises](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#server-limits>). A limit that it does not advertise is `null` in `canfar server ls -o json` and `None` in Python, so check for that before you compare.

The upgrade of the file drops the old values and does not copy them into `resources`. Run `canfar login IDP` or `canfar server use SERVER_NAME` to read the limits again.

### Request at most 256 replicas

`canfar create --replicas` and `CreateRequest(replicas=...)` take 1 to 256, down from 512. Send a larger run as [several requests](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md#replicas>), each with its own name.

### Install cadcutils for CADC tools

`canfar` no longer installs `cadcutils`, because `canfar login cadc` requests the certificate from the CADC credential service itself. If your scripts run `cadc-get-cert` or import `cadcutils`, install it, or install `cadcdata` or `vos`, which depend on it:

```bash
pip install cadcutils
```

### Replace removed Python APIs

| v1.4.1 | Now |
| --- | --- |
| `fetch(view="all")`, `View` | `fetch(kind=..., status=...)`. It lists only your own Sessions, and nothing replaces the list of all users. |
| `await session.destroy_with(prefix, kind, status)` | `await session.destroy_with(prefix, kind=kind, status=status)` |
| `ServerDiscoveryError.structured`, `ServerFetchError.structured` | `error.code` and `str(error)` |
| `canfar.idp.is_valid_idp(key)` | `canfar.idp.get_idp(key)`, which raises `KeyError` for an unknown key |
| `canfar.errors.structured_error_to_json(error)` | `error.model_dump_json()` |
| `canfar.errors.structured_error_to_yaml(error)` | `yaml.safe_dump(error.model_dump(mode="json"))` |
| `canfar.utils.logging.CanfarLogger().configure(...)` | `canfar.configure_logging(...)` |
| `canfar.set_log_level(level)`, `canfar.LOG_LEVEL` | `canfar.configure_logging(level)` |
| `configure_logging(level, filelog=True)` | `configure_logging(level, log_file=Path("canfar.log"))` |
| `Session(loglevel=...)` | `canfar.configure_logging(...)`. The client ignores `loglevel` without a message. |
| `canfar.auth.x509.gather(days_valid=...)` | `gather()`. The client asks for a certificate of 30 days. |

## Migrate from the older skaha package

The package is now `canfar`, published from [opencadc/canfar](<https://github.com/opencadc/canfar>). The addresses of the service and the `X-Skaha-*` request headers keep the old name, because the Server defines them.

| `skaha` | `canfar` |
| --- | --- |
| `from skaha.session import Session` | `from canfar.sessions import Session` |
| `from skaha.session import AsyncSession` | `from canfar.sessions import AsyncSession` |
| `from skaha.client import SkahaClient` | `from canfar.client import HTTPClient` |

[Common Tasks](<https://www.opencadc.org/canfar/edge/client/examples/index.md>) has complete examples. [Session](<https://www.opencadc.org/canfar/edge/client/session/index.md>) says what each method takes and returns.

### Rename runtime environment variables

Replace the prefix `SKAHA_` with `CANFAR_` in shell profiles, notebooks, and job scripts. This applies to `SKAHA_TOKEN`, `SKAHA_CERTIFICATE`, `SKAHA_URL`, `SKAHA_TIMEOUT`, and `SKAHA_CONCURRENCY`.

A token or a certificate needs `CANFAR_URL`, which includes the API version of the Server. [Which value wins](<https://www.opencadc.org/canfar/edge/client/configuration/index.md#order>) has the order of the settings.

`CANFAR_LOGLEVEL` sets the default logging level of the command line. [Environment variables](<https://www.opencadc.org/canfar/edge/client/configuration/index.md#variables>) lists every variable with its range and its default.

## Recover a configuration file that the client refuses

The configuration file moved from `~/.skaha/config.yaml` to [`~/.canfar/config.yaml`](<https://www.opencadc.org/canfar/edge/client/configuration/index.md#file>), and the client does not read the old one.

The client upgrades a file of schema version 1 or 2 in place, without a backup. It refuses a file in any other old or unknown format, and does not change it. A new login does not help, because `canfar login` reads the file first.

If a command fails with `CANFAR config error`, the message lists each invalid `key = value`, and suggests that you remove the file. It can print registry secrets and the client secret of an SRCNet login, so read it before you share it. If only one setting is invalid, correct that setting. To start again and keep a copy:

1. Read the path of the file in the message. Use it in the next step if it differs from the default.
2. Move only that file to a new name. `-i` asks before it overwrites an older copy:

   ```bash
   mv -i ~/.canfar/config.yaml ~/.canfar/config.bak
   ```

   Do not delete the directories `.canfar`, `.skaha`, or `.ssl`. The copy can hold credentials, so keep it private and do not attach it to a bug report.
3. Log in, and check the result:

   ```bash
   canfar login cadc
   canfar auth show
   canfar server ls
   ```
4. Select your Server with `canfar server use SERVER_NAME`. Set display settings again with `canfar config set`, and save registry credentials again with `canfar registry login HOST`.

Keep the copy until the new setup works. If the error stays, [write to support](<https://www.opencadc.org/canfar/edge/platform/support/index.md#contact>).
