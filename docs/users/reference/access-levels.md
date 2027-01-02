---
myst:
  html_meta:
    "description lang=en": "The three access levels a person can hold on a FairDM project, dataset, sample or measurement, what each allows, and the rules that decide which one applies"
    "keywords": "FairDM, access levels, permissions, Can view, Can edit, Can manage"
---

# Access levels

The level you give each person on your record decides what they may do with it, from opening it while it's private to deleting it.

Everyone credited on a project, dataset, sample or measurement holds one of three levels, and each includes everything the one before it allows. You choose a person's level under **Select their access** when you [add or edit them](../guides/access.md#let-a-colleague-in) on the record's **Contributors** tab, and you need **Can manage** to do it.

## Can view

- On screen: **Open this … while it is private.**, with the kind of record in place of the dots.
- What it allows: Opening the record and every page of it, even while it's private. On a dataset, that includes its samples and measurements before the dataset is published.
- What it doesn't: Changing anything.
- Given: To everyone you add as a contributor, until you choose another level.

For example, give the external examiner of a thesis **Can view** on the Lake Aurelia sediment cores dataset, so they can read the data while it's still private.

## Can edit

- On screen: **Also change this … and the data in it.**
- What it allows: Everything **Can view** allows, and changing the record's details, descriptions, dates, identifiers and keywords. On a dataset, also adding a sample or a measurement to it from its pages, importing samples and measurements into it, opening its past imports and undoing an import. On a dataset or sample, also adding records under it through the API.
- What it doesn't: Changing who is credited, changing the record's visibility, moving it to another parent, or deleting it.

For example, give the student who logs the cores **Can edit** on the dataset, so they can import each new batch of samples without being able to delete anything.

## Can manage

- On screen: **Also change its contributors and their access, change its visibility and delete it.**
- What it allows: Everything **Can edit** allows, and adding, removing and reordering contributors, changing their roles and levels, switching the record between **Private** and **Public**, moving it to another project or dataset, and deleting it.
- Given: To you, on every project or dataset you create, and on every record you create through the API. Samples and measurements you import aren't credited to anyone, and everyone's access to them comes from the dataset.

For example, give your co-investigator **Can manage** on the project, so either of you can add people and make datasets public.

## Levels pass down

A level you hold on a record also applies to everything under it, and never to anything above it.

- A level on a project applies to every dataset in it and to their samples and measurements.
- A level on a dataset applies to its samples and measurements.
- A measurement follows its own dataset, even when the sample it was made on sits in another dataset.
- Someone credited only on a dataset can't open its project if the project is private.

When a person holds one level on a record and another from a record above it, the higher one applies. You see the people who reach the record from above under **Access from other records** on its **Contributors** tab. You can't give them a lower level on the record than the one they already hold from above, so the lower choices are greyed out.

For example, the student holds **Can edit** on the Lake Aurelia project. On each of its datasets they hold at least **Can edit**, and you can raise them to **Can manage** on one dataset alone.

## Rules that always hold

- **Organizations hold no level.** Belonging to an organization credited on a record gives you no access to it.
- **Roles give no access.** A [contributor role](contributor-roles.md) such as Data Collector records what someone did and never changes their level.
- **A record always keeps a manager.** You can't remove or lower the last person who can manage a record. You see **… is the only person who can manage this …. Give someone else “Can manage” first.**
- **A move keeps a manager too.** You can't move a dataset to a project, or a sample to a dataset, where nobody could manage it. You see **Nobody who can sign in would be able to manage this … there. Choose another, or give someone the “Can manage” level on it first.**
- **A level waits for an account.** You can give a level to someone whose profile has no active account yet. It takes effect once they have one. Until then, managers see **Access not in effect yet** beside the person on the **Contributors** tab and a note in their **Edit** sheet. Nobody else sees it, and the note goes once the account is active.

## Portal roles

A few people hold a role across the whole portal, given by the portal's administrators. A role adds to any level they hold on a record and never lowers it.

| Role | What it adds on your records |
|---|---|
| Data Curator | The same as **Can manage** on every project, dataset, sample and measurement, without being credited on it. |
| Portal Administrator | Nothing. The role looks after accounts and profiles. |
| Community Manager | Nothing. The role looks after people's and organizations' pages. |
| Developer | Nothing. |

For example, if someone you never credited can still open your private dataset, ask your portal's administrators whether they hold the Data Curator role.
