# CARTA Sessions

[CARTA](<https://cartavis.org/>), the Cube Analysis and Rendering Tool for Astronomy, shows astronomical images and data cubes in your browser. Use a CARTA Session to inspect the channels, the Stokes axes, the spectra, and the moment maps of a cube on CANFAR, without a download to your computer.

## Launch CARTA

In the [Science Portal](<https://www.canfar.net/science-portal/>), [launch a Session](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#launch>) with the **Kind** `carta` and the suggested image. When its card shows `Running`, click it.

On the command line, `canfar create` prints the `SESSION_ID`:

```bash
canfar image ls --kind carta
canfar create carta IMAGE
canfar open SESSION_ID
```

The version of CARTA, its controls, and the file formats that it reads depend on the image.

## Copy your data to `/arc` first

CARTA shows only the files under `/arc`, and its file browser starts in `/arc/projects`. It does not show `/scratch`, and a CARTA Session has no terminal.

So [copy a cube](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md>) from a VOSpace Service, or from your computer, to `/arc` before you open it. For a cube in Vault, run this command on your computer or in a [Notebook Session](<https://www.opencadc.org/canfar/edge/platform/sessions/notebook/index.md>):

```bash
canfar data cp vault:/PROJECT/cube.fits arc:/projects/PROJECT/cube.fits
```

For a cube in the `/scratch` of a running Notebook Session, run `cp /scratch/cube.fits /arc/projects/PROJECT/` in that Session.

You can copy while CARTA runs, and the new file appears when you open the file browser of CARTA again.

## Open a file

In the file browser of CARTA, go to `/arc/projects/PROJECT/` or `/arc/home/USERNAME/` and select the file.

If the file is not there, or does not open, check its path and its size:

```bash
canfar data info arc:/projects/PROJECT/cube.fits
```

If the path is right, you may lack the [permission to read it](<https://www.opencadc.org/canfar/edge/platform/permissions/index.md>).

## Save what you export

Files under `/arc` stay when the Session ends. To share them with your project, export to `/arc/projects/PROJECT/`.

Closing the tab does not end the Session. The Server starts CARTA with an idle limit of 100000 seconds, which is about 28 hours. After a longer break, check with `canfar ps --all` whether the Session still runs.

## Keep CARTA fast

A large cube can need much memory, storage, and network traffic. These steps help:

- Start with a part of the cube that represents the whole, and close the views that you do not use.
- If CARTA is slow, run `canfar info SESSION_ID`. It shows how many cores and how much memory the Session uses.
- If the cube needs more memory, launch a new Session with a [fixed request](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#flexible-and-fixed>) that you have measured. A request that is too large can wait a long time for room.

For problems, see [Troubleshooting & Support](<https://www.opencadc.org/canfar/edge/platform/support/index.md>).
