# Storage & Data

Files that you save under `/arc` stay when a Session ends, and files in `/scratch` are deleted with it. Vault and other VOSpace Services hold data that you share, publish, or reach from outside a Session.

## Where files live

| Place | When the Session ends | Who sees the files | Use it for |
| --- | --- | --- | --- |
| `/arc/home/USERNAME` | Files stay | All your Sessions | Scripts, configuration, and small results |
| `/arc/projects/PROJECT` | Files stay | The Sessions of all members of the project | Data sets, software environments, and shared results |
| `/scratch` | Files are deleted | Only this Session | Temporary files on a local disk |
| Vault | Files stay | The people that its permissions allow | Data that you share, or reach without a Session |

`USERNAME` is your username at the Canadian Astronomy Data Centre (CADC), and `PROJECT` is the name of your project.

> [!CAUTION]
>
> **Files in `/scratch` are deleted with the Session**
>
> Copy your results to `/arc` before you delete a Session and before its lifetime ends. `/scratch` is no backup.

Work in `/scratch` when you need a fast local disk, keep results under `/arc`, and share or publish through a VOSpace Service. The steps are in [Copy Files](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md>), [Groups & Permissions](<https://www.opencadc.org/canfar/edge/platform/permissions/index.md>), and [Publish Data with a DOI](<https://www.opencadc.org/canfar/edge/platform/doi/index.md>).

These details matter when you choose a place:

- **Space.** Home, project, and Vault space have a [quota](<#quota>). `/scratch` shares the [temporary storage](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#temporary-storage>) of the Session, by default at most 200 GB, and 10 GB in a `desktop` Session.
- **`/scratch` belongs to one container.** Each application of a [`desktop` Session](<https://www.opencadc.org/canfar/edge/platform/sessions/desktop/index.md>) has its own. In a `headless` Session, the command itself must [copy its results](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md#results>) before it ends.
- **Path names.** `/arc` is the name on the CANFAR Server. Another Server can use another name.

In a Session, every program opens files under `/arc` by their path, without a download. A Session does not show Vault as a directory. [Copy the file to `/scratch`](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md#scratch>) first, or [read it from Python](<https://www.opencadc.org/canfar/edge/client/data/index.md>).

A read from a VOSpace Service is a download, and not every service can [send only a part of a file](<https://www.opencadc.org/canfar/edge/client/data/index.md#ranges>).

If a file is missing or a command is refused, find your symptom in [Troubleshooting & Support](<https://www.opencadc.org/canfar/edge/platform/support/index.md>).

## See your quota and ask for more

You can see the quota and the use in three places:

- **Storage Management.** A folder in [ARC](<https://www.canfar.net/storage/arc/list>) shows a line of the form `SIZE remaining of quota SIZE`. A folder in [Vault](<https://www.canfar.net/storage/vault/list/>) shows only `Total quota SIZE`. `canfar data du -sh vault:/USERNAME` adds up what you use.
- **Science Portal.** **Home Storage** shows how full your home directory is. Select it to see the used space and the quota.
- **A terminal in your Session.** `du -sh` adds up only the files that you can read in a directory, and it takes time on a large one.

In your Session

```bash
du -sh /arc/projects/PROJECT
```

`df -h /arc/home/USERNAME` reports the whole ARC file system and never your own quota. The numbers can lag a few minutes behind a large write or a large cleanup.

Keep your home directory small, and put data sets, software environments, and download caches into project space. When home is nearly full, saving files and opening a Session can fail, so free space there first.

To ask for more space, write to [support@canfar.net](<mailto:support@canfar.net>). Give the project name, the directory, the space that you use now, the space that you need, and the research that needs it.

## Storage Identifiers

Outside a Session there is no `/arc` directory. The client reaches each storage by its Storage Identifier, a short name. Write it in front of a path in [`canfar data`](<https://www.opencadc.org/canfar/edge/cli/data/index.md#operands>), and pass it to [`canfar.storage.filesystem()`](<https://www.opencadc.org/canfar/edge/client/data/index.md#open>) in Python.

| Identifier | Storage | The same file in a Session |
| --- | --- | --- |
| `arc` | ARC, the home and project directories | `arc:/home/USERNAME/cube.fits` is `/arc/home/USERNAME/cube.fits` |
| `vault` | Vault | Not shown as a directory |
| `local` | The computer that runs the command | `local:/scratch/cube.fits` is `/scratch/cube.fits`, if the command runs in that Session |

On your computer

```bash
canfar data ls -lh arc:/projects/PROJECT
canfar data cp arc:/projects/PROJECT/result.fits "local:$PWD/result.fits"
```

Three rules apply:

- **`arc` and `vault` are built in.** Both need `canfar login cadc`, even when your Sessions run on a Server of another Identity Provider.
- **Other Servers add their own.** When the client finds a Server that has a VOSpace Service, it saves that service under the Server Name. After `canfar login cadc`, `canfar` is therefore a second name for `arc`. The help of each command, such as `canfar data ls --help`, ends with your identifiers.
- **An identifier is a name in your configuration.** It is not a URL scheme, and `local` is the only reserved name.

## Many Sessions and one file

All your Sessions show the same home directory, with `~/.canfar`, your keys, and your configuration. The Sessions of all members show the same project directories. Two Sessions, or the replicas of one batch run, can therefore write to the same file at the same time. Each Session has its own `/scratch`.

Write so that two writers never meet, as the [advanced batch example](<https://www.opencadc.org/canfar/edge/client/advanced-examples/index.md>) does for replicas:

- **One output file for each writer.** Name it after the input or the replica. Keep many writers out of one directory when a run makes thousands of files.
- **Write, then rename.** Write to a temporary name and rename the file when it is complete. Then no reader sees a half-written file.
- **Databases in `/scratch`.** Keep an SQLite database in `/scratch` while it is in use, and copy an export to `/arc`. File locks on a shared network file system are slow, and two Sessions can corrupt one database.
