<div id="containers"></div>
<div id="container-images"></div>
<div id="technical-details"></div>

# Software and images

A Container Image holds the software of a Session: the system libraries, the astronomy packages, and the
application that starts. Choose a listed image, or add the software that you miss.

The image is the same for everyone who launches it. Your launch adds the kind of Session, the resources, your
storage, and, for a `headless` Session, the command.

<span id="session-type-integration"></span>
<span id="notebook-sessions"></span>
<span id="batchheadless-sessions"></span>
<span id="contributed-application-sessions"></span>
<span id="carta-radio-astronomy-visualisation"></span>
<span id="desktop-ubuntu-environment"></span>
<span id="notebook-jupyter-environment"></span>
<span id="firefly-catalogue-data-analysis"></span>
<span id="version-management"></span>
<span id="choose-an-image"></span>

## Choose an image { #choose }

Each image has a label for every [kind of Session](../sessions/index.md#kinds) that it can run. The Science Portal
offers the images of the kind that you choose. On the command line, [list them](registry.md#find):

```bash
canfar image ls --kind notebook
```

| You want | Use |
| --- | --- |
| Python analysis in a notebook | `skaha/astroml:latest`, which the portal suggests for a [Notebook](../sessions/notebook.md) |
| The same analysis as a script without a window | `skaha/astroml:latest` in a [`headless` Session](../sessions/batch.md) |
| CASA, or another program with windows | A [Desktop](../sessions/desktop.md) Session, and [the image of the program](../community/CASA_and_more.md) from its **AstroSoftware** menu |
| A look at an image cube | A [CARTA](../sessions/carta.md) Session with the image that the portal suggests |
| Catalogues and images side by side | A [Firefly](../sessions/firefly.md) Session with the image that the portal suggests |
| VS Code, a code editor, in the browser | A [Contributed](../sessions/contributed.md) Session with the image `vscode`, which the portal suggests |

`canfar image ls` shows the name, a short digest, and the kinds of an image, not the software inside. To see what an
image holds, launch it and look:

```bash title="In your Session"
python --version
python -m pip list
```

The maintainers of an image can move a tag such as `latest` to a new build. For a result that you must repeat, note
the name and the digest. The column `ID` of `canfar image ls` shows its first 12 characters, and
[`Images.details()`](../../client/images.md) returns all of it in Python.

<span id="what-are-containers"></span>
<span id="why-containers-matter-for-astronomy"></span>
<span id="traditional-software-installation"></span>
<span id="canfar-containers"></span>
<span id="container-architecture-on-canfar"></span>
<span id="runtime"></span>
<span id="how-containers-relate-to-sessions"></span>
<span id="desktop-container"></span>
<span id="desktop-app-containers"></span>
<span id="canfar-supported-containers"></span>
<span id="visualisation-containers"></span>
<span id="development-and-desktop-containers"></span>
<span id="container-selection-guide"></span>
<span id="container-updates-and-maintenance"></span>
<span id="build-time-and-run-time"></span>

## Add software that an image lacks { #add-software }

A Session never changes its image, and you are never root in a Session. So `sudo`, `apt`, and `dnf` fail, and a
file that you write outside your storage is gone when the Session ends. Three ways remain:

| You need | Do this | How long it stays |
| --- | --- | --- |
| A Python package | [Install it into your home directory](../sessions/notebook.md#packages), or into an environment under `/arc`. This needs no root. | Until you remove it, in every Session with the same Python version |
| A compiler, a library, or a tool that the Alliance provides | Load a module of the [Alliance software (CVMFS)](../cvmfs.md), on a Server that mounts it. | In the shell that loaded it |
| A system package, or the same software for every run and every collaborator | [Build your own image](build.md). | In each Session of that image |

Keep software that must stay the same in an image. Keep your scripts and your settings under `/arc`.

<span id="storage-mounting-and-integration"></span>
<span id="canfar-storage-integration"></span>
<span id="storage-hierarchy"></span>
<span id="storage-best-practices"></span>
<span id="runtime-storage"></span>

An image holds no data. Each Session mounts [your storage](../storage/index.md#locations), where `/arc` keeps
files and `/scratch` is gone with the Session.

<span id="user-context-and-permissions"></span>

## What a Server requires of an image

An image must come from a registry that the Server trusts, work as your user without root, and start what its
kind expects. See [What the Server requires](build.md#requirements).

<span id="resource-and-security-considerations"></span>
<span id="build-time-vs-runtime"></span>
<span id="build-time"></span>
<span id="build-and-publish"></span>
<span id="related-guides"></span>

## Next steps

- [Build your own image](build.md) and test it on your computer.
- [Push it to the Container Registry and label it](registry.md#push), so that the Server lists it.
- [Launch an image that needs a credential](registry.md#private).
