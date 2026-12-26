# Copy Files to and from CANFAR

Upload a few files in your browser, or copy whole directories with `canfar data` from a terminal. Both reach the home and project directories that a Session shows under `/arc`, and Vault.

Choose the way that fits the task:

| Task | Use |
| --- | --- |
| Copy a few files by hand | [Storage Management in your browser](<#browser>) |
| Copy many files or a directory, or repeat a copy in a script | [`canfar data` in a terminal](<#terminal>) |
| Move a directory from ARC to Vault | [Copy, check, and delete](<#move>) |
| Keep a script that calls `vcp` or `vsync` | [vostools](<https://www.opencadc.org/canfar/edge/platform/storage/vospace/index.md#vostools>) |
| Get observations from a CADC archive | [`cadcget`](<https://www.opencadc.org/canfar/edge/platform/storage/archives/index.md#download>) |
| Download a list of URLs from another archive | [`wget` in a Session](<#url-list>) |

## Copy files in your browser

Open Storage Management for [ARC](<https://www.canfar.net/storage/arc/list>) or for [Vault](<https://www.canfar.net/storage/vault/list/>), and log in with your account of the Canadian Astronomy Data Centre (CADC). The Science Portal links to it as **Storage Management**.

In ARC, your own files are in the folder `home/USERNAME`, which a Session shows as `/arc/home/USERNAME`. Shared files are in `projects/PROJECT`.

### Upload

1. Open the folder where the files should stay.
2. Select **Add**, then **Upload File**.
3. Select the area in the dialog and choose the files.
4. Select **Upload**, and wait for the message `New file(s) added successfully.`
5. Close the dialog, and check the names and the sizes in the list.

**Add** is grey when you cannot write to the folder. For a project folder, [ask the administrator of the project for access](<https://www.opencadc.org/canfar/edge/platform/permissions/index.md#give-access>). Where the **Add** menu has **Upload Folder**, that entry uploads a folder with its files.

In a [`notebook` Session](<https://www.opencadc.org/canfar/edge/platform/sessions/notebook/index.md>), the file browser of JupyterLab also uploads and downloads a few small files.

### Download

1. Open the folder that has the files.
2. To download one file, select its name.
3. To download several files or folders, select the checkbox of each one. Then select **Download**, and **ZIP Package** or **TAR Package**. If the page has no **Download** menu, use [`canfar data`](<#terminal>).
4. Unpack the package on your computer, and check that the files are complete.

A link to a private file works only after you log in.

## Copy files from a terminal

> [!NOTE]
>
> **Before you start**
>
> - [Install the client](<https://www.opencadc.org/canfar/edge/client/get-started/index.md#install>) on the computer that has the files.
> - Run `canfar login cadc`. `arc` and `vault` need this login, even when your Sessions run on an SRCNet Server.

Every path is a [Storage Identifier](<https://www.opencadc.org/canfar/edge/platform/storage/index.md#identifiers>), a colon, and the full path, which starts with `/`. `local` is the computer that runs the command, `arc` has the home and project directories, and `vault` is Vault. In the commands, replace `PROJECT` with the name of your project and `USERNAME` with your CADC username.

On your computer

```bash
canfar data cp local:/data/cube.fits arc:/projects/PROJECT/cube.fits
canfar data cp arc:/projects/PROJECT/result.fits local:/data/result.fits
```

For each file, `cp` prints two lines:

```text
cp: arc:/projects/PROJECT/cube.fits: uploaded 5760 bytes
cp: arc:/projects/PROJECT/cube.fits: verified 5760 bytes
```

Three rules prevent most errors:

- **Write `local:` in front of a path on your computer.** For a file in the current directory, write `"local:$PWD/cube.fits"`.
- **Create the destination directory first.** `cp` fails with `not found` when it is missing. `canfar data mkdir -p arc:/projects/PROJECT/raw` creates it.
- **`cp` replaces an existing file and does not ask.**

Look at the storage before and after a copy, with these or the other [data commands](<https://www.opencadc.org/canfar/edge/cli/data/index.md>):

On your computer

```bash
canfar data ls -lh arc:/projects/PROJECT
canfar data du -sh arc:/projects/PROJECT
canfar data info arc:/projects/PROJECT/cube.fits
```

SSHFS and SFTP access to ARC are not supported. Use `canfar data` or Storage Management in place of older instructions that mount ARC over SSH.

From a Python program, copy with [`canfar.storage`](<https://www.opencadc.org/canfar/edge/client/data/index.md>).

## Copy a directory

Add `-R`, and name an existing directory as the destination:

On your computer

```bash
canfar data cp -R local:/data/run-42 arc:/projects/PROJECT
```

This writes `arc:/projects/PROJECT/run-42`. To download a directory, turn the two paths around: `canfar data cp -R arc:/projects/PROJECT/run-42 local:/data`.

Three rules apply to a directory, and [How `cp` copies](<https://www.opencadc.org/canfar/edge/cli/data/index.md#copy-rules>) has the others:

- **If the copy stops, run the same command again.** `cp -R` skips each file that is complete at the destination, and copies the others.
- **If the destination did not exist, change the command before the second run.** The first run created that directory as the copy, so the same command now puts another copy inside it. Name its parent directory instead. This works if both directories have the same name.
- **`cp -R` copies nothing if the directory has 10,000 or more files and subdirectories, or a symbolic link.** Copy a large directory one subdirectory at a time. Remove the links, or pack the directory first.

Each file is one transfer, so many small files copy slowly. Pack them into one file first, and unpack it in a Session:

On your computer

```bash
tar -czf run-42.tar.gz -C /data run-42
canfar data cp "local:$PWD/run-42.tar.gz" arc:/projects/PROJECT/run-42.tar.gz
```

## Move a directory between ARC and Vault

`canfar data mv` works only inside one storage, and it refuses a directory. To move a directory from ARC to Vault, copy it, check the copy, and delete the source. The same steps work from Vault to ARC.

Inside ARC you need none of this. Use `mv` in a Session, or select the folder in Storage Management and then **Move**.

### Copy

Create a directory at Vault, and copy into it:

On your computer

```bash
canfar data mkdir -p vault:/USERNAME/archive
canfar data cp -R arc:/projects/PROJECT/run-42 vault:/USERNAME/archive
```

This writes `vault:/USERNAME/archive/run-42`. The bytes pass through the computer that runs the command, so use one with a fast connection and with [room for temporary files](<https://www.opencadc.org/canfar/edge/cli/data/index.md#copy-rules>).

### Check the copy

Run the same copy again. It compares every file with the source, and copies what is missing or different. Where the storage publishes no checksum, it downloads both copies to compare them, so this run can take as long as the first.

Do not change a source file from the first copy until you delete it. ARC can keep the old checksum of a file that a program in a Session rewrites, and the check then misses the change.

On your computer

```bash
canfar data cp -R arc:/projects/PROJECT/run-42 vault:/USERNAME/archive
```

The copy is complete when this run prints nothing. Then compare the sizes. Both commands must print the same number of bytes:

On your computer

```bash
canfar data du -s arc:/projects/PROJECT/run-42
canfar data du -s vault:/USERNAME/archive/run-42
```

> [!CAUTION]
>
> **A directory that you cannot read looks empty**
>
> `cp -R` and `du` print no error for such a directory. The check passes, although the files of that directory are not in the copy. In a Session, run `find /arc/projects/PROJECT/run-42 ! -readable`. It must print nothing.

### Delete the source

Only when the check is complete, [delete the source directory](<#delete-directory>).

## Delete a directory

`canfar data rm` cannot delete a directory that has files in it. Use one of these ways.

> [!CAUTION]
>
> **The directory and all its files are gone**
>
> The commands do not ask. Read the path again before you run them.

In Storage Management, open `projects`, then the folder of your project. Select the checkbox of `run-42`, then **Delete**, and confirm with **Yes**. Storage Management deletes the files of a folder in the background, so this can take a while.

In a Session, ARC is a directory, and one command is enough:

In your Session

```bash
rm -r /arc/projects/PROJECT/run-42
```

On another computer, delete the files first and then the empty directories:

On your computer

```bash
canfar data find arc:/projects/PROJECT/run-42 \
    | sed 's/^/arc:/' | tr '\n' '\0' | xargs -0 canfar data rm
canfar data find arc:/projects/PROJECT/run-42 --type d | sort -r \
    | sed 's/^/arc:/' | tr '\n' '\0' | xargs -0 canfar data rmdir
```

`find` prints paths without the identifier, so `sed` puts `arc:` in front. `sort -r` lists each directory before its parent.

In Python, `rm()` with `recursive=True` deletes a directory with its files:

```python
from canfar.storage import filesystem

arc = filesystem("arc")
try:
    arc.rm("/projects/PROJECT/run-42", recursive=True)
finally:
    arc.close()
```

To delete a directory at Vault, write `vault:` in place of `arc:`, or use the Vault page of Storage Management. With [vostools](<https://www.opencadc.org/canfar/edge/platform/storage/vospace/index.md#vostools>), `vrm -R` deletes a directory with its files.

## Download a list of URLs

Some archives give you a text file with one download URL on each line. Download the files with `wget` in a Session whose image has it, directly into project storage. Replace the name of the list with yours.

In your Session

```bash
mkdir -p /arc/projects/PROJECT/inputs
wget --input-file=download-urls.txt --directory-prefix=/arc/projects/PROJECT/inputs
```

Four points apply to such a list:

- A protected archive needs its own login or its own download script. A CANFAR login does not cover every archive.
- Count the files, and compare them with the checksums of the archive, before you use them.
- `canfar data` copies between your storage locations only and cannot download a URL.
- For files of the CADC archives, use [`cadcget`](<https://www.opencadc.org/canfar/edge/platform/storage/archives/index.md#download>) and not a list of URLs.

## Work in `/scratch` inside a Session

Open files under `/arc` by their path, without a copy. Copy a file to `/scratch` when it is at Vault, or when a program reads it many times and needs a fast local disk. Then save the results under `/arc`:

In your Session

```bash
canfar data cp vault:/USERNAME/cube.fits local:/scratch/cube.fits
python reduce.py /scratch/cube.fits /scratch/result.fits
cp /scratch/result.fits /arc/projects/PROJECT/result.fits
```

These points keep the work safe and fast:

- **`canfar data` in a Session needs the client.** [Install it](<https://www.opencadc.org/canfar/edge/client/get-started/index.md#install>) if the image lacks it. In a Session on the CANFAR Server, [you are logged in](<https://www.opencadc.org/canfar/edge/cli/authentication-contexts/index.md#cadc>).
- **For an input in ARC, use plain `cp`.** `cp /arc/projects/PROJECT/cube.fits /scratch/` needs no login.
- **The Server deletes `/scratch` with the Session.** Copy the results out as the last step. In a `headless` Session, [the script itself must do that](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md#results>).
- **Many small reads from a remote file are slow.** Copy the file once and read the copy, or [use a cache](<https://www.opencadc.org/canfar/edge/client/data/index.md#cache>) in Python.

## If a copy fails

`canfar data` prints the path and the reason. `source entry failure (AuthContextError)` means that the login for that storage is missing or has expired, so run `canfar login cadc` again.

`metadata mismatch (md5)` on a copy between ARC and Vault does not always mean a damaged copy. The checksum that ARC reports does not match if you uploaded the file more than once, or if a program in a Session changed it. Use a new name in ARC. Before a copy to Vault, copy the file with `cp` in a Session, and send the new file. For a copy from Vault, choose a name that ARC does not have yet.

For other problems, the support page has [Permission denied](<https://www.opencadc.org/canfar/edge/platform/support/index.md#permission-denied>), [Something is slow](<https://www.opencadc.org/canfar/edge/platform/support/index.md#slow>), and [Files are missing](<https://www.opencadc.org/canfar/edge/platform/support/index.md#missing-files>). For an outage, or an error that does not go away, [write to support](<https://www.opencadc.org/canfar/edge/platform/support/index.md#contact>).
