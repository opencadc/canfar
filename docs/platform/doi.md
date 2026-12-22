---
icon: lucide/book-marked
---

<div id="data-publication-service-dois"></div>

# Publish data with a DOI

Give the data of a paper a landing page and a Digital Object Identifier (DOI) that readers can cite. You request the
DOI, upload the data, and publish. Publication makes the data public, and you cannot undo it.

<span id="service-purpose-access"></span>
<span id="data-publication-service-overview"></span>
<span id="access-points"></span>
<span id="using-the-data-publication-service"></span>
<span id="using-the-dps"></span>

!!! note "Before you start"

    You need an account with the Canadian Astronomy Data Centre (CADC). The Science Portal shows the link to the
    service to everybody, and the service asks you to sign in. If it does not accept your account, ask
    [CANFAR support](support/index.md#contact).

<span id="doi-workflow-guide"></span>
<span id="workflow"></span>
<span id="step-2-upload-data-package"></span>
<span id="data-package-requirements"></span>
<span id="doi-data-package"></span>
<span id="build-a-useful-package"></span>

## Prepare the package

A reader must understand and reuse the package without you. Before you request the DOI, collect these things:

- **The data.** Include the data, code, figures, and tables that a reader needs to interpret the research. Leave out
  credentials and temporary files.
- **A `README` at the top.** Describe the layout, the provenance, the software, the units, and any restrictions.
- **Provenance.** Record the source observations, the processing steps, and the versions of the software.
- **Names.** Use stable, descriptive file names and a short directory structure.
- **Metadata.** Put machine-readable metadata beside tables and images. Document missing values, coordinate systems,
  units, and selection criteria.
- **Terms.** Include a licence, and say how to cite the data.
- **Checksums.** Include checksums of the data files, so that readers can verify their copies.

Keep the package under `/arc` while you build it. Use [`/scratch`](storage/index.md#locations) only for temporary
copies, because the Server deletes it with the Session.

<span id="step-1-request-a-doi"></span>
<span id="managing-your-dois"></span>
<span id="doi-request-requirements"></span>
<span id="doi-management-interface"></span>
<span id="listing-current-dois"></span>
<span id="requesting-a-new-doi"></span>
<span id="doi-details"></span>
<span id="editing-details"></span>

## Request the DOI

1. Open [Data Publication](https://www.canfar.net/citation/) and sign in. The menu **Services** of the Science
   Portal also opens it. The page lists your DOIs with their status, data directory, and landing page.
2. Select **New DOI**.
3. Enter the **Publication Title** and the **First Author**. They are the title and the first author of the paper
   that the data belongs to. Add **Additional Authors** and a **Journal Reference** if you have them.
4. Select **Request**.

The service reserves the number of the DOI and shows it in **Data DOI Reference**. It also creates a data directory
and a group for it. You are a member and an administrator of that group, and only the group can read and write the
directory. Nothing is public yet, and the DOI is not registered.

Until you publish, you can change the form and save it with **Update**.

<span id="storage-implementation"></span>
<span id="content-organization"></span>
<span id="upload-methods"></span>
<span id="contents"></span>
<span id="uploading"></span>

## Upload the data

1. On the page of the DOI, select the link beside **Data Directory**. Storage Management opens the directory.
2. Select **Add**, then **Upload File** or **Upload Folder**, and upload the package.

To copy from a terminal instead, use [the client](storage/transfers.md#terminal). `canfar data` is in beta.
`DATA_DIRECTORY` is the text beside **Data Directory** without `/storage/list/` at the front. The directory is on
Vault.

```bash title="On your computer"
canfar data cp local:/tmp/catalog.csv vault:/DATA_DIRECTORY/catalog.csv
canfar data ls vault:/DATA_DIRECTORY
```

Copy one small file first, and check that it appears in the directory of your DOI.

<span id="step-3-referee-access-optional"></span>
<span id="publication-access-control"></span>
<span id="refereeing-access"></span>

## Let a referee read the data

The service has no separate access for referees. Before publication, only the members of the group of the DOI can
read the data directory. The name of the group ends with the part of the DOI after the slash.

To let a referee read the package with the paper, [add the referee to that group](permissions.md#add-members). The
referee needs a CADC account.

!!! warning "A member can also change the data"

    The group has read and write access to the data directory. Add only people whom you trust with the files, and
    keep your own copy under `/arc`.

<span id="step-4-publish-with-datacite"></span>
<span id="final-publication-integration"></span>
<span id="publishing-a-doi"></span>
<span id="publish-discoverability"></span>

## Publish

!!! danger "Publication is final"

    **Publish** starts at once and does not ask again. It makes the data directory readable for everyone, removes
    the access of the group, and locks the directory so that nobody can change a file. Then it registers the DOI
    and its landing page with DataCite. You cannot take any of this back.

1. Read the package once more from the data directory. Check the list of files, the authors, and the title.
2. If you changed the form, select **Update** first. **Publish** is not available until the change is saved.
3. When the package and the form are final and the referees have finished, select **Publish**.

The service first locks the directory and then registers the DOI. Locking runs in the background and can take longer
than the page waits, so the page can show an error. Load the page again, and look at **Status**:

| Status | Do this |
| --- | --- |
| Locking data directory | Wait, then load the page again. |
| Data directory locked | Select **Retry Publish** to register the DOI. This is a normal second step. |
| An error | Select **Retry Publish** once. If it fails again, contact [CANFAR support](mailto:support@canfar.net). |
| Published | Nothing. The publication is complete. |

Until **Status** shows "Published", the data is public and locked, and the DOI does not work yet.

<span id="viewing-the-landing-page"></span>
<span id="final-linking"></span>

## After publication

Use the address in **Landing Page URL** in your paper, and cite the data set as a research output. For one package,
the landing page and the data directory that the service shows are the source of truth. Do not copy the address of
a sample DOI.

Published files are never changed. A correction adds files, such as an erratum or a corrected table. To add them,
contact [CANFAR support](mailto:support@canfar.net).

The form has no **Update** button after publication. If the reference to the journal or other details of the paper
arrive later, ask support to add them to the published record.

<span id="deleting-unpublished-dois"></span>

## Delete a DOI that you did not publish

!!! danger "You lose the data directory"

    **Delete** starts at once and does not ask again. It removes the information of the DOI, the data directory
    with all its files, the group, and the reserved DOI. Check that you have another copy of the files.

On the page of the DOI, select **Delete**. The button disappears when you select **Publish**. You cannot delete a
published DOI.

<span id="related-guides"></span>

## Next steps

- [Acknowledgement](../about/acknowledgement.md): thank CANFAR in the paper with the agreed wording.
