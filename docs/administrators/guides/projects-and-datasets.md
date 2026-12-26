# Projects and datasets

As a Data Curator you can open and repair every project and dataset in your portal, private ones included. You also make one decision nobody else can: releasing a dataset's samples and measurements to the public.

The people credited on a project or dataset run it on the portal's own pages, and most of the time you have nothing to do with it. You use the administration interface for what those people cannot do: a record whose managers have all left, a batch of projects whose funding ended together, and the release of a dataset's data, which your portal deliberately keeps away from the dataset's own page. You need the Data Curator role or a superuser account. How a team works with its own projects and datasets day to day is in the [user guide](../../users/index.md).

## Finding a record

Open **Project**, then **Projects**, or **Dataset**, then **Datasets**. On both lists you see the most recently changed record first, private records included, which the portal's own lists leave out.

In the search box you can type part of a name, a portal ID such as `d3kQ9vX2mZbT7pL4nR8sYwA`, or the value of an identifier such as a DOI. On projects it also finds the name of the organization that owns the project, and on datasets the name of the project a dataset belongs to. With the filters on the right you narrow the list by status, visibility or date added for projects, and by project, licence, visibility and published for datasets.

## Visibility

Every project and dataset is private or public. A private record opens only for the people who hold a level on it, and a public one opens for everyone. A new record starts private, and its managers usually make it public from its own page when they are ready.

When they cannot, you set it in the administration interface as a Data Curator. On a project the field is **Visibility** in the **Access & Visibility** section, which is folded until you choose its heading. On a dataset it is in **Basic Information**. Choose **Public** and save.

Visibility works downwards. A private project hides every dataset in it, whatever their own visibility says, and the datasets of a public project keep their own. No list action changes visibility, so you make a record public one at a time and never expose a private dataset by a slip of the mouse.

## Releasing a dataset's data

A public dataset's page opens for everyone, but its samples and measurements stay hidden until the dataset is also **Published**. You set the flag only in the administration interface, so releasing data is never one click on the dataset's own page. People who hold a level on the dataset see its data either way.

1. Open the dataset.
2. Under **Basic Information**, check **Visibility** is **Public**. A private dataset's data stays hidden whatever the flag says.
3. Tick **Published** and choose **Save**.

Everyone now sees the samples and measurements, provided the dataset's project is public too. The flag is not a formal publication: your portal registers no DOI, and the user guide's [Publication](../../users/guides/publication.md) guide explains the difference.

:::{admonition} A published dataset cannot be deleted
:class: warning

Once you tick **Published**, nobody can delete the dataset, from the administration interface, the portal's pages or the API. Its data may already have been cited, so untick **Published** first only if the release was a mistake.
:::

## A dataset's other fields

On the dataset form you find the fields its team sets on the portal: the **License**, the **Data reference**, which names the literature item that cites the data as a paper or repository record, the **Keywords** and the **Image**. Rows beneath the fields hold its descriptions, dates and identifiers, each type at most once.

If you change the licence of a dataset that carries a DOI, you see a warning after saving, because the metadata registered with the DOI still names the old licence. Update it with whoever registered the DOI.

## A project's status

A project has one of five statuses: **Concept**, **Planning**, **In progress**, **Complete** and **Searching for collaborators**. A new project starts at **Concept**. Change one project's status on its form, under the first section.

When a group of projects moves on together, such as when a funding round ends, change them in one go:

1. On the **Projects** list, narrow the list with the search and the filters, then tick the projects.
2. In the **Action** menu, choose **Mark selected projects as Concept**, **Mark selected projects as In progress** or **Mark selected projects as Complete**.
3. Choose **Go**.

The action runs at once and you see, for example, "3 project(s) marked as In progress." It changes the status and nothing else, not even the project's last-changed date, and keeps no record of the statuses it replaced. No action sets **Planning** or **Searching for collaborators**, so note them before you run it.

A project also takes an **Owner**, the organization it belongs to, and a list of funders under **Metadata**, written as JSON. You write each funder as an entry that must have a `funderName` and may have `funderIdentifier`, `funderIdentifierType`, `awardNumber`, `awardTitle` and `awardURI`, all as text. `funderIdentifierType` is one of `ISNI`, `GRID`, `Crossref Funder ID`, `ROR` or `Other`, and any other key is refused:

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

With two list actions you write the ticked projects to a file:

- **Export selected projects as JSON** downloads `projects_export.json`, with one schema.org description for each project: its address, name, abstract, the people its citation names as creators and the other contributors, and the site as publisher.
- **Export selected projects as DataCite JSON** downloads `projects_datacite.json`, with one DataCite entry for each project: its title, descriptions, dates, identifiers, the people credited, as creators or contributors by their role, and its funders.

The DataCite entries carry no publisher and no publication year, so add those before you register anything with them. The export includes private projects and names the people credited, without their email addresses, so keep the file where only the right people can read it.

## Deleting

As a Data Curator you can delete projects and datasets, with the list's **Delete selected** action or the **Delete** link on a form. You first see everything the deletion takes with it, and it waits for you to confirm. A dataset takes its samples and measurements with it, and a project takes its datasets. Three things stop a deletion:

- A published dataset cannot be deleted, as above.
- A project with a public dataset cannot be deleted until that dataset is private or gone.
- A dataset cannot be deleted while a measurement in another dataset was made on one of its samples.

You can't delete an organization while it owns a project.
