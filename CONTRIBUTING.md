# Contribute to CANFAR

Set up the repository, run the checks that every pull request must pass, and submit your change. The repository
`opencadc/canfar` holds the CANFAR client and the documentation of the platform.

You do not need to write code to contribute. Answer a question, share feedback, or show an example of your
research in [Discussions](https://github.com/opencadc/canfar/discussions). Report a problem with the
[issue forms](https://github.com/opencadc/canfar/issues/new/choose), or propose an idea in
[Ideas](https://github.com/opencadc/canfar/discussions/categories/ideas). A short description is enough to start.
The [community guidelines](https://www.opencadc.org/canfar/edge/platform/community/guidelines/#where-to-post) say
where each kind of post belongs and how the maintainers follow up.

Everyone who takes part follows the
[Code of Conduct](https://github.com/opencadc/canfar/blob/main/CODE_OF_CONDUCT.md).

<span id="how-to-contribute-code"></span>
<span id="1-fork-the-repository"></span>
<span id="2-clone-your-fork"></span>
<span id="3-set-up-your-development-environment"></span>

## Set up

You need Git and [uv](https://docs.astral.sh/uv/getting-started/installation/). You do not need a CANFAR account.

1. Fork [opencadc/canfar](https://github.com/opencadc/canfar) on GitHub, and clone your fork. Replace `USERNAME`
   with your GitHub name.

    ```bash
    git clone https://github.com/USERNAME/canfar.git
    cd canfar
    ```

2. Install the client with the tools for tests and documentation.

    ```bash
    uv sync --group dev --group docs
    ```

    uv creates the virtual environment in `.venv`. The client supports Python 3.11 to 3.15. To choose a version,
    add `--python 3.13`.

3. Install the Git hooks. They check your files at each commit.

    ```bash
    uv run pre-commit install
    ```

You can work without uv. The tools are dependency groups in `pyproject.toml`, and pip 25.1 or later installs them
with `--group`.

<span id="4-make-your-changes"></span>
<span id="5-run-the-tests"></span>
<span id="running-tests-efficiently"></span>

## Run the checks

Make one change on its own branch. When you change how the client behaves, add or change a test.

Before you open a pull request, run both checks. Neither needs a CANFAR account.

```bash
uv run pre-commit run --all-files
uv run pytest tests -m "not slow"
```

`pre-commit` runs every hook on all files that Git tracks, so run `git add` for a new file first. The hooks include
Ruff for format and lint, ty for types, and scanners for secrets. `pytest` runs the fast tests.

Continuous integration (CI) runs the same two checks on every pull request to `main`. It runs the tests with
Python 3.11 to 3.15, and fails when they cover less than 75% of the code.

Tests with the marker `slow` use a real Server and need a CANFAR account. CI runs them after a change of
`canfar/` or `tests/` reaches `main`. To run one test file or the slow tests, see
[Run the Tests](https://www.opencadc.org/canfar/edge/client/testing/).

<span id="contributing-to-documentation"></span>
<span id="documentation"></span>

## Write documentation

Preview the pages of `docs/` at `http://localhost:8000` while you write, and build the site before you submit.

```bash
uv run --group docs zensical serve
uv run --group docs zensical build --clean --strict
```

The strict build fails on a link or an API name that it cannot resolve. Each kind of box has one meaning:

| Box | Use it when |
| --- | --- |
| `danger` | The step can delete data or expose a secret. |
| `warning` | The step fails, or wastes time or compute. |
| `note` | A condition changes what the reader does. |
| `tip` | A shorter way exists. |
| `success` | A tutorial shows the result of a step. |
| `info` | A feature is in beta or not released. |
| `quote` | The reader copies the text to cite. |

Five more rules apply:

- **Menu labels and page titles** are in Title Case, with `&` for "and". Headings inside a page are in sentence case.
- **Tabs** have one of these labels: `Portal`, `CLI`, `Python`, `Async Python`, `macOS`, `Linux`, `Windows`, or the
  name of a coding agent.
- **Headings** that other pages link to have a fixed id, such as `## Renew a Session { #renew }`. Keep the id
  when you change the heading.
- **Links** stand in the text where the reader needs them. Do not end a page with a list such as "Next steps".
- **Examples** work as shown, and use the image `skaha/astroml:latest`.

These fast tests compare the pages with the code:

| Test | Checks |
| --- | --- |
| `tests/test_docs_site.py` | Menu, boxes, and tabs |
| `tests/test_docs_reference.py` | Options and settings |
| `tests/test_docs_examples.py` | Python examples |
| `tests/test_skills.py` | `canfar` commands and Python names |
| `tests/test_docs_api.py` | Docstrings |

<span id="6-commit-your-changes"></span>
<span id="7-push-changes-to-your-fork"></span>
<span id="8-create-a-pull-request"></span>

## Submit a change

1. Commit with a [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) message, such as
   `fix(cli): name the create kind argument`. Release Please builds the changelog from these messages. To write
   a message step by step, run:

    ```bash
    uv run cz commit
    ```

2. Push the branch to your fork, and open a pull request against `main` of `opencadc/canfar`.
3. In the description, say what the change does and name the checks that you ran.

<span id="9-celebrate"></span>

The maintainers review the pull request and merge it when it is ready.
