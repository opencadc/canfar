# Repository Instructions

- Always use conventional commit standard for creating commit messages.
- Prefix shell commands with `rtk`; use `rtk proxy` when unfiltered output is needed.
- Prefer `rg` and `rg --files` for code search. Use `uv` for project commands.
- Keep docs truthful to implemented behavior. Check command help and source before documenting CLI options or Python APIs.
- Preserve unrelated working-tree changes. Stage only the files belonging to the requested work.

## Repo Map

- `canfar/models/` contains Pydantic models for persisted config, Authentication Records, server metadata, registry data, and Session requests/responses.
- `canfar/models/config.py` defines `Configuration`; `canfar/config/editor.py` owns validated dotted edits and atomic persistence through `config.editor`.
- `canfar/authentication.py` owns public credential operations and Python `login`/`alogin`; `canfar/auth/` implements X.509 and OIDC flows. Shared OIDC credential initialization lives in `canfar/auth/oidc.py`.
- `canfar/server.py` owns public Server Selection and discovery operations; `canfar/_server_discovery.py` implements discovery and metadata enrichment. Selection policy does not live on `Configuration`.
- `canfar/client.py` composes native sync/async `httpx2` clients, credentials, auth hooks, and timeouts. Runtime credential precedence applies to hooks as well as headers and TLS.
- `canfar/sessions.py`, `canfar/images.py`, `canfar/context.py`, and `canfar/overview.py` expose Science Platform operations.
- `canfar/storage.py` resolves configured Storage Identifiers into fsspec filesystems; `canfar/cli/data.py` integrates the delegated storage CLI.
- `canfar/cli/` contains Typer adapters. `machine.py` declares shared options (leaf output, model-derived ranges); `output.py` renders structured output, and `output.fail()` reports a command failure in the selected mode and exits. `main.py` registers root commands in `_COMMANDS` as `module:attribute` targets that load only when used; keep feature-only dependencies (Authlib, segno, fsspec) and the HTTP stack (`httpx2`, `canfar.authentication`, `canfar.server`, `canfar.client`) out of import-time paths that every command takes. `tests/test_cli_startup.py` guards startup imports, and `banned-module-level-imports` in `pyproject.toml` lists what a function has to import itself.
- `canfar/hooks/httpx/` contains the request and response hooks of the HTTP clients. `canfar/utils/` contains discovery utilities, logging, console output, and request builders. `canfar/helpers/session.py` holds the Session clients' request, logging, and failure-policy helpers.
- `tests/` has one file for each module or topic, such as `test_cli_sessions.py` for `ps`, `info`, `delete`, and `prune`; `tests/conftest.py` isolates the test home and CANFAR environment. Its fixtures and those in `tests/helpers/fixtures.py`, which import `canfar`, provide a private configuration file (`config_path`), HTTP replies (`serve`), and both Session clients (`call`).
- `docs/` is the Zensical site; `zensical.toml` defines navigation and the sections of `llms.txt`. The API reference in `docs/client/` is built from docstrings and, through griffe-pydantic, from the `Field` descriptions of the models. `skills/canfar/SKILL.md` is the user-facing operations skill, separate from repository engineering guidance.

## Validation

Use these project commands with the `rtk` prefix. Set `UV_CACHE_DIR=/tmp/canfar-uv-cache` if the default cache is unavailable.

- Fast lint: `rtk proxy uv run --no-sync ruff check . --no-cache`
- Type check: `rtk proxy uv run --no-sync ty check canfar`
- Deterministic non-slow tests: `rtk proxy uv run --no-sync pytest tests -m "not slow" --no-cov -q -o cache_dir=/tmp/canfar-pytest-cache`
- Docs build: `rtk proxy uv run --group docs zensical build --clean --strict`. It fails on a link or an API name that it cannot resolve. It ignores plugins that it does not know without a message.
- Full test suite: `rtk proxy uv run --no-sync pytest`
- Skill and docs truth: `rtk proxy uv run --no-sync pytest tests/test_skills.py tests/test_docs_*.py --no-cov -q -n0`

