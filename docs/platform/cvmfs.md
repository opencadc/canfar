---
icon: lucide/library
---

<div id="software-repositories-cvmfs"></div>

# Use Alliance software from CVMFS

Load compilers, libraries, and tools of the Digital Research Alliance of Canada in a Session without installing them.
They come from the [CernVM File System (CVMFS)](https://cvmfs.readthedocs.io/en/stable/), a read-only file system
that fetches software when you first use it.

<span id="why-use-cvmfs"></span>
The open-source platform does not mount CVMFS by itself. The operator of a Server adds it to the Sessions, so a
repository that one Server has can be missing on another.

<span id="accessing-the-software"></span>

## Check the repository

In a terminal of your Session, list the repository of the Alliance:

```bash title="In your Session"
ls /cvmfs/soft.computecanada.ca
```

If the command lists directories, the repository is there. If the path is missing, the Server does not provide it.
You cannot install a CVMFS client yourself, because a Session has no administrator rights.
[Ask the operator](support/index.md#contact) which image or which software distribution to use.

<span id="example-before-vs-after-cvmfs"></span>

## Load software

1. Set up the `module` command. Run this line only when the path exists.

    ```bash title="In your Session"
    source /cvmfs/soft.computecanada.ca/config/profile/bash.sh
    ```

2. List the modules that you can load.

    ```bash title="In your Session"
    module avail
    ```

3. Load a module, and check what you got.

    ```bash title="In your Session"
    module load python/3.10
    python --version
    module list
    ```

A module changes only the shell in which you load it, and the programs that you start from that shell. Another
terminal of the same Session does not see it, and neither does the kernel of a notebook.

<span id="pointers-for-advanced-readers"></span>
<span id="learning-more"></span>
The names and versions of the modules change as the maintainers publish software. Record the name and the version
of each module with your workflow. The Alliance guides
[Accessing CVMFS](https://docs.alliancecan.ca/wiki/Accessing_CVMFS),
[Available software](https://docs.alliancecan.ca/wiki/Available_software), and
[Using modules](https://docs.alliancecan.ca/wiki/Using_modules) describe the current contents.

## Use the software in a batch run

A `headless` Session runs one command, and the Server splits that command at every space. Lines that load modules
therefore belong in a script. Save the script in persistent storage:

```bash title="/arc/projects/PROJECT/run.sh"
#!/bin/bash
source /cvmfs/soft.computecanada.ca/config/profile/bash.sh || exit 1
module load python/3.10 || exit 1
python /arc/projects/PROJECT/reduce.py
```

If the Server does not have the software, `|| exit 1` ends the script, and the Session becomes `Failed`. Without it,
the script would go on with the Python of the image.

Then [launch a Session that runs the script](sessions/batch.md#run-one-script):

```bash title="On your computer"
canfar create headless skaha/astroml:latest -- bash /arc/projects/PROJECT/run.sh
```

<span id="pros-and-trade-offs-user-perspective"></span>
<span id="advanced-cvmfs-containers-hybrid-model"></span>
<span id="platform-evolution"></span>

## Choose where software lives

| You need | Use |
| --- | --- |
| The same environment for every run and every collaborator | A versioned [Container Image](containers/index.md) |
| A compiler, a library, or a tool that the Alliance already provides | A module from CVMFS |
| An environment of your project that changes often | An environment under `/arc/projects/PROJECT`, created from a lock file |

<span id="trade-offs"></span>
Before you build on CVMFS, know its limits:

- **The first use is slower.** CVMFS fetches metadata and files when a program first reads them.
- **You cannot write to it.** Keep notebooks, code, intermediate files, and results under `/arc` or `/scratch`, not
  under `/cvmfs`.
- **An image does not get it.** A version that CVMFS publishes is not installed in a Container Image.
- **A cache is no record.** Do not rely on a private cache on one node to get the same software again.

<span id="related-guides"></span>

## Next steps

- [Ways to add software](containers/index.md#add-software): compare an image, an environment, and a package in your
  home directory.
- [Build an image](containers/build.md): fix the software of a workflow for every run.
- [Batch processing](sessions/batch.md): run the script on many inputs.
