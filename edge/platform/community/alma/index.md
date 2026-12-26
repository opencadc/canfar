# ALMA Data: from the Archive to an Image

Copy an ALMA delivery to CANFAR, calibrate and image it with CASA in a Desktop Session, and look at the result in CARTA. You can do each step in the browser. The command line is an option for the copies.

> [!NOTE]
>
> **Before you start**
>
> - You need [an account with access to CANFAR](<https://www.opencadc.org/canfar/edge/platform/get-started/index.md#get-access>).
> - You need a project directory, `/arc/projects/PROJECT`. Your home directory is small, by default 10 GB, and a delivery can fill it. If your group has no directory, [ask for one](<https://www.opencadc.org/canfar/edge/platform/permissions/index.md#create-a-group>).
> - For the `canfar data` commands, which are in beta, [install the client](<https://www.opencadc.org/canfar/edge/client/get-started/index.md#install>) and run `canfar login cadc`.

In the examples, replace `PROJECT` with the name of your project directory.

## 1\. Copy the delivery to `/arc`

Download the data from the [ALMA Science Archive](<https://almascience.nrao.edu/>) to your computer. Then [upload them in your browser](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md#browser>), or copy them on the command line:

On your computer

```bash
canfar data mkdir -p arc:/projects/PROJECT/alma/raw
canfar data cp local:/tmp/alma-data.tar.gz \
    arc:/projects/PROJECT/alma/raw/alma-data.tar.gz
canfar data ls -lh arc:/projects/PROJECT/alma/raw
```

`local:` is the computer that runs the command. For a large delivery, skip your computer and [download the list of URLs in a Session](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md#url-list>).

To copy data that is already in Vault, use a `vault:` source:

On your computer

```bash
canfar data cp vault:/ALMA/test-data/cutouts/test-4d-cube.fits \
    arc:/projects/PROJECT/alma/raw/test-4d-cube.fits
```

## 2\. Start CASA in a Desktop Session

1. [Launch a Desktop Session](<https://www.opencadc.org/canfar/edge/platform/sessions/desktop/index.md>), and open it.
2. Start the CASA version that the README of your delivery requires [from the **AstroSoftware** menu](<https://www.opencadc.org/canfar/edge/platform/sessions/desktop/index.md#start-an-application-from-the-astrosoftware-menu>).

> [!WARNING]
>
> **Work under `/arc`, or copy back before you close CASA**
>
> The CASA window has its own `/scratch`, which no other window sees and which is gone when you close CASA. For speed, copy working data to `/scratch` in the CASA window. Copy the results back to `/arc` in the same window.

## 3\. Calibrate and image

Unpack the delivery in the terminal window of CASA:

In your Session

```bash
mkdir -p /scratch/alma-reduction/results
tar -xf /arc/projects/PROJECT/alma/raw/alma-data.tar.gz -C /scratch/alma-reduction
cd /scratch/alma-reduction
```

Then follow the README of your delivery. For a delivery with these scripts:

1. Start CASA as the README says, with `casa` or with `casa --pipeline`.
2. Run `scriptForPI.py` as the README says. It calibrates the observations.
3. Find the calibrated measurement sets, usually in the directory `calibrated`. A measurement set holds observations that are ready for imaging. It is not an image.
4. Run `scriptForImaging.py` as its instructions say, or follow the imaging procedure of the README. The result is a set of CASA images.
5. Check the images, and move those that you keep to `/scratch/alma-reduction/results`.

## 4\. Save the results

Copy the results to `/arc` in the CASA window that wrote them.

In your Session

```bash
mkdir -p /arc/projects/PROJECT/alma/results
cp -a /scratch/alma-reduction/results/. /arc/projects/PROJECT/alma/results/
```

To check the copy from your computer, run:

On your computer

```bash
canfar data ls -lh arc:/projects/PROJECT/alma/results
```

## 5\. Look at the products and delete the Session

[Launch a CARTA Session](<https://www.opencadc.org/canfar/edge/platform/sessions/carta/index.md>) to move through a cube, and to make spectra, regions, or moment maps. In CARTA, choose **File** \> **Open Image**, and open a CASA image or a FITS image. [CARTA opens images](<https://carta.readthedocs.io/en/latest/file_browser.html>), not measurement sets.

CARTA reads files under `/arc`, and it cannot open `/scratch`. For analysis in Python, [launch a Notebook](<https://www.opencadc.org/canfar/edge/platform/sessions/notebook/index.md>), which reads the same files under `/arc`.

> [!CAUTION]
>
> **A delete removes `/scratch`**
>
> Check that the results are under `/arc` before you delete the Session. The Server deletes each `/scratch` of the Session, and nobody can bring those files back.

Then [delete each Session](<https://www.opencadc.org/canfar/edge/platform/sessions/manage/index.md#delete>) that you launched here, also the one with CARTA. In a terminal, the command is `canfar delete SESSION_ID`.

The files under `/arc` stay, and each later Desktop, Notebook, or CARTA Session reads them.

If a step fails, find your symptom in [Troubleshooting & Support](<https://www.opencadc.org/canfar/edge/platform/support/index.md>).