Run focused tests for changed behavior before broader validation. Use the deterministic suite for work without live credentials. The full suite contacts CANFAR and creates/deletes test Sessions; run it only with a valid account, usable Authentication Record, and certificate.

Pytest creates an empty temporary home by default, so a certificate in your normal home alone does not configure integration tests. For an authenticated run, set `CANFAR_TEST_HOME` to a prepared temporary home containing a private copy of the test configuration and certificate. Keep the developer's normal configuration untouched and remove the temporary credential copies afterward.

Tests constructing `Configuration` must isolate `CONFIG_PATH` with the `config_path` fixture, even when using `model_validate`: settings sources can merge a populated configuration into explicit input. Report deterministic results separately from live service failures; a docs build or local test pass does not establish live workflow success.

Agent shells may set `FORCE_COLOR=0` or `NO_COLOR=1`, which fail tests of CLI output; unset both before treating those failures as a baseline.

## Agent skills

### Published skill

`skills/canfar/` is the one skill users install (`npx skills add opencadc/canfar`). A change to the CLI or Python surface updates `docs/` and the skill in the same change; `tests/test_skills.py` fails on commands, Python examples, API names, and links that drift. Put new platform knowledge in `docs/` and point the skill at it. See `docs/agents/skill.md`.

### Private launch credential check

`tests/test_private_registry_launch.py` enumerates `Session.create` over saved credentials, `CANFAR_REGISTRY__USERNAME` / `CANFAR_REGISTRY__SECRET`, and a public launch. Run it when changing `registry_headers`, `registry_credential`, or `env_credential`. Before any commit, `pre-commit run --all-files` and `pytest tests -m "not slow"` must both exit 0.

### Issue tracker

Issues, PRDs, and implementation decisions can be tracked in Jira on `herzberg.atlassian.net` (project `CADC`, label `CANFAR`) or GitHub Issues in `opencadc/canfar`. Follow the user's choice or the existing work item's tracker; ask which to use when neither resolves the destination. See `docs/agents/issue-tracker.md`.

### Triage labels

Map the five canonical skill roles to Jira statuses or GitHub issue labels according to the work item's tracker. Keep the `CANFAR` label on Jira work. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context layout: root `CONTEXT.md` is the domain glossary. Read relevant existing records under `docs/agents/adrs/`; the selected Jira or GitHub work item holds the authoritative spec and decisions for that work. See `docs/agents/domain.md`.

## Working Preferences

- Use normal concise prose; use caveman style only when explicitly requested. Keep PR descriptions and issues direct (root cause, fix, verification) and docs concise, without long narratives.
- During design grilling, ask one question at a time and converge decisions incrementally. Reuse established tracker and domain choices when rerunning setup.
- During refactors, preserve existing tests and API/CLI output behavior unless a change is explicitly approved.
- Use domain Pydantic models under `canfar/models/` directly; do not introduce a separate DTO/request-model layer. Use those models for structured output where applicable.
- Prefer Python stdlib utilities and Pydantic built-ins (`logging`, `model_dump`, `model_dump_json`, `SecretStr`, `to_jsonable_python`) over custom serialization, configuration glue, or telemetry stacks. Preserve CLI `--log-file` behavior.
- Prefer deleting unused code and dependencies over adding abstraction layers. Keep the supported native sync and async interfaces and distributed helpers.
- Write no comments in code, tests, styles, or configuration. Names, docstrings, tests, and commit messages carry the meaning. Lint exceptions go into `per-file-ignores` in `pyproject.toml`, never into `noqa`. Only comments that a tool reads stay: the `syntax` line of the `Dockerfile`, the version beside a pinned action, which Dependabot updates, and the markers in Markdown pages. Comments inside the examples of Markdown pages and slides are text for readers and stay too.
- Prefer functional tests at public seams (`CliRunner`, `httpx2.MockTransport`) over large Authlib-mock matrices or near-duplicate unit cases.

