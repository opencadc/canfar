---
icon: lucide/square-terminal
---

<div id="cli-reference"></div>

# CLI commands

The `canfar` command launches and manages Sessions, copies files, and keeps your logins and settings.

!!! info "Newer than v1.6.0"

    These behaviours came after v1.6.0:

    - `canfar delete` and `canfar prune` name the Sessions that they could not delete, and exit with 1.
    - `canfar prune` deletes `Completed` Sessions by default. v1.6.0 selects `Succeeded`.
    - `canfar info`, `open`, `events`, `logs` and `delete` exit with 1 when no Server is active. In v1.6.0 they
      exit with 0.
    - An invalid client setting, such as `CANFAR_TIMEOUT`, gives one line for each problem. v1.6.0 prints a Python
      traceback.

Words in capitals, such as `SESSION_ID`, stand for your own values. `--help` after `canfar` or after any command
prints the options of the client that you have installed.

<span id="canonical-commands"></span>

## Commands by task

| Task | Command |
| --- | --- |
| Log in and select a Server | [`canfar login`](#canfar-login) |
| Show, select or delete saved logins | [`canfar auth show`](#canfar-auth-show), [`auth ls`](#canfar-auth-ls), [`auth use`](#canfar-auth-use), [`auth rm`](#canfar-auth-rm), [`auth purge`](#canfar-auth-purge) |
| List the Servers, or select another one | [`canfar server ls`](#canfar-server-ls), [`server use`](#canfar-server-use) |
| List, copy and delete files | [`canfar data`](data.md) |
| Launch a Session | [`canfar create`](#canfar-create) |
| List your Sessions | [`canfar ps`](#canfar-ps) |
| Find out why a Session does not start | [`canfar events`](#canfar-events) |
| Read the details or the output of a Session | [`canfar info`](#canfar-info), [`canfar logs`](#canfar-logs) |
| Open a Session in your browser | [`canfar open`](#canfar-open) |
| Renew a Session before it expires | [`canfar renew`](#canfar-renew) |
| Delete Sessions by ID, or by name | [`canfar delete`](#canfar-delete), [`canfar prune`](#canfar-prune) |
| See the load and the limits of the Server | [`canfar stats`](#canfar-stats) |
| List Container Images | [`canfar image ls`](#canfar-image-ls) |
| Save a credential for private images | [`canfar registry login`](#canfar-registry-login), [`registry logout`](#canfar-registry-logout), [`registry ls`](#canfar-registry-ls) |
| Show or change settings | [`canfar config show`](#canfar-config-show), [`config get`](#canfar-config-get), [`config set`](#canfar-config-set), [`config path`](#canfar-config-path) |
| Print the version, or the link for help | [`canfar version`](#canfar-version), [`canfar feedback`](#canfar-feedback) |

A [CLI extension](extensions.md) that you install adds a command with options of its own. `canfar --help` lists
it under Extensions.

<span id="root-logging-controls"></span>
<span id="root-logging-options"></span>

## Root options { #root-options }

Root options stand between `canfar` and the command, and set which [log messages](logging.md) you see.

```text
canfar [ROOT OPTIONS] COMMAND [ARGUMENTS] [OPTIONS]
```

| Option | Value | Meaning |
| --- | --- | --- |
| `--log-level` | `critical`, `error`, `warning`, `info` or `debug` | Show log messages of this level and above. Upper and lower case both work. |
| `-v` | | Show progress, which is the level `info`. Write `-vv` for the level `debug`. |
| `--log-file` | `PATH` | Also write the log to this file, as JSON Lines. |

`canfar --install-completion` sets up the completion of commands in your shell. `canfar --show-completion` prints
the script for it.

## Authentication and Servers

[Log in and select a Server](authentication-contexts.md) shows these commands as tasks.

<span id="login"></span>

### `canfar login` { #canfar-login }

Log in to an Identity Provider (IDP), find its Servers, and select one.

```text
canfar login [OPTIONS] [IDP]
```

| Argument or option | Value | Meaning |
| --- | --- | --- |
| `IDP` | `cadc` or `srcnet` | Identity Provider. Without it, the command asks you to choose. |
| `--force`, `-f` | | Get a new CADC certificate even when the current one is valid. `srcnet` always starts a new login. |
| `--dev` | | Also look for development Servers. |
| `--timeout`, `-t` | 1 to 300, default `10` | Seconds that each request may wait. |

While the command checks several Servers, it draws one square for each of them and counts those that answered, timed
out, were unreachable, or failed. After a timeout, it names a command with twice the timeout.
[Read the result of the Server check](authentication-contexts.md#discovery-outcomes) explains the squares.

<span id="authentication"></span>
<span id="canfar-auth"></span>

### `canfar auth show` { #canfar-auth-show }

Show the active Authentication Record and its Server. `canfar auth` alone does the same.

```text
canfar auth show [OPTIONS]
```

| Option | Value | Meaning |
| --- | --- | --- |
| `--output`, `-o` | `json` or `yaml` | Print the record as JSON or YAML. |

A new installation shows the record `cadc` and the Server `canfar` before any login, and the command does not read
your certificate. To test a login, run `canfar ps`.

### `canfar auth ls` { #canfar-auth-ls }

List your Authentication Records, and mark the active one.

```text
canfar auth ls [OPTIONS]
```

| Option | Value | Meaning |
| --- | --- | --- |
| `--output`, `-o` | `json` or `yaml` | Print the records as JSON or YAML. |

### `canfar auth use` { #canfar-auth-use }

Make another saved login the active one, together with a Server.

```text
canfar auth use IDP
```

The command keeps the active Server if it belongs to this IDP. Otherwise it selects the Server that you used last
with this IDP, or the only one. If there are several and you used none, it asks. It checks the new Server as
[`canfar server use`](#canfar-server-use) does.

### `canfar auth rm` { #canfar-auth-rm }

Delete one Authentication Record and the Servers of its IDP.

```text
canfar auth rm [OPTIONS] IDP
```

| Option | Value | Meaning |
| --- | --- | --- |
| `--force`, `-f` | | Delete the active record without asking. The command asks for no other record. |

When you delete the active record, another record becomes active, without a Server. Run
`canfar server use SERVER_NAME` next. When you delete your only record, everything returns to the defaults: the
record `cadc` and the Server `canfar`. The certificate file stays on your disk.

### `canfar auth purge` { #canfar-auth-purge }

Delete all Authentication Records and their Servers, and return to the defaults `cadc` and `canfar`.

```text
canfar auth purge --force
```

| Option | Value | Meaning |
| --- | --- | --- |
| `--force` | | Required. Without it, the command changes nothing and exits with 1. |

Your registry credentials, your console settings and your certificate files stay.

<span id="server-selection"></span>
<span id="canfar-server"></span>

### `canfar server ls` { #canfar-server-ls }

List the Servers of the active IDP with their limits. If none is saved, the command looks for them first.

```text
canfar server ls [OPTIONS]
```

| Option | Value | Meaning |
| --- | --- | --- |
| `--output`, `-o` | `json` or `yaml` | Print the Servers as JSON or YAML. |

The table shows the [flexible and fixed ranges](../platform/sessions/limits.md#server-limits) for CPU cores and
memory, the GPUs, and the number of interactive Sessions that you may run. A limit is `unknown` until
`canfar login` or `canfar server use` has asked that Server. With `-o`, the limits stand under `resources`, which
is `null` while they are unknown.

### `canfar server use` { #canfar-server-use }

Select the active Server by its Server Name, or by its URI in the registry of the International Virtual Observatory
Alliance (IVOA), such as `ivo://cadc.nrc.ca/skaha`.

```text
canfar server use SERVER_NAME
```

Before it saves, the command contacts the Server and its storage, and the registry of the IDP if that storage is not
saved yet. If one of them does not answer within 2 seconds, the command fails and changes nothing. For a name that is
not saved, it looks for Servers again.

## Data

[`canfar data`](data.md) lists, reads, copies and deletes files in remote storage. Each path is `IDENTIFIER:/PATH`,
such as `arc:/home/USERNAME/file.fits`.

The data commands have been in beta since v1.5.0. Their help says so, and their output does not.

## Sessions

[Launch and manage Sessions](../platform/sessions/manage.md) shows these commands as tasks.

<span id="create"></span>

### `canfar create` { #canfar-create }

Launch one Session, or several replicas of it, from a Container Image.

```text
canfar create [OPTIONS] KIND IMAGE [-- CMD [ARGS]...]
```

| Argument or option | Value | Meaning |
| --- | --- | --- |
| `KIND` | `desktop`, `notebook`, `carta`, `headless`, `firefly` or `contributed` | Session Kind. |
| `IMAGE` | `PROJECT/IMAGE:TAG`, or `HOST/PROJECT/IMAGE:TAG` | Container Image. Without `HOST`, the client adds `images.canfar.net`. Without `TAG`, it adds `latest`. A name without `PROJECT`, such as `astroml`, fails with exit code 1. |
| `CMD [ARGS]...` | after `--` | Command that a `headless` Session runs, with its arguments. |
| `--name`, `-n` | letters, digits and hyphens | Name of the Session. The default is the surname of a scientist, picked at random. |
| `--cpu`, `-c` | 1 to 256 | Number of CPU cores. |
| `--memory`, `-m` | 1 to 512 | Memory in GB. |
| `--gpu`, `-g` | 1 to 28 | Number of GPUs. Without it, the Session has none. |
| `--env`, `-e` | `KEY=VALUE` | Environment variable for a `headless` Session. Repeat the option for more. |
| `--replicas`, `-r` | 1 to 256, default `1` | Number of Sessions to launch. `desktop` and `firefly` allow only 1. |
| `--private` | | Send your registry credential, for a private image. `IMAGE` must name its `HOST`. |
| `--dry-run` | | Check and print the request, with the `--env` values. It contacts no Server, so it does not check that the image exists. |
| `--debug` | | Print the request on standard error, then send it. It prints the `--env` values. |
| `--output`, `-o` | `json` or `yaml` | Print the IDs of the new Sessions as a list. |

- **Flexible or fixed.** Without `--cpu` and `--memory`, the Session is
  [flexible](../platform/sessions/limits.md#flexible-and-fixed). For `desktop` and `firefly`,
  [the Server sets the size](../platform/sessions/limits.md#client-limits), and `--cpu` and `--memory` have no
  effect.
- **Ranges follow the Server.** When the client knows the limits of the active Server, it narrows the ranges of
  `--cpu`, `--memory` and `--gpu` to them. `canfar create --help` then shows the ranges, and how far a flexible
  Session can grow, such as `[default: flexible ≤ 16]`.
- **A value outside its range** is a usage error with exit code 2, before any request and even with `--dry-run`.
  When the Server offers no GPU, the client accepts only `--gpu 0`. A Server can also
  [offer GPUs that it does not have](../platform/sessions/limits.md#gpus).
- **Your command starts after `--`.** Everything after it belongs to your command, also words that look like
  options of `canfar`. `canfar create headless skaha/astroml:latest -- python run.py --debug` passes `--debug` to
  the script. Put `-o` before `--`. The Server splits the command at each space, so
  [an argument with spaces breaks apart](../platform/sessions/batch.md#run-one-script).
- **Only `headless` takes a command and `--env`.** For every other kind, the command fails with exit code 1.
- **[Replicas](../platform/sessions/batch.md#replicas).** `--replicas 3 --name reduce` launches `reduce-1`,
  `reduce-2` and `reduce-3`.
- **[Private images](../platform/containers/registry.md#private).** `--private` sends the credential that
  `canfar registry login` saved for the host of the image, or else `CANFAR_REGISTRY__USERNAME` and
  `CANFAR_REGISTRY__SECRET`. With neither, the command fails before any request. It never asks for a secret. The
  first part of the name counts as the host when it holds a `.` or a `:`, or is `localhost`. The credential
  travels in the header `X-Skaha-Registry-Auth` of the launch request, and of no other request.
- **Success means accepted.** When the command returns, the Server has accepted the request, and the Session is
  [`Pending`](../platform/sessions/manage.md#status).
- **A failed launch** prints `Failed to create session(s).` and a general hint. To see
  [the reason of the Server](../client/bug-reports.md#create-fails), put `-vv` before `create`. Run
  `canfar ps --all` before you launch again, because the Server can have accepted the first request.

<span id="list-sessions"></span>

### `canfar ps` { #canfar-ps }

List your Sessions. Without options, the list holds the `Pending` and `Running` ones.

```text
canfar ps [OPTIONS]
```

| Option | Value | Meaning |
| --- | --- | --- |
| `--all`, `-a` | | Include every status. |
| `--quiet`, `-q` | | Print only the Session IDs. |
| `--kind`, `-k` | `desktop`, `notebook`, `carta`, `headless`, `firefly`, `desktop-app` or `contributed` | List only Sessions of this kind. |
| `--status`, `-s` | `Pending`, `Running`, `Terminating`, `Succeeded`, `Completed`, `Error` or `Failed` | List only Sessions with this status. The names are case-sensitive. |
| `--debug` | | Warn on standard error about values that are missing or unreadable in the reply. No effect with `-q` or `-o`. |
| `--output`, `-o` | `json` or `yaml` | Print the Sessions as a list of objects. |

- **A finished status also needs `--all`.** The Server filters by `--kind` and `--status`. Without `--all`, the
  client then drops every status except `Pending` and `Running`, so `canfar ps --status Completed` lists nothing.
  Run `canfar ps --all --status Completed`.
- **`-q` is for people.** Its first line names the active Server, such as `@canfar`. In a script, read the IDs with
  `canfar ps -o json | jq -r '.[].id'`.

<span id="inspect-open-and-remove"></span>
<span id="inspect-and-clean-up"></span>

### `canfar events` { #canfar-events }

Show the events that the Server recorded for each Session, such as scheduling and the download of the image.

```text
canfar events SESSION_ID...
```

For a failed request or an unknown ID, the command prints `No events found for the specified session(s).` and
exits with 0. `-v` before `events` shows the HTTP status.

### `canfar info` { #canfar-info }

Show the details of each Session: name, status, kind, image, start and expiry time, address, and resource use.

```text
canfar info [OPTIONS] SESSION_ID...
```

| Option | Value | Meaning |
| --- | --- | --- |
| `--debug` | | Warn on standard error about values that are missing or unreadable in the reply. |

For a failed request or an unknown ID, the command prints `No information found for the specified session(s).`
and exits with 0. With several IDs, it shows those that it found and does not name the others. `-v` before `info`
shows the HTTP status.

### `canfar open` { #canfar-open }

Open each Session in a new tab of your web browser.

```text
canfar open SESSION_ID...
```

A Session that is not `Running` stays closed, and the command still exits with 0. A `headless` Session has no
address to open.

### `canfar logs` { #canfar-logs }

Print the log of each Session, which holds the output of its program.

```text
canfar logs SESSION_ID...
```

For a failed request, the command prints `No logs found for the specified session(s).` and exits with 0.

### `canfar renew` { #canfar-renew }

Renew Sessions at once, without a question.

```text
canfar renew SESSION_ID...
```

The Server gives the Session its configured lifetime, counted from now. If the Session has more time left than
that, nothing changes. The command names a Session that it could not renew on standard error, and still exits with
0. See [Renew a Session](../platform/sessions/manage.md#renew).

!!! danger "A deleted Session takes `/scratch` with it"

    `canfar delete` and `canfar prune` also delete the files in `/scratch`, the logs and the events, and you cannot
    get them back. Copy your results to `/arc` first.

### `canfar delete` { #canfar-delete }

Delete Sessions by ID. The command asks before it deletes.

```text
canfar delete [OPTIONS] SESSION_ID...
```

| Option | Value | Meaning |
| --- | --- | --- |
| `--force`, `-f` | | Delete without asking. |

- **The answer No** deletes nothing and exits with 0. In a script, add `--force`, because the command fails
  without a terminal to answer.
- **Result.** The command prints the number of Sessions that the Server deleted. It names each Session that
  remains on standard error, and then exits with 1.
- **Check the ID first.** The Server also reports success for an ID that does not exist.

### `canfar prune` { #canfar-prune }

Delete Sessions by the start of their names, their kind and their status. The command does not ask.

```text
canfar prune PREFIX [KIND] [STATUS]
```

| Argument | Value | Meaning |
| --- | --- | --- |
| `PREFIX` | text, or a regular expression | Start of the Session names. The Server stores names in lower case, so `Cal-` matches nothing. |
| `KIND` | `desktop`, `notebook`, `carta`, `headless`, `firefly` or `contributed` | Delete only Sessions of this kind. The default is `headless`. |
| `STATUS` | a status name of [`canfar ps`](#canfar-ps) | Delete only Sessions with this status. The default is `Completed`. |

`canfar prune cal-` therefore deletes your `Completed` `headless` Sessions whose names start with `cal-`, and no
others.

- **Other kinds and statuses.** Name them, as in `canfar prune cal- headless Failed`. Kind and status are
  case-sensitive.
- **Regular expressions.** A `PREFIX` with one of the characters `.^$*+?{}[]()|` is a regular expression, and it
  matches anywhere in the name. `canfar prune 'notebook.*' notebook Running` also deletes `my-notebook-1`. Start
  the expression with `^` to match from the start of the name.
- **No shell patterns.** `name-*` means `name` followed by any number of hyphens. Put quotes around an expression,
  so that your shell does not expand it.
- **Result.** The command prints the number of deleted Sessions. It names each Session that remains on standard
  error, and then exits with 1.

<span id="platform-information"></span>
<span id="images-and-platform-state"></span>

## Platform

### `canfar stats` { #canfar-stats }

Show the load of the active Server and the largest Session that you can request.

```text
canfar stats
```

Under **CPU** and **RAM**, `Usage` is what the Server has set aside for Sessions, not what they use, and `Total` is
what the Server has. The reply has GPU numbers only on some Servers. **Maximum Resource Requests** shows the fixed and
flexible maxima that the client saved for the active Server, or `unknown`. A maximum does not mean that this capacity
is free now.

## Container Images

### `canfar image ls` { #canfar-image-ls }

List the Container Images that the active Server offers.

```text
canfar image ls [OPTIONS]
```

| Option | Value | Meaning |
| --- | --- | --- |
| `--kind`, `-k` | `desktop`, `notebook`, `carta`, `headless`, `firefly`, `desktop-app` or `contributed` | List only images for this kind of Session. |

The column `IMAGE` holds `PROJECT/IMAGE:TAG` without the registry. The title of the table holds the registry host of
the first image. When that host is not `images.canfar.net`, write it in front of the image name for
`canfar create`, as `HOST/PROJECT/IMAGE:TAG`.

<span id="private-container-images"></span>
<span id="canfar-registry"></span>

### `canfar registry login` { #canfar-registry-login }

Save a credential for the [private images](../platform/containers/registry.md#private) of one Container Registry,
or replace the saved one. A public image needs none. Clients from v1.6.0 have the `registry` commands.

```text
canfar registry login [OPTIONS] [HOST]
```

| Argument or option | Value | Meaning |
| --- | --- | --- |
| `HOST` | host of the registry | The default is `images.canfar.net`. One credential per host serves every Server. |
| `--username`, `-u` | `USERNAME` | Your username at the registry. Without it, the command asks. |
| `--secret-stdin` | | Read the secret from standard input, for scripts. The command reads the first line. |

- **The secret** is never an argument. On a terminal, the command asks for it and hides what you type. Without a
  terminal, it needs `--secret-stdin` and `--username`.
- **No check.** The command saves the credential without asking the registry. A wrong secret shows later, as a
  failed download of the image in `canfar events SESSION_ID`.

```bash title="In a script"
printf %s SECRET | canfar registry login images.canfar.net -u USERNAME --secret-stdin
```

### `canfar registry logout` { #canfar-registry-logout }

Delete the saved credential of one Container Registry.

```text
canfar registry logout [HOST]
```

Without `HOST`, the command uses `images.canfar.net`. If no credential is saved for the host, it says so and exits
with 0. It warns you when the two [registry variables](../client/configuration.md#variables) still supply a
credential.

### `canfar registry ls` { #canfar-registry-ls }

List your registry credentials with host, username and source, and never the secret.

```text
canfar registry ls [OPTIONS]
```

| Option | Value | Meaning |
| --- | --- | --- |
| `--output`, `-o` | `json` or `yaml` | Print the credentials as JSON or YAML. |

The source is `saved`, or `env` for the two environment variables. A row with the source `env` has the host `*`,
and serves every host that has no saved credential.

## Client

<span id="data-and-configuration"></span>
<span id="client-configuration"></span>

### `canfar config show` { #canfar-config-show }

Show the whole [configuration](../client/configuration.md#keys), with each secret as `**********`.

```text
canfar config show [OPTIONS]
```

| Option | Value | Meaning |
| --- | --- | --- |
| `--output`, `-o` | `json` or `yaml` | Print the configuration as JSON or YAML. |

### `canfar config get` { #canfar-config-get }

Show one setting. `KEY` is a path with dots, such as `console.width` or `active.server`.

```text
canfar config get [OPTIONS] KEY
```

| Option | Value | Meaning |
| --- | --- | --- |
| `--output`, `-o` | `json` or `yaml` | Print the value as JSON or YAML. |

### `canfar config set` { #canfar-config-set }

Change one setting and save the file. The client reads `VALUE` as [YAML](../client/configuration.md#edit).

```text
canfar config set KEY VALUE
```

An invalid value changes nothing, and the command exits with 1.

### `canfar config path` { #canfar-config-path }

Print the path of the configuration file.

```text
canfar config path
```

### `canfar version` { #canfar-version }

Print the version of the client.

```text
canfar version [OPTIONS]
```

| Option | Value | Meaning |
| --- | --- | --- |
| `--debug` | | Also print the Python version, the operating system, the installation and the main dependencies, for a bug report. |

The path of the Python program in the `--debug` output can hold your username. Read it before you share it.

<span id="help-and-feedback"></span>

### `canfar feedback` { #canfar-feedback }

Print the link for problems, questions, ideas and feedback on the documentation. Clients from v1.5.0 have it.

```text
canfar feedback
```

The command prints `https://github.com/opencadc/canfar/issues/new/choose` and nothing else. It needs no login,
reads no configuration, opens no browser and sends nothing.
[Troubleshooting and bug reports](../client/bug-reports.md#report) says what to write.

<span id="machine-output-contract"></span>

## Machine output { #machine-output }

Nine commands print JSON or YAML when you add `-o json` or `-o yaml`: `canfar auth`, `canfar auth show`,
`canfar auth ls`, `canfar server ls`, `canfar create`, `canfar ps`, `canfar registry ls`, `canfar config show` and
`canfar config get`. Every other command rejects `-o`.

- **Standard output** holds only the result, without the Server line. Logs, warnings and errors go to standard
  error.
- **No envelope.** `canfar create` prints a list of Session IDs, and `canfar ps` prints a list of Session objects.
- **Place.** Put `-o` after the command that owns it, and for `canfar create` before `--`. `--json` and `--yaml`
  are no options.

To keep the ID of a new Session in a shell variable, read the first item of the list. This example uses `jq`:

```bash title="On your computer"
ID=$(canfar create headless skaha/astroml:latest -o json \
  -- python /arc/projects/PROJECT/run.py | jq -r '.[0]')
canfar info "$ID"
```

When such a command fails, standard output stays empty and the exit code is 1. Standard error holds one object with
`code`, `message` and `hint`, in the format that you asked for:

```json
{"code": "authentication.required", "message": "Not authenticated with 'cadc'.\nReason: X.509 certificate has not been issued.", "hint": "Run `canfar login cadc` and retry."}
```

In a script, test the [`code`](#error-codes). The codes are stable, and the wording of `message` and `hint` can
change.

Without `-o`, most commands first print a line that names the active Server, such as `@canfar`. The output of
`canfar config path` therefore has two lines. In a script, turn the line off with
`canfar config set console.banner false`, or use a command with `-o`.

<span id="failures-and-exit-status"></span>

## Exit codes { #exit-codes }

| Code | Meaning |
| --- | --- |
| 0 | The command did its work, or it had nothing to do. |
| 1 | The command failed, and standard error says why. |
| 2 | Usage error: the command line or a logging setting is invalid, and nothing ran. |
| 130 | You stopped the command with Ctrl-C. |

Exit code 0 does not always mean success:

- `canfar create` launched only some of the replicas. It does not say how many failed, so count the IDs.
- `canfar renew` failed to renew a Session, or you are not logged in.
- `canfar info`, `canfar events`, `canfar logs` or `canfar open` got no reply for a Session.
- You answered No to `canfar delete` or `canfar auth rm`.
- You cancelled the choice of an IDP or a Server in `canfar login`, or its input ended there. Nothing is saved
  then.

Most failures with exit code 1 give a message and a hint. A failure that the client does not expect ends in a
Python traceback. A failed request of `canfar stats`, `canfar image ls` or `canfar prune` is such a case, and so
is a `PREFIX` that is not a valid regular expression.

Exit code 2 covers these cases. The first three give plain text, even with `-o`:

- An unknown option, a missing argument, or a value outside its range.
- `--dry-run` or `-q` together with `-o`.
- `-o` before the subcommand of `canfar auth`.
- An invalid `CANFAR_LOGLEVEL`, or a `--log-file` that is `-` or a directory. These two have an
  [error code](#error-codes).

[`canfar data`](data.md) has more exit codes.

## Error codes { #error-codes }

With `-o`, a failed command prints one of these codes on standard error.

| Code | Meaning | What to do |
| --- | --- | --- |
| `authentication.required` | You have no login that the client can use, or the client could not refresh your login. | Run `canfar login IDP`. |
| `authentication.credential_missing` | A login from Python got no credential. Either the login in the browser did not finish in time, or no CADC certificate exists. | Finish the login in the browser in time. For `cadc`, run `canfar login cadc` first. |
| `authentication.expired` | Your saved certificate or token has expired. | Run `canfar login IDP`. |
| `authentication.credential_invalid` | The client cannot use the saved credential, such as a file that is not a certificate. | Run `canfar login IDP`. For `cadc`, add `--force`. |
| `server.discovery_failed` | The search for Servers failed, because no registry of Servers answered. | Check your network, then run `canfar login IDP` with a longer `--timeout`. |
| `server.none_available` | No Server is active, or the search found none. | Run `canfar server ls`, then `canfar server use SERVER_NAME`. |
| `config.invalid` | The client cannot read the configuration file. | Correct the file, or delete it and log in again. |
| `logging.invalid_env_value` | `CANFAR_LOGLEVEL` holds no level. The command exits with 2 before it starts. | Set it to a level, or remove it. |
| `logging.invalid_file_path` | `--log-file` is `-` or a directory. The command exits with 2 before it starts. | Name a file. |
| `logging.file_sink_unavailable` | A warning that the client cannot write the log file. The command goes on and logs to standard error. | Check the path and its permissions. |
| `transport.failure` | A request to the Server or the IDP failed, or the client could not read the reply. | Run the command again with `-v` before it, and read the HTTP status. Without a status in the log, the Server did not answer. |
| `command.validation_failed` | The client rejected a launch setting, a `CANFAR_*` variable, or the key of `canfar config get`. A private launch without a credential also gives this code. | Read `message`. For a launch, run the command without `-o`, because the message then names the setting. |
| `command.cancelled` | You stopped `canfar create` with Ctrl-C. The exit code is 130. | Run `canfar ps --all` before you launch again. |

Not every failure has a code. `canfar logs`, `canfar delete` and `canfar renew` report a missing login in their own
words and without a hint. A usage error has no code either.
