# Agent Architecture Notes

Use these notes to find your way in the code. They are not a list of refactoring work.

## Module map

- Domain request, response, and configuration models are in `canfar/models/`.
- HTTP composition, credential precedence, and the sync and async clients are in `canfar/client.py`. It attaches the hooks of `canfar/hooks/httpx/`.
- The library operations for users are in `canfar/sessions.py`, `canfar/images.py`, `canfar/context.py`, and `canfar/overview.py`.
- The Typer command adapters are in `canfar/cli/`. Keep them thin over the library modules. `canfar/cli/main.py` loads the built-in commands from `_COMMANDS` and extensions from installed `canfar.commands` entry points. Root help and root completion use summaries. A call and nested completion load the selected command. See [CLI Extensions](../cli/extensions.md). `canfar/__init__.py` also loads `authentication`, `server`, `login`, and `alogin` on first use.
- The login flows are in `canfar/auth/`. The request and response hooks are in `canfar/hooks/`.
- `canfar/server.py` has the public operations for Servers. `canfar/_server_discovery.py` finds the Servers.
- Logging, request builders, the registry lookup, and other helper modules are in `canfar/utils/`. The request, failure-logging, and `errors` policy helpers of the Session clients are in `canfar/helpers/session.py`.

## Current seams

- `Configuration` is the validated, saved data seam. `config.editor` owns dotted edits and atomic saves. A test that builds a `Configuration` must isolate `CONFIG_PATH` from the developer's real `~/.canfar/config.yaml` with the `config_path` fixture.
- `HTTPClient` is the transport seam. It decides the precedence of runtime credentials before it creates the `httpx2` clients. Authlib 1.8.0 or later uses `httpx2` through its `authlib.integrations.httpx_client` integration. The integration and the modules under `canfar/hooks/httpx/` keep `httpx` in their names.
- For `create` and for every method that takes Session IDs, `Session` and `AsyncSession` differ only in how `_send` runs requests. Both take these requests from the shared functions in `canfar/helpers/session.py` and hand the replies to them. Change behaviour there. `fetch` and `stats` send their own request, so change them in both classes.
- CLI modules are adapters over library modules. Test command parsing and output apart from library behaviour.
- The request builders in `canfar/utils/build.py` are good test targets for the shape and validation of a payload.
- Logging is stdlib `logging`, Rich on stderr, and an optional JSON Lines file with `--log-file` (`canfar/utils/logging.py`). There is no Logfire, OTLP, or `telemetry.py` layer.

## Authentication configuration

The Authentication Records, `OIDCCredential` and `X509Credential`, are in `Configuration.authentication`. The bound
`config.editor` owns validated edits and atomic saves. The operations in `canfar.authentication` and `canfar.server`
own the decisions about credentials, Servers, and Server Selection. `ActiveConfig` stores the references to the active
Authentication Record and Server. `HTTPClient` composes `Configuration` and resolves those records for transport.
The history of Server Selection is on `ActiveConfig` and in `canfar.server`. There is no separate `selection.py`.

## Test caveats

- A test that contacts a live CANFAR endpoint must have the markers `slow` and `integration`, also when it is fast. Continuous integration leaves out only `slow` tests.
- `pytest -m "not slow"` needs no CANFAR credentials.
- The full `uv run --no-sync pytest` needs a valid CANFAR login in `CANFAR_TEST_HOME`, and a platform that answers.

[Run the Tests](../client/testing.md) has the commands.

## Change rules

- Change the CLI and its documentation in the same change.
- Add a new seam only when at least two adapters need it.
- Prefer Pydantic models for structured request and configuration data to dictionaries at call sites.
- Keep the secrets in configuration output redacted, or justify the exception in the change.

## Platform repositories

The client talks to services that other `opencadc` repositories maintain. Checked on 2026-09-18:

| Component | Repository | Notes |
| --- | --- | --- |
| Session service (skaha) | `opencadc/science-platform` (`skaha/`, chart in `helm/`) | The launch templates in `helm/skaha-config/launch-*.yaml` define the ports and probes of the interactive Session Kinds. `headless` has neither. The service fills in the CPU and memory limits |
| Science Portal | `opencadc/science-portal` | `opencadc/canfar-portal` is the static canfar.net website |
| Persistent storage (Cavern) | `opencadc/vos` (`cavern/`) | Chart in `opencadc/deployments` |
| Object storage (Vault) | `opencadc/storage-inventory` (`vault/`) | |
| Users, groups, POSIX mapping | `opencadc/ac` (`ac/`, `posix-mapper/`) | The SRCNet permissions service is external |
| Service registry | `opencadc/reg` | |
| Storage Management UI | `opencadc/storage-ui` | |
| Container Registry | External Harbor instance | The Session service caches its artifact labels |
| Legacy CLI tools | `opencadc/vostools`, `opencadc/cadctools` | `vos`, `cadcdata`, `cadctap`, `cadcutils` on PyPI |

When the docs state a Server default, cite the chart value or the template line that it comes from. Present it as a
default that an operator can change.

## Historical notes

`zensical.toml` keeps three folders for dated records out of the site: `docs/agents/adrs/`, `docs/agents/research/`,
and `docs/agents/reviews/`. A record there describes the code at its date. Prefer this page and `docs/cli/` for the
present design. Treat a dated record as history unless it matches the code.
