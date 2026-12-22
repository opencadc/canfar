---
icon: lucide/messages-square
---

<div id="get-help-and-shape-canfar"></div>

# Community and feedback

Ask a question, report a problem, or propose an idea in the place where the right people see it. You do not need
to write code, and you do not need to know which part of CANFAR is at fault.

<span id="choose-where-to-post"></span>

## Where to post { #where-to-post }

| You want to | Go to |
| --- | --- |
| Get help with your account, your data, or a Session | [support@canfar.net](mailto:support@canfar.net), with [these details](../support/index.md#contact) |
| Ask how to do something | [Q&A](https://github.com/opencadc/canfar/discussions/categories/q-a) |
| Say what worked, what confused you, or where you needed a workaround | [Feedback](https://github.com/opencadc/canfar/discussions/categories/feedback) |
| Propose an improvement, or add your use case to one | [Ideas](https://github.com/opencadc/canfar/discussions/categories/ideas) |
| Share a notebook, a workflow, or a tip | [Show and tell](https://github.com/opencadc/canfar/discussions/categories/show-and-tell) |
| Report a bug, or correct the documentation | [Issue forms](https://github.com/opencadc/canfar/issues/new/choose) |
| Read what the team announces | [Announcements](https://github.com/opencadc/canfar/discussions/categories/announcements) |
| Chat with other users | [CANFAR Discord](https://discord.gg/vcCQ8QBvBa) |
| Report a security problem | In private, as [the security policy](../../security.md) says |

Start in Feedback if you are unsure. A short description of what you tried to do and what happened is enough.
Commands, examples, and screenshots are optional. Keep one concern in each topic, so that others can follow it.

You need a GitHub account to post or to vote. Without one, use email or Discord. Maintainers ask before they
publish a summary of private feedback, and they answer through the channel that you used. You do not need to
repeat a report in several places.

On the command line, `canfar feedback` prints the address of the issue forms. It opens no browser, sends nothing,
and works without a login.

## What happens after you post

The team reviews new posts each week. A maintainer answers, asks a question, links existing work, or names the
next step. The team guarantees no deadline for an answer.

- **Problems in other software.** Report them here too. Maintainers work with the projects that CANFAR depends
  on.
- **Updates.** The team updates your conversation when a decision or a release changes something. When a fix
  ships, the team names the release and asks whether it solves your problem.
- **Answers.** In Q&A, mark the answer that solved your question as accepted. A workaround can answer a question
  while a linked bug stays open.
- **Open bugs.** A confirmed bug stays open unless the team decides not to fix it. The team does not close a report
  only because it is quiet. It can close a report that lacks details, and then says what would reopen it.

The team intends to summarize the feedback in the release notes of the platform, every three months with the new
release. No release note has such a summary yet.

<span id="follow-an-idea-through-the-roadmap"></span>

## Follow an idea

Each proposal is a discussion in [Ideas](https://github.com/opencadc/canfar/discussions/categories/ideas), and its
status label says where it stands.

| Status | Meaning |
| --- | --- |
| Considering | A proposal without a commitment to build it |
| Planned | The team accepted the scope and intends to build it |
| In progress | The work started. A merged change can still wait for a release. |
| Released | The change is in a published release or in the deployed documentation |
| Not planned | The team does not pursue it. The discussion explains why. |

To support a proposal, upvote it or add your use case in a comment. You can remove an upvote. Explain a concern in
a comment, because a reaction does not count as a vote against.

Votes count beside scientific impact, data safety, accessibility, feasibility, and the cost of maintenance. They
guarantee nothing. A date appears only when the team has committed to a delivery.

## Give feedback on the Data beta

The `canfar data` commands and the Python tools in `canfar.storage` are in beta. The help of `canfar data` says so.
The commands themselves and the Python calls print no notice.

Start a discussion in [Feedback](https://github.com/opencadc/canfar/discussions/categories/feedback), or join one
about the same workflow. Maintainers link each issue or proposal that grows out of your report.

## Participate and help others

Answer a question, try to reproduce a problem, improve an example, test a fix, or share a workflow. Maintainers
mark a task as `help wanted` or `good first issue` when it has a defined scope and a reviewer. For a change to the
code, read the [contributor guide](../../contributing.md).

Criticism and disagreement are welcome. Discuss the behaviour or the proposal, not the person. An incomplete
report or imperfect English is no misconduct. The [Code of Conduct](../../conduct.md) applies in each community
space, and it explains private reports and enforcement.

## Keep private information private

!!! danger "Everyone can read a discussion and an issue"

    Do not post a password, a token, a certificate, a full configuration file, or private research data. Read
    error text and screenshots before you share them. Debug logs can hold response bodies and paths.

For account access, an outage, or a concern about private data, write to
[support@canfar.net](mailto:support@canfar.net). The discussions are not a channel for emergencies.
