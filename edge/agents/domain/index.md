# Domain Docs

Read the domain documentation before architecture, diagnosis, test design, implementation planning, or issue-writing work.

## Single-context layout

- `CONTEXT.md` at the repository root is the domain glossary for CANFAR.
- Specifications, product requirements documents (PRDs), and implementation decisions are in the selected Jira or GitHub work item. See [Issue Trackers](<https://www.opencadc.org/canfar/edge/agents/issue-tracker/index.md>). Follow the links between trackers, and respect the identified authoritative record for each piece of work.
- The records under `docs/agents/adrs/` give supporting decision context. Read the records that are relevant to the change. Verify their implementation and release claims against the current code and the relevant tracker records.
- `docs/agents/architecture.md` maps the implementation.
- Dated research and review reports, when the repository holds any, are in `docs/agents/research/` and `docs/agents/reviews/`. Such a report is evidence from its recorded revision.

This repository uses one glossary. It does not need a `CONTEXT-MAP.md` or a parallel `docs/adr/` tree. Create new ADR or RFC files as authoritative decisions only when the user explicitly requests that change in convention.

## Consumer rules

- Use the vocabulary of the glossary when you name concepts in issues, plans, tests, and reviews. Examples are Authentication, Authentication Record, Science Platform Server, Server Selection, Session, and Container Image.
- Keep `CONTEXT.md` free of implementation. It names domain concepts and their relationships. It is not a specification or a module map.
- If a concept is missing or overloaded, use `grill-with-docs` and `domain-modeling` to resolve the term before you update the glossary.
- Report conflicts with an existing Jira, GitHub, or repository decision record explicitly. Do not silently supersede a decision, and do not assume that an old report describes the current implementation.
- If a supporting document does not exist, continue with the available context. Do not create missing ADRs or context files to satisfy a generic skill template.