## Current Interface Contracts

- `Configuration.servers` and `.authentication` are dicts keyed by Server Name and IDP. Nested `Server.name` and credential `idp` may repeat those keys. Active and remembered Server Selections reference Server Names; `server.use()` also accepts an IVOA URI as a selector.
- Use `config.editor.get()`, `.set()`, `.update()`, and `.save()` for configuration edits. `update()` checks several top-level settings together. Use `canfar.authentication` and `canfar.server` operations for credential and server decisions.
- Python `canfar.login()` / `canfar.alogin()` return `True` when that Identity Provider has a saved Authentication Record. They save credentials and discovered servers without selecting the active identity/server. Follow with `authentication.use()`, `server.list_servers()`, and `server.use()` as needed. In a running event loop, use `await alogin()` and offload synchronous selection/discovery with `asyncio.to_thread`; see `docs/cli/authentication-contexts.md`.
- `Session.create()` and `AsyncSession.create()` return `list[str]`, omit replicas that fail with HTTP/network errors, and return `[]` on total HTTP/network failure. Request validation errors still raise. `destroy_with()` has keyword-only `kind` and `status` filters in both clients.
- `create`, `info`, `logs`, `events`, `destroy`, `destroy_with`, and `renew` take keyword-only `errors: Literal["ignore", "raise"] | None`; `None` uses the client's `errors` field (default `"ignore"`, env `CANFAR_ERRORS`). `"raise"` runs every request, then raises `canfar.exceptions.session.SessionRequestError(operation, results, errors)` keyed by Session ID (1-based replica number for create), chained from the first failure. Authentication errors, and any failure that is not an `httpx2.HTTPError`, raise under either policy.
- `renew(ids)` posts `action=renew` to `session/{id}` and returns `dict[str, bool]` like `destroy()`. `canfar renew` renews immediately, with no prompt.
- `HTTPClient(transport=...)` is a keyword-only constructor argument, not a settings field, so no environment variable can set it. Clients never close it; it must match sync/async use, rejects X.509 credentials, and replaces `concurrency` limits on the async client.
- `Session.fetch()` and `AsyncSession.fetch()` accept only `kind` and `status`. `view="all"` and the `View` type are removed; `stats()`, `logs()`, and `events()` are unchanged.
- Session creation does not imply readiness. Monitor the returned IDs, save results in persistent storage, and scope cleanup to the requested work. Closing a Python client does not delete remote Sessions.
- CLI layout is `canfar login`, `canfar auth`, and `canfar server`. Bare `auth` runs `show`; canonical subcommands include `ls` and `rm`. `canfar auth login` and `canfar context` were removed; login is `canfar login`.
- CLI machine output is leaf `-o json` / `-o yaml` (or `--output`), replacing `--json` / `--yaml`. Supported leaves are bare `auth`, `auth show`, `auth ls`, `server ls`, `create`, `ps`, `registry ls`, `config show`, and `config get`. Stdout must contain only the payload; logs and diagnostics go to stderr. Do not add a human server banner or custom redaction/serialization layer.
- `canfar ps` defaults to Pending and Running Sessions; use `--all` for other statuses. `ps -q` applies the same filters and can include the human banner, so use supported machine output for scripts. Quote `canfar prune` prefixes containing shell metacharacters and pass cleanup filters explicitly.
- Built-in CADC/CANFAR server metadata lists `x509` only. Discovery enriches supported authentication modes from VOSI capabilities; do not add OIDC to static defaults without evidence.
- `Server.resources` holds the Session limits a Server's context endpoint advertises (`flexible` and `fixed` CPU/RAM ranges, `gpus`, `sessions`); `None` means unknown, never a default. It replaced the flat `cores`/`ram`/`gpus` fields, which are dropped when v1.4.1 configuration files load. Discovery reports each endpoint to `discover(on_probe=...)` as `pending`, then `connected`, `timeout`, `unreachable`, or `error`.
- `canfar create` validates `--cpu`, `--memory`, `--gpu`, and `--replicas` with Typer `min`/`max` ranges; `--cpu`, `--memory`, and `--gpu` narrow to the active Server's saved limits before parsing. Out-of-range values are usage errors (exit 2), not structured `command.validation_failed` payloads.
- Saved registry credentials are `Configuration.registries` (schema version 3), keyed by registry host and shared by every Server. On a private launch, a saved credential for the image host wins. Otherwise `CANFAR_REGISTRY__USERNAME` and `CANFAR_REGISTRY__SECRET` are used (names match without case) and a debug log records that fallback. They are never written to the file. If neither exists, the launch raises `RegistryCredentialsRequired` before any request. A version 2 `registry` block is removed on upgrade; `canfar registry login` is what saves a credential. `X-Skaha-Registry-Auth` is sent only on `POST /session` when `create(private=True)` or `canfar create --private`. Public launches send no registry header. Private images must name their host; public short names still expand to `images.canfar.net`. `canfar registry login` takes the secret only from a hidden prompt or `--secret-stdin`.
- Runtime `HTTPClient` tokens or certificates bypass saved Authentication Record expiry and OIDC refresh hooks (`uses_runtime_credentials`), without changing saved credentials. Discovery and Server Selection create clients with `canfar.utils.registry.connect`, not `HTTPClient.build`, so `CANFAR_TOKEN` and `CANFAR_CERTIFICATE` go only to the scheme, host and port of `CANFAR_URL`. `canfar.storage` sends them to the storage that the user names.
- Observability uses stdlib `logging`, Rich stderr, and an optional rotating JSON Lines file via `--log-file`. There is no Logfire or `canfar/utils/telemetry.py` layer. SecretStr masking does not make arbitrary debug response bodies safe to share. `-v` is INFO (one redacted line per Science Platform HTTP response) and `-vv` or more is DEBUG; the `vosfs` and `fss_cli` loggers follow the same level and sinks.
- `canfar data` is a thin POSIX-shaped CLI over configured Storage Identifiers, plus reserved `local`; every operand is `IDENTIFIER:/PATH` (no bare local paths). Each subcommand's help ends with that syntax and the configured identifiers, and a usage error after a bare local path adds a `local:/PATH` hint. Python storage access is `canfar.storage.identifiers()` / `filesystem(identifier)`; do not recreate VOSpace functionality in CANFAR or expose dynamic identifier imports.
- Remote storage uses its owning server's IDP independently of the active compute selection. Default `arc` and `vault` require CADC credentials even when compute uses SRCNet. Recursive removal and cross-source `mv` are unsupported; copy and verify before separately scoped removal.
- `authlib>=1.8.0` is a hard floor: older releases raise `httpx` rather than `httpx2` errors, escaping canfar's OIDC error handling.

