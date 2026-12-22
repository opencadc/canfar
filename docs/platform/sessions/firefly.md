---
icon: lucide/chart-scatter
---

# Firefly Sessions

[Firefly](https://github.com/Caltech-IPAC/firefly) is a browser application for astronomical images, tables, and
archive searches. Use a Firefly Session to look at images and catalogues together. The tools depend on the Firefly
image of your Server.

<span id="what-is-firefly"></span>
<span id="key-features"></span>
<span id="launching-firefly"></span>
<span id="step-1-create-new-session"></span>
<span id="step-2-choose-container"></span>
<span id="available-versions"></span>
<span id="step-3-configure-session"></span>
<span id="session-name"></span>
<span id="step-4-launch-session"></span>
<span id="launch-from-the-command-line-optional"></span>

## Launch Firefly

In the [Science Portal](https://www.canfar.net/science-portal/), [launch a Session](manage.md#launch) with the
**Kind** `firefly` and the suggested image. When its card shows `Running`, click it.

On the command line, `canfar create` prints the `SESSION_ID`:

```bash
canfar image ls --kind firefly
canfar create firefly IMAGE
canfar open SESSION_ID
```

<span id="memory-requirements"></span>
<span id="cpu-cores"></span>

The Server sets the size of a Firefly Session, by default at most 1 core and 4 GB of memory.
[You cannot change it](limits.md#client-limits). You can launch one Firefly Session with one command, so
`--replicas` does not work.

<span id="loading-data"></span>
<span id="upload-local-files"></span>
<span id="access-canfar-storage"></span>
<span id="storage-access"></span>
<span id="load-data"></span>

## Copy your data to `/arc` first

A Firefly Session has no terminal, so you cannot copy files from inside it. Put the files under
`/arc/home/USERNAME/` or `/arc/projects/PROJECT/` before you load them in Firefly. To
[copy a file](../storage/transfers.md) from Vault, run this command on your computer or in a
[Notebook Session](notebook.md):

```bash
canfar data cp vault:/PROJECT/image.fits arc:/projects/PROJECT/image.fits
```

<span id="remote-data-access"></span>
<span id="cutout-services"></span>

## Search archives

By default, the Server adds the CADC catalogue service YouCAT to the Table Access Protocol (TAP) services of
Firefly.

Use other archive and URL features only as the documentation of the image describes them. Not every Server offers
every VOSpace address, archive, table format, or remote service. Do not put a password or a token into a URL.

<span id="using-firefly"></span>
<span id="interface-overview"></span>
<span id="main-components"></span>
<span id="image-analysis"></span>
<span id="basic-image-display"></span>
<span id="multi-band-rgb"></span>
<span id="coordinate-systems"></span>
<span id="catalogue-analysis"></span>
<span id="table-operations"></span>
<span id="statistical-analysis"></span>
<span id="plotting-tools"></span>
<span id="advanced-features"></span>
<span id="multi-wavelength-analysis"></span>
<span id="common-workflows"></span>
<span id="survey-photometry"></span>
<span id="multi-object-analysis"></span>
<span id="cross-matching-catalogues"></span>
<span id="time-series-visualisation"></span>
<span id="typical-workflow"></span>

## Look at the data

A typical inspection has these steps:

1. Open a FITS image, a table, or the result of an archive search.
2. Inspect the metadata and the coordinates of an image before you interpret what you see.
3. Use the tools for images, tables, and catalogues.
4. Export what you want to keep to a directory under `/arc`.

<span id="data-export"></span>
<span id="integration-with-canfar"></span>
<span id="collaborative-features"></span>
<span id="working-with-other-canfar-tools"></span>

## Save what you export

Figures, tables, and regions under `/arc` stay when the Session ends. With each file, record the path of the input,
the image, and the display settings that matter.

Some analysis must run again later, or needs more than a Firefly Session has. For that, use Python in a
[Notebook Session](notebook.md) or a [`headless` Session](batch.md).

<span id="troubleshooting"></span>

For problems, see [Troubleshooting and support](../support/index.md).
