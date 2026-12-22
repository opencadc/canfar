---
icon: lucide/lightbulb
---

<div id="canfar-platform-concepts"></div>
<div id="canfar-science-platform-overview"></div>
<div id="platform-design-philosophy"></div>
<div id="platform-architecture"></div>
<div id="key-architectural-principles"></div>
<div id="platform-integration"></div>
<div id="understanding-platform-connections"></div>
<div id="platform-concepts"></div>

# How CANFAR works

CANFAR keeps three things apart: the Session that computes, the Container Image that holds the software, and the
storage that holds your files. Each has its own lifetime. Files and packages get lost when you expect one of them to
behave like another.

```mermaid
flowchart LR
    you["You<br>browser or client"]
    image["Container Image<br>the software<br>does not change"]
    session["Session<br>cores, memory, /scratch<br>ends after days"]
    storage["Storage<br>/arc/home, /arc/projects<br>stays"]
    you -->|launch and open| session
    image -->|starts| session
    session <-->|reads and writes| storage
    you -->|copy and share| storage
```

## Three things with three lifetimes

The price of the separation is that a Session forgets. What you leave in `/scratch`, in memory, or in the software
of a running Session is gone [when the Session ends](sessions/index.md#what-stays).

The benefit is that you can throw a Session away. Delete it and launch a larger one, another kind, or a hundred
copies. Each of them finds the same files and the same software.

<span id="scientific-workflow"></span>
<span id="storage-integration-automation"></span>
<span id="browser-based-access-automation"></span>
<span id="web-based-computing"></span>
<span id="key-api-services"></span>
<span id="automation-examples"></span>
A piece of work therefore has the same shape every time. You log in, launch a Session from an image, read your
data, compute, save the results under `/arc`, and delete the Session.

<span id="sessions"></span>
<span id="session-fundamentals"></span>
<span id="session-types-interfaces"></span>

## A Session is temporary compute

A Session is a computing environment that a Science Platform Server runs for one user. It starts from one Container
Image and has one [Session Kind](sessions/index.md#kinds). The interactive kinds open an application in your
browser, and the kind `headless` runs one command and ends.

Every Session has an end. The Server ends it after its [lifetime](sessions/limits.md#lifetime), unless you
[renew it](sessions/manage.md#renew) before that. Closing the browser tab does not end a Session.

<span id="resource-allocation-modes"></span>
<span id="core-benefits"></span>
<span id="sessions-computing-resources"></span>
<span id="resource-selection-guidelines"></span>
<span id="programmatic-platform-access"></span>
You ask for cores and for memory separately, each as a
[flexible share or a fixed amount](sessions/limits.md#flexible-and-fixed).

<span id="container-images"></span>
<span id="container-environments"></span>
<span id="container-fundamentals"></span>
<span id="traditional-vs-container-workflows"></span>
<span id="popular-canfar-containers"></span>
<span id="container-lifecycle-performance"></span>
<span id="container-registry-management"></span>

## An image is the software

A Container Image is a packaged software environment: an operating system, the astronomy packages, and their
versions. The image decides which programs a Session has, and the Session cannot change it.

A package that you install in a running Session is gone with the Session. Software that you
[install below your home directory](containers/index.md#add-software) is the exception, because the home directory
is storage.

Images belong to a Server, so a tag from an example need not exist on yours.
[Choose an image](containers/index.md#choose) from the list of your Server.

<span id="storage"></span>
<span id="storage-systems-data-management"></span>
<span id="data-persistence-fundamentals"></span>
<span id="arc-storage-arc-active-research-storage"></span>
<span id="vault-vospace-vosuserproject-long-term-object-storage"></span>
<span id="scratch-storage-scratch-high-performance-temporary"></span>
<span id="storage-strategy-best-practices"></span>
<span id="storage-quotas-management"></span>

## Storage outlives the Session

Every Session mounts the same [persistent directories](storage/index.md#locations): `/arc/home/USERNAME` for your
own files, and `/arc/projects/PROJECT` for the shared files of a project. Each Session also has its own `/scratch`,
a fast working space that the Server deletes with the Session.

You also reach `/arc` from outside a Session, because it is a VOSpace Service, a storage service with a network
interface. Use Storage Management in the browser, or `canfar data` and `canfar.storage` from your computer. Both
client interfaces are in beta. A Server can have several VOSpace Services. Each has a short name, its
[Storage Identifier](storage/index.md#identifiers), such as `arc` or `vault`.

## What happens when you launch a Session

The Session service checks a launch in a fixed order, and the first check that fails ends the launch. The service
checks your login and your access to the Server, the image, the cores and memory, and the name. Then it checks the
number of interactive Sessions that you already have, and the GPUs. Last, it asks for a registry credential if the
image is not in its list.

When all checks pass, the service puts the Session in a queue and returns its ID at once. An ID therefore means
accepted, not running. No status tells you the place of a [`Pending`](sessions/index.md#states) Session in the
queue, but its [events](sessions/manage.md#events) name what it waits for. By default,
[interactive Sessions go before `headless` ones](sessions/limits.md#scheduling).

The Server knows the address of an interactive Session from the start. The portal and the client offer it only when
the Session is `Running`.

The programs of a Session run with your user ID and with the groups that you had when you launched it. A `headless`
command can therefore read and write exactly what you can. A group that you joined later
[needs a new Session](permissions.md#denied).

<span id="authentication-and-server-selection"></span>

## Logins and Servers

CANFAR is one Science Platform Server among several, and an account with one Identity Provider (IDP) gives you
nothing on a Server of another. The client knows the Server `canfar` from the start. It finds others, such as the
Servers of the SKA Regional Centre Network (SRCNet), when you [log in](../cli/authentication-contexts.md#log-in).

If you [select another Server](../cli/authentication-contexts.md#select-a-server), new Sessions go there and
`canfar ps` lists the Sessions there. A Session that exists does not move or end.

Storage keeps its own login. `arc` and `vault` need a login of the Canadian Astronomy Data Centre (CADC), also when
you compute on a Server of SRCNet.

<span id="platform-components"></span>
<span id="system-components"></span>
<span id="architecture-components"></span>

## The parts behind the portal { #parts }

A Science Platform Server is several services that work together. You rarely call them directly, but most error
messages make sense once you know which service answered.

| Part | What it does for you |
| --- | --- |
| Science Portal | The web page to launch and manage interactive Sessions. It does not show `headless` Sessions. |
| Session service | Accepts a launch from the portal or the client, checks it, and starts the Session. Its open-source name is Skaha. |
| Container Registry | Stores the Container Images, and the labels that list them by Session Kind. |
| Service registry | Lets the client find a Server and its VOSpace Services from an identifier of the International Virtual Observatory Alliance (IVOA). |
| Group management | Holds users, groups, and members. A Server asks it, or a separate permissions service, whether you may use the Server. |
| User and group mapping | Gives your account the numeric user and group IDs that your Sessions run with. |
| Persistent storage | The home and project directories that Sessions mount. It is also a VOSpace Service. |
| Object storage | A VOSpace Service for long-term and shared data, which you reach with `canfar data`. |
| Storage Management | The web page for files and their permissions. |
| Data Publication | Gives a data set a landing page and a [Digital Object Identifier (DOI)](doi.md). |

The menu **Services** of the Science Portal opens Storage Management, Group Management, and Data Publication.

The open-source platform calls its persistent storage Cavern and mounts it at `/cavern` by default. The CADC runs
the same service as ARC, mounted at `/arc`, beside the object storage Vault. These pages use the names of the CADC.
On another Server, the help of `canfar data ls` lists your Storage Identifiers. No command reports the mount paths,
so list `/` in a Session to see them.

## Glossary { #glossary }

These pages use one name for each thing.

[Session](sessions/index.md)
:   A computing environment that a Server runs for one user, from one Container Image.

[Session Kind](sessions/index.md#kinds)
:   What a Session runs: `notebook`, `desktop`, `carta`, `firefly`, `contributed`, or `headless`.

[Flexible and fixed](sessions/limits.md#flexible-and-fixed)
:   The two ways to ask for cores and memory: a share that the Server decides, or an amount that you name.

[Replica](sessions/batch.md#replicas)
:   One of several numbered copies of a `headless` Session.

[Container Image](containers/index.md#choose)
:   The packaged software that a Session starts from, named `PROJECT/IMAGE:TAG`.

[Container Registry](containers/registry.md)
:   The service that stores Container Images.

[Science Platform Server](../cli/authentication-contexts.md#select-a-server)
:   One installation of the platform, which runs Sessions. After the first mention, a page calls it the Server.

Server Name
:   The short name by which the client knows a Server, such as `canfar`.

[Identity Provider (IDP)](../cli/authentication-contexts.md#log-in)
:   The organization that confirms who you are: `cadc` or `srcnet`.

[Authentication Record](../cli/authentication-contexts.md#records)
:   A login that the client saved on your computer.

[`/arc` and `/scratch`](storage/index.md#locations)
:   The persistent and the temporary directory of a Session.

[VOSpace Service](storage/vospace.md)
:   A storage service that you reach over the network with the VOSpace standard of the IVOA.

[Storage Identifier](storage/index.md#identifiers)
:   The name of a storage location in a command: `arc`, `vault`, `local`, or one of your own.

[Group](permissions.md)
:   A list of accounts that share access to directories.

Science Portal
:   The web page where you [launch](sessions/manage.md#launch) and manage interactive Sessions.

Storage Management
:   The web page where you see, [upload, download](storage/transfers.md#browser), and share files.

[Client](../client/home.md)
:   The Python package `canfar` with its command line.

Operator
:   The people who run a Server. They [grant access](get-started.md#get-access) to it and set its limits.

Project administrator
:   A person who manages the group of a project and [decides who is a member](permissions.md#add-members).

<span id="related-concepts"></span>
<span id="recommended-learning-path"></span>
<span id="advanced-platform-usage"></span>

## Next steps

- [Get started](get-started.md): launch a notebook, save a result, and delete the Session in the browser.
- [Sessions](sessions/index.md): choose a kind, and learn the states of a Session.
- [Storage and data](storage/index.md): decide where each file belongs.
