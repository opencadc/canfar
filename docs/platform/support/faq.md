---
icon: lucide/circle-question-mark
---

# Frequently Asked Questions

Short answers about access, login, Sessions, storage, and images on the CANFAR Science Platform, each with a link
to the details.

## What is the CANFAR Science Platform?

CANFAR runs interactive and batch Sessions for astronomy, next to your project storage, VOSpace Services, and
published Container Images. [Platform concepts](../concepts.md#parts) names the parts.

<span id="authentication-and-access-issues"></span>
<span id="cant-access-files-or-storage"></span>
<span id="permission-denied-errors"></span>

## How do I get access?

You need [a CADC account and the permission to use the platform](../get-started.md#get-access). A Server of SRCNet
needs an SKA IAM account instead.

If you have access and a path refuses you, see [Permission denied](index.md#permission-denied).

<span id="who-can-use-it-and-what-does-it-cost"></span>

## Who can use CANFAR and what does it cost?

CANFAR serves Canadian astronomers and their collaborators. Access is for astronomical research, under the
policies of the site and within the storage and compute of your project. It is not a free cloud for general use.

A project that needs more than CANFAR offers can apply for a resource allocation of the Digital Research Alliance
of Canada, which has [technical documentation](https://docs.alliancecan.ca/). A Server of SRCNet has its own rules
and its own support contacts.

<span id="authentication-options-for-programs"></span>
<span id="how-do-i-authenticate"></span>
<span id="certificate-problems"></span>

## How do I log in and select a Server?

In the browser, log in to the [Science Portal](https://www.canfar.net/science-portal/). You need no client there.
On the command line, run [`canfar login`](../../cli/authentication-contexts.md#log-in), which also selects the
Server, and check the result with `canfar auth show`. For an error, see
[Login problems](../../client/bug-reports.md#login-problems).

<span id="what-session-types-are-available-and-when-should-i-use-them"></span>
<span id="how-long-can-sessions-run"></span>
<span id="can-i-automate-session-management-with-the-python-client"></span>
<span id="can-i-run-multiple-sessions-at-once"></span>
<span id="sessions-wont-start-or-take-too-long-to-launch"></span>
<span id="which-session-kind-should-i-use"></span>

## Which kind of Session should I use?

Use `notebook` for Python, `desktop` for programs with windows, `carta` for image cubes, and `firefly` for images
and catalogues. Use `contributed` for other web applications, and `headless` for scripts without a window.
[Kinds of Session](../sessions/index.md#kinds) compares them.

[Resources & Limits](../sessions/limits.md#lifetime) says how long a Session runs and
[how many you can have](../sessions/limits.md#number). To launch Sessions from a program, see
[the Python examples](../../client/examples.md#launch).

<span id="troubleshooting-slow-or-failing-sessions"></span>
<span id="why-is-my-session-stuck-in-pending"></span>
<span id="i-cant-connect-to-my-session-url"></span>
<span id="troubleshooting"></span>
<span id="performance-is-slow-or-variable"></span>

## What does `Pending` mean?

The Server accepted the Session, which now waits for free resources, downloads its image, or starts its
application. [A Session stays `Pending`](index.md#pending) says how to find the reason.

For the other symptoms, see [A Session does not open](index.md#does-not-open) and
[Something is slow](index.md#slow).

## What does `canfar create` print?

`canfar create` prints the ID of each Session that the Server accepted, and does not wait until the Session runs.
With `-o json` or `-o yaml` it prints the IDs as a list for a script. When the launch fails, it prints an error
and exits with the code 1.

[`canfar create`](../../cli/cli-help.md#canfar-create) lists the options, and
[Headless Sessions](../sessions/batch.md#3-launch-the-script) explains the command after `--`.

<span id="how-much-storage-do-i-get-and-where-should-i-put-data"></span>
<span id="how-do-i-transfer-large-datasets"></span>
<span id="how-do-i-check-platform-status-and-quotas-from-the-cli"></span>

## Where should I put data?

Save what you want to keep under `/arc/home/USERNAME` or `/arc/projects/PROJECT`, or in a VOSpace Service.
`/scratch` is fast and temporary, and the Server deletes it with the Session.
[Where files live](../storage/index.md#locations) compares the locations.

To move data, see [Copy Files](../storage/transfers.md). To see how much you use, see
[See your quota](../storage/index.md#quota).

## How do I use storage from Python?

`canfar.storage.identifiers()` returns the names of your storage, and `canfar.storage.filesystem(IDENTIFIER)`
opens one of them as a filesystem. There is no `vault://` or `arc://` address, and `local` is the computer that
runs Python. [Open a storage](../../client/data.md#open) has an example.

<span id="can-i-run-gpuaccelerated-workloads"></span>
<span id="session-resources"></span>
<span id="why-is-my-session-performance-variable"></span>
<span id="community-resources"></span>

## Can I use a GPU or request more resources?

Yes, up to [the limits of your Server](../sessions/limits.md#server-limits), which `canfar server ls` shows. Ask
for [a GPU](../sessions/limits.md#gpus), cores, and memory with `--gpu`, `--cpu`, and `--memory` of `canfar create`,
or in the launch form of the portal. A larger [fixed request](../sessions/limits.md#flexible-and-fixed) can wait
longer.

<span id="what-softwarecontainers-are-available"></span>
<span id="can-i-install-additional-software"></span>

## How do I build or publish a Container Image?

[Build the image](../containers/build.md), push it to the Container Registry, and
[label it](../containers/registry.md#label). A Server launches an image only from a registry that it trusts, and
lists it only with a label for the kind.

To find an image, or to add software without a new image, see [Software & Images](../containers/index.md).

<span id="platform"></span>
<span id="collaboration-and-sharing"></span>
<span id="getting-help-and-community"></span>
<span id="client"></span>
<span id="how-do-i-call-the-rest-api-directly"></span>
<span id="cli"></span>
<span id="where-can-i-find-more-cli-help"></span>
<span id="common-platform-issues"></span>
<span id="browser-or-interface-problems"></span>
<span id="getting-help"></span>
<span id="when-to-use-each-support-channel"></span>
<span id="use-discord-for"></span>
<span id="use-github-issues-for"></span>
<span id="email-support-for"></span>
<span id="before-contacting-support"></span>
<span id="what-to-include-in-support-requests"></span>
<span id="response-time-expectations"></span>

## How do I get help?

Find your symptom on [Troubleshooting & Support](index.md). If the checks do not help, write to
[support@canfar.net](mailto:support@canfar.net) with [the details in the list](index.md#contact), and without
passwords, tokens, certificates, or private data.

For a question that others can read, or an idea, see [Where to post](../community/guidelines.md#where-to-post).
[CLI Commands](../../cli/cli-help.md) lists each command.
