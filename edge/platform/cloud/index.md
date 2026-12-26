# Cloud (Legacy)

Read this only if you still own a virtual machine (VM) of the older CANFAR Cloud, which runs on OpenStack. The cloud is not recommended for new work. Use a [Session](<https://www.opencadc.org/canfar/edge/platform/sessions/index.md>) of the Science Platform instead.

## If you already have a legacy VM

The menu **Services** of the Science Portal has the entry **OpenStack Cloud**, which opens the sign-in page of the cloud. Keep to these rules while you still use the VM:

- **Follow the operator of the cloud.** The operator defines how you create a VM, the network access, the firewall rules, the quotas, and the images.
- **Use the VM only for work that depends on it.** Keep new scripts and data in persistent storage of the platform, under `/arc` or in a VOSpace Service.
- **Do not expect the disk of the VM in a Session.** A Session mounts the storage of the platform, not a path of your VM.

## Move a workflow to Sessions

1. Put the command and the software that it needs in a [Container Image](<https://www.opencadc.org/canfar/edge/platform/containers/index.md>).
2. Save the inputs and outputs that must stay under [`/arc` or in a VOSpace Service](<https://www.opencadc.org/canfar/edge/platform/storage/index.md#locations>).
3. Explore in a notebook or a desktop Session. Run commands that need no attention in a [`headless` Session](<https://www.opencadc.org/canfar/edge/platform/sessions/batch/index.md>).
4. [Work in `/scratch`](<https://www.opencadc.org/canfar/edge/platform/storage/transfers/index.md#scratch>) when a program needs a local file, and copy the results to `/arc`.

For help with the choice of a workflow, [contact support](<https://www.opencadc.org/canfar/edge/platform/support/index.md#contact>).
