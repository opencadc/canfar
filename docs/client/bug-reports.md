---
icon: lucide/bug
---

<div id="bug-reports"></div>

# Troubleshoot the client and report bugs

Find the message that the `canfar` client printed, and follow its repair. If the problem remains, report it, and
remove private data from what you attach.

!!! info "Messages up to v1.6.0"

    The messages below are those of the client after v1.6.0. Up to v1.6.0, a rejected setting and a missing Server
    end in a Python traceback, with the same reason near its end. When no Server is active, `canfar info`,
    `events`, `open` and `logs` say there that they found nothing, and `canfar delete` reports success. A debug log
    also holds the `--env` values of each launch there.

For a Session that stays `Pending`, does not open, or lost its files, see
[Troubleshooting and support](../platform/support/index.md).

## Find your message

| The client prints | Go to |
| --- | --- |
| `command not found`, or `No module named 'canfar'` | [Installation problems](#install-problems) |
| `CANFAR config error:` | [Installation problems](#install-problems) |
| `Not authenticated with 'cadc'.` | [Login problems](#login-problems) |
| `Auth Context 'cadc' invalid.` | [Login problems](#login-problems) |
| `Server not found for Authentication Record: cadc` | [Login problems](#login-problems) |
| `Server URL must be provided when using runtime credentials.` | [Login problems](#login-problems) |
| `Authentication for 'cadc' expired.` | [The certificate has expired](#certificate-expired) |
| `Failed to create session(s).` | [A launch fails](#create-fails) |
| `Error:` and `Check the create arguments and retry.` | [A launch fails](#create-fails) |
| `Unable to list sessions.` | [Timeouts and failed requests](#timeouts) |
| `No information found for the specified session(s).` | [Timeouts and failed requests](#timeouts) |
| A Python traceback that ends in `ReadTimeout`, `ConnectError` or `HTTPStatusError` | [Timeouts and failed requests](#timeouts) |
| `Check the CANFAR_* environment variables and retry.` | [Environment variables](configuration.md#variables) |
| `Invalid value for`, or `No such option` | [Exit codes](../cli/cli-help.md#exit-codes) |
| `logging.invalid_env_value`, or `logging.invalid_file_path` | [When the log setup fails](../cli/logging.md#when-the-setup-fails) |

## Installation problems { #install-problems }

### `command not found`

**Cause.** The client is not installed, or your shell does not look in the directory of the command.

**Repair.** [Install the client](get-started.md#install), then open a new terminal. If the command is still
missing after `uv tool install`, run `uv tool update-shell`, which adds the directory of the tools to your `PATH`.

### `No module named 'canfar'`

**Cause.** You installed the client as a tool with `uv tool` or `pipx`. A tool has its own environment, so your
Python cannot import it.

**Repair.** [Install the client into the environment of your program](get-started.md#install).

### An older version than you expect

**Cause.** The client needs Python 3.11 or later since v1.6.0. On Python 3.10, an installer gives you v1.5.2 or
older.

**Repair.** Create the environment with Python 3.11 or later, and install again.

### `CANFAR config error:`

```text
CANFAR config error:
  version = 9 (expected 3)
If you recently updated canfar, reset the configuration with `rm /home/USERNAME/.canfar/config.yaml`, then run
`canfar login` and try again.
```

**Cause.** The client cannot use its configuration file. Only `canfar feedback` and most help texts still work. The
second line names the key. If a selected login or Server does not exist, that line prints a part of the file
instead, and ends with the reason. That part can hold registry secrets and the client secret of an SRCNet login, so
do not share the text. The usual causes are these:

- An older client reads a file that a newer client wrote. The line then names `version`.
- An edit by hand left invalid YAML or an invalid value.
- A `CANFAR_*` variable that replaces a key holds an invalid value, such as a Server that is not saved.

**Repair.** Correct the key in [the file](configuration.md#file), or remove the variable. If you cannot, delete
the file and run `canfar login`. Deleting the file also deletes your saved logins, your Servers and your registry
credentials. A CADC certificate file stays.

## Login problems { #login-problems }

`canfar logs`, `canfar delete` and `canfar renew` print the same reasons in other words, such as
`Error during deletion: Not authenticated with 'cadc'.`

### `Not authenticated with 'cadc'.`

```text
Not authenticated with 'cadc'.
Reason: X.509 certificate has not been issued.
Run `canfar login cadc` and retry.
```

**Cause.** You have not logged in on this computer, or the certificate file is gone. `canfar auth show` shows the
record `cadc` even then, because a new installation starts with it.

**Repair.** Run `canfar login cadc`.

### `Auth Context 'cadc' invalid.`

```text
Auth Context 'cadc' invalid.
Reason: X.509 certificate cannot be used.
Check the active Authentication Record and retry.
```

**Cause.** The certificate file is damaged, has no key, or is not a certificate. Or you may not read it.

**Repair.** Run `canfar login cadc --force`, which gets a new certificate. `canfar auth show` does not help here,
because it does not read the certificate.

### `Server not found for Authentication Record: cadc`

```text
Server not found for Authentication Record: cadc
Run `canfar server ls`, then `canfar server use NAME`.
```

**Cause.** No Server is active. This happens after you delete the active login with `canfar auth rm`, because
the login that becomes active has no Server yet.

**Repair.** Run `canfar server ls`, then `canfar server use SERVER_NAME`.

### `Server URL must be provided when using runtime credentials.`

**Cause.** `CANFAR_TOKEN` or `CANFAR_CERTIFICATE` is set, and `CANFAR_URL` is not.

**Repair.** To use your saved login, remove the variable with `unset CANFAR_TOKEN`. To use the token, also set
[`CANFAR_URL`](configuration.md#variables) to the address of the Server with its API version.

## The certificate has expired { #certificate-expired }

```text
Authentication for 'cadc' expired.
Reason: X.509 certificate expired.
Run `canfar login cadc` to authenticate again, then retry.
```

**Cause.** The certificate of a CADC login is valid for 30 days, and in a Session on CANFAR for
[7 days](../cli/authentication-contexts.md#cadc).

**Repair.** Run [`canfar login cadc`](../cli/authentication-contexts.md#cadc).

## A launch fails { #create-fails }

### `Error:` and `Check the create arguments and retry.`

**Cause.** The client rejected a setting and sent nothing. The line with `Error:` says which setting.

| The line with `Error:` | Repair |
| --- | --- |
| `invalid image container reference` | Name the image with its project, such as `skaha/astroml:latest`. |
| `cmd, args, env only allowed for headless sessions.` | Use the kind `headless`, or leave out `--env` and the command. |
| `multiple replicas invalid for desktop sessions.` | Launch `desktop` and `firefly` Sessions one at a time. |
| `Invalid env variable` | Write each variable as `KEY=VALUE`. |
| `private images must name their registry host` | Write the image as `HOST/PROJECT/IMAGE:TAG`. The message suggests the full name. |
| `No container registry credential for HOST.` | Run `canfar registry login HOST`. See [Private images](../platform/containers/registry.md#private). |

With `-o json`, the message is `Session request validation failed.`, except for a missing registry credential. Run
the command without `-o` to see the line with `Error:`.

### `Failed to create session(s).`

**Cause.** The Server refused the request, or it did not answer in time. The message and its hint are the same in
both cases, and they do not hold the reason.

**Repair.** Look at `canfar ps --all` first, because the Server can have accepted the request although its reply got
lost. If the Session is not there, run the command again with `-vv` between `canfar` and `create`. Among the lines of
the log, the reason of the Server stands below `HTTP STATUS CODE`.

```bash title="On your computer"
canfar -vv create notebook skaha/astroml:latest
```

```text
DEBUG    POST https://ws-uv.canfar.net/skaha/v1/session
INFO     POST https://ws-uv.canfar.net/skaha/v1/session -> 400
DEBUG    HTTP STATUS CODE -> 400
         image not in a trusted repository
ERROR    Failed to create session: replica 1/1 (HTTPStatusError)
```

Look up the reason under [A launch or a Session fails](../platform/support/index.md#failed). If the last line names
`ReadTimeout` or `ConnectError` in place of `HTTPStatusError`, see [Timeouts](#timeouts). `create --debug` does not
show the reason, because it prints your own request, not the reply of the Server. In Python, see
[Handle failures](examples.md#handle-failures).

## Timeouts and failed requests { #timeouts }

A request that fails or gets no answer looks different in each command:

| Command | What you see |
| --- | --- |
| `canfar create` | `Failed to create session(s).` |
| `canfar ps` | `Unable to list sessions.` |
| `canfar info`, `canfar events`, `canfar logs`, `canfar open` | `No information found for the specified session(s).` or a similar line, and exit code 0 |
| `canfar renew` | `Failed to renew 1 session(s): SESSION_ID`, and exit code 0 |
| `canfar stats`, `canfar image ls`, `canfar prune` | A Python traceback |

**Find the cause.** Put `-v` between `canfar` and the command. The log, or the last line of the traceback, then
names the error:

| In the log | Meaning |
| --- | --- |
| `ReadTimeout` | The Server did not answer within the timeout. |
| `ConnectTimeout`, `ConnectError` | Your computer cannot reach the Server. Check your network. |
| Nothing, after `canfar ps` | One of the two cases above. This command does not name them. |
| `-> 401` | The Server refused your login. [Log in again](../cli/authentication-contexts.md#log-in). |
| `-> 403` | The Server knows your account, but the account may not do this. A new login does not help. [Ask for access](../platform/get-started.md#get-access). |
| `-> 500` and above | The Server has a problem. Try again later, then [contact support](../platform/support/index.md#contact). |

**Repair for a timeout.** Do not launch again at once. The Server can accept a launch although its reply got lost,
and a second launch then gives you two Sessions. Look first, then wait longer:

```bash title="On your computer"
canfar ps --all
CANFAR_TIMEOUT=120 canfar create notebook skaha/astroml:latest
```

[`CANFAR_TIMEOUT`](configuration.md#variables) is the number of seconds that each request waits, 30 by default
and 300 at most. It does not shorten the time that a Session stays `Pending`. The wait for resources and the
download of the image happen on the Server. `canfar login` has its own option `--timeout`, with the default 10.

<span id="before-reporting-a-bug"></span>
<span id="how-to-report-a-bug"></span>
<span id="start-with-a-short-description"></span>

## Report a bug { #report }

The report form on GitHub takes a problem in a few lines.

1. Open the [report form](https://github.com/opencadc/canfar/issues/new/choose). `canfar feedback` prints this
   link in clients from v1.5.0. The command opens no browser, reads no configuration, collects nothing and sends
   nothing.
2. Give the report a title that describes the problem.
3. Say what you tried to do, what happened, and what you expected.
4. Add details if you have them, after you have removed private data from them.

You need not know which part of CANFAR caused the problem, have a complete way to reproduce it, or update the
client first. If you cannot make a short example, describe your workflow, and the maintainers help you to narrow the
problem down. For a question or general feedback, use
[CANFAR Discussions](https://github.com/opencadc/canfar/discussions) instead.
[Where to post](../platform/community/guidelines.md#where-to-post) names the category for each purpose.

!!! danger "Read every log and output before you attach it"

    A report is public. A debug log, `canfar create --debug` and `canfar create --dry-run` can show private data.
    [Remove private data](#redact) first.

<span id="add-details-if-you-have-them"></span>
<span id="create-a-detailed-bug-report"></span>
<span id="what-makes-a-good-bug-report"></span>
<span id="good-bug-reports-include"></span>

These details help. The form requires only the description.

- The commands that you ran.
- The version of the client. `canfar version` prints it.
- Your operating system.
- The part of the error message that you have read and found safe to share.

<span id="gather-system-information"></span>

`canfar version --debug` prints the version, the Python version, the operating system, the installation and the
main dependencies in one block.

<span id="avoid-these-common-issues"></span>

Keep one problem per report. If a report about the same problem exists, add your experience to it, or start a new
report that the maintainers link. The maintainers find out which component a report belongs to, and they keep you
informed.

To fix the bug yourself, read [Contributing](../contributing.md).

<span id="share-diagnostics-selectively"></span>

## Remove private data { #redact }

A report and everything that you attach to it are public. Never attach these:

- A certificate, a token, a password, or a registry secret.
- The whole configuration file. It holds registry secrets and SRCNet tokens as plain text.
- A message that starts with `CANFAR config error:`, before you have read it. It can print registry secrets and the
  client secret of an SRCNet login.
- Private research data.
- A debug log that you have not read.

In a log or an output that you do attach, look for these:

- **Values of `--env`.** `canfar create --debug` and `--dry-run` print them as you typed them.
- **Reply bodies.** At the level `debug`, the log holds what the Server sent: your user name, the names of your
  Sessions and images, and more.
- **Paths.** A traceback, a log of `canfar data`, and the output of `canfar version --debug` hold paths. A path
  can include your user name or the name of your project.
- **Addresses with a query.** A failed renewal or deletion logs the full address of the request.

Apart from that message, the client shows the secrets of a saved login as `**********`. It does not hide the other
items of this list. See [What a log can reveal](../cli/logging.md#what-a-log-can-reveal).

For account or service help that cannot be public, email [support@canfar.net](mailto:support@canfar.net).

## Security issues

Do not open a public report for a vulnerability. Follow the [security policy](../security.md) to report it
privately.

<span id="after-reporting"></span>

## After you report

The team reviews feedback weekly. It may ask a question, link your report to existing work, or create an issue
from a discussion. [Community and feedback](../platform/community/guidelines.md) says how the team follows a report up to its
release.
