---
icon: lucide/database
---

<div id="data-access"></div>

# Read and write remote files in Python

`canfar.storage.filesystem()` opens ARC, Vault, or another storage of your configuration as a file system object in
Python. Its methods are those of [fsspec](https://filesystem-spec.readthedocs.io/), so
[pandas, Dask, and Zarr can read from it](../platform/storage/filesystem.md).

!!! info "`canfar.storage` is in beta"

    The module has been in the client since v1.5.0. Your storage permissions apply as before.
    [Tell us what works and what does not](../platform/community/guidelines.md#give-feedback-on-the-data-beta).

Inside a Session, open files under `/arc` as ordinary local files. Use `canfar.storage` when your program runs
outside a Session, or when the file is in Vault.

[Install the client](get-started.md#install) and [log in](get-started.md#log-in) first. `arc` and `vault` need
`canfar login cadc`, also when your Sessions run on a Server of another Identity Provider (IDP), such as SRCNet.

<span id="open-a-vospace-service"></span>
<span id="find-and-open-a-storage-identifier"></span>

## Open a storage { #open }

A [Storage Identifier](../platform/storage/index.md#identifiers) is the name of one storage. `identifiers()` lists
the names that you have, and `filesystem()` opens one of them.

```python
from canfar.storage import filesystem, identifiers

print(identifiers())

vault = filesystem("vault")
try:
    path = "/ALMA/test-data/cutouts/test-4d-cube-cutout.fits"
    print(vault.info(path)["size"])
finally:
    vault.close()
```

A new installation prints `['arc', 'vault', 'local']`, and then the size of the file in bytes. The examples here read
one test file at Vault. Replace its path with the path of your own file, and `USERNAME` with your CADC username.

These rules apply to every file system that you open:

- **Paths start at the top of the storage.** The file that a Session shows as `/arc/home/USERNAME/fit.py` is
  `/home/USERNAME/fit.py` in `arc`.
- <span id="python-api-boundary"></span><span id="what-does-not-work"></span>**The identifier and the path are
  separate arguments.** `canfar.storage` exports only `filesystem` and `identifiers`. There is no
  `storage.configure()`, no `from canfar.storage import vault`, and no `vault://` or `arc://` scheme. The `vos`
  protocol of the package vosfs knows neither your Server nor your login.
- **`local` is the computer that runs your program.** `filesystem("local")` needs no login.
- **Every identifier works at any time**, whichever Server you selected.
- **Close each file system with `close()`.** A closed one raises `ValueError`. `local` needs no `close()`.

### Use another credential

`filesystem()` uses the saved login of the Server that owns the storage. Pass `token` to use a bearer token for this
file system only:

```python
from canfar.storage import filesystem

vault = filesystem("vault", token="TOKEN")
try:
    print(vault.exists("/ALMA/test-data/cutouts"))
finally:
    vault.close()
```

`certificate="/home/USERNAME/.ssl/cadcproxy.pem"` passes an X.509 certificate file in the same way. If you pass
both, the token wins. Neither changes your saved configuration.

`filesystem()` raises these errors, and the reference of [`canfar.storage`](storage.md) has every argument:

| Error | Cause |
| --- | --- |
| `KeyError` | Your configuration has no such Storage Identifier. |
| `canfar.exceptions.context.AuthContextError` | The saved login or the certificate is missing, has expired, or does not work. The message names the `canfar login` command to run. It never shows the credential. |
| `canfar.hooks.httpx.auth.AuthenticationError` | The client could not renew the saved token. |

<span id="byte-ranges"></span>

## Read part of a large file { #ranges }

By default, `open()` downloads the whole file into a temporary file before the first read. That suits a file that
you read from start to end. To read a small part of a large file, pass `block_size` to `open()`. This example reads
the header of a FITS file and leaves the data at Vault:

```python
from astropy.io import fits

from canfar.storage import filesystem

vault = filesystem("vault")
try:
    path = "/ALMA/test-data/cutouts/test-4d-cube-cutout.fits"
    with vault.open(path, "rb", block_size=57_600) as handle:
        header = fits.getheader(handle)
    print(header["NAXIS"])
finally:
    vault.close()
```

With `block_size`, each request fetches the bytes that you read and up to `block_size` bytes after them. A FITS
header consists of blocks of 2880 bytes, so 57,600 bytes hold 20 of them.

If you know the offsets, `cat_file(path, start, end)` fetches one range and `cat_ranges()` fetches several:

```python
from canfar.storage import filesystem

vault = filesystem("vault")
try:
    path = "/ALMA/test-data/cutouts/test-4d-cube-cutout.fits"
    first_block = vault.cat_file(path, 0, 2880)
    cards = vault.cat_ranges([path, path], [0, 80], [80, 160])
finally:
    vault.close()

print(first_block[:30])
```

The service decides how many bytes travel:

- **Vault sends only the range**, as a measurement on 2026-07-24 showed.
- **ARC sent the whole file in the same measurement.** The file system then keeps that file and takes the bytes from
  it. Your code gets the right bytes, but the first read is a full download.
- **Another service can do either.** The name of a Storage Identifier says nothing about ranges. The file system
  accepts a part only when the service answers with a valid HTTP `206` response.

For a file in ARC, read it in a Session under `/arc`, where every read is local. `cat_ranges()` returns the error of
a failed range in its place in the list. Pass `on_error="raise"` to raise it instead.

<span id="filesystem-operations"></span>
<span id="standard-fsspec-operations"></span>

## List, write, and delete

The object has the standard methods of fsspec:

| Task | Methods |
| --- | --- |
| List | `ls(path, detail=False)`, `glob(pattern)`, `find(path)` |
| Inspect | `exists(path)`, `isdir(path)`, `info(path)`, `size(path)`, `du(path)` |
| Read | `cat_file(path)`, `open(path, "rb")` |
| Write | `pipe_file(path, data)`, `open(path, "wb")` |
| Upload | `put_file(local, remote)`, `put(local, remote, recursive=True)` |
| Download | `get_file(remote, local)`, `get(remote, local, recursive=True)` |
| Create a directory | `mkdir(path)`, `makedirs(path, exist_ok=True)` |
| Move | `mv(old, new)` |
| Delete | `rm(path)`, `rm(path, recursive=True)` |

!!! danger "`rm` with `recursive=True` deletes a directory and everything in it"

    It does not ask. Print the path and check it before you delete.

Writing needs write permission on the directory. This example writes a small file, reads it, and deletes it.

```python
from canfar.storage import filesystem

vault = filesystem("vault")
try:
    note = "/USERNAME/notes/run-42.txt"
    vault.pipe_file(note, b"done\n")
    print(vault.cat_file(note))
    vault.rm(note)
finally:
    vault.close()
```

Three behaviours differ from a local disk:

- **Listings are remembered for 30 seconds.** A file that another program wrote in that time is missing from `ls()`.
  Call `ls(path, refresh=True)` or `invalidate_cache(path)` to ask the storage again.
- **You cannot append.** `open(path, "ab")` raises `NotImplementedError`. Write the whole file again.
- **`pipe_file()` and `put_file()` create missing parent directories.**

<span id="content-caching"></span>
<span id="whole-files"></span>
<span id="ram"></span>

## Keep downloaded files in a cache { #cache }

`filesystem()` keeps no file contents. Each default `open()` and each `cat_file()` downloads again. If you read the
same files many times, wrap the file system in one cache of fsspec and name the directory yourself.

`SimpleCacheFileSystem` downloads each file once and never looks at the storage again for it. In a Session, put it
in `/scratch`, which is local, and which the Server deletes with the Session.

```python
from fsspec.implementations.cached import SimpleCacheFileSystem

from canfar.storage import filesystem

remote = filesystem("vault")
try:
    cached = SimpleCacheFileSystem(fs=remote, cache_storage="/scratch/canfar-vault")
    path = "/ALMA/test-data/cutouts/test-4d-cube-cutout.fits"
    first = cached.cat_file(path)
    second = cached.cat_file(path)
finally:
    remote.close()
```

The second read comes from `/scratch/canfar-vault` and sends no request.

`WholeFileCacheFileSystem` can outlive a Session. It checks whether the file at the storage changed
(`check_files=True`) and drops copies after `expiry_time` seconds, which is one week by default.

```python
from fsspec.implementations.cached import WholeFileCacheFileSystem

from canfar.storage import filesystem

remote = filesystem("vault")
try:
    cached = WholeFileCacheFileSystem(
        fs=remote,
        cache_storage="/arc/home/USERNAME/.cache/canfar/vault",
        expiry_time=24 * 60 * 60,
        check_files=True,
    )
    path = "/ALMA/test-data/cutouts/test-4d-cube-cutout.fits"
    with cached.open(path, "rb") as handle:
        first_card = handle.read(80)
finally:
    remote.close()
```

Keep to these rules:

- **Close the file system that you opened, not the cache.** The cache has no `close()` of its own.
- **Use one cache directory for each Storage Identifier.** The cache names a copy after the path alone, so equal
  paths in `arc` and `vault` would share one copy.
- **Use one cache, and give it a local directory.** Do not put a cache around a cache, and do not pass a URL such as
  `memory://` as `cache_storage`.
- **You own the directory.** Nothing limits its size. Delete it when you are done, or when `/scratch` fills up.
- **A cache does not read ranges.** It downloads whole files. vosfs does not support the block cache of fsspec
  (`blockcache`). For a part of a file, use [`block_size`](#ranges).

<span id="materialize-a-local-file"></span>
<span id="get-a-local-path"></span>

## Copy a file to a local path { #local-copy }

Some programs open a file by its name and accept no Python file object. CASA, programs in C or C++, and memory
mapping in NumPy and Astropy are examples. Copy the file once with `get_file()` and pass the local path.

```python
from astropy.io import fits

from canfar.storage import filesystem

vault = filesystem("vault")
try:
    vault.get_file(
        "/ALMA/test-data/cutouts/test-4d-cube-cutout.fits",
        "/scratch/cutout.fits",
    )
finally:
    vault.close()

with fits.open("/scratch/cutout.fits", memmap=True) as hdul:
    print(hdul[0].data.shape)
```

You choose the destination, and you delete the copy when you are done. From a terminal,
[`canfar data cp`](../cli/data.md#copy-rules) makes the same copy.

<span id="async"></span>

## Call it from async code

The file system is synchronous, and the module has no async variant. A call inside a running event loop works, but
it blocks the loop until the storage answers. Move each call to a thread with `asyncio.to_thread()`:

```python
import asyncio

from canfar.storage import filesystem


async def main() -> None:
    vault = filesystem("vault")
    try:
        directory = "/ALMA/test-data/cutouts"
        names = await asyncio.to_thread(vault.ls, directory, detail=False)
        print(names)
    finally:
        vault.close()


asyncio.run(main())
```

<span id="scientific-tools"></span>
<span id="astropy"></span>
<span id="numpy"></span>
<span id="pandas"></span>
<span id="dask"></span>

## Next steps

- [pandas, Dask and Zarr](../platform/storage/filesystem.md) has one recipe for each of pandas, NumPy, Astropy, Dask,
  and Zarr.
- [Data commands](../cli/data.md) does the same work from a terminal.
