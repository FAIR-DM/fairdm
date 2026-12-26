---
myst:
  html_meta:
    "description lang=en": "Change the descriptions, keywords, dates and identifiers of a project, dataset, sample or measurement in a FairDM portal, and delete one, with every rule that can stop a deletion"
    "keywords": "FairDM, edit, descriptions, keywords, key dates, identifiers, DOI, IGSN, delete, portal user"
---

# Editing and deleting

You change any part of a project, dataset, sample or measurement from the panel that shows it, and you can't delete anything other people may rely on.

Projects, datasets, samples and measurements share the same pages for their descriptions, keywords, dates and identifiers, so once you've edited one kind of record you can edit them all. You change each record's own fields, such as [a dataset's licence](datasets.md#change-its-details) or [a sample's status](samples.md#record-its-status), with **Edit** in its header, and the people credited on it from its [**Contributors** tab](contributors.md).

## Find the right button

You'll find no editing menu on a record's page. Each part has its own **Edit** button on the panel that shows it, beside what it changes:

- **Descriptions**: **Edit** on the descriptions, or on **Notes** for a sample or measurement.
- **Keywords**: **Edit** beside the keywords under the record's name, or **Add keywords** when there are none.
- **Dates**: **Edit** on the timeline, which is **History** on a sample and **How it was measured** on a measurement.
- **Identifiers**: **Edit** beside **Identifiers** in the **Details** panel.
- **Deleting**: **Delete this** and the kind of record, in red as the last line of **Details**.

You need the **Can edit** level on the record, or on the dataset or project above it, to see the **Edit** buttons, and **Can manage** to see the delete line. With a [lower level](../reference/access-levels.md) you see the same page without them.

Each editing page ends with **Save & continue** and **Save & continue editing**. Both save your changes, and the message **Saved** followed by the record's name confirms it.

## Write descriptions

Descriptions are the prose about your record: what it is, why it exists, how it was made. Each kind of record takes its own set:

| Record | Descriptions, in the order you'll see them |
|---|---|
| Project | Abstract, Introduction, Background, Objectives, Expected Output, Conclusions, Other |
| Dataset | Abstract, Methods, Series Information, Technical Information, Other |
| Sample | Collection, Preparation, Storage, Destruction, Other |
| Measurement | Conditions, Preparation, Tear Down, Other |

1. Open the record's page and select **Edit** on its descriptions. On a project or dataset with none yet, select **Write an abstract** or **Write a description**.
2. Fill in the areas you need. Each one says under it what belongs there. Leave the rest empty.
3. Select **Save & continue**.

Every description is optional and takes up to 20,000 characters. You can format it with Markdown, the plain-text formatting many writing tools use for bold text, lists and links. Empty an area and save to remove that description.

On a sample or measurement, **Other** appears as the record's **Notes**, and each of the rest becomes the note on the matching step of its timeline. A sample's **Collection** is the note beside the Collected step, for example. A dataset's abstract and methods are what a stranger reads first, so [write them for that stranger](datasets.md#write-reusable-metadata).

## Add keywords

Keywords are the words people find your record under.

1. Open the record's page and select **Edit** beside its keywords, or **Add keywords**.
2. In **Free keywords**, type a word and press Enter. Repeat for each word.
3. To take a word off, remove it from the field.
4. Select **Save & continue**.

You can type any word, including one nobody has used in the portal before. Spell a word the same way on every record, so that a search finds all of them. Saving with the field empty removes all your free keywords.

```{admonition} Your free keywords don't show as badges
:class: note

The badges under a record's name are keywords chosen from a controlled vocabulary, which you don't change here. Your free keywords are saved and searched, but they don't join the badges, and saving here leaves the badges as they are.
```

## Record key dates

Key dates mark the moments in your record's life, such as when a project started or when a sample was collected. Each kind of record has its own dates, and it carries each one once:

| Record | Dates |
|---|---|
| Project | Start Date, End Date |
| Dataset | Date Available, Collection Start Date, Collection End Date, Submission Date, Publication Date, Withdrawal Date |
| Sample | Creation date, Destruction date, Collection date, Return date, Preparation date, Storage date, Restoration date |
| Measurement | Setup date, Tear down date |

1. Open the record's page and select **Edit** on its timeline.
2. Select **Add row**.
3. Choose the **Type** of date, and type the **Date**.
4. To take a date off, select **Remove** on its row.
5. Select **Save & continue**.

Enter a date only as precisely as you know it: a year such as `2024`, a month such as `2024-06`, or a day such as `2024-06-14`. A sample collected some time in 1987 is recorded as exactly that, and shown that way, which is more honest than inventing a day. **Add row** switches off once the record has a row for every type.

You can't save an end date that comes before its start, so that your record never claims impossible dates. On a project, the end date can't be before the start date, and on a dataset, the collection end date can't be before the collection start date. The message gives both dates, and nothing is saved until you correct one.

When a published dataset turns out to be wrong, record a **Withdrawal Date** rather than trying to delete it. Its page then tells visitors the dataset was withdrawn on that date, and that it's kept so existing citations still resolve.

## Add identifiers

Identifiers name your record outside the portal, so that someone holding a DOI or an IGSN can find their way back to it. Each kind of record takes its own types, and it carries each one once:

| Record | Identifiers |
|---|---|
| Project | DOI, Grant Number, Proposal Identifier |
| Dataset | DOI |
| Sample | IGSN, DOI |
| Measurement | DOI |

1. Open the record's page and select **Edit** beside **Identifiers** in its **Details** panel.
2. Select **Add row**.
3. Choose the **Type**, and type or paste the **Identifier**.
4. To take one off, select **Remove** on its row.
5. Select **Save & continue**.

A DOI or an IGSN is checked for its form before it's saved, so a mistyped identifier is caught straight away:

- **A DOI** must look like `10.1000/xyz123`.
- **An IGSN** must be a DOI in that form, such as `10.60516/AU1101`, or an older IGSN handle, such as `10273/BGRB5054RX05201`.

You can paste either with `https://doi.org/`, `https://igsn.org/`, `doi:` or `igsn:` in front, and the prefix is removed. Anything else is refused with a message that shows the form it expects. Grant numbers and proposal identifiers aren't checked.

An identifier can name only one record in the whole portal, because a DOI that led to two records would lead nowhere useful. A value another record already uses is refused with a message such as **The identifier '10.1000/xyz123' is already in use.**

After you save a new or changed DOI, or an IGSN written as a DOI, it's looked up at doi.org. If doi.org doesn't know it, your record's page warns you that the identifier was saved but didn't resolve, and asks you to check it's typed correctly. The identifier stays saved, because a newly registered DOI can take a while to appear. Check it, and correct it if you mistyped it. If doi.org can't be reached, you see no warning.

Your record also has a **Portal ID**, which never changes and which you don't edit here. Copy it, or the record's **Permalink**, with the button beside it in **Details**.

## Delete a record

Deleting removes a record from the portal for good, and it can't be undone. Delete a record you made by mistake, never one that others may already cite. You need the **Can manage** level on the record, or on the dataset or project above it.

1. Open the record's page and select **Delete this** and the kind of record, the red last line of **Details**.
2. Check the list under **The following related records will also be permanently deleted:** for what goes with the record.
3. Under **Type the name to confirm**, type the record's name exactly. For a measurement without a name, type its portal ID, which the page shows.
4. Select **Delete**. It stays switched off until what you've typed matches.

The message **Deleted** followed by the record's name confirms it. A deleted project takes you to the projects list, and a deleted dataset to the datasets list. A deleted sample or measurement takes you to its dataset's page, or to the datasets list if you can't open the dataset. **Back** leaves without deleting anything.

Every record takes its own descriptions, dates, identifiers and credits with it. Beyond that:

- **A project** takes every dataset in it, and their samples and measurements. The page counts them, under **Datasets**, **Samples** and **Measurements**.
- **A dataset** takes its samples and measurements, counted the same way.
- **A sample** takes its links to other samples.
- **A measurement** takes nothing more, and its sample stays.

## Why it's refused

When something stops a deletion, you see **This record cannot be deleted.**, with what stands in the way, and only **Back**. Each rule protects work that someone else relies on:

- **A published dataset can't be deleted at all.** Other people may already cite it and reuse its data, and a citation that leads nowhere breaks their work. You see **A published dataset cannot be deleted, because other people may cite it and reuse its data.** If the data is wrong, record a withdrawal date instead.
- **A project holding a published dataset can't be deleted**, for the same reason. You see them under **It holds the following published datasets, which cannot be deleted:**
- **A project holding a public dataset can't be deleted** until you make those datasets private or delete them. People can already see them, and deleting the project would remove them without warning. You see them under **It holds the following public datasets, which must be removed or made private first:**
- **A sample with measurements on it can't be deleted**, because those results would be left describing nothing. Delete the measurements first.
- **A dataset or project can't be deleted while measurements in another dataset sit on its samples**, for the same reason. Those measurements belong to someone else's work.

For the last two, you see the measurements under **It is referenced by the following measurements, which must be removed or updated first:** A measurement can always be deleted.

A project with only private, unpublished datasets can be deleted, and they go with it.

Some of what stands in the way may be in datasets you can't open. You see what you can open by name and the rest as a count, such as **One more measurement you do not have access to also stops this deletion.** Ask someone who manages that dataset to delete those measurements, or to talk to you about it.

```{admonition} Publishing wins over an open delete page
:class: note

If someone publishes the dataset while you have its delete page open, confirming deletes nothing and you're told why. The same rules apply however a deletion is asked for, through the API too.
```
