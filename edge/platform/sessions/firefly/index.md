# Firefly Sessions

[Firefly](<https://github.com/Caltech-IPAC/firefly>) is a browser application for astronomical images, tables, and archive searches. Use a Firefly Session to look at images and catalogues together. The tools depend on the Firefly image of your Server.

## Launch Firefly

In the [Science Portal](<https://www.canfar.net/science-portal/>), [launch a Session](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#launch>) with the **Kind** `firefly` and the suggested image. When its card shows `Running`, click it.

On the command line, `canfar create` prints the `SESSION_ID`:

```bash
canfar image ls --kind firefly
canfar create firefly IMAGE
canfar open SESSION_ID
```

The Server sets the size of a Firefly Session, by default at most 1 core and 4 GB of memory. [You cannot change it](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#client-limits>). You can launch one Firefly Session with one command, so `--replicas` does not work.

## Copy your data to `/arc` first

A Firefly Session has no terminal, so you cannot copy files from inside it. Put the files under `/arc/home/USERNAME/` or `/arc/projects/PROJECT/` before you load them in Firefly. To [copy a file](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md>) from Vault, run this command on your computer or in a [Notebook Session](<https://www.opencadc.org/canfar/edge/platform/sessions/notebook/index.md>):

```bash
canfar data cp vault:/PROJECT/image.fits arc:/projects/PROJECT/image.fits
```

## Search archives

By default, the Server adds the CADC catalogue service YouCAT to the Table Access Protocol (TAP) services of Firefly.

Use other archive and URL features only as the documentation of the image describes them. Not every Server offers every VOSpace address, archive, table format, or remote service. Do not put a password or a token into a URL.

## Save what you export

Figures, tables, and regions under `/arc` stay when the Session ends. With a figure, record its display settings.

Some analysis must run again later, or needs more than a Firefly Session has. For that, use Python in a [Notebook Session](<https://www.opencadc.org/canfar/edge/platform/sessions/notebook/index.md>) or a [`headless` Session](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md>).

For problems, see [Troubleshooting & Support](<https://www.opencadc.org/canfar/edge/platform/support/index.md>).
