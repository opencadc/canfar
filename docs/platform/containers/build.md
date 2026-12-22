---
icon: lucide/hammer
---

<div id="building-custom-containers"></div>
<div id="container-development-process"></div>

# Build a Container Image

Build your own Container Image when no listed image has the software that you need. An image works on the
platform only if it meets the requirements of the kind of Session that runs it.

<span id="when-to-build-custom-containers"></span>
<span id="scenarios-requiring-custom-containers"></span>
<span id="alternatives-to-consider-first"></span>
<span id="development-environment-setup"></span>
<span id="local-development-prerequisites"></span>
<span id="development-workflow-setup"></span>
<span id="before-you-build"></span>

!!! note "Before you start"

    - Check that you need an image. [A package in your home directory, or Alliance software](index.md#add-software),
      is less work.
    - Decide which [kind of Session](../sessions/index.md#kinds) runs the image. A program with windows needs the
      kind `desktop-app`, not `desktop`.
    - Install Docker on your computer.
    - Get a project in the Container Registry that you can [push to](registry.md#push).

## What the Server requires { #requirements }

A Science Platform Server applies these rules to every kind:

- **You are the user, never root.** The application runs with your user ID and your groups. It has no Linux
  capabilities and cannot gain privileges, so `sudo` fails. A `USER` line in the Dockerfile has no effect. Install
  software where every user can read and run it, not under `/root`.
- **Your files live outside the image.** `HOME` is your home directory on the platform, `/arc/home/USERNAME`. The
  application can write there, to `/scratch`, and to `/tmp`. Files that the Dockerfile puts into a home directory are
  not in `HOME` at run time.
- **The image has `/bin/sh` and `cp`.** The Server runs both from your image before the Session starts, to add the
  users and groups of the platform to `/etc/passwd` and `/etc/group`.

Each kind adds its own requirements:

| Kind | The Server runs | Port | The image must have |
| --- | --- | --- | --- |
| `notebook` | Its own script, which runs `jupyter lab`. The `ENTRYPOINT` of the image has no effect. | 8888 | `bash`, and `jupyter lab` on the `PATH` |
| `headless` | Your command, which replaces the `ENTRYPOINT`. Without a command, the `ENTRYPOINT` and `CMD` of the image. | None | The command and what it needs |
| `contributed` | The `ENTRYPOINT` of the image | 5000 | A web application that answers at the path `/`. See [Contributed applications](../sessions/contributed.md). |
| `carta` | The `ENTRYPOINT` of the image | 6901 | CARTA, served under the path in the variable `SKAHA_SESSION_URL_PATH` |
| `firefly` | The `ENTRYPOINT` of the image | 8080 | Firefly, served under the path in the variable `baseURL`, which is `/session/firefly/SESSION_ID/` |
| `desktop-app` | Its own script, which opens an `xterm` window in the Desktop Session | None | `bash`, `xterm`, and an X11 application |
| `desktop` | Its own script, which builds the **AstroSoftware** menu and then runs `/dockerstartup/vnc_startup.sh` | 6901 | `bash`, `curl`, `jq`, a directory `/etc/xdg/menus/applications-merged` that every user can write to, and that script, which serves the desktop to the browser |

For `desktop-app`, the script of the Server first runs `/skaha/init.sh`, if the image has it. Then it runs
`/skaha/startup.sh` with the command for the `xterm` window as its one argument. Without `/skaha/startup.sh`, it
opens the `xterm` window directly.

A Desktop Session builds its **AstroSoftware** menu when it starts, from the listed `desktop-app` images. Your image
appears in each Desktop Session that starts after the Server lists the image.

The Server also sets [thread variables](../sessions/limits.md#threads) such as `OMP_NUM_THREADS`, which differ by
kind.

<span id="starting-from-canfar-base-images"></span>
<span id="basic-dockerfile-patterns"></span>
<span id="package-installation-failures"></span>
<span id="notebook-container-extension"></span>
<span id="desktop-app-container"></span>
<span id="advanced-container-features"></span>
<span id="gpu-enabled-containers"></span>
<span id="testing-desktop-app-containers"></span>
<span id="build-arguments-for-flexibility"></span>
<span id="minimal-dockerfile"></span>

## Write the Dockerfile { #dockerfile }

This Dockerfile makes an image for the kinds `notebook` and `headless`.

```dockerfile title="Dockerfile"
FROM python:3.13-slim

RUN python -m pip install --no-cache-dir \
    jupyterlab==4.4.3 \
    astropy==8.0.1 \
    numpy==2.5.5
```

The base image has `bash`, `/bin/sh`, and `cp`, and `pip` puts `jupyter` on the `PATH` of every user. The image
needs no `ENTRYPOINT` line and no `USER` line, because the Server starts JupyterLab itself, as you.

Choose a base image that fits your software and its processor architecture. For CASA, GPU libraries, and other
system packages, follow the installation and licence instructions of the software. If the build cannot install a
package, check the package name, the architecture of the base image, and those instructions.

<span id="version-management-and-tagging"></span>
<span id="multi-stage-builds-for-complex-software"></span>
<span id="building-and-optimization"></span>
<span id="efficient-docker-practices"></span>
<span id="layer-optimization"></span>
<span id="size-minimization"></span>
<span id="performance-optimization"></span>
<span id="parallel-builds"></span>
<span id="container-size-issues"></span>

### Keep the image reproducible

- Keep the Dockerfile and the files that it copies in a repository under version control, so that another
  researcher can rebuild the image.
- Pin the versions of the packages that matter, as in the example. Rebuild the image when a security fix arrives.
- Keep one installation in each `RUN` line, and remove the package cache in the same line. A small image starts
  sooner.
- List `.git`, data, local environments, and test output in a `.dockerignore` file.
- Give each image one tag with a version, such as `1.0.0`, and keep `latest` for development. Record the digest of
  the image that produced a result, and [launch by the tag](registry.md#find).

<span id="storage-and-runtime-behavior"></span>

!!! danger "Keep secrets and data out of the image"

    Everyone who can pull the image can read each file in it. Never copy a certificate, a token, a private key, a
    password, or research data into an image. On CANFAR, the Server puts your proxy certificate into
    `.ssl/cadcproxy.pem` in your home directory at each launch. Read data from
    [the storage of the platform](../storage/index.md#locations).

<span id="testing-and-debugging"></span>
<span id="local-testing-strategy"></span>
<span id="testing-notebook-containers"></span>
<span id="automated-testing-framework"></span>
<span id="debugging-common-issues"></span>
<span id="test-locally"></span>

## Test the image on your computer { #test }

A build that succeeds does not show that the image works in a Session. Run it the way the Server runs it.

1. Build the image under the name that it gets in the registry. Replace `PROJECT`, `IMAGE`, and `TAG` with your
   registry project, a name, and a version.

    ```bash title="On your computer"
    docker build --platform linux/amd64 -t images.canfar.net/PROJECT/IMAGE:TAG .
    ```

    CANFAR builds its own images for `linux/amd64`. The option `--platform` matters on a computer with another
    architecture, such as a Mac with Apple silicon.

2. Check that the image has `/bin/sh` and `cp`. The command prints nothing when both work.

    ```bash title="On your computer"
    docker run --rm --entrypoint /bin/sh images.canfar.net/PROJECT/IMAGE:TAG \
      -c "cp /etc/passwd /tmp/passwd"
    ```

3. Run the application as a user that is not root. For a `notebook` image, this command prints the version of
   JupyterLab:

    ```bash title="On your computer"
    docker run --rm --user 12345:12345 --cap-drop ALL \
      --security-opt no-new-privileges --env HOME=/tmp \
      --entrypoint jupyter images.canfar.net/PROJECT/IMAGE:TAG lab --version
    ```

The options of step 3 copy what the Server does:

| Option | What it copies |
| --- | --- |
| `--user 12345:12345` | A user ID that is not root and that the image does not know |
| `--cap-drop ALL` | No Linux capabilities |
| `--security-opt no-new-privileges` | No way to gain privileges |
| `--env HOME=/tmp` | A home directory outside the image |
| `--entrypoint` | A command that replaces the `ENTRYPOINT` of the image |

Change step 3 for the other kinds:

- **`headless`.** Put the program after `--entrypoint` and its arguments after the name of the image. Use the exact
  command that you pass after `--` to `canfar create`. Put a command that needs quotes into a
  [script file](../sessions/batch.md#put-several-steps-into-a-script-file).
- **`contributed`.** Remove `--entrypoint jupyter` and `lab --version`. Add `--publish 5000:5000`, and open
  `http://localhost:5000/` in your browser.
- **`desktop-app`.** Check that `xterm` and your program are on the `PATH`. The windows need a Desktop Session.

Your storage and your groups exist only on the platform. After the push, launch one Session with a small input
before you launch many.

<span id="publishing-to-harbor-registry"></span>
<span id="registry-authentication"></span>
<span id="pushing-images"></span>
<span id="publish-and-launch"></span>
<span id="troubleshooting"></span>
<span id="related-guides"></span>

## Next steps

- [Push the image and label it](registry.md#push), so that the Server can launch it.
- [Launch a new image before the Server lists it](registry.md#private), with a registry credential.
- [Find out why a Session of your image fails](../support/index.md#failed).
