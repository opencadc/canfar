---
title: Sessions overview
---

<div id="interactive-sessions"></div>

# Sessions

A Session is a computing environment that a Science Platform Server runs for you. It has the software of one
Container Image, the cores and memory that you request, and your CANFAR storage.

<span id="session-management"></span>
<span id="creating-sessions"></span>
<span id="start-a-session"></span>

To launch a Session now, follow [Launch a Session](manage.md#launch). [Settings](manage.md#settings) explains each
field of the launch form.

<span id="session-fundamentals"></span>
<span id="what-are-interactive-sessions"></span>
<span id="key-benefits"></span>
<span id="session-type-comparison"></span>
<span id="choosing-your-session-type"></span>
<span id="for-astronomy-specialisations"></span>
<span id="for-production-work"></span>

## Kinds of Session { #kinds }

| Kind | Use it for | You work in | Guide |
| --- | --- | --- | --- |
| `notebook` | Python analysis | JupyterLab | [Notebook Sessions](notebook.md) |
| `desktop` | CASA and other programs with windows | A Linux desktop | [Desktop Sessions](desktop.md) |
| `carta` | Images and spectral cubes | CARTA | [CARTA Sessions](carta.md) |
| `firefly` | Tables and images | Firefly | [Firefly Sessions](firefly.md) |
| `contributed` | Web applications from the community | The page of the application | [Contributed applications](contributed.md) |
| `headless` | Scripts and pipelines that run without you | No window. You read the logs. | [Batch processing](batch.md) |

The first five kinds are interactive and open in your browser. The Science Portal launches and shows only these.
For a `headless` Session, use the command line or Python.

<span id="session-lifecycle"></span>
<span id="lifecycle-and-status"></span>

## States of a Session { #states }

A new Session starts as `Pending`. The launch returns its ID at once and does not wait until the Session runs.

| Status | Meaning | What to do |
| --- | --- | --- |
| `Pending` | The Session waits for free resources, the Server pulls its image, or its application starts. | Wait, or [find out why it waits](manage.md#events). |
| `Running` | The application is ready. In a `headless` Session, the command runs. | [Open the Session](manage.md#open). |
| `Completed` | The Session ended without an error. In a `headless` Session, the command ended with exit code 0. | Check your results. |
| `Failed` | A `headless` command ended with an error, the Session reached the end of its lifetime, or its application failed again and again. | [Read the logs](manage.md#events) of a `headless` Session soon. In the other two cases, the logs can be gone already. |
| `Terminating` | The Session stops. | Nothing. |

A `Running` Session goes back to `Pending` when its application stops answering. The same happens when the Server
stops the Session to make room for work with a higher priority. After such a stop, the Session starts again from the
beginning, with an empty `/scratch`.

You cannot stop a Session and start it again. It runs until you delete it, until its command ends, or until its
[lifetime](limits.md#lifetime) is over. By default that is 4 days for an interactive Session and 14 days for a
`headless` Session.

The portal hides `Failed` and `headless` Sessions. [`canfar ps --all`](manage.md#status) lists every status.

<span id="storage-integration"></span>
<span id="for-data-analysis"></span>
<span id="storage-boundary"></span>

## What stays after a Session ends { #what-stays }

A Session is temporary, and so is everything that is not under `/arc`.

| What | After the Session ends |
| --- | --- |
| Files under `/arc/home/USERNAME/` and `/arc/projects/PROJECT/` | They stay. |
| Files in `/scratch` | The Server deletes them with the Session. |
| Running programs, and the variables of a notebook kernel | They are gone. |
| Logs, events, and the entry in `canfar ps --all` | By default, the Server keeps them for 1 day, or for 1 hour for a `headless` Session. If you delete the Session, they go at once. |
| Software that you installed into the container | It is gone. [Packages under your home directory](notebook.md#packages) stay. |

You cannot get files in `/scratch` back. Copy your results to
[`/arc` or a VOSpace Service](../storage/index.md#locations) before you delete a Session, and before its lifetime is
over.

<span id="integration-with-platform-services"></span>
<span id="container-environments"></span>
<span id="cvmfs-software-repositories"></span>
<span id="authentication-permissions"></span>
<span id="flexible-allocation-default"></span>
<span id="fixed-allocation"></span>
<span id="resource-allocation"></span>
<span id="resource-selection-guide"></span>
<span id="resource-requests"></span>

## What you choose at launch

Each launch combines three choices.

- **Image.** [Choose an image](../containers/index.md#choose) that holds your software, or load
  [Alliance software from CVMFS](../cvmfs.md).
- **Resources.** Leave out cores and memory for a [flexible Session](limits.md#flexible-and-fixed), or request a
  fixed amount, which can wait longer.
- **Storage.** Every Session sees the same `/arc`. Your [groups and permissions](../permissions.md) decide what you
  may read there.

<span id="api-access-to-sessions"></span>
<span id="session-apis"></span>

## Sessions from a program

The client has every Session operation as a [CLI command](../../cli/cli-help.md) and as a method of the Python
class [Session](../../client/session.md), synchronous and asynchronous. The Python methods return plain lists and
dictionaries. [Common tasks in Python](../../client/examples.md) has examples that run.

Some applications have an API of their own when the Session is `Running`, which their documentation describes.

<span id="related-guides"></span>

## Next steps

- [Launch and manage Sessions](manage.md): launch, open, renew, and delete a Session.
- [Resources and limits](limits.md): how much you can request, and how long a Session lasts.
