---
icon: lucide/warehouse
---

<div id="harbor-container-registry"></div>

# Container Registry

The Container Registry holds the Container Images that a Science Platform Server can launch. Find an image there,
push your own, label it so that the Server lists it, and launch an image that needs a credential.

A Server launches images only from the registries that its operator trusts. By default that is
`images.canfar.net`.

<span id="harbor-registry-overview"></span>
<span id="what-is-harbor"></span>
<span id="canfar-harbor-instance"></span>
<span id="repository-management"></span>
<span id="understanding-repositories"></span>
<span id="repository-naming"></span>
<span id="tagging-strategy"></span>
<span id="semantic-versioning"></span>
<span id="date-based-versioning"></span>
<span id="feature-and-environment-tags"></span>
<span id="managing-image-metadata"></span>
<span id="web-interface-access"></span>
<span id="harbor-web-interface"></span>
<span id="navigation-and-features"></span>
<span id="repository-view"></span>
<span id="image-details"></span>
<span id="basic-image-operations"></span>
<span id="registry-maintenance"></span>
<span id="monitoring-and-analytics"></span>
<span id="usage-statistics"></span>
<span id="audit-logging"></span>
<span id="backup-and-disaster-recovery"></span>
<span id="exportimport-procedures"></span>
<span id="best-practices"></span>
<span id="registry-best-practices"></span>
<span id="registry-organization"></span>
<span id="naming-conventions"></span>
<span id="network-optimization"></span>
<span id="integration-with-canfar-services"></span>
<span id="find-an-image"></span>

## Find an image { #find }

