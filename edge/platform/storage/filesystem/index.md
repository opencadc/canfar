# Read Remote Files with Pandas, Dask & Zarr

pandas, NumPy, Astropy, Dask, and Zarr read files in ARC and Vault through the file system object of `canfar.storage`. This page has one recipe for each package.

Inside a Session, pass the path of a file under `/arc` to the package. Use the recipes when your program runs outside a Session, or when the file is in Vault.

> [!NOTE]
>
> **Before you start**
>
> - [Install the client and log in](<https://www.opencadc.org/canfar/edge/client/get-started/index.md>) with `canfar login cadc`.
> - Install the package of the recipe. The client installs fsspec, but not pandas, NumPy, Astropy, Dask, or Zarr.
> - Replace `USERNAME` with your CADC username. For ARC, write `filesystem("arc")` and a path such as `/projects/PROJECT/catalog.csv`.

Each `open()` in a recipe downloads the whole file before the first read. That is right for a file that you read completely and once. To read a small part of a large file, [pass `block_size`](<https://www.opencadc.org/canfar/edge/client/data/index.md#ranges>). To read the same file many times, [put a cache around the file system](<https://www.opencadc.org/canfar/edge/client/data/index.md#cache>).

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

A memory map needs a file on a local disk. [Copy the file to a local path](<https://www.opencadc.org/canfar/edge/client/data/index.md#local-copy>) first, then pass that path to `numpy.load()` with `mmap_mode="r"`.

## Astropy

`astropy.io.fits.open()` accepts the open file. Read the header and the data inside the `with` block, while the file is open:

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

- To read only the header, [open the file with `block_size`](<https://www.opencadc.org/canfar/edge/client/data/index.md#ranges>).
- To read the cube many times, or with `memmap=True`, [copy it to a local path](<https://www.opencadc.org/canfar/edge/client/data/index.md#local-copy>) first.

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

With local copies, no worker needs a login, and Dask can split the files as it likes. If the workers must read the storage themselves, follow these rules:

- **Each worker needs the client and a credential that works there.** A file system that Dask sends to a worker is built again in the worker, with the same settings. A token travels with it. A certificate is a path, and the file must exist on the worker.
- **Do not use an open file system after a fork.** It raises `RuntimeError`. Open a new one in the new process.
- **Do not pass a URL such as `vos://` or `storage_options`.** They know neither your Server nor your login. `dd.read_parquet()` accepts `filesystem=` with a file system from `filesystem()`. `dd.read_csv()` does not, so open each file in a function of your own and pass that function to `dd.from_map()`.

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

- **Each chunk is one file and one download.** That is the default of Zarr 3. Keep the chunks reasonably large, because many small chunks mean many requests.
- **Zarr reads a chunk as a whole.** A byte range adds nothing to it.
- **Zarr opens its own connection.** It copies the settings of `remote`, so `remote.close()` does not close the connection of Zarr.

## Other programs

h5py also accepts the open file. CASA and programs in C or C++ open a file by its name, so [copy the file to a local path](<https://www.opencadc.org/canfar/edge/client/data/index.md#local-copy>) and pass that path.

## Topics that moved

The directories of ARC and their quotas are in [Storage & Data](<https://www.opencadc.org/canfar/edge/platform/storage/index.md#locations>).

SSHFS mounts of ARC are not supported. [Copy Files](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md#terminal>) has the commands that replace them.

[Groups & Permissions](<https://www.opencadc.org/canfar/edge/platform/permissions/index.md>) explains who can read a file, and how to change that.

[Troubleshooting & Support](<https://www.opencadc.org/canfar/edge/platform/support/index.md>) lists storage problems by symptom.