## Documentation and Presentations

- Write for astronomers, advanced programmers, and coding agents. Address readers as "you", explain acronyms on first use, use descriptive headings, and keep paragraphs focused.
- Preserve the established Home / Platform / Client / Deployments / Contribute / About navigation, Platform > Releases, and Client > What's New. Deployments is a top-level nav entry to the OpenCADC deployments site (`https://www.opencadc.org/deployments/`). Keep existing page paths and heading anchors working when refining docs.
- `client/get-started.md` is the one start page of the client: overview, install, login, first Session. `client/home.md` shows the same text at the address that published release notes link to. It is not in the menu. What's New shows only Updates, which links to the Upgrade Guide. That page has `status: hidden` in its front matter, so the menu shows it only while it is open. Workshops and talks go under Presentations, and pages for people who extend the client go under Advanced, the last section.
- Menu labels and page titles are in Title Case, with `&` for "and". Keep labels short, such as "Login" and "Contributed". Headings inside a page are in sentence case. A link that names a page uses its label or its title.
- Do not end a page with a list of links, such as Next steps. The menu leads to the next page, and a link stands in the text where the reader needs it.
- Steps with icons are a numbered list in `<div class="canfar-steps" markdown>`. A picture made of tiles is a table in `<div class="canfar-tiles">`. It follows the color scheme, and the Markdown copy of the page keeps it as a table. `canfar-replicas` gives the rows the colors of replicas 1 to 3.
- To move a page, delete it and add its old address to `redirect_maps` in `zensical.toml`. The redirect keeps the anchor of a link, so the new page needs the old ids.
- Pages in the sidebar have an `icon` in their front matter, such as `icon: lucide/zap`. A group that opens and closes (Accessing Files, Python API, Data Models) takes the icon of its `index.md`. The index page of a section heading and the pages of Python API, Data Models, and Agent Guidance have none.
- Browser tabs and search results show the label of a page in the navigation, or the `title` in its front matter. Give a page a `title` when another page has the same label, such as Overview. Search results also show the first paragraph, or the `description` in the front matter. An old anchor above the title is therefore a `<div id="..."></div>`: a `<span>` would become an empty first paragraph.
- Each page has one job: tutorial, how-to, reference, explanation, or landing page. Each fact has one home, and other pages give it at most one sentence and a link. The homes that are easy to miss: steps and settings to launch a Session in `platform/sessions/manage.md`, limits and lifetimes in `platform/sessions/limits.md`, problems by symptom in `platform/support/index.md`, messages of the client in `client/bug-reports.md`, options and exit codes in `cli/cli-help.md`, settings and variables in `client/configuration.md`, login in `cli/authentication-contexts.md`, version statements and upgrade commands in `client/updates.md`.
- Boxes have one meaning each: `danger` (lost data, exposed secret), `warning` (the step fails), `note` (a condition), `tip`, `success` (what you should see), `info` (beta or unreleased), `quote`. Tabs hold equal ways to one result, with the labels Portal, CLI, Python, Async Python, or macOS, Linux, Windows, or the names of coding agents. `tests/test_docs_site.py` checks both. Keep prerequisites and data-loss warnings outside collapsed content.
- Give a heading that other pages link to a short fixed id, such as `## Renew a Session { #renew }`. When a heading or a text moves, keep its old id as a `<span id="..."></span>` line above the text or link that replaced it.
- `tests/test_docs_reference.py` compares the tables of commands, data commands, settings and variables with the code. `tests/test_docs_examples.py` runs the Python blocks of `README.md` and `docs/`, in page order, against the platform in `tests/helpers/platform.py`. It leaves out `releases/`, `agents/`, `migration.md`, and each block that logs in, opens a filesystem, or uses a real configuration. It also compares the pictures of `stripe` and `chunk` with the functions, and runs the shell files of the Headless page.
- Keep browser workflows complete and client installation optional for them. Compare user-facing feature coverage with both main and the previous published client release when revising the corpus.
- Mark unreleased interfaces explicitly and verify installed capabilities as well as version strings. Keep platform release history separate from client upgrade guidance.
- Update source docstrings as well as Markdown when correcting generated API reference content. `tests/test_docs_api.py` fails when a parameter or model field on a reference page has no description, or when the texts of `Session` and `AsyncSession` differ. Link from a docstring with `[text][canfar.server.use]`; a relative link breaks on pages in other folders. Keep the CANFAR operations skill aligned with supported commands and Python APIs.
- Use `skaha/astroml:latest` as the Container Image in every example.
- Version-control presentation `.typ` source. Generate PDF/PNG previews outside the repository; do not add HTML exports or generated presentation files unless requested.
- `zensical.toml` keeps `docs/agents/adrs/`, `docs/agents/research/`, and `docs/agents/reviews/` out of the site for dated evidence. Consult current source and the configured issue tracker before relying on the implementation or release claims of a record there.
