<div id="getting-help-and-support"></div>
<div id="support"></div>

# Troubleshooting & Support

Find the symptom that you see, run the checks, and apply the fix. If that does not help,
[write to CANFAR support](#contact).

<span id="self-help-resources"></span>
<span id="having-problems"></span>
<span id="troubleshooting"></span>
<span id="troubleshooting-guides"></span>
<span id="quick-checks"></span>
<span id="fast-checks"></span>
<span id="frequent-issues"></span>

- [You cannot log in, or the client uses the wrong Server](#no-access)
- [`Failed to create session(s).`, or the portal refuses a launch](#failed)
- [A Session stays `Pending`](#pending)
- [A Session is `Running`, but nothing opens in the browser](#does-not-open)
- [A Session has the status `Failed`, or a batch command did not finish](#failed)
- [A Session is no longer in the list](#disappeared)
- [`Killed`, exit code 137, or a notebook kernel that dies](#killed)
- [`No space left on device`, or an empty `/scratch`](#scratch-full)
- [A Session, a file, or a copy is slow](#slow)
- [`Permission denied`, or `sudo` does not work](#permission-denied)
- [`canfar image ls` or the portal does not show your image](#image-not-listed)
- [A file or a package is gone](#missing-files)
- [Another message of the `canfar` client](../../client/bug-reports.md)
- [Something else, or the checks did not help](#contact)

The commands need [the client](../../client/get-started.md#install). `SESSION_ID` is the ID in the first column of
`canfar ps --all`.

<span id="new-to-canfar"></span>
<span id="login-or-server-selection"></span>

## You cannot log in { #no-access }

CANFAR uses a CADC account, and a Server of SRCNet uses an SKA IAM account. In the browser, look at what the portal
refuses:

- **Your username or password.** [Reset your password at CADC](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/auth/resetPassword.html).
  The login window links to the same page as **Forgot your Account information?**
- **The list of Sessions, the images, and each launch.** Your account may lack
  [access to the platform](../get-started.md#get-access).
- **Only a launch.** See [A launch or a Session fails](#failed).

With the client, check the Identity Provider (IDP), the expiry of the login, and the Server that it uses:

```bash
canfar auth show
```

| The table shows | Do this |
| --- | --- |
| `N/A` as the expiry, or an expiry in the past | Run `canfar login`, and choose the IDP. The command also selects the Server. |
| Another Server than the one you want | Run `canfar server ls` for the Server Names, and then `canfar server use SERVER_NAME`. The list has only the Servers of the active IDP, so run `canfar login` for another IDP. |
| `canfar login` itself fails | Run `canfar --log-level debug login cadc --force`, and then `canfar auth show` again. |
| The right login, and a command still fails | [Find the message that the client printed](../../client/bug-reports.md). |

`arc` and `vault` always use your CADC login, even when you compute on a Server of SRCNet. If a `canfar data`
command reports an expired login, run `canfar login cadc`.

<span id="session-wont-start"></span>
<span id="a-session-is-not-ready"></span>

## A Session stays `Pending` { #pending }

The Server accepted a `Pending` Session, which now waits for free resources, downloads its image, or starts its
application. Its events say which.

=== "Portal"

    In the [Science Portal](https://www.canfar.net/science-portal/), select **View launch info** on the card of the
    Session.

=== "CLI"

    ```bash
    canfar events SESSION_ID
    ```

| The events say | Do this |
| --- | --- |
| No node has enough CPU, memory, or GPUs, for example `Insufficient memory` | Wait. Or delete the Session and launch it with [flexible resources or a smaller fixed size](../sessions/limits.md#flexible-and-fixed). |
| A node pulls the image | Wait. A large image takes longer. |
| A node cannot pull the image, for example `ErrImagePull` or `ImagePullBackOff` | Delete the Session. Check the name and the tag with `canfar image ls`, and the registry credential with [`canfar registry ls`](../containers/registry.md#credentials). To test the secret alone, [log Docker in](../containers/registry.md#push) with it. |
| The application starts again and again | The image does not start what its kind expects. Read `canfar logs SESSION_ID`, and check [what the Server requires](../containers/build.md#requirements). |

A large fixed request can wait long, because one node must have all of it free. `canfar stats` shows how busy the
Server is. A Session has no logs until its container starts.

If the events do not say why the Session waits, or you cannot wait longer, [write to support](#contact).

<span id="browser-quirks"></span>
<span id="a-browser-session-does-not-open"></span>

## A Session does not open { #does-not-open }

A Session opens only when its status is `Running`. In the Science Portal, the card under **Active Sessions** shows
the status. `canfar open SESSION_ID` prints the status of a Session that is not ready, and opens nothing.

| Status | Do this |
| --- | --- |
| `Pending` | See [A Session stays `Pending`](#pending). |
| `Running`, and the browser shows an error | Try again in a current browser or in a private window. |
| `Running`, and a notebook kernel does not start | Read the output of JupyterLab with `canfar logs SESSION_ID`. |
| `Running`, and the page was open before | The Session still runs when the browser loses the connection. Open it again. |

If a `Running` Session still does not open, [write to support](#contact) with the error that the browser shows.

## A launch or a Session fails { #failed }

**The Server refuses the launch.** The portal shows the reason. `canfar create` prints
`Failed to create session(s).` and a general hint. To see the reason,
[put `-vv` between `canfar` and `create`](../../client/bug-reports.md#create-fails), and read the line below
`HTTP STATUS CODE`. That output can hold private details.
[Remove them](../../client/bug-reports.md#redact) before you share it.

| Reason of the Server | Do this |
| --- | --- |
| `has reached the maximum of N active sessions` | You have as many interactive Sessions as [the Server allows](../sessions/limits.md#number). [Delete one](../sessions/manage.md#delete) that you no longer need. |
| `image not in a trusted repository` | The Server does not trust the registry of the image. Use an image from `canfar image ls`. |
| `No authentication provided for unknown or private image`. In the portal: `This image requires authentication.` | The image is not in the list of the Server. [Launch it with a registry credential](../containers/registry.md#private). |
| `Not authorized to use the skaha system` | [Ask for access](../get-started.md#get-access) to this Server. |
| `Invalid value for 'ram'`, or `Invalid value for 'cores'` | [Choose a size that the Server offers](../sessions/limits.md#server-limits). |
| `name can only contain alpha-numeric chars and '-'` | Use only letters, digits and hyphens in the name of the Session. |
| No reason, or a timeout | The Server did not answer in time, or your computer did not reach it. The Server may have accepted the Session, so run `canfar ps --all` before you launch again. See [Timeouts](../../client/bug-reports.md#timeouts). |

**The Session ends with the status `Failed`.** A `headless` Session fails when its command ends with an error. The
Server does not run it again. Each Session also fails when it reaches
[the end of its lifetime](../sessions/limits.md#lifetime).

The portal does not list a `Failed` Session, so use the command line:

```bash
canfar ps --all
canfar logs SESSION_ID
canfar events SESSION_ID
```

Read the logs soon. By default, the Server removes a `headless` Session with its logs and events 1 hour after it
ends, and an interactive Session after 1 day. The logs of a Session that reached the end of its lifetime are gone at
once. The next time, [let the command save its output](../sessions/batch.md#keep-log).

| The logs or events show | Do this |
| --- | --- |
| An error of your program, or a missing file | Correct the command or the path, and launch a new Session. |
| `Killed`, or exit code 137 | See [`Killed` or exit code 137](#killed). |
| A command that the image does not have | [Test the image on your computer](../containers/build.md#test) with the same command. |

## A Session disappeared { #disappeared }

| Cause | Do this |
| --- | --- |
| `canfar ps` lists only `Pending` and `Running` Sessions. The portal lists no `headless` and no `Failed` Sessions. | Run `canfar ps --all`. |
| An interactive Session reached the end of its lifetime, by default 4 days after its start. | Launch a new Session. Next time, [renew the Session](../sessions/manage.md#renew) before it ends. |
| A Session that ended left the list, by default after 1 hour for `headless` and after 1 day for the other kinds. A deleted Session leaves it at once. | Nothing. Its logs and events are gone too. |

Your files under `/arc` [stay after a Session ends](../sessions/index.md#what-stays).

## `Killed` or exit code 137 { #killed }

`Killed`, exit code 137, or a notebook kernel that dies usually means that a process used more memory than the
Session may use. The node then ends the process. Files in `/dev/shm` count as memory.

Exit code 137 can have other causes. You deleted the Session, or the Server stopped it, because it reached the end of
its lifetime, wrote [more temporary data than its limit](#scratch-full), did not answer any more, or had to make room
for work with a higher priority.

| Session | Do this |
| --- | --- |
| Notebook or `headless` | Launch a Session with [a fixed amount of memory](../sessions/limits.md#flexible-and-fixed) that fits your data, or work on smaller pieces. |
| An application of a Desktop Session, such as CASA | Start the application again from the **AstroSoftware** menu. Answer `y` when it asks whether you want to specify resources, and enter more memory. |

A kernel that dies loses its variables, but not the files that you saved.
[Measure what a Session has](../sessions/limits.md#measure) and uses before you launch many Sessions. `free -h`
shows the memory of the whole node instead.

## `/scratch` is full or empty { #scratch-full }

`/scratch` is part of [the temporary storage](../sessions/limits.md#temporary-storage) of the Session, on the
local disk of a node. By default the limit is 200 GB, and 10 GB in a Desktop Session.

| What you see | It means | Do this |
| --- | --- | --- |
| `No space left on device` under `/scratch` | The local disk of the node is full. | Delete files that you no longer need, or write large results directly to `/arc`. |
| A `headless` Session has the status `Failed` while it wrote to `/scratch` | The Session wrote more local data than it may. | Copy results to `/arc` as soon as they exist, and write less to `/scratch`. |
| A Session started again with an empty `/scratch` | The Server stopped it for work with a higher priority, or an interactive Session wrote more local data than it may. | The same. |
| You cannot save a file under `/arc/home`, or a Session does not open | Your home directory is full. | [Check your usage and ask for more space](../storage/index.md#quota). |

Measure what you use. `df -h /scratch` shows the disk of the whole node instead.

```bash title="In your Session"
du -sh /scratch
```

<span id="performance-feels-slow"></span>

## Something is slow { #slow }

| What is slow | Do this |
| --- | --- |
| A computation in a Session with flexible resources | Launch a Session with [fixed cores](../sessions/limits.md#flexible-and-fixed). A flexible Session shares cores with others, and numerical libraries start only 1 thread. |
| A program with many threads | [Set the number of threads](../sessions/limits.md#threads). The program counts the cores of the node, not the cores of your Session. |
| A Desktop Session | Close applications that you do not use. Give a heavy application its own resources when you start it from the **AstroSoftware** menu. The Server gives each Desktop the same small size, whatever you request. |
| A notebook that reads the same remote file many times | Copy the file once to `/scratch`, or [use a cache](../../client/data.md#cache). |
| CARTA with a large cube | Launch a CARTA Session with [a fixed amount](../sessions/limits.md#flexible-and-fixed) of memory and cores. |
| A copy with `canfar data` | Many small files copy slowly, because each file is one transfer. [Pack them into one file first](../storage/transfers.md#for-many-small-files). |

[Measure what a Session has](../sessions/limits.md#measure) and uses. `nproc` shows the cores of the whole node
instead.

<span id="cannot-access-files"></span>
<span id="a-data-operation-fails"></span>

## Permission denied { #permission-denied }

| What fails | Do this |
| --- | --- |
| Reading or writing under `/arc/projects/PROJECT` | Ask the project administrator to [add you to the group](../permissions.md#add-members) that owns the directory. Then launch a new Session, because a Session keeps the groups that you had at its launch. |
| `sudo`, `apt`, or `dnf` | You are never root in a Session. See [Add software that an image lacks](../containers/index.md#add-software). |
| `pip install` in a virtual environment of the image | [Make an environment of your own](../sessions/notebook.md#packages) under `/arc`. You cannot write to the one of the image, and pip does not use your home directory instead. |
| A `canfar data` command | Check the path with `canfar data ls -lh arc:/projects/PROJECT`. If the command prints `AuthContextError`, your login for that storage is missing or expired, so run `canfar login cadc`. Then see [Fix "Permission denied"](../permissions.md#denied). |

Do not repeat a command that deletes or moves data while you do not know who owns the path.

## An image is not in the list { #image-not-listed }

The Server lists an image for a kind only under these conditions:

- The image is in a public project of a registry that the Server trusts.
- The image has the label of that kind in the registry. A new push needs
  [the label again](../containers/registry.md#label).
- The tag is the first one that the registry reports for the image.
- The Server has read the registry since then. By default it does so every 30 minutes.

Until the image is in the list, [launch it with a registry credential](../containers/registry.md#private).

<span id="critical-data-issues"></span>

## Files are missing { #missing-files }

| What is gone | It means | Do this |
| --- | --- | --- |
| Files in `/scratch` after a Session ended | The Server [deletes `/scratch` with the Session](../storage/index.md#locations). Nobody can bring these files back. | Copy results to `/arc` before you delete a Session or let it end. |
| Files of one Desktop application in the `/scratch` of another | Each application of a Desktop Session has its own `/scratch`. | Copy results to `/arc` in the terminal of the application that wrote them, before you close it. |
| A package that you installed in an earlier Session | You installed it outside your home directory, and a Session never changes its image. | [Install it into your home directory](../sessions/notebook.md#packages). |
| A file that another tool cannot find | The path or the Storage Identifier differs. A file under `/arc/home/USERNAME` is `arc:/home/USERNAME` on the command line. | Check it with `canfar data info arc:/home/USERNAME/results.fits`. `canfar data stat` and `canfar data ls -lh` take a path in the same way. |
| The results of a `headless` Session | The command failed, or it wrote to a folder that is gone with the Session. | Read `canfar logs SESSION_ID`, and write results under `/arc`. |

<span id="quick-start-for-support"></span>
<span id="gather-information-before-asking-for-help"></span>
<span id="contact-support"></span>
<span id="when-to-reach-out"></span>
<span id="what-to-include"></span>
<span id="expected-response-times"></span>
<span id="escalation"></span>
<span id="before-filing"></span>
<span id="what-maintainers-need"></span>
<span id="screenshots"></span>
<span id="additional-context"></span>
<span id="emergency-contacts"></span>
<span id="system-outages"></span>
<span id="security-incidents"></span>
<span id="contact-canfar-support"></span>

## Write to support { #contact }

Write to [support@canfar.net](mailto:support@canfar.net) about your account, your membership in a project, or an
outage. Write also about an error with your data that does not go away, or a Session that stays `Pending` too
long. You do not need to know which part of the platform is at fault.

Include what you have of this list:

- The Server Name and the Identity Provider (IDP), as `canfar auth show` prints them
- What you did: the command, or the steps in the portal, with the image and the resources
- The Session ID and its status
- The time, with the time zone
- The exact text of the error, and for a storage problem the path with its Storage Identifier, such as
  `arc:/projects/PROJECT/cube.fits`
- The output of `canfar info SESSION_ID` and `canfar events SESSION_ID`, and of `canfar stats` for a Session that
  waits
- The version of the client, from `canfar version`, and for a problem in the browser its name and version

!!! danger "Never send a secret"

    Do not put a password, a token, a certificate, or private data into an email or a public post. Debug output
    can hold such details. [Remove private data](../../client/bug-reports.md#redact) before you share it.

<span id="check-the-documentation-first"></span>
<span id="give-feedback-or-ask-a-question"></span>
<span id="community-support"></span>
<span id="github"></span>
<span id="discord"></span>
<span id="helpful-bug-reports"></span>
<span id="contributing"></span>
<span id="community-and-bug-reports"></span>

For a question that others can read, a bug in the client, or an idea, use
[the public channels](../community/guidelines.md#where-to-post). `canfar feedback` prints the address of the
forms, and it works without a login. Report a security problem in private, as
[the security policy](../../security.md) says.
