---
icon: lucide/telescope
---

<div id="casa-containers-and-adjacent-software"></div>
<div id="casa-and-adjacent-astronomy-software"></div>

# CASA and related software

CASA with its windows, such as `plotms`, runs as an application of a Desktop Session. Launch a Desktop, and start
the CASA version that you need from its **AstroSoftware** menu.

<span id="choose-and-inspect-an-image"></span>

## Start CASA with its windows

!!! warning "CASA has its own `/scratch`"

    Each application of a Desktop Session has its own `/scratch`. The Desktop and the other applications do not see
    it, and it is gone when you close the CASA window. Keep scripts and measurement sets under `/arc`, or copy
    the results to `/arc` in the CASA window before you close it.

1. [Launch a Desktop Session](../sessions/desktop.md), and open it. The image of the Desktop does not matter,
   because CASA is not part of it.
2. In the desktop, open **Applications**, and then **AstroSoftware**. The menu has one submenu for each project of
   the Container Registry.
3. Choose the CASA version that your data needs. A launcher window asks whether you want to specify resources.
   Press Enter for the default size, or
   [type `y` for a fixed size](../sessions/desktop.md#start-an-application-from-the-astrosoftware-menu).
4. A terminal window of the CASA image opens. Start CASA in it:

    ```bash title="In your Session"
    casa
    ```

    For the ALMA pipeline, run `casa --pipeline` in an image that has the pipeline.

Check the version of CASA in that window before you rely on it.

## Find the CASA versions

The **AstroSoftware** menu lists the images of the kind `desktop-app`. To see them without a Desktop, run:

```bash
canfar image ls --kind desktop-app
```

To use CASA in a notebook or in a script, look for a CASA image with the kind `notebook` or `headless`. The column
`KIND` of `canfar image ls` names the kinds of each image.

The maintainers of an image can move a tag to a new build. Note the image and its digest with your results.

<span id="known-issues"></span>

## Known problems

- CASA 6.5.0 to 6.5.2 can open with display errors. Exit CASA, and start it again.
- If a program is missing or does not behave as its documentation says, [write to support](../support/index.md#contact).
  Include the name of the image, the kind of Session, the command, and the error.

<span id="casa-add-on-tools-and-packages"></span>
<span id="astroquery-astropy"></span>
<span id="analysis-utilities"></span>
<span id="firefox"></span>
<span id="uvmultifit"></span>
<span id="casa-adjacent-containers"></span>
<span id="galario"></span>
<span id="starlink"></span>

## Documentation of the packages

- [CASA](https://casadocs.readthedocs.io/)
- [Astropy](https://docs.astropy.org/)
- [Astroquery](https://astroquery.readthedocs.io/)
- [Analysis Utilities](https://casaguides.nrao.edu/index.php/Analysis_Utilities)
- [UVMultiFit](https://github.com/onsala-space-observatory/UVMultiFit)
- [Galario](https://mtazzari.github.io/galario/)
- [Starlink](https://starlink.eao.hawaii.edu/starlink/)

## Next steps

- [Reduce ALMA data](alma/index.md), from the archive to an image.
