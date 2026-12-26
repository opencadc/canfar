# Frequently Asked Questions

Short answers about access, login, Sessions, storage, and images on the CANFAR Science Platform, each with a link to the details.

## What is the CANFAR Science Platform?

CANFAR runs interactive and batch Sessions for astronomy, next to your project storage, VOSpace Services, and published Container Images. [How CANFAR Works](<https://www.opencadc.org/canfar/edge/platform/concepts/index.md#parts>) names the parts.

## How do I get access?

You need [a CADC account and the permission to use the platform](<https://www.opencadc.org/canfar/edge/platform/get-started/index.md#get-access>). A Server of SRCNet needs an SKA IAM account instead.

If you have access and a path refuses you, see [Permission denied](<https://www.opencadc.org/canfar/edge/platform/support/index.md#permission-denied>).

## Who can use CANFAR and what does it cost?

CANFAR serves Canadian astronomers and their collaborators. Access is for astronomical research, under the policies of the site and within the storage and compute of your project. It is not a free cloud for general use.

A project that needs more than CANFAR offers can apply for a resource allocation of the Digital Research Alliance of Canada, which has [technical documentation](<https://docs.alliancecan.ca/>). A Server of SRCNet has its own rules and its own support contacts.

## How do I log in and select a Server?

In the browser, log in to the [Science Portal](<https://www.canfar.net/science-portal/>). You need no client there. On the command line, run [`canfar login`](<https://www.opencadc.org/canfar/edge/cli/authentication-contexts/index.md#log-in>), which also selects the Server, and check the result with `canfar auth show`. For an error, see [Login problems](<https://www.opencadc.org/canfar/edge/client/bug-reports/index.md#login-problems>).

## Which kind of Session should I use?

Use `notebook` for Python, `desktop` for programs with windows, `carta` for image cubes, and `firefly` for images and catalogues. Use `contributed` for other web applications, and `headless` for scripts without a window. [Kinds of Session](<https://www.opencadc.org/canfar/edge/platform/sessions/index.md#kinds>) compares them.

[Resources & Limits](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#lifetime>) says how long a Session runs and [how many you can have](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#number>). To launch Sessions from a program, see [the Python examples](<https://www.opencadc.org/canfar/edge/client/examples/index.md#launch>).

## What does `Pending` mean?

The Server accepted the Session, which now waits for free resources, downloads its image, or starts its application. [A Session stays `Pending`](<https://www.opencadc.org/canfar/edge/platform/support/index.md#pending>) says how to find the reason.

For the other symptoms, see [A Session does not open](<https://www.opencadc.org/canfar/edge/platform/support/index.md#does-not-open>) and [Something is slow](<https://www.opencadc.org/canfar/edge/platform/support/index.md#slow>).

## What does `canfar create` print?

`canfar create` prints the ID of each Session that the Server accepted, and does not wait until the Session runs. With `-o json` or `-o yaml` it prints the IDs as a list for a script. When the launch fails, it prints an error and exits with the code 1.

[`canfar create`](<https://www.opencadc.org/canfar/edge/cli/cli-help/index.md#canfar-create>) lists the options, and [Headless Sessions](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md#3-launch-the-script>) explains the command after `--`.

## Where should I put data?

Save what you want to keep under `/arc/home/USERNAME` or `/arc/projects/PROJECT`, or in a VOSpace Service. `/scratch` is fast and temporary, and the Server deletes it with the Session. [Where files live](<https://www.opencadc.org/canfar/edge/platform/storage/index.md#locations>) compares the locations.

To move data, see [Copy Files](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md>). To see how much you use, see [See your quota](<https://www.opencadc.org/canfar/edge/platform/storage/index.md#quota>).

## How do I use storage from Python?

`canfar.storage.identifiers()` returns the names of your storage, and `canfar.storage.filesystem(IDENTIFIER)` opens one of them as a filesystem. There is no `vault://` or `arc://` address, and `local` is the computer that runs Python. [Open a storage](<https://www.opencadc.org/canfar/edge/client/data/index.md#open>) has an example.

## Can I use a GPU or request more resources?

Yes, up to [the limits of your Server](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#server-limits>), which `canfar server ls` shows. Ask for [a GPU](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#gpus>), cores, and memory with `--gpu`, `--cpu`, and `--memory` of `canfar create`, or in the launch form of the portal. A larger [fixed request](<https://www.opencadc.org/canfar/edge/platform/sessions/limits/index.md#flexible-and-fixed>) can wait longer.

## How do I build or publish a Container Image?

[Build the image](<https://www.opencadc.org/canfar/edge/platform/containers/build/index.md>), push it to the Container Registry, and [label it](<https://www.opencadc.org/canfar/edge/platform/containers/registry/index.md#label>). A Server launches an image only from a registry that it trusts, and lists it only with a label for the kind.

To find an image, or to add software without a new image, see [Software & Images](<https://www.opencadc.org/canfar/edge/platform/containers/index.md>).

## How do I get help?

Find your symptom on [Troubleshooting & Support](<https://www.opencadc.org/canfar/edge/platform/support/index.md>). If the checks do not help, write to [support@canfar.net](<mailto:support@canfar.net>) with [the details in the list](<https://www.opencadc.org/canfar/edge/platform/support/index.md#contact>), and without passwords, tokens, certificates, or private data.

For a question that others can read, or an idea, see [Where to post](<https://www.opencadc.org/canfar/edge/platform/community/guidelines/index.md#where-to-post>). [CLI Commands](<https://www.opencadc.org/canfar/edge/cli/cli-help/index.md>) lists each command.
