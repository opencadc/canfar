# Use VOSpace with vostools

ARC and Vault are VOSpace Services, storage that you reach over the network with one standard protocol. `canfar data` does the daily copies. The older vostools add permissions, links, synchronisation, and the deletion of whole directories.

## Choose a tool

Most tasks need no vostools. [Copy Files](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md>) names the tool for each copy. For the CADC archives, use [`cadcget`](<https://www.opencadc.org/canfar/edge/platform/storage/archives/index.md>), because vostools do not reach them. vostools do these tasks:

| Task | Tool |
| --- | --- |
| Give a group access | [Storage Management](<https://www.opencadc.org/canfar/edge/platform/permissions/index.md#give-access>), or `vchmod` |
| Send only the new and changed files of a local directory | `vsync` |
| Delete a directory with its files from a terminal | `vrm -R` |
| Make a link, lock a file, or set a property | `vln`, `vlock`, `vtag` |

Use `canfar data` for new work. Keep vostools for a script that calls them already, and for the tasks in the table that `canfar data` does not do.

## What a VOSpace Service is

[VOSpace](<https://www.ivoa.net/documents/VOSpace/>) is a standard of the International Virtual Observatory Alliance (IVOA) for remote storage. A Server can have one or more VOSpace Services, and the CANFAR Server has ARC and Vault. Three things follow for your work:

- **A VOSpace Service is not a disk.** For example, you cannot append to a file. Inside a Session, use the files of ARC under `/arc`, where they behave like files on a disk.
- **vostools use other words.** A file is a data node, a directory is a container node, and a link is a link node.
- **Each service has its own rules** for the quota, for who can read, and for how long files stay.

From Python, [Remote Files in Python](<https://www.opencadc.org/canfar/edge/client/data/index.md>) opens a service, reads [parts of a large file](<https://www.opencadc.org/canfar/edge/client/data/index.md#ranges>), and keeps [a cache](<https://www.opencadc.org/canfar/edge/client/data/index.md#cache>).

## vostools

### Install and log in

vostools are the commands of the package `vos`:

```bash
pip install vos
```

vostools read the certificate `~/.ssl/cadcproxy.pem`. You get it in one of two ways:

- `canfar login cadc` writes the file. It is valid for 30 days.
- Without the client, `cadc-get-cert -u USERNAME` writes the same file. It is valid for 10 days, unless you pass `--days-valid`.

Every command also accepts `--certfile PATH` or `--token TOKEN`, but `vcat` ignores the token. With neither, and without the certificate file, a command tries `~/.netrc` and then works without a login.

vostools write a path in another way than `canfar data`. In the examples, replace `USERNAME` with your CADC username and `PROJECT` with the name of your project.

| Storage | vostools | `canfar data` |
| --- | --- | --- |
| Vault | `vos:USERNAME/cube.fits` or `vault:USERNAME/cube.fits` | `vault:/USERNAME/cube.fits` |
| ARC | `arc:projects/PROJECT/cube.fits` | `arc:/projects/PROJECT/cube.fits` |

Any other name before the colon is the CADC service with that name. The long forms are `vos://cadc.nrc.ca~vault/PATH` and `vos://cadc.nrc.ca~arc/PATH`.

### Commands

| vostools | What it does | `canfar data` |
| --- | --- | --- |
| `vls -l vos:USERNAME/data` | Lists a directory with details. `-h` prints sizes with units. | `ls -lh` |
| `vcp cube.fits vos:USERNAME/data/` | Uploads. `vcp vos:USERNAME/data/cube.fits ./` downloads. | `cp` |
| `vcp "vos:USERNAME/data/*.fits" ./` | Downloads by pattern. Quote the pattern, so that the shell leaves it alone. | None. `canfar data` takes no patterns. |
| `vsync --recursive ./run-42 arc:projects/PROJECT` | Copies the files of `./run-42` that are missing or different at `arc:projects/PROJECT/run-42`. | `cp -R`, run again |
| `vmkdir -p vos:USERNAME/a/b` | Creates a directory and its parents. | `mkdir -p` |
| `vmv vos:USERNAME/a vos:USERNAME/b` | Moves or renames a file or a directory inside one service. | `mv`, files only |
| `vcat vos:USERNAME/notes.txt` | Prints a file. `--head` prints only its headers, if the service can do that for the file type. | `cat`, `head -c` |
| `vrm vos:USERNAME/data/old.fits` | Deletes a file. | `rm` |
| `vrm -R vos:USERNAME/old` | Deletes a directory and everything in it. | None |
| `vrmdir vos:USERNAME/old` | Deletes a directory. ARC refuses one that is not empty. | `rmdir` |
| `vchmod`, `vln`, `vlock`, `vtag` | Set permissions, links, locks, and properties. See below. | None |

Each command prints its options with `--help`.

These points differ from `canfar data`:

- **`vcp` always copies directories with their content.** It has no `-R`.
- **`vcp` copies only between your computer and a service.** To copy from one VOSpace path to another, use `canfar data cp`, which also [copies from one service to another](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md#move>).
- **`vsync` works in one direction, from your computer to the service, and deletes nothing there.** `--nstreams N` sets the number of parallel streams, 5 by default and 30 at most.
- **`vsync` compares MD5 checksums.** Run it again until it reports no errors. It always skips links, and names with a space, a comma, a quote, `%`, `#` or an accent. It prints an error for each. Copy those files with `canfar data cp`.
- **`vrm` and `vrmdir` do not ask.** At Vault, `vrmdir` can delete the content of the directory too.

### Set permissions with `vchmod`

Each file and directory names the groups that may read it and the groups that may write it, and it can be public. Set these in [Storage Management](<https://www.opencadc.org/canfar/edge/platform/permissions/index.md#give-access>), or from a terminal with `vchmod`:

```bash
vchmod g+r vos:USERNAME/data "GROUP"
vchmod g+w vos:USERNAME/data "GROUP"
vchmod o+r vos:USERNAME/data
vchmod o-r vos:USERNAME/data
```

The arguments mean this:

- `g+r` lets the group read, and `g+w` lets it write. Each replaces the groups that were set before, so name every group that keeps its access. `g+rw` takes two names, the group that reads and then the group that writes.
- `o+r` makes the path public, and `o-r` takes that back. To publish the data of a paper with an identifier that readers can cite, [get a DOI](<https://www.opencadc.org/canfar/edge/platform/doi/index.md>).
- `-R` applies the change to everything below a directory.
- To name several groups, pass them as one argument in quotes with spaces between them, such as `"GROUP1 GROUP2"`. The limit is three groups.

If a command is refused, go through [Permission denied](<https://www.opencadc.org/canfar/edge/platform/support/index.md#permission-denied>).

### Links, locks, and properties

```bash
vln vos:USERNAME/data/cube.fits vos:USERNAME/link-to-cube.fits
vlock --lock vos:USERNAME/data/cube.fits
vtag vos:USERNAME/data/cube.fits quality=good
```

Each command does one thing:

- `vln` makes a link that points to a file, a directory, or a URL. The link uses no storage of its own.
- `vlock --lock` protects a file or a directory against writes, and `--unlock` removes the lock. `vlock --verbose PATH` prints `True` or `False` for the state.
- `vtag` sets a property of your own on a file or a directory. `vtag PATH` lists the properties, and `vtag PATH quality --remove` deletes one.
