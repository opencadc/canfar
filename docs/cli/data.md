---
icon: lucide/database
---

# Data Commands

`canfar data` lists, reads, copies, and deletes files on your computer and in CANFAR storage. Look up here how to
write a path, what each command and option does, and how `cp` treats existing files.

!!! info "`canfar data` is in beta"

    The commands have been in the client since v1.5.0. Your storage permissions apply as before.
    [Tell us what works and what does not](../platform/community/guidelines.md#give-feedback-on-the-data-beta).

For the steps of a task, see [Copy Files](../platform/storage/transfers.md). For Python, see
[Remote Files in Python](../client/data.md).

<span id="sources-and-operands"></span>
<span id="install-and-authenticate"></span>
<span id="address-mapped-sources"></span>

## Paths and Storage Identifiers { #operands }

Write every path as a [Storage Identifier](../platform/storage/index.md#identifiers), a colon, and the absolute path
in that storage:

```text
IDENTIFIER:/PATH
```

| Identifier | Storage | Example |
| --- | --- | --- |
| `local` | The computer that runs the command | `local:/data/cube.fits` |
| `arc` | Your home and project directories, which a Session shows under `/arc` | `arc:/home/USERNAME/cube.fits` |
| `vault` | Vault, for data that you share or publish | `vault:/USERNAME/cube.fits` |

A new installation has these three. After `canfar login cadc`, `canfar` is a second name for `arc`. The help of each
command, such as `canfar data ls --help`, ends with the identifiers of your configuration. `canfar data --help` lists
only the commands. In the examples, replace `USERNAME` with your CADC username and `PROJECT` with the name of your
project.

These rules apply to every command:

- **Log in first.** A storage uses the login of the Server that owns it. `arc` and `vault` need `canfar login cadc`,
  even when your Sessions run on a Server of another Identity Provider (IDP), such as SRCNet.
- **Every identifier works at any time.** The commands see the storage of all saved Servers, not only of the Server
  that you selected. There is no `active:` identifier and no `canfar storage` command.
- **Paths are literal.** The commands do not expand patterns such as `*.fits`.
- **A local path needs `local:` too.** For a file in the current directory, write `"local:$PWD/cube.fits"`.

A relative path, `~`, or a path without an identifier is a usage error, `invalid mapped filesystem operand`. After a
path such as `./cube.fits`, a hint names `local:/PATH`. An identifier that your configuration does not have fails
with `unknown filesystem (known: arc, local, vault)`.

<span id="directory-listings"></span>

## Commands { #commands }

```text
canfar data COMMAND [OPTIONS] IDENTIFIER:/PATH...
```

| Command | Options | What it does |
| --- | --- | --- |
| `info` | | Prints what the storage knows about one file or directory. |
| `size` | | Prints the size of each file in bytes. |
| `stat` | | Prints one line per path with permissions, owner, size, and time. |
| `test` | `-e`, `-d`, `-f` | Exits with 0 if the path exists (`-e`), is a directory (`-d`), or is a file (`-f`). Takes exactly one option. |
| `ls` | `-A`, `-l`, `-h` | Lists directories. `-A` includes names that start with a dot. `-l` adds details. `-h` prints sizes with units and needs `-l`. |
| `du` | `-s`, `-h` | Prints the size of each file below a directory. `-s` prints only the total. `-h` prints sizes with units. |
| `find` | `--maxdepth N`, `--type f`, `--type d` | Prints the files below a directory, or the directories with `--type d`. `--maxdepth` limits the depth. |
| `tree` | `--maxdepth N` | Draws the directory as a tree. |
| `head` | `-c N` | Prints the first N bytes of a file. `-c` is required. |
| `tail` | `-c N` | Prints the last N bytes of a file. `-c` is required. |
| `cat` | | Prints files one after the other. |
| `cp` | `-R`, `-r`, `--metadata-wait SECONDS` | Copies files, or one directory with `-R` or `-r`. See [How `cp` copies](#copy-rules). |
| `mv` | | Renames or moves files inside one remote storage. |
| `mkdir` | `-p` | Creates directories. `-p` also creates missing parents and accepts a directory that exists. |
| `rmdir` | | Deletes empty directories. |
| `unlink` | | Deletes one file. |
| `rm` | `-d`, `-f`, `-v` | Deletes files. `-d` also deletes empty directories. `-f` ignores paths that do not exist. `-v` prints each deleted path. Takes one option at a time. |

`ls`, `size`, `stat`, `cat`, `mkdir`, `rmdir`, and `rm` accept several paths. `cp` and `mv` accept several sources
before the destination. The other commands take one path.

These points surprise people:

- **`find` and `du` print paths without the identifier**, such as `/projects/PROJECT/run-42/a.fits`. Put the
  identifier in front before you pass such a path to another command.
- **`mv` copies and then deletes**, and the bytes pass through your computer. It fails for a directory, for a
  destination that is an existing file, between two identifiers, and between two `local:` paths.
- **`rm` has no recursive option**, because CANFAR turns it off. To delete a directory with its files, follow the
  steps in [Delete a directory](../platform/storage/transfers.md#delete-directory).
- **`rm`, `rmdir`, and `unlink` reject the top directory of a storage**, such as `arc:/`.
- **`ls -lh local:/tmp` on macOS prints one line**, because `/tmp` is a link there. Name the real directory,
  `local:/private/tmp`.

<span id="copy-files-and-directories"></span>
<span id="move-data-between-sources"></span>

## How `cp` copies { #copy-rules }

The last path is the destination, and what exists there decides the result:

| Destination | Result |
| --- | --- |
| An existing directory | `cp` puts each source into it under its own name. |
| A name that does not exist | `cp` writes the source under that name. The parent directory must exist, or `cp` fails with `not found`. |
| An existing file | `cp` replaces it and does not ask. |

A trailing slash changes nothing. `canfar data cp local:/data/cube.fits arc:/home/USERNAME/raw/` writes a file with
the name `raw` when no such directory exists, so create the directory first with `mkdir -p`.

### Directories

`cp` copies a directory only with `-R` or `-r`, and only one directory for each command:

```bash
canfar data mkdir -p arc:/projects/PROJECT/runs
canfar data cp -R local:/data/run-42 arc:/projects/PROJECT/runs
```

This writes `arc:/projects/PROJECT/runs/run-42`. Three limits apply:

- **Name an existing destination.** Otherwise `cp -R` creates it as the copy, and a second run puts another copy
  inside it.
- **Fewer than 10,000 files and subdirectories.** With 10,000 or more, `cp -R` stops with
  `source tree exceeds 10000 entries` and copies nothing. Copy the subdirectories one by one.
- **No symbolic links.** If the directory contains one, `cp -R` stops with `unsupported entry type` and copies
  nothing.

A remote subdirectory that you may not read counts as empty. `ls`, `du` and `cp -R` print no error for it.

### Checks and repeated copies

`cp` checks every file that it copies, and `cp -R` skips the files that are complete:

- After each file, `cp` compares the size of the new file at the destination with the source, and a checksum if both
  sides publish one. A difference is a failure.
- `cp` prints two lines for each file on standard error: `uploaded` or `copied`, then `verified`.
- A storage can report the new size late. `cp` asks again every 5 seconds for up to 60 seconds. Change that time with
  `--metadata-wait SECONDS`.
- A copy of single files always transfers them, even when the destination is identical.
- `cp -R` skips a file that the destination has already, if a checksum matches or the bytes are equal, and replaces
  a file with other contents. To resume a copy that stopped, run the same command again.
- If one side publishes no checksum, `cp -R` downloads both copies to compare them, even when it then uploads
  nothing.
- `cp -R` takes no snapshot of the source. Files that change during the copy can arrive in mixed states.
- A copy that stops leaves the files that it finished at the destination.

### Where the bytes go

Every copy passes through the computer that runs the command, even a copy inside one identifier, such as `arc:` to
`arc:`. The service does not copy on its own.

An upload, a download, and a copy between two identifiers, such as `vault:` to `arc:`, go through temporary files.
`cp -R` holds up to 16 of them at a time, and up to 32 while it compares files that the destination has already. Set
`TMPDIR` to a directory with enough room.

<span id="output-and-accepted-omissions"></span>
<span id="upstream-releases"></span>

## Output and exit codes

The commands come from the package `fss-cli`, which decides their output. They print no Server banner, no JSON or
YAML, and have no `-o` or `--output` option.

| Exit code | Meaning |
| --- | --- |
| 0 | The command worked. For `test`, the condition is true. |
| 1 | The command failed, for example with `not found`. For `test`, the condition is false, or the login or the storage failed. |
| 2 | The command line is wrong: a path without identifier, an unknown option, or a missing option. |

<span id="files-and-byte-ranges"></span>

## Examples

Read the first header block of a FITS file, 2880 bytes, without the rest of the file:

```bash
canfar data head -c 2880 vault:/USERNAME/cube.fits
```

Copy a file from Vault to ARC, and check the copy:

```bash
canfar data cp vault:/USERNAME/cube.fits arc:/projects/PROJECT/cube.fits
canfar data info arc:/projects/PROJECT/cube.fits
```

Upload a file in a script only if the storage does not have it. `test` also fails when the storage does not answer,
and `cp` then replaces a file that exists.

```bash
canfar data test -e arc:/projects/PROJECT/cube.fits \
    || canfar data cp "local:$PWD/cube.fits" arc:/projects/PROJECT/cube.fits
```

<span id="cache-data-locally"></span>
<span id="cache-byte-ranges"></span>

`canfar data` keeps no copy of remote files for later commands. To cache files or read byte ranges in a program, see
[Remote Files in Python](../client/data.md#cache).
