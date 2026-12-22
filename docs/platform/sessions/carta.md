---
icon: lucide/image
---

# CARTA Sessions

[CARTA](https://cartavis.org/), the Cube Analysis and Rendering Tool for Astronomy, shows astronomical images and
data cubes in your browser. Use a CARTA Session to inspect a cube on CANFAR, without a download to your computer.

<span id="overview"></span>
<span id="key-features"></span>
<span id="creating-a-carta-session"></span>
<span id="step-1-select-session-type"></span>
<span id="step-2-choose-container-version"></span>
<span id="available-versions"></span>
<span id="step-3-configure-session"></span>
<span id="session-name"></span>
<span id="step-4-launch-session"></span>
<span id="for-remote-access"></span>
<span id="launch-from-the-command-line-optional"></span>

## Launch CARTA

In the [Science Portal](https://www.canfar.net/science-portal/), [launch a Session](manage.md#launch) with the
**Kind** `carta` and the suggested image. When its card shows `Running`, click it.

On the command line, `canfar create` prints the `SESSION_ID`:

```bash
canfar image ls --kind carta
canfar create carta IMAGE
canfar open SESSION_ID
```

<span id="data-format-support"></span>

The version of CARTA, its controls, and the file formats that it reads depend on the image.

<span id="data-loading"></span>
<span id="supported-file-paths"></span>
<span id="from-canfar-storage"></span>

## Copy your data to `/arc` first

CARTA shows only the files under `/arc`, and its file browser starts in `/arc/projects`. It does not show
`/scratch`, and a CARTA Session has no terminal.

So [copy a cube](../storage/transfers.md) from a VOSpace Service, or from your computer, to `/arc` before you open
it. For a cube in Vault, run this command on your computer or in a [Notebook Session](notebook.md):

```bash
canfar data cp vault:/PROJECT/cube.fits arc:/projects/PROJECT/cube.fits
```

For a cube in the `/scratch` of a running Notebook Session, run `cp /scratch/cube.fits /arc/projects/PROJECT/` in
that Session.

You can copy while CARTA runs, and the new file appears when you open the file browser of CARTA again.

<span id="using-carta"></span>
<span id="first-steps"></span>
<span id="session-wont-load-data"></span>
<span id="open-data"></span>

## Open a file

In the file browser of CARTA, go to `/arc/projects/PROJECT/` or `/arc/home/USERNAME/` and select the file.

If the file is not there, or does not open, check its path and its size:

```bash
canfar data info arc:/projects/PROJECT/cube.fits
```

If the path is right, you may lack the [permission to read it](../permissions.md).

<span id="interface-overview"></span>
<span id="main-components"></span>
<span id="essential-controls"></span>
<span id="analysis-features"></span>
<span id="spectral-analysis"></span>
<span id="line-profiles"></span>
<span id="moment-maps"></span>
<span id="region-analysis"></span>
<span id="creating-regions"></span>
<span id="statistical-analysis"></span>
<span id="animation-and-navigation"></span>
<span id="data-cube-navigation"></span>
<span id="multi-panel-views"></span>
<span id="advanced-features"></span>
<span id="scripting-and-automation"></span>
<span id="integration-with-other-tools"></span>
<span id="custom-colour-maps"></span>
<span id="display-problems"></span>
<span id="interactive-analysis"></span>

A typical analysis has these steps:

1. Open an image or a cube.
2. Inspect the coordinates, the channels, the Stokes axes, and the statistics of the image.
3. Draw regions, and look at their spectra or moment maps.
4. Export regions, tables, or figures to a directory under `/arc`.

<span id="export-capabilities"></span>
<span id="collaboration-features"></span>
<span id="real-time-sharing"></span>
<span id="best-practices-for-collaboration"></span>

## Save what you export

Files under `/arc` stay when the Session ends. To share them with your project, export to
`/arc/projects/PROJECT/`. With each exported file, record the path of the input, the image, and the version of
CARTA.

Closing the tab does not end the Session. The Server starts CARTA with an idle limit of 100000 seconds, which is
about 28 hours. After a longer break, check with `canfar ps --all` whether the Session still runs.

<span id="performance-optimisation"></span>
<span id="large-dataset-handling"></span>
<span id="memory-management"></span>
<span id="network-performance"></span>
<span id="slow-performance"></span>
<span id="resource-allocation"></span>
<span id="optimisation-tips"></span>
<span id="performance"></span>

## Keep CARTA fast

A large cube can need much memory, storage, and network traffic. These steps help:

- Start with a part of the cube that represents the whole, and close the views that you do not use.
- If CARTA is slow, run `canfar info SESSION_ID`. It shows how many cores and how much memory the Session uses.
- If the cube needs more memory, launch a new Session with a [fixed request](limits.md#flexible-and-fixed) that you
  have measured. A request that is too large can wait a long time for room.

<span id="common-issues"></span>
<span id="connection-issues"></span>
<span id="troubleshooting"></span>

For problems, see [Troubleshooting and support](../support/index.md).
