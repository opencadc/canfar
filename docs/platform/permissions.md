---
icon: lucide/lock-keyhole
---

<div id="user-management-permissions"></div>
<div id="api-integration-examples"></div>
<div id="accounts-groups-and-permissions"></div>

# Groups and permissions

A group lets the accounts of a project share a directory. Create the group, add your colleagues, and give the group
read or write access to the directory.

Your account with the Canadian Astronomy Data Centre (CADC) says who you are. What you can open depends on the
access that the owner of a directory gave to you or to your groups.

<span id="group-management-collaboration"></span>
<span id="group-based-resource-sharing"></span>
<span id="group-administration-interface"></span>
<span id="creating-research-groups"></span>
<span id="group-resource-access"></span>
<span id="project-organization"></span>
<span id="enterprise-integration"></span>
<span id="create-a-project-group"></span>

## Create a group { #create-a-group }

!!! note "Before you start"

    You need a CADC account. If your project already has a group, ask one of its administrators to add you
    instead.

1. Sign in to [Group Management](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/groups/). The menu **Services** of
   the Science Portal also opens it.
2. Select **New Group**.
3. Enter a **Name** that your project recognizes, and a **Description**. The name cannot have a space, a slash, a
   backslash, or a percent sign.
4. Select **Create**. The new group appears in the list, and you are its owner.

