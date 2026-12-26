# What's New in the Client

The latest release of the client is [v1.6.0](<https://github.com/opencadc/canfar/releases/tag/v1.6.0>), of November 30, 2026. Each section names what one release changed for you, and what to do about it. Platform releases, such as [2026.3](<https://www.opencadc.org/canfar/edge/releases/2026-3/index.md>), have their own numbers.

## Upgrade the client

> [!CAUTION]
>
> **The first run of v1.6.0 deletes a registry credential of v1.5**
>
> Before you upgrade from v1.5 or older, follow the [Upgrade Guide](<https://www.opencadc.org/canfar/edge/client/migration/index.md>). It has the steps for your scripts and your configuration file.

Run `canfar version` to see which release you have. Then use the command for the way that you installed the client.

| You installed with | Upgrade with |
| --- | --- |
| `pip install canfar` | `pip install --upgrade canfar`, in the same environment |
| `uv tool install canfar` | `uv tool upgrade canfar` |
| `pipx install canfar` | `pipx upgrade canfar` |
| `uv add canfar` | `uv sync --upgrade-package canfar`, in the project |

## After v1.6.0

> [!NOTE]
>
> **Not released yet**
>
> Only the development branch has these changes. To try them, [install the development branch](<#development>).

Four changes concern scripts that read an exit status:

- `canfar delete` and `canfar prune` count only the Sessions that they deleted. If a Session remains, they name it on standard error and exit with status 1.
- `canfar prune PREFIX` deletes `Completed` Sessions by default, without confirmation. Up to v1.6.0 the default status is `Succeeded`, which Servers do not report, so the short form deletes nothing. There, run `canfar prune PREFIX headless Completed`.
- `canfar info`, `canfar open`, `canfar events`, `canfar logs`, `canfar delete`, and `canfar renew` exit with status 1 when no Server is active. Up to v1.6.0 they exit with status 0. The first four then say that they found nothing, and `canfar delete` even reports success.
- `canfar delete` and `canfar renew` exit with status 1 when you are not logged in. Up to v1.6.0 they exit with status 0.

Two Python clients changed:

- `AsyncSession` raises a failure that is not an HTTP error, such as a reply that is not JSON, as `Session` does. Up to v1.6.0 it logs the failure and returns a partial result.
- `Overview` uses the `transport` that you pass, so you can [test it without a Server](<https://www.opencadc.org/canfar/edge/client/client/index.md#test-without-a-server>). Up to v1.6.0 it replaces your transport and sends real requests.

The other changes protect your logins and make errors shorter:

- An invalid launch option or `CANFAR_*` variable gives a short error. Up to v1.6.0 the client prints a long traceback, which can show the value of `CANFAR_TOKEN`.
- In Python, an error about a client setting, such as a `token` without a `url`, no longer shows the values that you passed.
- A debug log holds the address of each request without its query. Up to v1.6.0 it holds the `--env` values of every launch, so [check such a log before you share it](<https://www.opencadc.org/canfar/edge/client/bug-reports/index.md#redact>).
- When no Server is active, `canfar ps`, `canfar stats`, `canfar prune`, and `canfar image ls` say what is wrong and what to run. Up to v1.6.0 they print a traceback.
- Programs that run at the same time can share one OpenID Connect (OIDC) login. A token refresh saves only the tokens, so it no longer undoes settings, a login or a logout that another program saved. Each program uses the token that another one refreshed.
- `canfar login`, `canfar auth use`, `canfar server use` and `canfar server ls` send `CANFAR_TOKEN` and `CANFAR_CERTIFICATE` only to [the address in `CANFAR_URL`](<https://www.opencadc.org/canfar/edge/client/configuration/index.md#variables>). Up to v1.6.0 they send them to every Server that they ask, so unset both variables before you log in to another Identity Provider.
- An error about the configuration file never shows a registry secret or a client secret.
- The client reads the expiry from the certificate file. Up to v1.6.0 it reports a renewed certificate as expired until you run `canfar login cadc`.
- `canfar login cadc` makes the certificate file private before it writes the key into it.

These commands and settings changed too:

- `canfar logs` keeps text in square brackets, and names such as `:smile:`. Up to v1.6.0 it can drop the first and turns the second into an emoji.
- `canfar stats`, `canfar image ls` and `canfar prune` print a short error for a failed request, and `canfar prune` does so for an invalid regular expression. Up to v1.6.0 they print a traceback.
- `canfar open` prints the address when it finds no web browser. Up to v1.6.0 it says that it opened the Session.
- An empty `CANFAR_*` variable counts as not set, and `CANFAR_VERSION` has no effect.

> [!NOTE]
>
> **Try the development branch**
>
> To test unreleased changes, use a separate checkout with its own environment. You need Git and uv.
>
> On your computer
>
> ```bash
> git clone --branch main https://github.com/opencadc/canfar.git canfar-preview
> cd canfar-preview
> uv sync
> source .venv/bin/activate
> canfar --help
> ```
>
> The line with `activate` is for a shell on macOS or Linux. In another shell, put `uv run` before each command in the checkout, as in `uv run canfar ps`. A checkout can print the version of the last release. To see whether a feature is there, read the help of its command, such as `canfar create --help`.
>
> The checkout uses your normal `~/.canfar/config.yaml` and can upgrade it. An older client then cannot read the file. Read the [Upgrade Guide](<https://www.opencadc.org/canfar/edge/client/migration/index.md>) first.

## v1.6.0

Released on November 30, 2026. [Upgrade from v1.5 to v1.6](<https://www.opencadc.org/canfar/edge/client/migration/index.md#upgrade-from-v15-to-v16>) has the steps.

- **Python 3.11 or later.** The client no longer installs on Python 3.10.
- **Configuration schema version 3.** The first run rewrites your configuration file, deletes its `registry` block, and keeps no backup. Older clients cannot read the new file, and ask you to reset it.
- **CLI extensions.** An installed package can [add a command to `canfar`](<https://www.opencadc.org/canfar/edge/cli/extensions/index.md>). The root help and the shell completion list its name, and the client loads it only when you run it.
- **Typer 0.29.** `canfar create` works with Typer 0.29, which the client now requires.

### Private Container Images

The client [launches images from private projects](<https://www.opencadc.org/canfar/edge/platform/containers/registry/index.md#private>) of a Container Registry:

- `canfar registry login HOST` saves one credential for each registry host. The secret comes from a hidden prompt or `--secret-stdin`, never from an argument, and no command prints it. `canfar registry ls` and `canfar registry logout` list and remove the credentials.
- `canfar create --private` and `create(private=True)` send the credential of the image host with the launch. A public launch sends no registry credential.
- If the host has no saved credential, the client sends `CANFAR_REGISTRY__USERNAME` and `CANFAR_REGISTRY__SECRET`.
- A private image must name its registry host, as in `images.canfar.net/PROJECT/IMAGE:TAG`. Only public short names, such as `skaha/astroml`, still get `images.canfar.net`.

## v1.5.2

[Released](<https://github.com/opencadc/canfar/releases/tag/v1.5.2>) on October 23, 2026. It corrects the `vault` path in the help of `canfar data`, and the date of platform release 2026.3 in the documentation.

> [!WARNING]
>
> **A new installation of v1.5 cannot run `canfar create`**
>
> The installer adds Typer 0.29, which v1.5.0 to v1.5.2 do not support, and `canfar create` ends with `ModuleNotFoundError`. Install v1.6.0 or later.

## v1.5.1

Released on October 22, 2026. It is the first v1.5 release on the Python Package Index (PyPI).

The storage packages `vosfs` 0.12.0 or later and `fss-cli` 0.11.1 or later now come from PyPI. Their source is [opencadc/fsspec-tools](<https://github.com/opencadc/fsspec-tools>). The import name of `fss-cli` is `fss_cli`. Development checkouts before v1.5.0 had the package `fsspec-cli` with the import name `fsspec_cli`. For a development installation, `uv.lock` records the exact versions and hashes.

## v1.5.0

Released on GitHub on October 20, 2026. PyPI has no v1.5.0. Install v1.6.0 or later to get these changes. [Upgrade from v1.4.1](<https://www.opencadc.org/canfar/edge/client/migration/index.md#upgrade-from-v141>) lists what to change in your scripts.

### Copy and read research data

The [`canfar data`](<https://www.opencadc.org/canfar/edge/cli/data/index.md>) commands and the Python module [`canfar.storage`](<https://www.opencadc.org/canfar/edge/client/data/index.md>) are new, and in beta.

- `canfar data` lists, inspects, copies, moves, and removes files. Each path is `IDENTIFIER:/PATH`, and a path without an identifier is an error. `local` is the computer that runs the command, and `arc` and `vault` are the storage of the default Server.
- `canfar data cp -R` copies a directory. If the destination existed before the first run, you can run the same command again, and it skips each file whose contents are the same.
- The data commands cannot remove a directory with its contents, or move a file from one storage to another.
- In Python, `canfar.storage.identifiers()` lists the storage, and `filesystem(identifier)` opens it through fsspec.
- `arc` and `vault` need a CADC login, even when your Sessions run on a Server of the SKA Regional Centre Network (SRCNet).

### Log in from Python and choose where to run

`canfar.login()` and `canfar.alogin()` log you in from Python. For SRCNet they run the OIDC device login, where you approve the request on a web page of your Identity Provider (IDP).

- A Python login saves the Authentication Record and the Servers, and returns `True`. It keeps an existing record unless you pass `force=True`. It does not change the active login or Server, so [select both afterwards](<https://www.opencadc.org/canfar/edge/cli/authentication-contexts/index.md#python>).
- `canfar login cadc` keeps a certificate that is still valid, and asks for your username and password when it has expired. `canfar login srcnet` starts a new device login each time, shows a QR code, and tries to open your browser.
- A `token` or `certificate` that you pass to a client [replaces the saved login](<https://www.opencadc.org/canfar/edge/client/client/index.md#credentials>) for that client only, with its refresh and expiry checks.

### See which Servers connect and what they offer

`canfar login` checks each Server on its own, so a slow Server no longer holds back the others.

- With several Servers, the command [shows one square for each Server](<https://www.opencadc.org/canfar/edge/cli/authentication-contexts/index.md#log-in>) and counts the results. With one Server, it prints only a summary.
- A Server that an earlier login saved stays saved when it does not answer this time.
- The time of each registry request is a log record of level `INFO`, and no longer appears on the console.
- `canfar server ls` shows [the limits that each Server advertises](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#server-limits>), and `canfar server ls -o json` returns them under `resources`. A limit that the Server does not advertise stays unknown.
- `canfar create` refuses a `--cpu`, `--memory`, or `--gpu` value outside the limits of the active Server, before it sends the request.

### Renew Sessions and raise on failures

The Session clients gained three features, and three older calls became stricter:

- `canfar renew SESSION_ID...`, `Session.renew()`, and `AsyncSession.renew()` reset the lifetime of Sessions. The methods return `dict[str, bool]`, like `destroy()`.
- `create`, `info`, `logs`, `events`, `destroy`, `destroy_with`, and `renew` take `errors="ignore"`, the default, or [`errors="raise"`](<https://www.opencadc.org/canfar/edge/client/session/index.md#raise-on-failures>).
- `HTTPClient` and the Session clients take your own `transport` for requests with a token, and never close it. Use it to [share connections](<https://www.opencadc.org/canfar/edge/client/client/index.md#share-connections>) or to [test without a Server](<https://www.opencadc.org/canfar/edge/client/client/index.md#test-without-a-server>).
- One `create` call takes [at most 256 replicas](<https://www.opencadc.org/canfar/edge/client/migration/index.md#request-at-most-256-replicas>), down from 512.
- [`fetch()` takes only `kind` and `status`](<https://www.opencadc.org/canfar/edge/client/migration/index.md#replace-removed-helper-apis>). `view="all"` and the type `View` are gone. `stats()`, `logs()`, and `events()` work as before.
- `kind` and `status` of `AsyncSession.destroy_with()` are keyword-only, as they are in `Session`.

### Update scripts and configuration

The [Upgrade Guide](<https://www.opencadc.org/canfar/edge/client/migration/index.md#upgrade-from-v141>) has the old and the new form of each changed command, setting, import and Server field. v1.5 also made these changes:

- `canfar create --dry-run` shows the request, and does not combine with `-o`.
- `canfar login` and `canfar auth use` list the choices by number, and you type a number.
- `canfar feedback` prints the link for feedback. It needs no login and no valid configuration.
- `console.banner` turns the line that names the active Server on or off. Commands with machine output leave that line out. The setting `console.file` is gone.
- On its first run, v1.5 rewrites a version 1 configuration file as version 2.
- `--log-level`, `-v` for one line per reply of the Server, and `-vv` for debugging [stand before the command](<https://www.opencadc.org/canfar/edge/cli/logging/index.md>). `--log-file PATH` also writes the log to a rotating JSON Lines file. Python programs use the standard `logging` module and `canfar.configure_logging()`.
- The client requires `httpx2` 2.0.0 or later and Authlib 1.8.0 or later. It no longer installs [`cadcutils`](<https://www.opencadc.org/canfar/edge/client/migration/index.md#install-cadcutils-for-cadc-tools>), `questionary`, or `click`. v1.5 still runs on Python 3.10.

## v1.4.1 and older

The [changelog](<https://www.opencadc.org/canfar/edge/changelog/index.md>) lists the changes of every release. If your scripts still import `skaha`, follow [Migrate from the older skaha package](<https://www.opencadc.org/canfar/edge/client/migration/index.md#migrate-from-the-older-skaha-package>).
