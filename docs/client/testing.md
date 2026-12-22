---
icon: lucide/flask-conical
---

<span id="overview"></span>

# Testing

CANFAR uses [pytest](https://pytest.org/). Tests mirror the `canfar/` module
layout and include deterministic unit/contract tests plus
Authentication-dependent integration tests.

<span id="test-configuration"></span>

## Prerequisites

Install the project environment with `uv`. Full integration coverage requires a
valid CANFAR Authentication Record and X.509 certificate/configuration. Do not
run that suite against a real account unless the test workflow is explicitly
intended to create or clean up platform resources.

<span id="running-tests"></span>
<span id="basic-test-execution"></span>
<span id="unit-tests"></span>
<span id="development-workflow"></span>
<span id="troubleshooting"></span>
<span id="test-failures"></span>

## Local validation

The default local test gate excludes slow tests and avoids external
Authentication:

```bash
uv run --no-sync pytest tests -m "not slow" --no-cov -q \
  -o cache_dir=/tmp/canfar-pytest-cache
```

Useful focused checks include:

```bash
uv run --no-sync pytest tests/test_sessions.py tests/test_storage.py \
  tests/test_config.py -q
uv run --no-sync ruff check . --no-cache
uv run ty check canfar
uv run --group docs zensical build --strict
```

The documentation build is the check for broken navigation, Markdown, and
generated Python API pages.

<span id="test-categories"></span>

## Test markers

Use markers to select known test categories:

```bash
uv run --no-sync pytest -m integration
uv run --no-sync pytest -m slow
```

Integration and slow tests may contact CANFAR services and require valid
credentials. `-m "not slow"` is the deterministic default; it is not a claim
that every test marked `integration` is safe without Authentication.

<span id="integration-tests"></span>
<span id="continuous-integration"></span>

<span id="slow-tests"></span>
<span id="authentication-issues"></span>
<span id="slow-test-timeouts"></span>

## Full suite

Run the full suite only in an environment prepared for the credentialed gate:

```bash
uv run --no-sync pytest
```

The full run includes Authentication-dependent tests, Session lifecycle work,
and network operations. A local failure can therefore indicate missing
credentials or unavailable Science Platform infrastructure rather than a
library regression.

<span id="writing-tests"></span>

<span id="test-methodology"></span>

## Adding tests

- Mirror the source module path under `tests/`.
- Mark network or long-running tests with `integration` and/or `slow`.
- Prefer observable public seams such as `httpx2.MockTransport`, `CliRunner`,
  and the public Configuration editor.
- Use the shared fixtures in `tests/conftest.py`: `config_path` gives a test its
  own configuration file and default login, `serve` answers its HTTP requests and
  fails on any other, and `call` runs it once through `Session` and once through
  `AsyncSession`.
