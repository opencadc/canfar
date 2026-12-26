# CASA & Related Software

CASA with its windows, such as `plotms`, runs as an application of a Desktop Session. Launch a Desktop, and start the CASA version that you need from its **AstroSoftware** menu.

## Start CASA with its windows

> [!WARNING]
>
> **CASA has its own `/scratch`**
>
> No other window sees it, and it is [gone when you close the CASA window](<https://www.opencadc.org/canfar/edge/platform/sessions/desktop/index.md#keep-files-under-arc-where-every-window-sees-them>). Keep scripts and measurement sets under `/arc`, or copy the results to `/arc` in the CASA window before you close it.

1. [Launch a Desktop Session](<https://www.opencadc.org/canfar/edge/platform/sessions/desktop/index.md>), and open it. The image of the Desktop does not matter, because CASA is not part of it.
2. Start the CASA version that your data needs [from the **AstroSoftware** menu](<https://www.opencadc.org/canfar/edge/platform/sessions/desktop/index.md#start-an-application-from-the-astrosoftware-menu>).
3. Type `casa` in the terminal window that opens. For the ALMA pipeline, type `casa --pipeline` in an image that has the pipeline. Check the version of CASA before you rely on it.

## Find the CASA versions

The **AstroSoftware** menu lists the images of the kind `desktop-app`. To see them without a Desktop, run:

```bash
canfar image ls --kind desktop-app
```

To use CASA in a notebook or in a script, look for a CASA image with the kind `notebook` or `headless`. The column `KIND` of `canfar image ls` names the kinds of each image.

## Known problems

- CASA 6.5.0 to 6.5.2 can open with display errors. Exit CASA, and start it again.
- If a program is missing or does not behave as its documentation says, [write to support](<https://www.opencadc.org/canfar/edge/platform/support/index.md#contact>). Include the name of the image, the kind of Session, the command, and the error.

## Documentation of the packages

- [CASA](<https://casadocs.readthedocs.io/>)
- [Astropy](<https://docs.astropy.org/>)
- [Astroquery](<https://astroquery.readthedocs.io/>)
- [Analysis Utilities](<https://casaguides.nrao.edu/index.php/Analysis_Utilities>)
- [UVMultiFit](<https://github.com/onsala-space-observatory/UVMultiFit>)
- [Galario](<https://mtazzari.github.io/galario/>)
- [Starlink](<https://starlink.eao.hawaii.edu/starlink/>)
