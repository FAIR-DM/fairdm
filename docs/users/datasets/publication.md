# Publication

Making a dataset public shows its description to everyone, and publishing it releases its samples and measurements.

The two steps are separate on purpose. A team can describe its work openly long before it is ready to release the data, and nobody can release the data by accident from the page where they edit the description. A DOI is a third thing again, because a portal records a DOI and never creates one.

## Visibility and publication

A dataset has two settings, and they decide different things.

- **Visibility** is a field you change on **Edit details**. It decides whether the dataset's own page can be read by people outside its team. A dataset is **Private** or **Public**.
- **Published** is a state of the dataset. It decides whether the samples and measurements the dataset holds are shown to people outside its team. Every dataset starts unpublished.

The dataset page shows the result as a badge: **Private**, **Unpublished** for a public dataset whose records are still hidden, or **Published**.

Nobody can publish a dataset from a portal screen today. Someone who runs the portal sets it in the portal's administration pages. The **Publish** button on the dataset page is disabled, and its hint says it will check the **Ready to publish?** list and release the data. A researcher will be able to publish a dataset from its page *[planned]*. Keeping the control away from the editing form is a [deliberate choice](../../adr/0014-publication-is-a-separate-flag-from-visibility.md). A page you open to edit a description shouldn't also be one click away from releasing data.

Publication inside the portal also differs from formal publication in a data repository. A repository accepts the dataset, gives it a DOI and commits to keeping it. A portal does none of that, and a dataset marked published has been released by its portal and not accepted by a repository.

## Make a dataset public

Making a dataset public lets anyone, signed in or not, open its page and read its description, dates, identifiers and the counts the page shows. Do it when you are ready to tell the community what the dataset is. You need the **Can manage** level on the dataset or on its project, because only managers see **Visibility**.

1. Open the dataset's **Contributors** tab and check that only people you trust hold **Can edit** or **Can manage**. A public dataset keeps its levels, so these people can still change it.
2. Select **Edit** in the header of [the dataset page](dataset-page.md).
3. Under **Visibility**, choose **Public**.
4. Select **Save & continue**.
5. Open the dataset in a private browser window. The page should show its details and offer no editing controls.

The dataset's page now opens to everyone, it appears on [the datasets list](datasets-list.md), and the **Private** badge and the private-dataset notice are gone. The badge reads **Unpublished** until the dataset is published. Its samples and measurements stay hidden, and the page tells visitors so.

When the dataset sits in a private project, visitors can't open it, and nobody sees the project named. Make the project public on its [Edit details](../projects/edit-details.md) screen first.

## What publishing changes

Once a dataset is both public and published:

- Everyone can open its **Samples** and **Measurements** tabs, and the counts, charts and map on its page appear for visitors.
- Its badge reads **Published**, its card on the datasets list carries a **Published** badge with the number of samples and measurements it holds, and the **Published** step on its **Timeline** is done.
- The **Ready to publish?** panel leaves the page.
- Its samples and measurements appear in the portal-wide lists of each type.

A published dataset can't be deleted, because other people may cite it and reuse its data. The delete screen says "This record cannot be deleted." and offers no way to confirm, and the same holds through the API and the administration pages. A project that holds a published dataset can't be deleted either. To take a published dataset out of use without deleting it, record a withdrawal date on [Key dates](../editing-a-record/key-dates.md). The page then says "This dataset was withdrawn on" followed by the date, and "It is kept here so existing citations still resolve."

:::{admonition} Settle the licence first
:class: note

People cite and reuse a published dataset under the licence it carried. A registry's copy of the metadata isn't updated when you change the licence, so choose the licence on **Edit details** before the dataset is published.
:::

## DOIs

A DOI is an identifier issued by a registry after a repository has accepted a dataset. A portal can't create one or promise that a dataset will get one. It doesn't contact DataCite or any other registration agency. What it does is hold a DOI that someone else issued and use it:

- You record the DOI on [Identifiers](../editing-a-record/identifiers.md), and it then appears on the dataset page as a link to doi.org.
- The citation uses the DOI when there is one. It is written in DataCite's form as Creators (Year). Title. Publisher. Identifier, and the identifier is the DOI link or, with no DOI, the dataset's permalink. A note on the page says when the citation points at the page for lack of a DOI.
- A dataset can name its own data publication, the paper or report that describes it, in **Data publication** on Edit details. The citation is then of that publication, and the page says to cite it and not the page.

When you save a DOI, the portal [checks its form](../editing-a-record/editing-a-record.md#identifiers) and asks doi.org whether it knows it, so a mistyped DOI is caught early.

## Getting ready for a repository

Because the step to a repository happens elsewhere, the portal helps you prepare for it. The **Ready to publish?** panel lists [what a repository needs](datasets.md#what-complete-means) before it can accept the dataset. The **Metadata** button on the dataset page offers the dataset's metadata in [other formats](../metadata-formats.md), including DataCite, which a repository or another service can read. A credit with the Creator role becomes a DataCite creator, and any other role becomes a contributor.

Neither the panel nor the formats submit anything, and a repository may ask for more than the portal holds. They show you the gaps before you find them at the repository.
