---
icon: lucide/folder-tree
---

<div id="filesystem-access"></div>
<div id="filesystem-and-python-tools"></div>

# Read remote files with pandas, Dask, and Zarr

pandas, NumPy, Astropy, Dask, and Zarr read files in ARC and Vault through the file system object of
`canfar.storage`. This page has one recipe for each package.

<span id="arc-storage-as-filesystems"></span>
<span id="within-canfar-sessions"></span>
<span id="direct-filesystem-access-within-sessions"></span>

Inside a Session, pass the path of a file under `/arc` to the package. Use the recipes when your program runs
outside a Session, or when the file is in Vault.

<span id="construct-a-filesystem-explicitly"></span>

!!! note "Before you start"

    - [Install the client and log in](../../client/get-started.md) with `canfar login cadc`.
    - Install the package of the recipe. The client installs fsspec, but not pandas, NumPy, Astropy, Dask, or Zarr.
    - Replace `USERNAME` with your CADC username. For ARC, write `filesystem("arc")` and a path such as
      `/projects/PROJECT/catalog.csv`.

<span id="basic-operations"></span>
<span id="local-filesystem-operations"></span>
<span id="read-shape-and-backend-capability"></span>
<span id="performance-optimization"></span>
<span id="sshfs-performance-tips"></span>
<span id="performance-issues"></span>
<span id="ephemeral-and-persistent-caches"></span>
<span id="session-local-cache"></span>
<span id="persistent-cache"></span>
<span id="read-the-same-file-many-times"></span>

