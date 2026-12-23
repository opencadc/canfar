---
icon: lucide/bot
---

<div id="canfar-agent-skill"></div>

# Use CANFAR with a Coding Agent

Let a coding agent, such as Claude Code or Codex, launch Sessions, plan batch work, copy data, and answer questions
about CANFAR for you. The `canfar` skill gives the agent the instructions for these tasks. Its source is in the
[CANFAR repository](https://github.com/opencadc/canfar/tree/main/skills/canfar).

The agent uses the tools and the permissions of the environment in which it runs.

<span id="get-the-skill"></span>

## Install the skill

!!! note "Before you start"

    - You need a coding agent on your computer.
    - You need [Node.js with npm](https://docs.npmjs.com/downloading-and-installing-node-js-and-npm/). The installer
      requires Node.js 22.20.0 or newer. Its
      [`package.json`](https://github.com/vercel-labs/skills/blob/main/package.json) names the current requirement.
    - You need [Git](https://git-scm.com/downloads).

In the terminal of your project, run:

```bash title="On your computer"
npx skills add opencadc/canfar --skill canfar
```

The command runs the [`skills` installer](https://www.skills.sh/docs/cli). If npm asks to download the `skills`
package, confirm. Then select your agent and a scope.

| Scope | The skill is available |
| --- | --- |
| Project | In the project where you ran the command. |
| Global | In all your projects on this computer, for the agent that you selected. |

To select the global scope without the question, add `--global` to the command.

If the installer asks for a
[method](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#scope-and-methods), keep the symbolic
link, which it recommends. Choose the copy method if your system does not support symbolic links.

<span id="next-steps"></span>
With the skill alone, the agent can answer questions from the documentation. To launch Sessions or copy data, the
agent also needs the [client](../client/get-started.md), and you need an
[account with access](get-started.md#get-access). The agent installs the client only when you ask for it.

## Use the skill in your agent

Call the skill by name once, to check that your agent finds it. These agents also select the skill by themselves when
a request fits its description.

=== "Claude Code"

    In Claude Code, [type `/canfar`](https://code.claude.com/docs/en/skills) and your request:

    ```text { .canfar-wrap }
    /canfar explain where I should save my CANFAR results so they survive the end of a session.
    ```

=== "Codex"

    In the Codex CLI or the Codex editor extension,
    [type `$` and select `canfar`](https://learn.chatgpt.com/docs/build-skills#how-chatgpt-and-codex-use-skills), or
    find the skill with `/skills`. Then send your request:

    ```text { .canfar-wrap }
    $canfar explain where I should save my CANFAR results so they survive the end of a session.
    ```

=== "Cursor"

    In the Agent chat of Cursor, [type `/`, select `canfar`](https://cursor.com/docs/skills#how-skills-work), and
    add your request:

    ```text { .canfar-wrap }
    /canfar explain where I should save my CANFAR results so they survive the end of a session.
    ```

=== "GitHub Copilot"

    In the chat of GitHub Copilot in Visual Studio Code,
    [type `/`, select `canfar`](https://code.visualstudio.com/docs/agent-customization/agent-skills#use-skills-as-slash-commands),
    and add your request:

    ```text { .canfar-wrap }
    /canfar explain where I should save my CANFAR results so they survive the end of a session.
    ```

## Ask for what you want

Describe the task and the result that you expect. Name the Science Platform Server, the project, and the input and
output paths. Name the Container Image or the package versions that your analysis requires. Say so when you want a
plan before the agent acts.

In these examples, replace `PROJECT` and `SESSION_ID` with your own values. `canfar` is the Server Name of CANFAR.

### Start a notebook

```text { .canfar-wrap }
Start a notebook on the CANFAR Server canfar for my work. Use an available astronomy image, wait until the Session is Running, and give me its connection link and ID.
```

### Plan a batch run

```text { .canfar-wrap }
Plan a CANFAR batch run for reduce.py over the FITS files in /arc/projects/PROJECT/raw. Use four replicas and save outputs in /arc/projects/PROJECT/reduced. Check how the script will reach the remote Sessions and show me the plan before submitting it.
```

### Copy results

```text { .canfar-wrap }
Copy ./results from my laptop to arc:/projects/PROJECT/results and check that the expected files arrived.
```

### Diagnose a Session

```text { .canfar-wrap }
Find out why CANFAR Session SESSION_ID is still Pending and explain what I should do next.
```

## Complete login yourself

The skill tells the agent to check your installed client and to read the help of its commands. When a login is
missing or has expired, the agent asks you to log in.

!!! danger "Keep passwords and tokens out of the chat"

    Enter your password or approve the device yourself. Do not paste credentials into the chat, a script, or a
    shared log.

Run the command for your [Identity Provider (IDP)](../cli/authentication-contexts.md#log-in) in your own terminal.
For the Canadian Astronomy Data Centre (CADC), run:

```bash title="On your computer"
canfar login cadc
```

For the SKA Regional Centre Network (SRCNet), run `canfar login srcnet`. Then tell the agent to continue.

## Check the result

The skill has the agent finish with a report. The report has the Session IDs with their states, the output paths
that the agent checked, and the command that cleans up. The agent may claim only a state that it observed.

| State | The agent observed |
| --- | --- |
| accepted | `canfar create` returned a Session ID. The Session can still wait or fail. |
| Running | The Session reports the status `Running` and an address to open. |
| verified | The expected output is in persistent storage and passed its check. |

For a task that writes data, the work is complete only when the output is verified.

Review the report before you ask for cleanup. The skill tells the agent to delete only the Sessions of this work, and
only when you ask. It also tells the agent to wait for your explicit instruction before an action that you cannot
undo. Publishing a DOI and making data public are such actions.

## Update or remove the skill

To see whether `canfar` is installed, list the skills:

```bash title="On your computer"
npx skills list
```

The list has the skills of the project. Add `--global` to list the global skills. To update or remove only this
skill, use the [command](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) for the scope that you
chose at the installation.

| Scope | Update | Remove |
| --- | --- | --- |
| Project | `npx skills update canfar --project` | `npx skills remove canfar` |
| Global | `npx skills update canfar --global` | `npx skills remove canfar --global` |

Run the project commands in the directory of the project.

## If the skill does not appear

1. Run `npx skills list`, with `--global` for a global installation. Check the agent and the scope in the output.
2. For a project installation, open that project in your agent. The installation must be on the computer where the
   agent runs.
3. Call the skill by name as [your agent expects it](#use-the-skill-in-your-agent).
4. Restart Codex if it does not show a change. Restart Cursor, because it looks for skills when it starts.
5. If the installer rejects a command or reports an unsupported Node.js version, check the
   [requirements and options of the installer](https://github.com/vercel-labs/skills).
