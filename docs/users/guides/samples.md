---
myst:
  html_meta:
    "description lang=en": "Record samples in a FairDM portal: their custody status, where they were taken, their history and their identifiers, so others can find and re-examine them"
    "keywords": "FairDM, sample, specimen, custody status, location, IGSN, subsample, portal user"
---

# Samples

Record each sample with enough about where it came from and what happened to it that someone else could find it, trust it and measure it again.

A sample is the thing your team looked at: a rock, a slice of a sediment core, a bottle of lake water. Each sample sits in one of your datasets, beside the measurements made on it. The numbers you publish are only as useful as what's known about the specimen behind them, so a few minutes spent on its status, location and history saves the next researcher from guessing.

## Add samples

You add one sample at a time on a form, or many at once from a spreadsheet. Either way the dataset must not be [published](publication.md#once-its-published), because a published dataset takes no new sample, and you need the **Can edit** level on it.

To add one sample, open its dataset and select **Add a sample**, on the dataset's page or on its **Samples** tab. A portal with more than one sample type asks which to add first. Then:

1. Fill in the form. It holds the sample's name and the fields its type adds, and it leaves out the dataset, which is the one you came from.
2. Select **Save**.

You land on the new sample's page, with the message **Added** followed by its name. If a value is refused, or a required field is empty, you see the reason beside the field, nothing is saved, and everything else you entered is kept. Without the **Can edit** level you are offered no **Add a sample** button, and the page itself answers that you may not use it.

To add many, [import samples from a spreadsheet](importing-records.md), one type to a file, and you can undo the whole import if something goes wrong.

You choose a type for every sample when you add or import it, such as sediment sample or water sample. The types your portal offers are the ones its research community collects, and each adds the fields that community needs, such as a depth or a grain size. Where your portal describes a type, select the type's badge on a sample's page to read about it, with the standard it follows and the protocol it cites.

Give each sample a **Local ID**, the label your lab already uses for it, such as `C-14-30`. It only needs to be unique within its dataset. It lets you correct a file and import it again without adding the samples twice, and it's how a measurement file names the sample each measurement was made on.

## Change its details

You need the **Can edit** level on the sample, its dataset or its project. Without it, you see the sample's page with no **Edit** buttons.

1. Open the sample's page and select **Edit** in its header. **Edit** on the type's own panel or on **Location** opens the same page.
2. Change the sample's name, picture, **Local ID**, **Status**, **Location**, or the fields its type adds.
3. Select **Save & continue**.

You're back on the sample's page, with the message **Saved** followed by its name. If a value is refused, you see the reason beside the field, and nothing is saved.

A sample stays in the dataset you imported it into, and you can't move it from its edit page. Its **Portal ID** never changes. It's not a DOI or an IGSN, but the **Permalink** built from it keeps leading to the sample's page.

## Record its status

Your sample's status tells anyone hoping to re-examine the specimen whether they still can. A new sample starts as **Unknown**, and its page shows **Status unknown**. Change it under **Status** on the sample's edit page as soon as you know:

- **Available**: the specimen can be requested for further study.
- **In Use**: someone is working on it, so it may not be available.
- **Stored**: it's archived and can be retrieved.
- **Destroyed**: it no longer exists. Its record and measurements are kept, and its page says it can't be re-examined.

## Record its location

Most readers want to know where a sample came from before anything else, and a sample with a location appears on the maps on its dataset's and project's pages. Under **Location** on the sample's edit page:

1. Enter the **Latitude** and **Longitude** in decimal degrees, as a GPS receiver records them. South and west are negative, such as `48.9353` and `-8.4115`.
2. Enter the **Elevation** in metres above sea level, if you know it. Use a negative number below sea level, as on the seafloor.
3. Enter the **Uncertainty** in metres, the distance from the point within which the true place lies.
4. Select **Save & continue**.

You need both coordinates or neither, and an elevation or uncertainty needs coordinates to belong to. Your point is stored on the WGS 84 datum, the one GPS uses, so enter coordinates on that datum.

A measurement made on your sample shows the sample's location when it has none of its own, so you don't need to enter the same coordinates twice. Only people who can open the sample [see that borrowed location](measurements.md#where-it-was-made).

## Record its history

Record your sample's life, from collection to storage and, if it comes to that, destruction, and it appears as a timeline in the **History** panel on its page. Each step joins a date, a note and the people who did it:

| Step | Date | Note | People credited as |
|---|---|---|---|
| Created | Creation date | | |
| Collected | Collection date | Collection | Collector |
| Prepared | Preparation date | Preparation | Preparer |
| Archived | Storage date | Storage | Archivist |
| Returned | Return date | | |
| Restored | Restoration date | | Restorer |
| Destroyed | Destruction date | Destruction | Destroyer |

Add the dates with **Edit** on **History**, and the notes with **Edit** on **Notes**, [as on any record](editing-and-deleting.md#record-key-dates). A date can be as rough as a year. A note of the type Other shows in the sample's **Notes** panel. Credit the people on the sample's **Contributors** tab, with the roles the [contributor roles](../reference/contributor-roles.md) list for samples. A sample's citation names the people credited as Collector.

## Give it an IGSN

An IGSN gives your physical specimen an identifier that outlives the portal, and the sample's citation then points to it. Without one, the citation points to the sample's page in the portal. Add an IGSN or a DOI with **Edit** beside **Identifiers** in the sample's **Details** panel, [as on any record](editing-and-deleting.md#add-identifiers). One written in the wrong form is refused.

## Subsamples

When you cut a sample from another, as a thin section from a rock or a slice from a core, the sample it came from is its **Parent sample**. You see both directions in the **Related samples** panel on each sample's page, with the other sample's dataset when it's a different one. You can't record these links from the sample's page. Ask whoever runs your portal to add them from its administration pages.

You see a related sample in a dataset you can't open only as a count, such as **1 related sample belongs to a dataset that hasn't been published yet.**

## Who can see it

You never set privacy on a sample. It follows its dataset, so you decide who sees your samples in one place. While the dataset is private, or public but not yet published, only the people credited on it or its project can open the sample, and its page reminds them with **Only people with access to this dataset can see this sample until it is published.**

The **Samples** list in the navigation holds only the samples of published datasets, one table for each type, and everyone sees the same list. You find your own unpublished samples on your dataset's **Samples** tab.

## Delete a sample

You need the **Can manage** level. You can't delete a sample while any measurement is recorded on it, because those results would be left describing nothing. Delete the measurements first, then [delete the sample](editing-and-deleting.md#delete-a-record) as you would any record. Once the dataset is [published](publication.md#once-its-published), none of its samples can be deleted, because other people may cite them and reuse their data.
