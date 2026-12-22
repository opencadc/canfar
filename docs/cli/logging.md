---
icon: lucide/scroll-text
---

# Logging

The client logs each request that it sends and each reply of a Server, and by default it shows none of this.

<span id="controls-and-precedence"></span>
<span id="cli-controls-and-precedence"></span>
<span id="python-applications"></span>

## Choose a level

=== "CLI"

    Put the option between `canfar` and the command:

    ```bash
    canfar -v ps
    canfar --log-level debug ps
    ```

=== "Python"

    Call `configure_logging` before the first request:

    ```python
    import canfar

    canfar.configure_logging("debug")
    ```

<span id="http-request-and-response-debug"></span>

| Level | Option | What you see |
| --- | --- | --- |
| `critical` | none | Nothing in normal use. This is the default. |
| `error` | `--log-level error` | Each Session operation that failed, such as a launch or a renewal. |
| `warning` | `--log-level warning` | Also each reply with an HTTP error status, and each connection that breaks while a reply arrives. |
| `info` | `-v` | Also one line for each reply, with its HTTP status. |
| `debug` | `-vv` | Also each request before the client sends it, and the body of each reply. |

The first of these sources wins: `--log-level`, `-v`, the variable `CANFAR_LOGLEVEL`, the default `critical`. Level
names work in upper and lower case. No other variable changes logging.

The client uses the `logging` module of Python, with the logger `canfar`. The `canfar` command sets it up once,
before the command runs.

<span id="streams-and-machine-output"></span>
<span id="stdout-and-stderr"></span>

## Where messages go

Log messages, warnings and errors go to standard error, formatted for a terminal. Results go to standard output.
With [`-o`](cli-help.md#machine-output), standard output holds only the result:

```bash title="On your computer"
canfar --log-level debug ps -o json > sessions.json 2> diagnostics.log
```

`canfar data` uses the storage libraries `vosfs` and `fss-cli`, which follow the same level and write to the same
places:

- `canfar -v data cp` logs each file operation that finished. A recursive copy also logs each file that it skipped
  after a check, and one final record of the verification.
- A copy to or from remote storage can log messages of both libraries.
- `-vv` adds the address of the storage, the identity of the content, and the details of the staging.

<span id="json-lines-file-sink"></span>
<span id="rotating-json-lines-file-sink"></span>

## Write a log file { #log-file }

=== "CLI"

    Add `--log-file` with a path. The file gets the same messages as standard error, so choose a level as well:

    ```bash
    canfar --log-file canfar.jsonl -vv ps
    ```

=== "Python"

    Pass `log_file` to `configure_logging`:

    ```python
    from pathlib import Path

    import canfar

    canfar.configure_logging("debug", log_file=Path("canfar.jsonl"))
    ```

- **Only this option** turns the file on. The client has no default log file and no temporary file as a
  replacement.
- **Path.** A relative path starts at the current directory. The client creates missing parent directories.
- **Size.** Each run adds to the file. At 10 MiB the client starts a new file and keeps the last 10 older ones.

<span id="json-lines-schema"></span>

The file is UTF-8 text in the JSON Lines format: one JSON object on each line.

```json
{"timestamp":"2026-12-22T13:01:13.889Z","level":"INFO","logger":"canfar.hooks.httpx.debug","message":"GET https://ws-uv.canfar.net/skaha/v1/session -> 200"}
```

| Field | Meaning |
| --- | --- |
| `timestamp` | Time in UTC, in the RFC 3339 format with milliseconds and a final `Z`. |
| `level` | Level of the message, such as `INFO` or `ERROR`. |
| `logger` | Name of the logger, such as `canfar.sessions`. |
| `message` | Text of the message. |
| `exception` | Text of the exception and its traceback. Only messages about an exception have it. |

<span id="setup-diagnostics"></span>
<span id="stable-logging-diagnostics"></span>

### When the setup fails

Two mistakes stop the command before it starts, with exit code 2.

| Code | Cause |
| --- | --- |
| `logging.invalid_env_value` | `CANFAR_LOGLEVEL` holds no level, and no root option sets one. |
| `logging.invalid_file_path` | `--log-file` is `-` or an existing directory. |

A third code, `logging.file_sink_unavailable`, is only a warning that the client cannot open, write or rotate the
file. The command goes on, logs to standard error, and keeps its exit code. With `-o`, the warning is one object
in that format on standard error.

## What a log can reveal

!!! danger "Read a debug log before you share it"

    Remove what must stay private before you attach the file to a report.
    [Remove private data](../client/bug-reports.md#redact) lists what to look for.

The client removes the user name, the password and the query from each address in the lines for requests and
replies. It shows the secrets of an Authentication Record, such as a token, as `**********`. It does not protect
the rest:

- **Reply bodies.** At `debug`, the log holds the body of each reply: your user name, your Session names, your
  images, and whatever else the Server sends. Do not use `debug` when the replies must stay private.
- **Failed renewals and deletions.** The client logs the error with the full address, such as
  `.../session/SESSION_ID?action=renew`, and a traceback with paths on your computer.
- **Storage paths.** With `-v`, `canfar data` logs the source and the destination of each file.
- **Launch values.** Up to v1.6.0, a debug log holds the address of each launch with its query, which has the
  values of `--env`.

<span id="domain-debug-options"></span>
<span id="domain-debug-flags"></span>

## Commands with a `--debug` option { #debug }

Only four commands have a `--debug` option. It is not a log level, and it stands after the command.

| Command | What `--debug` does |
| --- | --- |
| `canfar create KIND IMAGE --debug` | Prints the request on standard error, with the values of `--env`, then sends it. |
| `canfar ps --debug`, `canfar info SESSION_ID --debug` | Warns about values that are missing or unreadable in the reply. For `ps`, it has no effect with `-q` or `-o`. |
| `canfar version --debug` | Prints details of your environment and of the dependencies, for a bug report. |

To see more log messages of any command, use a root option, as in `canfar --log-level debug login srcnet`. You can
combine the two: `canfar --log-level debug info SESSION_ID --debug`.
