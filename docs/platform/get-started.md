---
icon: lucide/rocket
---

<div id="getting-started-with-canfar"></div>

# Get started

We launch a notebook on CANFAR, read a file from your computer in it, save a result, and delete the notebook again.
You need only a web browser, and the steps take about 15 minutes once you have access.

<span id="1-get-your-cadc-account"></span>
<span id="2-join-or-create-your-research-group"></span>
<span id="3-first-login-and-set-up"></span>
<span id="1-get-an-account-and-access"></span>

## Get access { #get-access }

You need an account, and the account needs access to the platform before it can launch a Session.

1. Request an account from the
   [Canadian Astronomy Data Centre (CADC)](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/auth/request.html).
2. Ask for access to the platform. If your project already uses CANFAR, ask its project administrator to add you to
   the group of the project. If not, write to [support@canfar.net](mailto:support@canfar.net) with your CADC
   username and a short description of your research.

The operator of a Science Platform Server decides
[who can use it](support/faq.md#who-can-use-canfar-and-what-does-it-cost). For CANFAR, write to the operator at
[support@canfar.net](mailto:support@canfar.net), also if you can sign in but cannot launch a Session.

<span id="4-launch-your-first-session"></span>
<span id="2-run-your-first-notebook"></span>

## Launch a notebook

1. Open the [Science Portal](https://www.canfar.net/science-portal/) and select **Sign in**. Enter your CADC username
   and password.
2. Go to **Launch Session**. The form already has what we need: the **Kind** `notebook`, the **Project** `skaha`, the
   **Image** `astroml:latest`, and **Flexible** resources. The Server provides the list of images, so choose
   another notebook image if yours differs.
3. Select **Launch**. A card for the Session appears under **Active Sessions**.
4. Wait until the card shows the status `Running`. Then click the card.

!!! success "You should see"

    JupyterLab opens in a new tab. On the left, it lists the files of your home directory, `/arc/home/USERNAME`.
    `USERNAME` is your CADC username.

If the card stays `Pending`, select **View launch info** on the card to see
[what the Session waits for](support/index.md#pending).

A Session is a computer that CANFAR runs for you, and the image is its software.
[How CANFAR works](concepts.md) explains both.

<span id="understanding-your-workspace"></span>
<span id="3-upload-data-and-save-your-work"></span>

## Upload a file

1. Open [Storage Management](https://www.canfar.net/storage/arc/list) in another tab.
2. Open the folder `home`, then the folder with your username.
3. Select **Add**, then **Upload File**.
4. Choose a small file from your computer, such as a FITS image, and select **Upload**.

!!! success "You should see"

    A message that confirms the upload. Close it, and the folder lists your file.

The folder `home/USERNAME` in Storage Management is the directory `/arc/home/USERNAME` in your Session.

<span id="collaboration-features"></span>
<span id="storage-sharing"></span>
To [share files with your project](permissions.md), use [`/arc/projects/PROJECT`](storage/index.md#locations) in
the same way.

## Run a cell and save the result

1. Go back to the tab with JupyterLab. In the launcher, select a Python notebook.
2. Enter this code in the first cell:

    ```python
    from pathlib import Path

    home = Path.home()
    files = sorted(path.name for path in home.iterdir() if path.is_file())
    (home / "first-result.txt").write_text("\n".join(files))
    print(home)
    print(files)
    ```

3. Press **Shift+Enter** to run the cell.
4. Rename the notebook to `first-analysis.ipynb`. Then select **File > Save Notebook**.

!!! success "You should see"

    Below the cell, the path `/arc/home/USERNAME` and a list of file names. The list has the file that you uploaded.

The cell saved the list as `first-result.txt` in your home directory. To keep a file, save it under `/arc`. The
Server deletes everything else, also `/scratch`, together with the Session.

## Delete the Session

Closing the browser tab does not end the Session. It runs until you delete it or until it expires.

!!! danger "You lose the files in `/scratch`"

    The Server deletes `/scratch` together with the Session, and you cannot get the files back. In this guide, all
    files are under `/arc`, so you lose nothing.

1. Go back to the Science Portal.
2. On the card of the Session, select **Delete session**. The buttons on a card are icons, and their names appear
   when you point at them.
3. In the dialog **Delete Session**, select **Delete**.
4. Go to Storage Management and load the folder `home/USERNAME` again.

!!! success "You should see"

    The card is gone. The folder still has `first-analysis.ipynb`, `first-result.txt`, and the file that you
    uploaded. Your next Session finds them at the same place.

<span id="need-help"></span>
If a step does not work, find the symptom in [Troubleshooting and support](support/index.md).

<span id="4-automate-your-analysis-optional"></span>

## Next steps

- [Launch and manage Sessions](sessions/manage.md): choose memory and cores, and renew a Session.
- [Kinds of Session](sessions/index.md#kinds): work in a desktop, CARTA, Firefly, or a contributed application, or
  run a script without a browser.
- [First Session with the CLI](../cli/quick-start.md): do the same steps from a terminal, as a start for automation.
