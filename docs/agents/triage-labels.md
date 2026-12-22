# Triage labels

Engineering skills use five canonical triage roles. Apply each role as a Jira status or a GitHub issue label,
according to the tracker of the work item.

| Skill role | Jira status | GitHub label | Meaning |
| --- | --- | --- | --- |
| `needs-triage` | `To Do` | `needs-triage` | A maintainer needs to evaluate the issue |
| `needs-info` | `On Hold` | `needs-info` | Waiting for more information |
| `ready-for-agent` | `In Progress` | `ready-for-agent` | Fully specified and ready for an agent to implement |
| `ready-for-human` | `Review` | `ready-for-human` | Requires human implementation or review |
| `wontfix` | `On Hold` | `wontfix` | Nobody will act on it |

## Jira

When a skill says to apply a canonical triage label, use the mapped Jira status through an available workflow
transition. Keep the `CANFAR` label on work in the `CADC` project, and preserve other existing labels. Do not create
Jira labels named after the roles because a generic skill assumes a tracker with labels.

`needs-info` and `wontfix` share `On Hold` on purpose. The status alone does not distinguish them, so read the
triage explanation of the issue. When you triage, record the reason and any information needed to resume work.
These roles describe the triage workflow, not every status in the Jira project.

## GitHub Issues

Use the existing labels in `opencadc/canfar`. When you change the triage role, replace the previous canonical triage
label and preserve unrelated labels, including `PRD`. These labels describe the role. Closing an issue is a
separate action that the requested workflow governs.
