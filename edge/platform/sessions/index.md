# Sessions

A Session is a computing environment that a Science Platform Server runs for you. It has the software of one [Container Image](<https://www.opencadc.org/canfar/edge/platform/containers/index.md#choose>), the [cores and memory](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#flexible-and-fixed>) that you request, and your [CANFAR storage](<https://www.opencadc.org/canfar/edge/platform/storage/index.md>).

To launch a Session now, follow [Launch a Session](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#launch>). [Settings](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#settings>) explains each field of the launch form.

## Kinds of Session

| Kind | Use it for | You work in | Guide |
| --- | --- | --- | --- |
| `notebook` | Python analysis | JupyterLab | [Notebook Sessions](<https://www.opencadc.org/canfar/edge/platform/sessions/notebook/index.md>) |
| `desktop` | CASA and other programs with windows | A Linux desktop | [Desktop Sessions](<https://www.opencadc.org/canfar/edge/platform/sessions/desktop/index.md>) |
| `carta` | Images and spectral cubes | CARTA | [CARTA Sessions](<https://www.opencadc.org/canfar/edge/platform/sessions/carta/index.md>) |
| `firefly` | Tables and images | Firefly | [Firefly Sessions](<https://www.opencadc.org/canfar/edge/platform/sessions/firefly/index.md>) |
| `contributed` | Web applications from the community | The page of the application | [Contributed Applications](<https://www.opencadc.org/canfar/edge/platform/sessions/contributed/index.md>) |
| `headless` | Scripts and pipelines that run without you | No window. You read the logs. | [Headless Sessions](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md>) |

The first five kinds are interactive and open in your browser. The Science Portal launches and shows only these. For a `headless` Session, use the command line or Python.

## States of a Session

A new Session starts as `Pending`. The launch returns its ID at once and does not wait until the Session runs.

| Status | Meaning | What to do |
| --- | --- | --- |
| `Pending` | The Session waits for free resources, the Server pulls its image, or its application starts. | Wait, or [find out why it waits](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#events>). |
| `Running` | The application is ready. In a `headless` Session, the command runs. | [Open the Session](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#open>). |
| `Completed` | The Session ended without an error. In a `headless` Session, the command ended with exit code 0. | Check your results. |
| `Failed` | A `headless` command ended with an error, the Session reached the end of its lifetime, or its application failed again and again. | [Read the logs](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#events>) of a `headless` Session soon. In the other two cases, the logs can be gone already. |
| `Terminating` | The Session stops. | Nothing. |

A `Running` Session goes back to `Pending` when its application stops answering. The same happens when the Server stops the Session to make room for work with a higher priority. After such a stop, the Session starts again from the beginning, with an empty `/scratch`.

You cannot stop a Session and start it again. It runs until you delete it, until its command ends, or until its [lifetime](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#lifetime>) is over.

The portal hides `Failed` and `headless` Sessions. [`canfar ps --all`](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#status>) lists every status.

## What stays after a Session ends

A Session is temporary, and so is everything that is not under `/arc`.

| What | After the Session ends |
| --- | --- |
| Files under `/arc/home/USERNAME/` and `/arc/projects/PROJECT/` | They stay. |
| Files in `/scratch` | The Server deletes them with the Session. |
| Running programs, and the variables of a notebook kernel | They are gone. |
| Logs, events, and the entry in `canfar ps --all` | By default, the Server keeps them for 1 day, or for 1 hour for a `headless` Session. If you delete the Session, they go at once. |
| Software that you installed into the container | It is gone. [Packages under your home directory](<https://www.opencadc.org/canfar/edge/platform/sessions/notebook/index.md#packages>) stay. |

You cannot get files in `/scratch` back. Copy your results to [`/arc` or a VOSpace Service](<https://www.opencadc.org/canfar/edge/platform/storage/index.md#locations>) before you delete a Session, and before its lifetime is over.

## Sessions from a program

The client has every Session operation as a [CLI command](<https://www.opencadc.org/canfar/edge/cli/cli-help/index.md>) and as a method of the Python classes [Session](<https://www.opencadc.org/canfar/edge/client/session/index.md>) and [AsyncSession](<https://www.opencadc.org/canfar/edge/client/async_session/index.md>). The methods return plain lists and dictionaries. [Common Tasks in Python](<https://www.opencadc.org/canfar/edge/client/examples/index.md>) has examples that run.

Some applications have an API of their own when the Session is `Running`, which their documentation describes.
