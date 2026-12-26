# The CANFAR Skill

`skills/canfar/` is the one skill published for the coding agents of users. Users install it with `npx skills add opencadc/canfar --skill canfar`. See [Use CANFAR with a Coding Agent](<https://www.opencadc.org/canfar/edge/platform/agent-skill/index.md>) for installation and invocation in each agent. The skill is separate from `AGENTS.md`, which guides agents that work on this repository.

## How it stays true

Each kind of knowledge has one source of truth, and the skill copies as little of it as possible:

| Knowledge | Source of truth | What the skill does |
| --- | --- | --- |
| Flags, options, signatures | The user's installed `canfar --help` and `help()` | Tells the agent to read them first |
| Platform topics: storage, images, permissions, DOI | `docs/` | Points at the page in its topic table |
| Workflows, completion criteria, gotchas | `skills/canfar/` | States them, pinned by tests |

`tests/test_skills.py` runs with the fast tests and fails in these cases:

- A `canfar` command in the skill, or in the user docs, names a command or an option that the CLI rejects.
- A Python example imports a missing name, calls a missing method, or passes an argument that the API lacks.
- A dotted API name in the prose of the skill does not resolve.
- The machine-output list of the skill differs from the commands that own `-o`.
- A docs URL, an anchor, or a relative link in the skill has no target.

The user docs are `README.md` and the pages under `docs/`. The test leaves out `docs/agents/`, `docs/client/migration.md`, `docs/changelog.md`, and `docs/releases/` except `2026-3.md`, because those pages name removed interfaces on purpose.

A change to the CLI or the Python API therefore updates the docs and the skill in the same pull request.

## Which docs the skill links

`npx skills add` installs the skill from `main`, so the skill links the `edge` docs, which `mike` deploys from `main`. `latest` is the last release. It can describe an older interface, or lack a page that the skill points at.

The `llmstxt` plugin in `zensical.toml` writes `llms.txt`, an index of the pages, and a Markdown copy of each page. For example, the site serves `platform/doi/index.md` beside `platform/doi/`. The plugin makes the copies from the finished pages, so they include the generated API reference, and their links lead to other copies. `tests/test_docs_site.py` fails when a page is missing from the index.

## Editing the skill

- Put new platform knowledge in `docs/` and add its page to the topic table. Human readers need it too, and the people who run the platform review the docs.
- Keep `SKILL.md` to what every request needs. Material for one kind of request belongs in `skills/canfar/references/`, which the routing table leads to.
- State the command that exists. The command test has no allowance for removed commands in the skill.
- End each step on a condition that the agent can observe. Use the three states of the skill: accepted, Running, verified.

Run the checks of the skill:

```bash
uv run pytest tests/test_skills.py --no-cov -n0
```
