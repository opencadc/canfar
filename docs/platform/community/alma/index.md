---
icon: lucide/satellite-dish
---

<div id="alma-resources"></div>
<div id="alma-analysis-workflow"></div>

# ALMA data: from the archive to an image

Copy an ALMA delivery to CANFAR, calibrate and image it with CASA in a Desktop Session, and look at the result in
CARTA. You can do each step in the browser. The command line is an option for the copies.

<span id="new-users"></span>
<span id="prerequisites"></span>

!!! note "Before you start"

    - You need [an account with access to CANFAR](../../get-started.md#get-access).
    - You need a project directory, `/arc/projects/PROJECT`. Your home directory is small, by default 10 GB, and a
      delivery can fill it. If your group has no directory, [ask for one](../../permissions.md#create-a-group).
    - For the `canfar data` commands, which are in beta, [install the client](../../../client/get-started.md#install)
      and run `canfar login cadc`.

In the examples, replace `PROJECT` with the name of your project directory and `SESSION_ID` with the ID of your
Session.

<span id="workflow"></span>
<span id="2-stage-the-archive-data"></span>

## 1. Copy the delivery to `/arc`

Download the data from the [ALMA Science Archive](https://almascience.nrao.edu/) to your computer. Then
[upload them in your browser](../../storage/transfers.md#browser), or copy them on the command line:

```bash title="On your computer"
canfar data mkdir -p arc:/projects/PROJECT/alma/raw
canfar data cp local:/tmp/alma-data.tar.gz \
    arc:/projects/PROJECT/alma/raw/alma-data.tar.gz
canfar data ls -lh arc:/projects/PROJECT/alma/raw
```

`local:` is the computer that runs the command. For a large delivery, skip your computer and
[download the list of URLs in a Session](../../storage/transfers.md#url-list).

To copy data that is already in Vault, use a `vault:` source:

```bash title="On your computer"
canfar data cp vault:/ALMA/test-data/cutouts/test-4d-cube.fits \
    arc:/projects/PROJECT/alma/raw/test-4d-cube.fits
```

<span id="1-choose-a-session-and-storage-location"></span>
<span id="notebook"></span>
<span id="desktop"></span>
<span id="3-start-casa-in-a-desktop-session"></span>

## 2. Start CASA in a Desktop Session

1. [Launch a Desktop Session](../../sessions/desktop.md), and open it.
2. In the desktop, open **Applications**, and then **AstroSoftware**. Choose the CASA version that the README of
   your delivery requires.
3. [Answer the question about resources](../CASA_and_more.md#start-casa-with-its-windows), and wait for the
   terminal window of CASA.

!!! warning "Work under `/arc`, or copy back before you close CASA"

    The CASA window has its own `/scratch`, which no other window sees and which is gone when you close CASA. For
    speed, copy working data to `/scratch` in the CASA window. Copy the results back to `/arc` in the same window.

## 3. Calibrate and image

Unpack the delivery in the terminal window of CASA:

```bash title="In your Session"
mkdir -p /scratch/alma-reduction/results
tar -xf /arc/projects/PROJECT/alma/raw/alma-data.tar.gz -C /scratch/alma-reduction
cd /scratch/alma-reduction
```

Then follow the README of your delivery. For a delivery with these scripts:

1. Start CASA as the README says, with `casa` or with `casa --pipeline`.
2. Run `scriptForPI.py` as the README says. It calibrates the observations.
3. Find the calibrated measurement sets, usually in the directory `calibrated`. A measurement set holds
   observations that are ready for imaging. It is not an image.
4. Run `scriptForImaging.py` as its instructions say, or follow the imaging procedure of the README. The result
   is a set of CASA images.
5. Check the images, and move those that you keep to `/scratch/alma-reduction/results`.

<span id="5-save-results-and-clean-up"></span>

## 4. Save the results

Copy the results to `/arc` in the CASA window that wrote them.

```bash title="In your Session"
mkdir -p /arc/projects/PROJECT/alma/results
cp -a /scratch/alma-reduction/results/. /arc/projects/PROJECT/alma/results/
```

To check the copy from your computer, run:

```bash title="On your computer"
canfar data ls -lh arc:/projects/PROJECT/alma/results
canfar data info arc:/projects/PROJECT/alma/results/result.fits
```

<span id="4-inspect-and-analyse-the-products"></span>

## 5. Look at the products and delete the Session

[Launch a CARTA Session](../../sessions/carta.md) to move through a cube, and to make spectra, regions, or moment
maps. In CARTA, choose **File** > **Open Image**, and open a CASA image or a FITS image.
[CARTA opens images](https://carta.readthedocs.io/en/latest/file_browser.html), not measurement sets.

CARTA reads files under `/arc`, and it cannot open `/scratch`. For analysis in Python,
[launch a Notebook](../../sessions/notebook.md), which reads the same files under `/arc`.

!!! danger "A delete removes `/scratch`"

    Check that the results are under `/arc` before you delete the Session. The Server deletes each `/scratch` of
    the Session, and nobody can bring those files back.

Then delete the Desktop Session. The command asks you to confirm:

```bash title="On your computer"
canfar delete SESSION_ID
```

<span id="expected-results"></span>

The files under `/arc` stay, and each later Desktop, Notebook, or CARTA Session reads them.

<span id="troubleshooting"></span>
<span id="general-tools"></span>
<span id="tips-tricks"></span>
<span id="related-documentation"></span>

## Next steps

- [Find your symptom](../../support/index.md) if a step fails.
- [CASA and related software](../CASA_and_more.md) has the versions, the known problems, and the documentation.
- [Share the project directory with your group](../../permissions.md#give-access).
