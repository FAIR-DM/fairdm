# Editing a record

Every project, dataset, sample and measurement is edited through the same six screens, each reached from the panel that shows what it changes.

A portal has four kinds of record, and they would be tiresome to look after if each had its own editing pages. They share six instead: the record's own details, its descriptions, its keywords, its key dates, its identifiers, and its deletion. [Sharing them](../../adr/0026-a-records-editing-pages-are-six-shared-pages.md) means a screen you learn on a project works the same on a sample, and [opening each from its own panel](../../adr/0044-each-part-of-a-record-is-edited-from-the-panel-that-shows-it.md) puts the control beside what it changes. Who is credited on a record is changed on its [Contributors tab](../contributors/contributors.md) instead.

## Where each screen starts

A record's page has no editing menu. Each part has an **Edit** control on the panel that shows it, and a part with no panel has no control.

| To change | Choose | Screen |
|---|---|---|
| Name, image, and the fields a kind or type adds | **Edit** in the header or on the **Details** panel | **Edit details**, taught in the guide for each kind of record |
| The prose about the record | **Edit** on the descriptions panel, or on **Notes** for a sample or measurement | [Descriptions](descriptions.md) |
| Its keywords | **Edit** beside the keywords, or **Add keywords** | [Keywords](keywords.md) |
| Its dates | **Edit** on the timeline panel | [Key dates](key-dates.md) |
| Its identifiers | **Edit** beside **Identifiers** in **Details** | [Identifiers](identifiers.md) |
| Whether it exists | **Delete this** followed by the kind, last in **Details** | [Delete](delete.md) |

