---
icon: lucide/monitor
---

# Desktop Sessions

A Desktop Session is a Linux desktop in your browser. Use it for programs that need windows, such as CASA with its
viewers, or to run several graphical programs side by side. For Python analysis, a
[Notebook Session](notebook.md) is the lighter choice.

<span id="overview"></span>
<span id="common-use-cases"></span>
<span id="creating-a-desktop-session"></span>
<span id="step-1-select-session-type-and-name"></span>
<span id="step-3-launch-session"></span>
<span id="connecting-to-your-desktop"></span>
<span id="initial-connection"></span>
<span id="launch-from-the-command-line-optional"></span>

## Launch a Desktop

In the [Science Portal](https://www.canfar.net/science-portal/), [launch a Session](manage.md#launch) with the
**Kind** `desktop` and the suggested image. When its card shows `Running`, click it, and select **Connect** in the
new tab.

On the command line, `canfar create` prints the `SESSION_ID`:

```bash
canfar image ls --kind desktop
canfar create desktop IMAGE
canfar open SESSION_ID
```

<span id="session-persistence"></span>

Closing the tab does not end the Session. When you open it again and select **Connect**, your windows are as you
left them.

<span id="step-2-configure-resources"></span>
<span id="how-desktop-sessions-work"></span>
<span id="desktop-architecture"></span>
<span id="native-vs-container-applications"></span>

## The Desktop is small, and applications run beside it

The Server sets the size of a Desktop, by default at most 1 core and 4 GB of memory.
[You cannot change it](limits.md#client-limits).

The Desktop only shows the windows. Each astronomy application runs in a container of its own, with its own cores
and memory, and draws its window on your Desktop. Applications do not count towards your
[number of Sessions](limits.md#number). When you delete the Desktop, the Server deletes its applications too.

<span id="desktop-environment"></span>
<span id="key-desktop-features"></span>
<span id="desktop-session-features"></span>
<span id="available-software"></span>
<span id="available-applications"></span>
<span id="2-astro-software-menu"></span>
<span id="method-2-astro-software-menu"></span>
<span id="working-with-applications"></span>
<span id="launching-applications"></span>
<span id="casa-desktop-usage"></span>
<span id="example-multi-application-workflow"></span>
<span id="files-and-applications"></span>

## Start an application from the AstroSoftware menu

The menu **Applications > AstroSoftware** lists the applications that the Server offers. It groups them by project,
with one entry for each version. CASA is there.

Start astronomy programs from this menu, not from the terminal of the Desktop. That terminal runs inside the small
Desktop itself, and it does not have the astronomy programs.

1. Select an application in **Applications > AstroSoftware**. A launcher window opens and asks
   `Do you want to specify resources for NAME? (y/n) [n]`.
2. Press **Enter** for [flexible resources](limits.md#flexible-and-fixed). To request a fixed amount, answer `y`
   and enter the cores and the memory in GB from the values that the launcher offers.
3. Wait for `Successfully launched app.` Most applications then open a terminal window of their own. Start the
   program in it, for example `casa`. Some applications, such as DS9 and TOPCAT, open their program at once.

<span id="1-desktop-shortcuts"></span>
<span id="method-1-desktop-shortcuts"></span>
<span id="method-3-file-association"></span>

Some applications also have an icon on the desktop, which starts their newest version.

To add a program of your own, [build an image](../containers/index.md#add-software) instead of installing into a
running application. [CASA](../community/CASA_and_more.md) has more on the CASA versions.

<span id="storage-access"></span>
<span id="file-management"></span>
<span id="file-operations"></span>
<span id="file-transfer"></span>
<span id="collaboration-and-sharing"></span>
<span id="session-sharing"></span>
<span id="collaborative-workflows"></span>
<span id="best-practices-for-collaboration"></span>
<span id="good-desktop-practice"></span>

## Keep files under `/arc`, where every window sees them

The Desktop and each application see the same `/arc/home/USERNAME/` and `/arc/projects/PROJECT/`. Each of them has
its own `/scratch`, which the others do not see. Three rules follow from this:

- To pass a file from one application to another, or to the file manager of the Desktop, save it under `/arc`.
- To use data from a VOSpace Service or from your computer, [copy it to `/arc`](../storage/transfers.md) first.
- To keep a result, save it under `/arc` before you close the application that wrote it. Its `/scratch` is gone when
  its window closes. When you [delete the Session](manage.md#delete), every `/scratch` is gone.

<span id="cvmfs-software-repositories"></span>

Some Servers also offer read-only software through [CVMFS](../cvmfs.md). Record the module and the version that
your work uses.

<span id="font-size-adjustment"></span>
<span id="changing-terminal-font-size"></span>

## Make text easier to read

How you make the text larger depends on the window:

- **Terminal window of an application.** Hold **Ctrl**, press the right mouse button, and choose a size such as
  **Large**.
- **Terminal of the Desktop.** Open its preferences from the menu and choose a larger font.
- **Other programs.** Use the font or display settings of the program.

<span id="copy-paste-between-containers"></span>
<span id="accessing-the-clipboard"></span>
<span id="using-the-clipboard-for-text-transfer"></span>

## Copy and paste text

Between your computer and the Desktop, text goes through the **Clipboard** panel:

1. Open the control bar at the left edge of the Desktop tab, and select **Clipboard**.
2. To bring text in, paste it into the box. It is then on the clipboard of the Desktop.
3. To take text out, copy it in the Desktop. It appears in the box, and you copy it from there.

Inside the Desktop, the keys depend on the window:

| Window | Copy | Paste |
| --- | --- | --- |
| Terminal of the Desktop | **Ctrl+Shift+C** | **Ctrl+Shift+V** |
| Terminal window of an application | Select the text | Press the middle mouse button |
| Other programs | Often **Ctrl+C** | Often **Ctrl+V** |

If pasting fails, or for a long script, save the text as a file and
[upload or download it in your browser](../storage/transfers.md#browser).

<span id="troubleshooting"></span>

## If the Desktop is slow

Close the applications that you do not use, because the Desktop itself cannot get more cores or memory. If one
application is slow, start it again and answer `y` to request more cores and memory for it.

If a `Running` Desktop does not open, see [A Session does not open](../support/index.md#does-not-open).
