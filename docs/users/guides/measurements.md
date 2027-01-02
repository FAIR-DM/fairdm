---
myst:
  html_meta:
    "description lang=en": "Record measurements in a FairDM portal, tie each one to the sample it was made on, and record how it was made so others can compare their results with yours"
    "keywords": "FairDM, measurement, result, sample, method, location, portal user"
---

# Measurements

Tie every result to the sample it was made on and record how you got it, so that someone else can tell whether their numbers compare with yours.

A measurement is one result: a pH value, an XRF reading, a grain-size curve. Each sits in one of your datasets, and each names the sample it was made on, which may be in your dataset or someone else's. A value on its own invites the question of what it was measured on and how. Recording both is what lets another researcher put your result beside theirs.

## Add measurements

You add one measurement at a time on a form, or many at once from a spreadsheet. Adding one needs the **Can edit** level on a dataset that isn't [published](publication.md#once-its-published), because a published dataset takes no new measurement.

To add one measurement, select **Add a measurement** on a dataset's **Measurements** tab or on a sample's page. A portal with more than one measurement type asks which to add first. Then:

1. Fill in the form. From a dataset, the dataset is already chosen and the form offers that dataset's samples first, and a sample from another dataset that you may see is accepted. From a sample, the sample is already chosen, and so is its dataset when you may add to it, otherwise you choose one of your datasets.
2. Select **Save**.

You land on the new measurement's page, with the message **Added** followed by its name. If a value is refused, you see the reason beside the field, nothing is saved, and everything else you entered is kept. Without the **Can edit** level you are offered no **Add a measurement** button, and the page itself answers that you may not use it.

To add many, [import measurements from a spreadsheet](importing-records.md), one type to a file, and you can undo the whole import if something goes wrong.

You choose a type for every measurement when you add or import it. The types your portal offers are the kinds of measurement its community makes, and each adds the fields its result needs, such as a value, its uncertainty and its unit, or a detection limit. Where your portal describes a type, select the type's badge on a measurement's page to read about it, with the standard it follows and the protocol it cites.

Each row of your file names its sample in the [**Sample** column](../reference/import-file-columns.md), by the sample's **Local ID** when the sample is in the same dataset, or by its **Portal ID** when it's anywhere else. So import your samples before their measurements.

## Its sample

Once you've imported a measurement, it stays with its sample and in its dataset, because you can't change either from its edit page. Check the **Sample** column before you import. If a measurement landed on the wrong sample, delete it and import it again.

Your measurement and its sample don't have to be in the same dataset. That's normal when your group measures specimens another group collected. Put your measurements in your own dataset and name their samples by portal ID. Each dataset then decides who sees what it holds:

- Your measurement follows your dataset, and the sample follows its own.
- A visitor who can open your measurement but not its sample sees **The sample this was measured on belongs to a dataset that hasn't been published yet.** in place of the sample.
- In tables, a sample the reader can't open shows as **Not shown**.

To see everything measured on one sample, open the sample's page, which lists its measurements newest first.

## Change its details

You need the **Can edit** level on the measurement, its dataset or its project. Without it, you see the measurement's page with no **Edit** buttons.

1. Open the measurement's page and select **Edit** in its header. **Edit** on the type's own panel or on the location panel opens the same page.
2. Change the measurement's name, picture, **Local ID**, **Location**, or the result fields its type records.
3. Select **Save & continue**.

You're back on the measurement's page, with the message **Saved** followed by its name. You don't have to name a measurement. One without a name is shown by its **Portal ID**, which never changes. If a value is refused, you see the reason beside the field, and nothing is saved.

## How it was made

Record your procedure as three steps, and it appears in the **How it was measured** panel on the measurement's page. Each step joins a date, a note and the people who did it:

| Step | Date | Note | People credited as |
|---|---|---|---|
| Set up | Setup date | Preparation | Preparation |
| Measured | | Conditions | Collection |
| Taken down | Tear down date | Tear Down | |

Add the dates with **Edit** on **How it was measured**, and the notes with **Edit** on **Notes**, [as on any record](editing-and-deleting.md#record-key-dates). Write the conditions as a reader in another lab would need them: the instrument, its settings and calibration, and anything that could shift the value. A note of the type Other shows in the measurement's **Notes** panel.

Credit the people on the measurement's **Contributors** tab, with the roles the [contributor roles](../reference/contributor-roles.md) list for measurements. A measurement's citation names the people credited with Collection.

## Where it was made

Most measurements are made where their sample was taken, so you don't need to enter the coordinates again. A measurement with no location of its own shows its sample's location, under **Where the sample was taken**. Give a measurement its own **Location** only when it was made somewhere else, such as a reading taken in the field away from the sampling point. It then shows under **Where it was measured**. You enter it [as you would a sample's](samples.md#record-its-location).

```{admonition} A borrowed location stays hidden with its sample
:class: note

Only people who can open the sample see the location your measurement borrows from it. Anyone else sees no location for the measurement, on its page, in tables or on maps. Otherwise a public measurement would give away where an unpublished sample was taken.
```

## Citing a measurement

You usually cite a measurement through its dataset, and a measurement's citation offers a **Cite the dataset** link for that. When a single measurement carries a DOI of its own, its citation points to the DOI. Add one with **Edit** beside **Identifiers** in the measurement's **Details** panel, [as on any record](editing-and-deleting.md#add-identifiers).

## Who can see it

You never set privacy on a measurement. It follows its dataset, so while the dataset is private, or public but not yet published, only the people credited on it or its project can open the measurement. The **Measurements** list in the navigation holds only the measurements of published datasets, one table for each type. You find your own unpublished measurements on your dataset's **Measurements** tab.

## Delete a measurement

You need the **Can manage** level. Nothing else stops you, and the sample it was made on stays as it is. You [delete a measurement](editing-and-deleting.md#delete-a-record) as you would any record. Once the dataset is [published](publication.md#once-its-published), none of its measurements can be deleted, because other people may cite them and reuse their data.
