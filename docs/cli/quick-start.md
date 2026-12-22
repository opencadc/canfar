---
title: CLI quickstart
icon: lucide/timer
---

# CLI quickstart

This walkthrough logs in, launches a Session, checks it, opens it, and removes
it. Replace `SESSION_ID` with the ID printed by `canfar create` or `canfar ps`.

<span id="1-install"></span>
<span id="2-log-in"></span>

## Install and log in

[Install the client](../client/get-started.md#install) first. These examples
use the released v1.5.2 client. Read the [upgrade guide](../client/migration.md)
when moving from v1.4.1.

```bash
canfar login cadc
```

Use SRCNet OIDC instead when that is your Identity Provider:

```bash
canfar login srcnet
```

Inspect the active Authentication and available Servers:

```bash
canfar auth show
canfar server ls
```

For the OIDC Device Authorization steps, see [Authentication and Servers](authentication-contexts.md).

<span id="3-work-with-data"></span>

## Optional data check

Use a configured Storage Identifier and an absolute path:

```bash
canfar data ls -lh arc:/home/user
```

See [Data commands](data.md) for copy, recursive-copy, and cross-source
workflows.

<span id="4-create-a-notebook"></span>
<span id="3-create-a-notebook"></span>

<span id="fixed-resources"></span>
<span id="headless-job"></span>

## Create a notebook Session

```bash
canfar create notebook skaha/astroml:latest
```

The image shorthand is normalized to the CANFAR Container Registry. Fixed
resources are optional:

```bash
canfar create notebook skaha/astroml:latest --cpu 4 --memory 16
```

For a headless command, put the command delimiter before the container
command. Every token after `--` belongs to that command:

```bash
canfar create headless skaha/astroml:latest -- python /arc/projects/demo/run.py
```

<span id="5-check-status"></span>
<span id="6-open-the-notebook"></span>
<span id="7-inspect-startup-events"></span>
<span id="4-check-status"></span>
<span id="5-open-the-notebook"></span>
<span id="6-inspect-startup-events"></span>

## Check and open the Session

```bash
canfar ps
canfar info SESSION_ID
canfar open SESSION_ID
```

`ps` shows `Pending` and `Running` Sessions by default. Use `--all` for every
status, or `-o json` when a script needs a data-only payload:

```bash
canfar ps --all
canfar ps -o json
```

`ps -q` is a human-only ID shortcut and can include the active-Server banner;
use machine output when passing results between tools.

Inspect startup events or logs when a Session is not ready:

```bash
canfar events SESSION_ID
canfar logs SESSION_ID
```

<span id="8-clean-up"></span>
<span id="7-clean-up"></span>

## Remove the Session

```bash
canfar delete SESSION_ID
```

The command asks for confirmation. Use `--force` in a controlled script:

```bash
canfar delete SESSION_ID --force
```

## Troubleshooting

Put logging controls before the command:

```bash
canfar --log-level debug login cadc --force
canfar --log-level debug ps
```

See [Logging](logging.md) for level precedence, stderr routing, and the
optional JSON Lines file sink. See the [CLI reference](cli-help.md) for every
leaf and option.
