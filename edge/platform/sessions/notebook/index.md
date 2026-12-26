# Notebook Sessions

A Notebook Session runs JupyterLab on CANFAR and shows it in your browser. Use it to explore data, to test a reduction, and to prepare a script for a [`headless` Session](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md>).

## Launch a Notebook

In the [Science Portal](<https://www.canfar.net/science-portal/>), [launch a Session](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#launch>) with the **Kind** `notebook` and the suggested image. When its card shows `Running`, click it.

On the command line, `canfar create` prints the `SESSION_ID`:

```bash
canfar create notebook skaha/astroml:latest
canfar open SESSION_ID
```

`canfar image ls --kind notebook` lists the images for this kind.

If you [choose an image](<https://www.opencadc.org/canfar/edge/platform/containers/index.md#choose>) with CASA or another special package, follow the documentation of that image.

## Save your work under `/arc`

JupyterLab opens in your home directory, `/arc/home/USERNAME`. In its file browser you can go up to `/`, and from there to `/arc/projects/PROJECT`.

Save notebooks, code, and results under `/arc`. To save a notebook, select **File \> Save Notebook**. Files under `/arc` stay [when the Session ends](<https://www.opencadc.org/canfar/edge/platform/sessions/index.md#what-stays>). Files in `/scratch` and the variables of the kernel do not.

To share a notebook with your project, save it under `/arc/projects/PROJECT`, where you need [write access](<https://www.opencadc.org/canfar/edge/platform/permissions/index.md>).

Closing the browser tab does not end the Session. [Open it again](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#open>) to come back, [renew it](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#renew>) before its lifetime is over, and [delete it](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#delete>) when you are done.

## Install Python packages

A Session runs as your user and never as root, so `sudo` and system packages are not available. You can install Python packages, and the place where pip puts a package decides whether you keep it:

- A package in the Python of the image is part of the container, and is gone when the Session ends.
- A package under your home directory stays, because your home directory is under `/arc`.

Plain `pip install PACKAGE` writes into the image when the image allows it. Otherwise pip prints `Defaulting to user installation` and uses your home directory.

### Install a package that stays

In a terminal of JupyterLab

```bash
pip install --user PACKAGE
```

In a notebook cell, write `%pip install --user PACKAGE` and restart the kernel. pip puts the package under `/arc/home/USERNAME/.local`. Every later Session whose image has the same Python version finds it there, a `headless` Session too.

> [!WARNING]
>
> **A user install hides the package of the image**
>
> A package that you installed with `--user` replaces the version of that package in every image with the same Python version. If an image stops working, run `pip uninstall PACKAGE`.

### Keep an environment for a project

A virtual environment under `/arc` keeps a set of packages apart from your other work. Replace `survey` with a name of your own.

In a terminal of JupyterLab

```bash
python -m venv --system-site-packages /arc/home/USERNAME/envs/survey
/arc/home/USERNAME/envs/survey/bin/pip install ipykernel PACKAGE
/arc/home/USERNAME/envs/survey/bin/python -m ipykernel install --user --name survey
```

The last command registers the environment as a kernel. JupyterLab then offers `survey` when you create a notebook, in this Session and in later ones.

`--system-site-packages` lets the environment use the packages of the image, and those that you installed with `pip install --user`. Leave it out for an empty environment. The environment uses the Python of the image that made it, so use it with that image.

### Put the software into an image

When you need system packages, the same software for a team, or a run that others can repeat, [build your own image](<https://www.opencadc.org/canfar/edge/platform/containers/index.md#add-software>).

Some Servers also offer compiled software of the Alliance that needs no install, through [CVMFS](<https://www.opencadc.org/canfar/edge/platform/cvmfs/index.md>).

## Work with files

The file browser and the terminal of JupyterLab work inside the Session, so they see the same files as your code.

| To | Do this |
| --- | --- |
| Upload or download a few files | Use the file browser of JupyterLab, or [Storage Management](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md#browser>). |
| Copy many files or large files | Run [`canfar data cp`](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md#terminal>). Large uploads are often more reliable this way. |
| Read and write fast | [Work in `/scratch`](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md#scratch>), then copy the results to `/arc`. |
| Read a remote file in Python | [Open it without a copy](<https://www.opencadc.org/canfar/edge/client/data/index.md#open>). |

A slow notebook may read the same remote file again and again. Copy the file to `/scratch` once, or use a [cache](<https://www.opencadc.org/canfar/edge/client/data/index.md#cache>).

To change the size of the text, use the **Settings** menu of JupyterLab or the zoom of your browser.

## Move a notebook to a script

For a reduction that you repeat, save the code as a script under `/arc`, with the input and output paths as arguments. Then [run it as a `headless` Session](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md#run-one-script>) with the same image, and [record what each run used](<https://www.opencadc.org/canfar/edge/platform/best-practices/index.md#make-commands-reproducible>).

## If the kernel dies or does not start

A kernel that dies, or a program that prints `Killed`, has usually used more memory than the Session may have. See [`Killed` or exit code 137](<https://www.opencadc.org/canfar/edge/platform/support/index.md#killed>).

A kernel that does not start can point to a problem with the image or with the resources. Check `canfar info SESSION_ID` and `canfar events SESSION_ID`. Then read the output of JupyterLab with `canfar logs SESSION_ID`, or with **View session logs** on the card in the portal. The logs exist as soon as the container has started, even while the Session is still `Pending`.

For other problems, see [Troubleshooting & Support](<https://www.opencadc.org/canfar/edge/platform/support/index.md>).