Each `open()` in a recipe downloads the whole file before the first read. That is right for a file that you read
completely and once. To read a small part of a large file, [pass `block_size`](../../client/data.md#ranges). To read
the same file many times, [put a cache around the file system](../../client/data.md#cache).

<span id="scientific-python-recipes"></span>

## pandas

`pandas.read_csv()` and the other readers of pandas accept the open file:

```python
import pandas as pd

from canfar.storage import filesystem

remote = filesystem("vault")
try:
    with remote.open("/USERNAME/catalog.csv", "rb") as handle:
        frame = pd.read_csv(handle)
finally:
    remote.close()

print(frame.head())
```

To save a table, open the destination with `"wb"`. The upload happens when the `with` block ends.

```python
import pandas as pd

from canfar.storage import filesystem

frame = pd.DataFrame({"source_id": [1, 2], "flux": [2.0, 3.0]})

remote = filesystem("vault")
try:
    with remote.open("/USERNAME/fluxes.csv", "wb") as handle:
        frame.to_csv(handle, index=False)
finally:
    remote.close()
```

## NumPy

`numpy.load()` accepts the open file:

```python
import numpy as np

from canfar.storage import filesystem

remote = filesystem("vault")
try:
    with remote.open("/USERNAME/array.npy", "rb") as handle:
        array = np.load(handle, allow_pickle=False)
finally:
    remote.close()

print(array.shape)
```

A memory map needs a file on a local disk. [Copy the file to a local path](../../client/data.md#local-copy) first,
then pass that path to `numpy.load()` with `mmap_mode="r"`.

<span id="astropy-fits"></span>

## Astropy

`astropy.io.fits.open()` accepts the open file. Read the header and the data inside the `with` block, while the file
is open:

```python
from astropy.io import fits

from canfar.storage import filesystem

remote = filesystem("vault")
try:
    with remote.open("/USERNAME/cube.fits", "rb") as handle:
        with fits.open(handle) as hdul:
            header = hdul[0].header
            data = hdul[0].data.copy()
finally:
    remote.close()

print(header["NAXIS"], data.shape)
```

Two other ways fit a large cube better:

- To read only the header, [open the file with `block_size`](../../client/data.md#ranges).
- To read the cube many times, or with `memmap=True`,
  [copy it to a local path](../../client/data.md#local-copy) first.

## Dask

Copy the input files to a local disk, and let Dask read the copies. In a Session, `/scratch` is that disk.

```python
import dask.dataframe as dd

from canfar.storage import filesystem

remote = filesystem("vault")
try:
    remote.get("/USERNAME/catalog/", "/scratch/catalog/", recursive=True)
finally:
    remote.close()

frame = dd.read_csv("/scratch/catalog/part-*.csv")
result = frame.groupby("source_id").flux.mean().compute()
print(result)
```

With local copies, no worker needs a login, and Dask can split the files as it likes. If the workers must read the
storage themselves, follow these rules:

- **Each worker needs the client and a credential that works there.** A file system that Dask sends to a worker is
  built again in the worker, with the same settings. A token travels with it. A certificate is a path, and the file
  must exist on the worker.
- **Do not use an open file system after a fork.** It raises `RuntimeError`. Open a new one in the new process.
- **Do not pass a URL such as `vos://` or `storage_options`.** They know neither your Server nor your login.
  `dd.read_parquet()` accepts `filesystem=` with a file system from `filesystem()`. `dd.read_csv()` does not, so open
  each file in a function of your own and pass that function to `dd.from_map()`.

## Zarr

A Zarr array is a directory of chunk files. Give Zarr a store for that directory, and read the array with Dask:

```python
import dask.array as da
from zarr.storage import FsspecStore

from canfar.storage import filesystem

remote = filesystem("vault")
try:
    store = FsspecStore.from_mapper(remote.get_mapper("/USERNAME/cube.zarr"))
    cube = da.from_zarr(store, component="science")
    mean = cube.mean().compute()
finally:
    remote.close()

print(mean)
```

Three properties of Zarr matter for remote storage:

- **Each chunk is one file and one download.** That is the default of Zarr 3. Keep the chunks reasonably large,
  because many small chunks mean many requests.
- **Zarr reads a chunk as a whole.** A byte range adds nothing to it.
- **Zarr opens its own connection.** It copies the settings of `remote`, so `remote.close()` does not close the
  connection of Zarr.

<span id="other-path-oriented-tools"></span>

## Other programs

h5py also accepts the open file. CASA and programs in C or C++ open a file by its name, so
[copy the file to a local path](../../client/data.md#local-copy) and pass that path.

## Topics that moved

<span id="directory-structure-and-conventions"></span>
<span id="arc-home-directory-archomeuser"></span>
<span id="arc-projects-directory-arcprojectsproject"></span>
<span id="creating-a-project-allocation"></span>
<span id="create-the-allocation"></span>
<span id="check-allocation-status"></span>
<span id="delete-an-empty-allocation"></span>
<span id="update-quota-on-an-existing-allocation"></span>
<span id="working-with-large-datasets"></span>
<span id="linking-and-shortcuts"></span>
<span id="storage-space-issues"></span>

The directories of ARC and their quotas are in [Storage and data](index.md#locations).

<span id="sshfs-remote-filesystem-access"></span>
<span id="prerequisites"></span>
<span id="local-computer-setup"></span>
<span id="canfar-side-setup"></span>
<span id="mounting-arc-storage"></span>
<span id="basic-mount"></span>
<span id="advanced-mount-options"></span>
<span id="connection-configuration"></span>
<span id="using-mounted-storage"></span>
<span id="unmounting"></span>
<span id="sshfs-connection-problems"></span>
<span id="optimization-and-best-practices"></span>
<span id="workflow-integration"></span>
<span id="local-development-with-canfar-data"></span>
<span id="automated-backup-scripts"></span>
<span id="integration-examples"></span>
<span id="ide-and-editor-integration"></span>
<span id="vs-code-with-remote-filesystem"></span>
<span id="jupyter-lab-with-sshfs"></span>
<span id="automated-workflows"></span>
<span id="git-repository-sync"></span>

SSHFS mounts of ARC are not supported. [Copy files](transfers.md#terminal) has the commands that replace them.

<span id="access-control-and-permissions"></span>
<span id="understanding-arc-permissions"></span>
<span id="permission-types"></span>
<span id="managing-permissions"></span>
<span id="setting-file-permissions"></span>
<span id="group-management"></span>
<span id="access-control-lists-acls"></span>
<span id="user-and-group-information"></span>
<span id="permission-denied-errors"></span>

[Groups and permissions](../permissions.md) explains who can read a file, and how to change that.

<span id="troubleshooting"></span>
<span id="common-issues-and-solutions"></span>
<span id="diagnostic-commands"></span>
<span id="related-guides"></span>

## Next steps

- [Remote files in Python](../../client/data.md) has every method of the file system, the ranges, and the caches.
- [Troubleshooting and support](../support/index.md) lists storage problems by symptom.
