---
icon: lucide/flask-conical
---

<div id="overview"></div>
<div id="testing"></div>

# Run the Tests

Run the fast tests that every pull request must pass, one test file, or the slow tests that launch real Sessions.
Only the slow tests need a CANFAR account.

<span id="test-configuration"></span>
<span id="prerequisites"></span>

First [set up the repository](../contributing.md#set-up). Run every command from its top folder.

<span id="running-tests"></span>
<span id="basic-test-execution"></span>
<span id="unit-tests"></span>
<span id="development-workflow"></span>
<span id="local-validation"></span>

## Run the fast tests

```bash
uv run pytest tests -m "not slow"
```

The fast tests need no account. They do not use your own login either. `tests/conftest.py` replaces your home
folder with an empty temporary folder, and removes the `CANFAR_` variables of your shell for each test.

By default, [pytest](https://pytest.org/) runs the tests in parallel and measures coverage. For a shorter run, add `--no-cov -q`.

<span id="troubleshooting"></span>
<span id="test-failures"></span>

Some tests of command output fail in a shell that sets `NO_COLOR` or `FORCE_COLOR`. The shell of a coding agent
often sets both. If such tests fail, unset both variables and run the tests again.

## Run one test file

A test file has the name of a module or of a topic: `canfar/cli/create.py` has `tests/test_cli_create.py`, and the
commands `ps`, `info`, `delete`, and `prune` share `tests/test_cli_sessions.py`.

```bash
uv run pytest tests/test_cli_create.py --no-cov -q
```

## Run one check

| Check | Command |
| --- | --- |
| Lint | `uv run ruff check .` |
| Types | `uv run ty check canfar` |
| Documentation | `uv run --group docs zensical build --clean --strict` |
| Every hook | `uv run pre-commit run --all-files` |

The strict build fails on a link or an API name that it cannot resolve.
[Write documentation](../contributing.md#write-documentation) lists the tests that compare the pages with the code.

<span id="test-categories"></span>
<span id="test-markers"></span>
<span id="integration-tests"></span>
<span id="slow-tests"></span>
<span id="full-suite"></span>
<span id="authentication-issues"></span>
<span id="slow-test-timeouts"></span>

## Run the slow tests

The slow tests use a real Science Platform Server. They launch two `headless` Sessions with names that start with
`contract-`, read their logs and events, and delete them. They also list the images, read the limits and the
availability of the Server, run `canfar ps` and `canfar stats`, and list the storage `arc`. Use an account only
if tests may launch and delete Sessions with it.

!!! warning "The slow tests need a home folder with a login"

    Without `CANFAR_TEST_HOME`, they run in the empty temporary folder and find no login. Most of them then fail.
    They do not use a login in your own home folder.

1. Create a home folder for the tests, and log in there. Your own configuration stays as it is.

    ```bash
    export CANFAR_TEST_HOME="$(mktemp -d)"
    HOME="$CANFAR_TEST_HOME" uv run --no-sync canfar login cadc
    ```

2. Run the slow tests.

    ```bash
    uv run pytest -m slow --no-cov
    ```

3. Delete the folder, which holds your certificate.

    ```bash
    rm -rf "$CANFAR_TEST_HOME"
    unset CANFAR_TEST_HOME
    ```

To run every test, fast and slow, leave out `-m slow`. A failure of a slow test can mean a missing login or a
Server that does not answer, and not an error in the client.

Two markers select the tests:

| Marker | Tests |
| --- | --- |
| `slow` | Contact CANFAR, or take long. `-m "not slow"` leaves them out. |
| `integration` | Contact CANFAR. Each of them is `slow` too. |

<span id="continuous-integration"></span>

## What continuous integration runs

| Event | Tests |
| --- | --- |
| Pull request to `main` or `feat/interfaces` | Every hook, then the fast tests |
| Push to `main` that changes a file outside `docs/` | Every hook, then the fast tests |
| Push to `main` that changes `canfar/` or `tests/` | Every test, with a login |

The tests run with Python 3.11 to 3.15. A run fails when the tests cover less than 75% of the code.

<span id="writing-tests"></span>
<span id="test-methodology"></span>
<span id="adding-tests"></span>

## Add a test

- Put the test in the file that already tests the module or its topic.
- Test what a user can observe. Call commands with `CliRunner`, answer HTTP requests with `httpx2.MockTransport`,
  and change settings with the public configuration editor.
- Give a test that contacts CANFAR both markers, `slow` and `integration`. Continuous integration leaves out
  only `slow` tests, so a test with `integration` alone runs on every pull request.

`tests/conftest.py` has these fixtures:

| Fixture | Gives the test |
| --- | --- |
| `config_path` | Its own configuration file and certificate path. A test that builds a `Configuration` needs it. |
| `api` | Clients that use a test Server with a token. Its value is the address of the API. |
| `serve` | Answers to HTTP requests through `httpx2.MockTransport`, from one handler or from a dictionary by URL. With a dictionary, a request to another URL fails the test. |
| `certificate` | The path of the default certificate. The file does not exist until the test writes it. |
| `pem` | The path of a certificate that is valid for one day. |
| `call` | A function that calls one method of a new client. The test runs once with `Session` and once with `AsyncSession`. |

This test of `Images.fetch()` uses `api` and `serve`:

```python
from canfar.images import Images


def test_images_are_listed(api, serve):
    image = "images.canfar.net/skaha/astroml:latest"
    requests = serve({f"{api}/image": [{"id": image, "types": ["notebook"]}]})

    with Images() as images:
        assert images.fetch() == [image]
    assert len(requests) == 1
```

This test saves a setting. With `config_path`, it writes a temporary file and not your own configuration:

```python
from canfar.models.config import Configuration


def test_a_setting_is_saved(config_path):
    config = Configuration()
    config.editor.set("console.width", 132)
    config.editor.save()

    assert "width: 132" in config_path.read_text(encoding="utf-8")
```