A new group allocates no storage, sets no quota, and creates no project in the Container Registry. To get shared
storage for your project, [contact support](support/index.md#contact) and give the name of the group.

<span id="group-role-hierarchy"></span>
<span id="multi-institutional-collaboration"></span>
<span id="multi-institutional-collaboration_1"></span>
<span id="add-members-and-administrators"></span>

## Add members and administrators { #add-members }

The owner and the administrators of a group can change who belongs to it.

1. Find the group in the list of Group Management, and select **Edit** in the column **Members**.
2. Type at least two characters of the username or the name of your colleague. Pick the account from the
   suggestions.
3. Select **Add member**. Group Management saves the member at once. Without a pick from the suggestions, the button
   does nothing.
4. To let a colleague manage the group too, select **Edit** in the column **Administrators**. Add the account in the
   same way with **Add administrator**.
5. Open the dialog again, and check that the list has the accounts that you intended.

The suggestions also have entries such as "All members of GROUP", which add another group as a whole. To take a
person out, select the remove icon beside the name.

A group has three roles.

| Role | What the person can do |
| --- | --- |
| Owner | Change members, administrators, and the description, and delete the group. |
| Administrator | Change members, administrators, and the description. |
| Member | Open what the group has access to. |

An administrator who needs the files of the group must also be a member. The administrator role does not let a
person allocate resources of the platform or change data that somebody else owns.

The Server reads your groups once, when you launch a Session. A colleague whom you add must launch a new Session to
work with the files of the group.

<span id="canfar-permission-architecture"></span>
<span id="permission-model-benefits"></span>
<span id="advanced-permission-management"></span>
<span id="access-control-lists-acls"></span>
<span id="acl-fundamentals"></span>
<span id="traditional-posix-vs-acl-permissions"></span>
<span id="acl-vs-posix-comparison"></span>
<span id="setting-and-managing-acls"></span>
<span id="grant-the-group-access-to-data"></span>

## Give the group access to a directory { #give-access }

Membership alone opens no directory. The owner of the directory, or a person who may change its permissions, gives
the group access in a separate step.

1. Open [Storage Management](https://www.canfar.net/storage/arc/list) and go to the folder that contains the
   directory.
2. In the row of the directory, select the pencil icon in the column **Read/Write** or **Read**. The icon appears
   only on items that you may change.
3. Enter the group, and pick it from the suggestions. In **Read Group**, its members can read the directory but not
   change it. In **Write Group**, they can read and change it.
4. To change everything inside the directory too, select **Recursive**.

    !!! warning "**Recursive** replaces the settings of everything inside"

        Every file and subdirectory gets the values of this dialog, even where it had another group. An empty field
        removes the group. Items that you may not change stay as they are.

5. Select **Save**.

Storage Management answers "Permissions successfully modified". With **Recursive**, it answers "Recursive permissions
job submitted", and the contents change in the background.

Colleagues who should read your data but not change it must not be members of the group in **Write Group**.

Without **Recursive**, the files and subdirectories that already exist keep their permissions. A file that somebody
adds later can also lack the access that you gave to the directory. Check the ones that you intend to share. Then ask
a member to sign in with their own account and to open a sample file. For write access, ask them to create and remove
a small test file.

If the row has no pencil icon, ask the owner of the directory or
[CANFAR support](support/index.md#contact). Use the path that you received with your allocation. It need not match
the name of the group.

From a terminal, [`vchmod`](storage/vospace.md#vchmod) changes the same permissions on a VOSpace Service.

### Make data public

A project directory on ARC, the storage under `/arc`, is private to its group unless someone changes that. To
release data to everyone, place it on Vault and make it readable for all. Select **Public?** in the same dialog, or
run [`vchmod o+r`](storage/vospace.md#vchmod). Files that already exist in the directory stay private, unless you
also select **Recursive** or add `-R` to `vchmod`.

Each directory above it must be public too, or people without an account cannot reach it. A public directory shows the
names of everything in it. Then share the address of its page in Storage Management, such as
`https://www.canfar.net/storage/vault/list/USERNAME/DIRECTORY`.

For a release that people can cite, [publish the data with a DOI](doi.md).

<span id="viewing-acl-permissions"></span>
<span id="check-access-from-the-command-line"></span>

## Check access { #check }

In Storage Management, the columns **Read/Write** and **Read** show the groups of each file and directory.

From your computer, list a directory and read one byte of a file, where `arc` is the
[Storage Identifier](storage/index.md#identifiers) of ARC. `canfar data` is in beta.

```bash title="On your computer"
canfar data ls -lh arc:/projects/PROJECT
canfar data head -c 1 arc:/projects/PROJECT/catalog.csv
```

`head` fails if you may not read the file. `ls` does not fail. If you may not read the directory, it looks empty.

In a Session, ask the file system what it sees:

```bash title="In your Session"
id
ls -ld /arc/projects/PROJECT
namei -l /arc/projects/PROJECT/results/catalog.csv
```

`id` lists the groups that this Session started with. `namei -l` shows the owner, the group, and the mode of every
directory on the way to a file. You see the one that blocks you. A small image may not have `namei`.

Every program in a Session runs with your user ID and your groups, including the command of a `headless` Session. A batch
run can therefore read and write exactly what you can.

Do not put credentials in a path, a notebook, an image, or the command of a Session. Use your saved login, or pass a
credential to the client when it runs, as [Credentials](../client/client.md#credentials) describes.

<span id="common-issues-troubleshooting"></span>
<span id="when-access-is-denied"></span>

## Fix "Permission denied" { #denied }

A request passes six separate checks, and a refusal at any of them looks like "access denied". Go down the list
until one fails.

1. **Login.** Your credential must be valid for the Identity Provider (IDP) of the Server. For `canfar data`, that
   is the Server that owns the storage, so `arc` and `vault` need a CADC login, even when another Server is active.
   [Log in again](../cli/authentication-contexts.md#log-in).
2. **Access to the Server.** Your account must [have access](get-started.md#get-access) to this Science Platform
   Server. The operator grants it once, through an access group or a permissions service.
3. **Group membership.** You must belong to the group of the project. Ask the project administrator. If you joined
   after your Session started, launch a new Session.
4. **Allocation.** The project must have storage, and the path must lie inside it. Ask the project administrator
   for the path.
5. **File permissions.** The directory must give your group read or write access. Find the directory that blocks
   you with [the checks above](#check), and ask its owner to [give access](#give-access).
6. **Registry role.** For a [private image](containers/registry.md#private), your account in the Container Registry
   needs the right to pull it.

For `canfar data`, checks 1, 3, 4, and 5 matter. Check 6 is only for images.

If no check explains the refusal, ask the project administrator to confirm your membership and the owner of the
path. If both are right, [contact support](support/index.md#contact). Include the Storage Identifier and the command
with its path or image. Leave out credentials.

Do not repeat an operation that deletes or overwrites while the owner or the path is uncertain.

<span id="authentication-authorisation-layers"></span>
<span id="api-authentication-programmatic-access"></span>
<span id="authentication-framework"></span>
<span id="authentication-methods"></span>
<span id="registry-overview"></span>
<span id="container-registry-access-harbor"></span>
<span id="harbor-permission-levels"></span>
<span id="harbor-access-management"></span>
<span id="working-with-harbor"></span>

## Access that a group does not give

Three kinds of access have their own rules:

- <span id="identity-and-server-access"></span>**Servers.** An account with one IDP gives you nothing on a Server
  of another. If `canfar server ls` does not list a Server, another IDP is active, or the Server did not answer when
  you logged in. A Server in the list is no proof that your account may use it. To test your access,
  [select the Server](../cli/authentication-contexts.md#select-a-server) and run `canfar ps`.
- <span id="container-images"></span>**Images.** The project in the
  [Container Registry](containers/registry.md) decides who sees an image and who may push one.
- <span id="session-resources"></span>**Cores, memory, and GPUs.** The Server checks a request for resources
  against [its limits](sessions/limits.md#server-limits) when it accepts a Session. The request changes no
  permission and no membership.

<span id="related-guides"></span>

## Next steps

- [Storage locations](storage/index.md#locations): see which directory is for which data, and how much space a
  project has.
- [Copy files](storage/transfers.md): bring data into the directory that you now share.
