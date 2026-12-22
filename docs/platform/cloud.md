---
icon: lucide/cloud
---

<div id="legacy-cloud-platform-openstack-vms"></div>
<div id="legacy-cloud-workflows"></div>

# Cloud (legacy)

Read this only if you still own a virtual machine (VM) of the older CANFAR Cloud, which runs on OpenStack. The cloud
is not recommended for new work. Use a [Session](sessions/index.md) of the Science Platform instead.

<span id="modern-platform-advantages"></span>
<span id="when-to-use-legacy-platform"></span>
<span id="access-and-authentication"></span>
<span id="key-differences-from-digital-research-alliance-canada-defaults"></span>
<span id="registration-allocation"></span>
<span id="virtual-machine-management"></span>
<span id="creating-and-configuring-vms"></span>
<span id="1-create-a-vm"></span>
<span id="2-import-an-ssh-public-key"></span>
<span id="3-allocate-a-public-ip"></span>
<span id="4-launch-an-instance"></span>
<span id="5-connect-to-the-instance"></span>
<span id="vm-configuration-and-tools"></span>
<span id="pre-built-vm-helpers"></span>
<span id="system-maintenance"></span>
<span id="setting-up-batch-processing"></span>
<span id="1-create-a-vm_1"></span>
<span id="2-import-an-ssh-public-key_1"></span>
<span id="3-allocate-a-public-ip_1"></span>
<span id="4-launch-an-instance_1"></span>
<span id="5-connect-to-the-instance_1"></span>
<span id="install-software"></span>
<span id="test-on-the-vm"></span>
<span id="persist-results-to-vospace"></span>
<span id="snapshot-the-instance"></span>
<span id="automate-as-a-batch-script"></span>
<span id="write-a-submission-file"></span>
<span id="submit-jobs"></span>
<span id="extras-helpful-commands-vm-maintenance"></span>
<span id="option-2-hybrid-approach"></span>
<span id="modern-platform-documentation"></span>
<span id="platform-comparison"></span>

## If you already have a legacy VM

The menu **Services** of the Science Portal has the entry **OpenStack Cloud**, which opens the sign-in page of the
cloud. Keep to these rules while you still use the VM:

- **Follow the operator of the cloud.** The operator defines how you create a VM, the network access, the firewall
  rules, the quotas, and the images.
- **Use the VM only for work that depends on it.** Keep new scripts and data in persistent storage of the platform,
  under `/arc` or in a VOSpace Service.
- **Do not expect the disk of the VM in a Session.** A Session mounts the storage of the platform, not a path of
  your VM.

<span id="migration-to-modern-platform"></span>
<span id="batch-processing-workflow"></span>
<span id="migration-strategies"></span>
<span id="option-1-containerise-your-workflow"></span>
<span id="option-3-gradual-migration"></span>
<span id="migration-resources"></span>
<span id="support-and-migration-assistance"></span>
<span id="moving-a-workflow-to-sessions"></span>

## Move a workflow to Sessions

1. Put the command and the software that it needs in a [Container Image](containers/index.md).
2. Save the inputs and outputs that must stay under
   [`/arc` or in a VOSpace Service](storage/index.md#locations).
3. Explore in a notebook or a desktop Session. Run commands that need no attention in a
   [`headless` Session](sessions/batch.md).
4. Copy remote files to `/scratch` when a program needs a local file. Then copy the results to persistent storage,
   because `/scratch` ends with the Session.

For help with the choice of a workflow, [contact support](support/index.md#contact).