=== "Portal"

    In the [Science Portal](https://www.canfar.net/science-portal/), go to **Launch Session** and choose the **Kind**.
    The menus **Project** and **Image** then hold the images for that kind.

=== "CLI"

    ```bash
    canfar image ls --kind notebook
    ```

    The registry stands in the title of the table, not in the names:

    ```text
               CANFAR Registry Server: images.canfar.net

      IMAGE                  ID             KIND
     ──────────────────────────────────────────────────────────────
      skaha/astroml:latest   3f1c2d4e5a6b    notebook   headless
    ```

=== "Python"

    ```python
    from canfar.images import Images

    with Images() as images:
        print(images.fetch(kind="notebook"))
    ```

    The names come with the registry: `['images.canfar.net/skaha/astroml:latest']`.

The list is the same for every account. It holds the images of public registry projects that have
[a label for a kind](#label), with one tag for each image.

Name an image as `PROJECT/IMAGE:TAG`. The client adds `images.canfar.net` in front, and `:latest` when you give no
tag. For an image of another registry, write the full name, `REGISTRY/PROJECT/IMAGE:TAG`.

Launch a listed image by the tag in the list. A name with another tag, or with a digest, counts as
[an image that needs a credential](#private).

<span id="projects-and-organization"></span>
<span id="project-structure"></span>
<span id="project-types"></span>
<span id="public-projects"></span>
<span id="private-projects"></span>
<span id="project-creation-and-management"></span>
<span id="requesting-new-projects"></span>
<span id="project-membership-management"></span>
<span id="access-control-and-security"></span>
<span id="authentication-methods"></span>
<span id="docker-cli-authentication"></span>
<span id="api-access"></span>
<span id="permission-matrix"></span>
<span id="project-dashboard"></span>
<span id="cli-and-api-usage"></span>
<span id="harbor-cli-operations"></span>
<span id="docker-registry-v2-api"></span>
<span id="automated-workflows"></span>
<span id="cicd-integration"></span>
<span id="automated-scanning-and-deployment"></span>
<span id="automated-retention-policies"></span>
<span id="authentication-integration"></span>
<span id="publish-an-image"></span>

## Push an image { #push }

You need an image that [passes the test on your computer](build.md#test), and a registry project that gives your
account permission to push. If you have no such project, [write to CANFAR support](../support/index.md#contact).

1. Open `https://images.canfar.net/`, the web page of the registry, which runs Harbor. Select
   **LOGIN VIA OIDC PROVIDER**, and log in with your CADC account.
2. Open **User Profile** in the menu at the top right, and copy the **CLI secret**.
3. Log Docker in. Enter your username, and the CLI secret as the password.

    ```bash title="On your computer"
    docker login images.canfar.net
    ```

4. Push the image. Replace `PROJECT`, `IMAGE`, and `TAG` with the name that you built.

    ```bash title="On your computer"
    docker push images.canfar.net/PROJECT/IMAGE:TAG
    ```

The CLI secret is a password. Do not put it into a Dockerfile, an image, a notebook, or the command of a Session.
If the operator of the registry offers a credential that expires soon, prefer it.

A push that succeeds does not mean that every Server can launch the image. Each Server trusts its own registries.

By default, each launch pulls the newest build of its tag. A Session that already runs keeps the old build until the
Server starts it again.

## Label the image after every push { #label }

The Server lists an image for a kind only if the image has the label of that kind in the registry.

1. In the web page of the registry, open your project and the repository of the image.
2. Add a label to the image that you pushed, one for each kind that it supports: `notebook`, `desktop`,
   `desktop-app`, `carta`, `firefly`, `contributed`, or `headless`.
3. Wait until the Server reads the registry again. By default it does so every 30 minutes.
4. Check the list:

    ```bash
    canfar image ls --kind notebook
    ```

If your image is not in the list, check these rules:

- **The label belongs to one digest.** A push with new content makes a new digest, which has no label, even when
  the tag stays the same. Label the image again after every push.
- **A `LABEL` line in the Dockerfile has no effect.** Only a label that you set in the registry counts.
- **The project must be public.** The Server reads the registry without a login, so it never lists an image of a
  private project.
- **One tag for each image.** For an image with several tags, the list holds only the first tag that the registry
  reports.

<span id="launch-a-private-image"></span>

## Launch a private or unlisted image { #private }

The Server launches an image without a credential only if its list holds exactly that name. Each other image of a
trusted registry needs your registry credential:

- An image in a private project
- An image that [the Server does not list](#label), because it has no label or the Server has not read it yet
- Another tag of a listed image, or a name with a digest

A `desktop-app` image cannot start this way. Desktop Sessions start it from their menu, which holds only listed
images.

=== "Portal"

    In the Science Portal, go to **Launch Session** and open the **Advanced** tab. Under **Container Registry**,
    enter the **Project**, the **Image** with its tag, your **Username**, and your **Secret**. Then select
    **Launch**.

=== "CLI"

    ```bash
    canfar registry login images.canfar.net -u USERNAME
    canfar create notebook images.canfar.net/PROJECT/IMAGE:TAG --private
    ```

    The first command asks for your [CLI secret](#push) and saves it. With `--private`, the name of the image must
    start with the registry.

=== "Python"

    ```python
    from canfar.sessions import Session

    with Session() as session:
        ids = session.create(
            name="my-analysis",
            image="images.canfar.net/PROJECT/IMAGE:TAG",
            kind="notebook",
            private=True,
        )
    ```

    Python uses the credential that `canfar registry login` saved, or [the two variables](#credentials).

<span id="common-issues"></span>
<span id="authentication-problems"></span>
<span id="pushpull-failures"></span>
<span id="vulnerability-scan-issues"></span>
<span id="performance-issues"></span>
<span id="slow-pushpull-operations"></span>
<span id="troubleshooting"></span>

The Server [refuses a launch at once](../support/index.md#failed) for an image of a registry that it does not
trust. It does the same for an unlisted image or a wrong name without `--private`. With `--private`, the Server
accepts a wrong name, a removed tag, or a wrong credential. The Session then
[stays `Pending`](../support/index.md#pending), and its events show that the Server cannot pull the image.

## What `canfar registry login` does { #credentials }

`canfar registry login` saves a username and a secret for one registry, and nothing more:

- It does not log Docker in. `docker push` needs [`docker login`](#push).
- It does not check the credential with the registry. A wrong secret shows only when a Session cannot pull its
  image.
- It asks for the secret in a hidden prompt. A script passes it with
  [`--secret-stdin`](../../cli/cli-help.md#canfar-registry-login).

The client keeps one credential for each registry and uses it for every Server. It saves the secret as plain text
in [its configuration file](../../client/configuration.md#file). It sends the credential only with a launch that
has `--private` or `private=True`.

| Command | What it does |
| --- | --- |
| `canfar registry login HOST -u USERNAME` | Saves or replaces the credential for `HOST`. Without `HOST`, it uses `images.canfar.net`. |
| `canfar registry ls` | Lists the registry, the username, and the source of each credential, never the secret. |
| `canfar registry logout HOST` | Removes the saved credential. |

To give the credential without a file, for example in a pipeline, set two environment variables.
`CANFAR_REGISTRY__USERNAME` is your username in the registry, and `CANFAR_REGISTRY__SECRET` is your CLI secret.
They apply to each registry that has no saved credential. The client matches their names without case, and never
writes them to the file. `canfar registry ls` shows them with the source `env`.

Without a saved credential and without both variables, a launch with `--private` fails before it sends a request.
The error starts with `No container registry credential for images.canfar.net`.

<span id="vulnerability-scanning"></span>
<span id="scanning-process"></span>
<span id="vulnerability-reports"></span>
<span id="addressing-vulnerabilities"></span>
<span id="storage-management"></span>
<span id="repository-cleanup"></span>
<span id="performance-optimization"></span>
<span id="registry-performance"></span>
<span id="storage-integration"></span>
<span id="large-image-size"></span>
<span id="image-contents"></span>

## Next steps

- [Keep the image small and reproducible](build.md#keep-the-image-reproducible), with pinned versions and no data.
- [Launch and manage Sessions](../sessions/manage.md#launch) with the image.
