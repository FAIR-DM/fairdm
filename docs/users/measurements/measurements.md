# Measurements

A measurement is a result: what a method found when it was applied to a sample.

An XRF reading, a grain-size curve and a pH value are measurements. A portal keeps each one with the sample it was made on, the dataset that holds it and the people credited for it.

## What a measurement holds

Every measurement, whatever its type, carries the same core:

- a name and, optionally, an image. A measurement with no name is shown by its portal ID.
- a **Local ID**, the identifier your own lab gives it, which only has to be meaningful inside its dataset
- the sample it was made on
- a location, which is optional
- descriptions, key dates, identifiers and keywords, which [every record has](../editing-a-record/editing-a-record.md)
- the [people and organizations credited](../contributors/contributors.md) on it

A measurement also has a **Portal ID**, which the portal gives it and never changes. The portal ID is what its permanent link is built from.

## Measurement types

A portal defines the kinds of measurement its community makes. Each is a **measurement type**, and each adds the fields that describe its result, such as a value, its uncertainty and its unit, or a detection limit. A type's own fields appear in the **Result** area of the page and on the edit form, after the fields every measurement has.

You cannot add a measurement that has no type. When the portal describes a type, its badge on a measurement's page is a button headed "About" followed by the type's name, which opens a dialog with the type's description, keywords, the authority whose schema it follows and the protocol it cites. The people who build the portal [write those descriptions](../../portal-developers/guides/measurement-types.md).

## Its sample and its dataset

A measurement is always made on one sample, and it stays on that sample. The edit form has no sample field, and neither has the dataset field, so a measurement never moves.

A measurement and its sample can sit in different datasets. That happens when one group measures specimens that another group collected. Each dataset then [decides on its own](../datasets/access.md) who may open what it holds. A measurement in a public dataset can sit on a sample in a private one, and you see the sample only if you may open its dataset. The page says so when it applies, as in "The sample this was measured on belongs to a dataset that hasn't been published yet."

The measurement's page lists the other measurements made on the same sample. The sample's own page lists all of them.

## Finding measurements

Measurements in published datasets are listed under **Measurements** in the navigation menu, one table for each measurement type. The list shows the same rows to everyone, signed in or not. Your own unpublished measurements are found on the page of the dataset that holds them. [Searching, filtering and sorting](../lists-and-search.md) work the same on every table.

## Adding measurements

The portal has no form that adds one measurement at a time. Measurements arrive in a file.

You [import a file](../datasets/importing-records.md) from the dataset's measurements, and each row names the sample it was made on.

Programs can add measurements too, through [the API](../api/changing-records.md).

## Editing a measurement

You edit a measurement from the panel that shows the part you want to change. Each opens a screen of its own:

| Part | Where you start | What it changes |
|---|---|---|
| Name, image, **Local ID**, location and the type's own fields | **Edit** in the header, or **Edit** on the type's panel or on the location panel | [Edit details](edit-details.md) |
| Notes, and the descriptions behind **How it was measured** | **Edit** on **Notes** | [Descriptions](../editing-a-record/descriptions.md) |
| Keywords | **Edit** beside the keywords, or **Add keywords** | [Keywords](../editing-a-record/keywords.md) |
| Setup and tear-down dates | **Edit** on **How it was measured** | [Key dates](../editing-a-record/key-dates.md) |
| DOI | **Edit** beside **Identifiers** | [Identifiers](../editing-a-record/identifiers.md) |
| Who is credited | **Manage** on **People** | [Contributors](../contributors/contributors.md) |

You see an **Edit** control only when you may use its screen. You need the **Can edit** level on the measurement, or on the dataset or project above it. A field that is refused shows what is wrong beside it, and nothing is saved.

## Locations

A measurement's location is where it was made, as a latitude and a longitude in decimal degrees on the WGS 84 datum. Two optional extras go with it. The **elevation** is in metres above mean sea level, where a negative number is below it. The **uncertainty** is in metres, the distance within which the true place lies. Both need a location.

Most measurements are made where their sample was taken, so asking for the same coordinates twice would be repetition. A measurement with no location of its own is shown at its sample's location, under the heading **Where the sample was taken**. One with a location of its own shows it under **Where it was measured**.

The borrowed location is shown only to a viewer who may open the sample. Anyone else sees no location for the measurement, [because](../../adr/0033-a-measurement-borrows-its-samples-location-only-for-a-viewer-who-may-open-the-sample.md) a public measurement would otherwise give away where an unpublished sample was taken. The same rule decides the **Latitude** and **Longitude** in the table and how a dataset's map coverage counts the measurement.

## Deleting a measurement

A measurement is [deleted like any other record](../editing-a-record/editing-a-record.md#deleting-a-record), and its sample stays untouched. Nothing in the portal stops the deletion.
