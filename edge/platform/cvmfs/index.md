# Use Alliance Software from CVMFS

Load compilers, libraries, and tools of the Digital Research Alliance of Canada in a Session without installing them. They come from the [CernVM File System (CVMFS)](<https://cvmfs.readthedocs.io/en/stable/>), a read-only file system that fetches software when you first use it.

The open-source platform does not mount CVMFS by itself. The operator of a Server adds it to the Sessions, so a repository that one Server has can be missing on another.

## Check the repository

In a terminal of your Session, list the repository of the Alliance:

In your Session

```bash
ls /cvmfs/soft.computecanada.ca
```

If the command lists directories, the repository is there. If the path is missing, the Server does not provide it. You cannot install a CVMFS client yourself, because a Session has no administrator rights. [Ask the operator](<https://www.opencadc.org/canfar/edge/platform/support/index.md#contact>) which image or which software distribution to use.

## Load software

1. Set up the `module` command. Run this line only when the path exists.

   In your Session

   ```bash
   source /cvmfs/soft.computecanada.ca/config/profile/bash.sh
   ```
2. List the modules that you can load.

   In your Session

   ```bash
   module avail
   ```
3. Load a module, and check what you got.

   In your Session

   ```bash
   module load python/3.10
   python --version
   module list
   ```

A module changes only the shell in which you load it, and the programs that you start from that shell. Another terminal of the same Session does not see it, and neither does the kernel of a notebook.

The names and versions of the modules change as the maintainers publish software. Record the name and the version of each module with your workflow. The Alliance guides [Accessing CVMFS](<https://docs.alliancecan.ca/wiki/Accessing_CVMFS>), [Available software](<https://docs.alliancecan.ca/wiki/Available_software>), and [Using modules](<https://docs.alliancecan.ca/wiki/Using_modules>) describe the current contents.

## Use the software in a batch run

A `headless` Session runs one command, and the Server splits that command at every space. Lines that load modules therefore belong in a script. Save the script in persistent storage:

/arc/projects/PROJECT/run.sh

```bash
#!/bin/bash
source /cvmfs/soft.computecanada.ca/config/profile/bash.sh || exit 1
module load python/3.10 || exit 1
python /arc/projects/PROJECT/reduce.py
```

If the Server does not have the software, `|| exit 1` ends the script, and the Session becomes `Failed`. Without it, the script would go on with the Python of the image.

Then [launch a Session that runs the script](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md#run-one-script>):

On your computer

```bash
canfar create headless skaha/astroml:latest -- bash /arc/projects/PROJECT/run.sh
```

## Limits of CVMFS

[Add software that an image lacks](<https://www.opencadc.org/canfar/edge/platform/containers/index.md#add-software>) compares CVMFS with an image and with a package under `/arc`. Before you build on CVMFS, know its limits:

- **The first use is slower.** CVMFS fetches metadata and files when a program first reads them.
- **You cannot write to it.** Keep notebooks, code, intermediate files, and results under `/arc` or `/scratch`, not under `/cvmfs`.
- **An image does not get it.** A version that CVMFS publishes is not installed in a Container Image.
- **A cache is no record.** Do not rely on a private cache on one node to get the same software again.
