# Projects and datasets

As a Data Curator you open and repair every project and dataset on your portal, private ones included. You also make one decision nobody else can: releasing a dataset's samples and measurements to the public.

The people credited on a project or dataset run it on the portal's own pages, and most of the time you have nothing to do with it. You use the administration interface for what they can't do: a record whose managers have all left, a batch of projects whose funding ended together, and the release of a dataset's data, which your portal keeps away from the dataset's own page. You need the Data Curator role or a superuser account. How a team works with its own projects and datasets day to day is in the [user guide](../../users/index.md).

## Finding a record

Open **Project**, then **Projects**, or **Dataset**, then **Datasets**. You see the most recently changed record first, private ones included, which the portal's own lists leave out. Search by part of a name, a portal ID such as `d3kQ9vX2mZbT7pL4nR8sYwA` or the value of an identifier such as a DOI. On datasets the search also finds the name of the project a dataset belongs to, and on projects the name of the owning organization.

## Making a record public

Every project and dataset is private or public. A private record opens only for people who hold a level on it, and a public one opens for everyone. A new record starts private, and its managers usually make it public from its own page.

When they can't, you do it in the administration interface. On a project the field is **Visibility** in the **Access & Visibility** section, which is folded until you choose its heading. On a dataset it is in **Basic Information**. Choose **Public** and save.

A project's visibility has no bearing on who may see its datasets. A dataset's own visibility decides, so a public dataset in a private project is open to everyone and a private dataset in a public project stays hidden. Only the project's own page follows the project's visibility. No list action changes visibility, so you make records public one at a time and never expose a private dataset by a slip of the mouse.

## Releasing a dataset's data

A public dataset's page opens for everyone, but its samples and measurements stay hidden until you also tick **Published**. You set the flag only in the administration interface, so releasing data is never one click on the dataset's own page. People who hold a level on the dataset see its data either way.

1. Open the dataset.
2. Under **Basic Information**, tick **Published**. A published dataset is public, so saving it makes it public when it was private.
3. Choose **Save**.

Everyone now sees the samples and measurements, whatever the dataset's project says. The flag is not a formal publication: your portal registers no DOI, and the user guide's [Publication](../../users/guides/publication.md) guide explains the difference.

:::{admonition} A published dataset can't be deleted
:class: warning

Once you tick **Published**, nobody can delete the dataset, in the administration interface, on the portal's pages or through the API. Its data may already have been cited, so untick **Published** only if the release was a mistake.
:::

:::{admonition} A published dataset stays public and closed to change
:class: warning

The administration interface refuses to make a published dataset private: **Visibility** fails validation with "A published dataset stays public: other people may cite it. Only a granted takedown request can withdraw it." The dataset's samples and measurements can't be deleted either, and the interface offers no delete for them. No file can be imported into it. A dataset published before these rules may still be private, and it stays private until someone changes its visibility.
:::

A project is protected from deletion only by the published datasets in it, not by public ones.

## Changing a licence

If you change the **License** of a dataset that carries a DOI, you see a warning after saving, because the metadata registered with the DOI still names the old licence. Update it with whoever registered the DOI.

## Moving projects on together

A project has one of four statuses: **Concept**, **Planning**, **In progress** and **Complete**. A new project starts at **Concept**, and you change one project's status on its form, under the first section.

When a group of projects moves on together, such as when a funding round ends, you change them in one go:

1. On the **Projects** list, narrow the list with the search and the filters, then tick the projects.
2. In the **Action** menu, choose **Mark selected projects as Concept**, **Mark selected projects as In progress** or **Mark selected projects as Complete**.
3. Choose **Go**.

The action runs at once and you see, for example, "3 project(s) marked as In progress." It changes the status and nothing else, not even the project's last-changed date, and keeps no record of the statuses it replaced. No action sets **Planning**, so note which projects hold it before you run it.

## Recording funders

A project's funders go in **Funding**, under **Metadata**, written as JSON. Each funder is an entry with a `funderName` and, if you know them, `funderIdentifier`, `funderIdentifierType`, `awardNumber`, `awardTitle` and `awardURI`, all as text. `funderIdentifierType` is one of `ISNI`, `GRID`, `Crossref Funder ID`, `ROR` or `Other`, and any other key is refused:

```json
[
  {
    "funderName": "Research Council of Norway",
    "funderIdentifier": "https://ror.org/00epmv149",
    "funderIdentifierType": "ROR",
    "awardNumber": "325123"
  }
]
```

## Exporting projects

Tick projects and choose one of two actions to write them to a file:

- **Export selected projects as JSON** downloads `projects_export.json`, with one schema.org description for each project.
- **Export selected projects as DataCite JSON** downloads `projects_datacite.json`, with one DataCite entry for each project, funders included.

The DataCite entries carry no publisher and no publication year, so add those before you register anything with them. The export includes private projects and names the people credited, without their email addresses, so keep the file where only the right people can read it.

## Deleting

You delete projects and datasets with the list's **Delete selected** action or the **Delete** link on a form. You first see everything the deletion takes with it, and it waits for you to confirm. A dataset takes its samples and measurements with it, and a project takes its datasets. Three things stop a deletion:

- A published dataset can't be deleted, as above.
- A project holding a published dataset can't be deleted, because the dataset can't be.
- The samples and measurements of a published dataset can't be deleted.
- A dataset can't be deleted while a measurement in another dataset was made on one of its samples.

You also can't delete an organization while it owns a project.
