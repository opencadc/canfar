# Software & Images

A Container Image holds the software of a Session: the system libraries, the astronomy packages, and the application that starts. Choose a listed image, or add the software that you miss.

The image is the same for everyone who launches it. Your launch adds the kind of Session, the resources, your storage, and, for a `headless` Session, the command.

## Choose an image

Each image has a label for every [kind of Session](<https://www.opencadc.org/canfar/edge/platform/sessions/index.md#kinds>) that it can run. The Science Portal offers the images of the kind that you choose. On the command line, [list them](<https://www.opencadc.org/canfar/edge/platform/containers/registry/index.md#find>):

```bash
canfar image ls --kind notebook
```

| You want | Use |
| --- | --- |
| Python analysis in a notebook | `skaha/astroml:latest`, which the portal suggests for a [Notebook](<https://www.opencadc.org/canfar/edge/platform/sessions/notebook/index.md>) |
| The same analysis as a script without a window | `skaha/astroml:latest` in a [`headless` Session](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md>) |
| CASA, or another program with windows | A [Desktop](<https://www.opencadc.org/canfar/edge/platform/sessions/desktop/index.md>) Session, and [the image of the program](<https://www.opencadc.org/canfar/edge/platform/community/CASA_and_more/index.md>) from its **AstroSoftware** menu |
| A look at an image cube | A [CARTA](<https://www.opencadc.org/canfar/edge/platform/sessions/carta/index.md>) Session with the image that the portal suggests |
| Catalogues and images side by side | A [Firefly](<https://www.opencadc.org/canfar/edge/platform/sessions/firefly/index.md>) Session with the image that the portal suggests |
| VS Code, a code editor, in the browser | A [Contributed](<https://www.opencadc.org/canfar/edge/platform/sessions/contributed/index.md>) Session with the image `vscode`, which the portal suggests |

`canfar image ls` shows the name, a short digest, and the kinds of an image, not the software inside. To see what an image holds, launch it and look:

In your Session

```bash
python --version
python -m pip list
```

The maintainers of an image can move a tag such as `latest` to a new build. For a result that you must repeat, note the name and the digest. The column `ID` of `canfar image ls` shows its first 12 characters, and [`Images.details()`](<https://www.opencadc.org/canfar/edge/client/images/index.md>) returns all of it in Python.

## Add software that an image lacks

A Session never changes its image, and you are never root in a Session. So `sudo`, `apt`, and `dnf` fail, and a file that you write outside your storage is gone when the Session ends. Three ways remain:

| You need | Do this | How long it stays |
| --- | --- | --- |
| A Python package | [Install it into your home directory](<https://www.opencadc.org/canfar/edge/platform/sessions/notebook/index.md#packages>), or into an environment under `/arc`. This needs no root. | Until you remove it, in every Session with the same Python version |
| A compiler, a library, or a tool that the Alliance provides | Load a module of the Alliance from [CVMFS](<https://www.opencadc.org/canfar/edge/platform/cvmfs/index.md>), on a Server that mounts it. | In the shell that loaded it |
| A system package, or the same software for every run and every collaborator | [Build your own image](<https://www.opencadc.org/canfar/edge/platform/containers/build/index.md>). | In each Session of that image |

Keep software that must stay the same in an image. An image holds no data, so keep your files, your scripts, and your settings [under `/arc`](<https://www.opencadc.org/canfar/edge/platform/storage/index.md#locations>).

## What a Server requires of an image

An image must come from a registry that the Server trusts, work as your user without root, and start what its kind expects. See [What the Server requires](<https://www.opencadc.org/canfar/edge/platform/containers/build/index.md#requirements>).