You see a control only when you may use its screen. Changing needs the **Can edit** level on the record or on a record above it. Deleting needs **Can manage**. Anyone with a portal role that grants those rights has them too. A person with a lower [level](../datasets/access.md#access-levels) sees the same page with the controls taken away.

Someone who types the address of a screen they may not use is told the record does not exist, when they may not open the record at all. A visitor who may open it is sent to sign in, and a signed-in person is refused.

Each of the five changing screens ends with **Save & continue** and **Save & continue editing**. Either one saves and opens the record's page, which shows "Saved" followed by the record's name.

## Descriptions

Descriptions are the prose about a record, one passage for each kind of description the record offers. Every one is optional, written in markdown, and takes up to 20,000 characters.

| Record | Descriptions, in the order the screen shows them |
|---|---|
| Project | Abstract, Introduction, Background, Objectives, Expected Output, Conclusions, Other |
| Dataset | Abstract, Methods, Series Information, Technical Information, Other |
| Sample | Collection, Preparation, Storage, Destruction, Other |
| Measurement | Conditions, Preparation, Tear Down, Other |

To write one, open the screen, fill its text area and save. Saving writes each area you filled in and removes the description of each area you emptied. Each area is labelled with the description's name and carries its definition as help text.

On a sample or measurement, **Other** is the **Notes** panel and the rest are the notes of the matching steps on the timeline. A sample's **Collection** is the note on the Collected step, for example. A dataset's abstract and methods are what a stranger reads first, so [writing them well](../datasets/datasets.md) decides whether the data gets reused.

## Keywords

Keywords are the words a record is found under. The screen has one field, **Free keywords**, with the help text "Words this record should be found under." Type a word and press Enter to add it. Remove a word to take it off. The field accepts words the portal has never seen, and saving with it empty removes every free keyword.

This screen sets free keywords only. The badges under a record's name come from a controlled vocabulary, which this screen does not edit and saving leaves as they are. A free keyword therefore does not appear there.

## Key dates

Key dates mark the moments in a record's life. Each is a **Type** and a **Date**, and a record carries each type once.

| Record | Date types |
|---|---|
| Project | Start Date, End Date |
| Dataset | Date Available, Collection Start Date, Collection End Date, Submission Date, Publication Date, Withdrawal Date |
| Sample | Creation date, Destruction date, Collection date, Return date, Preparation date, Storage date, Restoration date |
| Measurement | Setup date, Tear down date |

A date takes a year such as `2024`, a year and month such as `2024-06`, or a full date such as `2024-06-01`, and the record shows it as precisely as you entered it. A sample collected some time in 1987 is recorded as exactly that. **Add row** adds a row until every type has one, and **Remove** on a row deletes its date when you save.

A project and a dataset refuse an end that comes before the start, so that nothing is saved. On a project the pair is **Start Date** and **End Date**. On a dataset it is **Collection Start Date** and **Collection End Date**. A sample and a measurement have no such pair.

## Identifiers

Identifiers name a record outside the portal. Each is a **Type** and an **Identifier**, and a record carries each type once.

| Record | Identifier types |
|---|---|
| Project | DOI, Grant Number, Proposal Identifier |
| Dataset | DOI |
| Sample | IGSN, DOI |
| Measurement | DOI |

The portal gives every record a **Portal ID** of its own, which is not a row here. It never changes and it is not a DOI or an IGSN.

A value can name only one record in the whole portal. One that another record already uses is refused with "The identifier" followed by the value and "is already in use."

The portal checks the form of two types. A **DOI** must look like `10.5555/example`. An **IGSN** must be a DataCite DOI in that form, such as `10.60516/AU1101`, or a legacy handle like `10273/BGRB5054RX05201`. You may paste either with a prefix such as `https://doi.org/`, `https://igsn.org/`, `doi:` or `igsn:`, and the portal removes it. Any other form is refused with a message that gives the form expected.

After you save a new or changed DOI, or an IGSN in DOI form, the portal asks doi.org whether it knows the identifier. When it says no, the page you arrive on warns you with the identifier. The identifier is saved anyway, because a registry can be slow to learn a new one. Other identifier types are not checked.

:::{admonition} A warning does not undo the save
:class: note

The identifier stays on the record when doi.org doesn't know it yet. Check the value and change it if you mistyped it. If doi.org can't be reached, you are told nothing.
:::

## Deleting a record

Deleting removes a record from the portal for good. It cannot be undone. Do it for a record made by mistake, never to retire work that others may have cited.

You need the **Can manage** level on the record or above it. Anyone who may only edit sees every other **Edit** control and no **Delete this** line.

1. Open the record's page and choose **Delete this** followed by the kind, the last red line of the **Details** panel.
2. Read the warning, "You are about to permanently delete this record. This action cannot be undone."
3. Read what goes with the record, under "The following related records will also be permanently deleted:".
4. Type the record's name in the field headed "Type the name to confirm". A measurement with no name is confirmed by its portal ID, which the page shows.
5. Choose **Delete**. The button stays off until what you typed matches exactly. **Back** abandons the deletion.

A message reads "Deleted" followed by the record's name, and you arrive on a list or on the record's dataset.

| Record | You arrive on |
|---|---|
| Project | The projects list |
| Dataset | The datasets list |
| Sample or measurement | Its dataset's page, or the datasets list if you may not open the dataset |

### What goes with it

A record takes its own descriptions, dates, identifiers and credits with it. Beyond that:

- A **project** takes every dataset still in it, and with them those datasets' samples and measurements. The page lists counts under **Datasets**, **Samples** and **Measurements** instead of rows, because listing every row could run to thousands of lines.
- A **dataset** takes its samples and measurements, listed the same way.
- A **sample** takes its links to other samples. It does not take the measurements made on it, because those stop the deletion.
- A **measurement** takes nothing else, and its sample stays.

Some rows can belong to records you may not see. A link between samples that names a sample you may not see is left off the list, and the page says "One more row you do not have access to also goes with this record."

### What refuses it

When something stops the deletion, the page says "This record cannot be deleted.", lists what stands in the way, and offers only **Back**.

| Record | What stops it | The page says |
|---|---|---|
| Project | Datasets with public visibility | "It holds the following public datasets, which must be removed or made private first:" |
| Project | Published datasets, public or private | "It holds the following published datasets, which cannot be deleted:" |
| Project | Measurements in a dataset outside the project, made on one of its samples. A project with public datasets shows those first | "It is referenced by the following measurements, which must be removed or updated first:" |
| Dataset | The dataset is published | "A published dataset cannot be deleted, because other people may cite it and reuse its data." |
| Dataset | Measurements in another dataset made on its samples | "It is referenced by the following measurements, which must be removed or updated first:" |
| Sample | Measurements made on it | "It is referenced by the following measurements, which must be removed or updated first:" |
| Measurement | Nothing | None |

A project with only private, unpublished datasets can be deleted, and they go with it.

A published dataset cannot be deleted at all, whatever its visibility, because other people may cite it. This holds however the deletion is reached, so the API refuses it too. When a dataset is published after you open its **Delete** screen, confirming deletes nothing and the page shows the same message. A project that holds a published dataset is refused for the same reason.

A measurement can sit in a dataset you may not open. The page then names the ones you may see and counts the rest, as in "One more measurement you do not have access to also stops this deletion." A project's published datasets you may not see are counted the same way.

To remove a sample that measurements sit on, delete those measurements first. When one belongs to a dataset you have no access to, ask someone who manages that dataset to delete it.
