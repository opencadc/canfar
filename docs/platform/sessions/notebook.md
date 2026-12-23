---
icon: lucide/notebook-text
---

# Notebook Sessions

A Notebook Session runs JupyterLab on CANFAR and shows it in your browser. Use it to explore data, to test a
reduction, and to prepare a script for a [`headless` Session](batch.md).

<span id="overview"></span>
<span id="creating-a-notebook-session"></span>
<span id="step-1-access-session-creation"></span>
<span id="step-2-choose-your-container"></span>
<span id="available-containers"></span>
<span id="step-3-configure-session-resources"></span>
<span id="session-name"></span>
<span id="memory-allocation"></span>
<span id="cpu-cores"></span>
<span id="step-4-launch-session"></span>
<span id="launch-from-the-command-line-optional"></span>

## Launch a Notebook

In the [Science Portal](https://www.canfar.net/science-portal/), [launch a Session](manage.md#launch) with the
**Kind** `notebook` and the suggested image. When its card shows `Running`, click it.

On the command line, `canfar create` prints the `SESSION_ID`:

```bash
canfar create notebook skaha/astroml:latest
canfar open SESSION_ID
```

`canfar image ls --kind notebook` lists the images for this kind.

<span id="working-with-casa"></span>
<span id="use-a-specialised-image"></span>

If you [choose an image](../containers/index.md#choose) with CASA or another special package, follow the
documentation of that image.

<span id="using-jupyter-lab"></span>
<span id="interface-overview"></span>
<span id="starting-your-first-notebook"></span>
<span id="persistent-storage-locations"></span>
<span id="create-run-and-save-a-notebook"></span>

## Save your work under `/arc`

JupyterLab opens in your home directory, `/arc/home/USERNAME`. Its file browser starts at `/`, so it also reaches
`/arc/projects/PROJECT`.

Save notebooks, code, and results under `/arc`. To save a notebook, select **File > Save Notebook**. Files under
`/arc` stay [when the Session ends](index.md#what-stays). Files in `/scratch` and the variables of the kernel do not.

<span id="collaboration"></span>
<span id="best-practices-for-collaboration"></span>
<span id="sharing-notebooks"></span>

To share a notebook with your project, save it under `/arc/projects/PROJECT`, where you need
[write access](../permissions.md).

<span id="close-the-tab-and-come-back"></span>

Closing the browser tab does not end the Session. [Open it again](manage.md#open) to come back,
[renew it](manage.md#renew) before its lifetime is over, and [delete it](manage.md#delete) when you are done.

<span id="advanced-features"></span>
<span id="jupyter-extensions"></span>
<span id="python-package-management"></span>
<span id="installing-additional-packages"></span>

## Install Python packages { #packages }

A Session runs as your user and never as root, so `sudo` and system packages are not available. You can install
Python packages, and the place where pip puts a package decides whether you keep it:

- A package in the Python of the image is part of the container, and is gone when the Session ends.
- A package under your home directory stays, because your home directory is under `/arc`.

Plain `pip install PACKAGE` writes into the image when the image allows it. Otherwise pip prints
`Defaulting to user installation` and uses your home directory.

### Install a package that stays

```bash title="In a terminal of JupyterLab"
pip install --user PACKAGE
```

In a notebook cell, write `%pip install --user PACKAGE` and restart the kernel. pip puts the package under
`/arc/home/USERNAME/.local`. Every later Session whose image has the same Python version finds it there, a
`headless` Session too.

!!! warning "A user install hides the package of the image"

    A package that you installed with `--user` replaces the version of that package in every image with the same
    Python version. If an image stops working, run `pip uninstall PACKAGE`.

### Keep an environment for a project

A virtual environment under `/arc` keeps a set of packages apart from your other work. Replace `survey` with a name
of your own.

```bash title="In a terminal of JupyterLab"
python -m venv --system-site-packages /arc/home/USERNAME/envs/survey
/arc/home/USERNAME/envs/survey/bin/pip install ipykernel PACKAGE
/arc/home/USERNAME/envs/survey/bin/python -m ipykernel install --user --name survey
```

The last command registers the environment as a kernel. JupyterLab then offers `survey` when you create a notebook,
in this Session and in later ones.

`--system-site-packages` lets the environment use the packages of the image, and those that you installed with
`pip install --user`. Leave it out for an empty environment. The environment uses the Python of the image that made
it, so use it with that image.

### Put the software into an image

When you need system packages, the same software for a team, or a run that others can repeat,
[build your own image](../containers/index.md#add-software).

<span id="accessing-cvmfs-software"></span>

Some Servers also offer compiled software of the Alliance that needs no install, through [CVMFS](../cvmfs.md).

<span id="file-management"></span>
<span id="uploading-files"></span>
<span id="efficient-data-loading"></span>
<span id="terminal-access"></span>
<span id="performance-optimisation"></span>
<span id="memory-management"></span>
<span id="storage-performance"></span>

## Work with files

The file browser and the terminal of JupyterLab work inside the Session, so they see the same files as your code.

| To | Do this |
| --- | --- |
| Upload or download a few files | Use the file browser of JupyterLab, or [Storage Management](../storage/transfers.md#browser). |
| Copy many files or large files | Run [`canfar data cp`](../storage/transfers.md#terminal). Large uploads are often more reliable this way. |
| Read and write fast | [Work in `/scratch`](../storage/transfers.md#scratch), then copy the results to `/arc`. |
| Read a remote file in Python | [Open it without a copy](../../client/data.md#open). |

A slow notebook may read the same remote file again and again. Copy the file to `/scratch` once, or use a
[cache](../../client/data.md#cache).

To change the size of the text, use the **Settings** menu of JupyterLab or the zoom of your browser.

<span id="move-from-exploration-to-automation"></span>

## Move a notebook to a script

For a reduction that you repeat, save the code as a script under `/arc`, with the input and output paths as
arguments. Then [run it as a `headless` Session](batch.md#run-one-script) with the same image. Record the image, the
resources, the paths, and the revision of the code with each run.

<span id="common-issues"></span>
<span id="kernel-not-starting"></span>
<span id="out-of-memory-errors"></span>
<span id="slow-performance"></span>
<span id="file-upload-issues"></span>
<span id="troubleshooting"></span>

## If the kernel dies or does not start

A kernel that dies, or a program that prints `Killed`, has usually used more memory than the Session may have. See
[`Killed` or exit code 137](../support/index.md#killed).

A kernel that does not start can point to a problem with the image or with the resources. Check
`canfar info SESSION_ID` and `canfar events SESSION_ID`. Then read the output of JupyterLab with
`canfar logs SESSION_ID`, or with **View session logs** on the card in the portal. The logs exist as soon as the
container has started, even while the Session is still `Pending`.

For other problems, see [Troubleshooting & Support](../support/index.md).
