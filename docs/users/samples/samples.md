# Samples

A sample is the thing a research team looked at, with the facts that let someone else find it, trust it and measure it again.

A rock, a sediment core, a water bottle and a tissue slice are all samples. A portal keeps them in one place, beside the measurements made on them and the dataset that holds both.

## What a sample holds

Every sample, whatever its type, carries the same core:

- a name and, optionally, an image
- a **Local ID**, the identifier your own lab gives it, which only has to be meaningful inside its dataset
- a custody status: **Available**, **In Use**, **Stored**, **Destroyed** or **Unknown**
- a location
- descriptions, key dates, identifiers and keywords, which [every record has](../editing-a-record/editing-a-record.md)
- the [people and organizations credited](../contributors/contributors.md) on it
- links to other samples

Each sample also has a **Portal ID**, which the portal gives it and never changes. It is not a name and it is not a DOI or an IGSN. The portal ID is what the sample's permanent link is built from.

A sample belongs to one dataset for as long as it exists. The [dataset decides who may open the sample](../datasets/access.md), so a sample in a private dataset is private too.

## Sample types

A portal defines the kinds of sample its research community collects. A geochemistry portal may have rock samples and mineral separates, and a limnology portal may have water samples and sediment cores. Each is a **sample type**, and each adds the fields its community needs, such as a grain size, a depth or a collection method. A type's own fields appear on its samples' pages and on their edit form, after the fields every sample has.

You cannot add a sample that has no type. The portal always asks which type you are adding.

When the portal describes a type, its badge on a sample's page is a button headed "About" followed by the type's name. It opens a dialog with the type's description, its keywords, the authority whose schema it follows and the protocol it cites. People who build the portal [write those descriptions](../../portal-developers/guides/sample-types.md).

## Finding samples

Samples in published datasets are listed under **Samples** in the navigation menu, one table for each sample type. The list shows the same rows to everyone, signed in or not. Your own unpublished samples are not mixed in, so you open those from the dataset that holds them. [Searching, filtering and sorting](../lists-and-search.md) work the same on every table.

## Adding samples

The portal has no form that adds one sample at a time. Samples arrive in a file, which suits the usual case of a field campaign or a lab run that produces many at once.

You [import a file](../datasets/importing-records.md) from the dataset's samples, and the portal shows what each row would do before it writes anything. A finished import can be undone for as long as nobody has touched its records.

Programs can add samples too, through [the API](../api/changing-records.md).

## Editing a sample

You edit a sample from the panel that shows the part you want to change, on its page. Each of these opens a screen of its own:

| Part | Where you start | What it changes |
|---|---|---|
| Name, image, **Local ID**, status, location and the type's own fields | **Edit** in the header, or **Edit** on the type's panel or on **Location** | [Edit details](edit-details.md) |
| Notes, and the descriptions behind the **History** panel | **Edit** on **Notes** | [Descriptions](../editing-a-record/descriptions.md) |
| Keywords | **Edit** beside the keywords, or **Add keywords** | [Keywords](../editing-a-record/keywords.md) |
| Dates of collection, preparation, storage and the rest | **Edit** on **History** | [Key dates](../editing-a-record/key-dates.md) |
| IGSN, DOI | **Edit** beside **Identifiers** | [Identifiers](../editing-a-record/identifiers.md) |
| Who is credited | **Manage** on **People** | [Contributors](../contributors/contributors.md) |

You see an **Edit** control only when you may use its screen. You need the [**Can edit** level](../datasets/access.md#access-levels) on the sample, or on the dataset or project above it.

The sample's own screen refuses a field it cannot accept and shows what is wrong beside the field. Nothing is saved until every field is accepted.

A sample cannot move to another dataset, so the form has no dataset field.

## Custody status

The status says whether anyone can still examine the physical specimen. A sample starts as **Unknown**, which the page shows as **Status unknown** and explains as "Where the specimen is now has not been recorded." Set it when you know:

- **Available** means the specimen can be requested for further study.
- **In Use** means it is being worked on and may not be available.
- **Stored** means it is archived and can be retrieved.
- **Destroyed** means it no longer exists. Its data remains, and the page says "This specimen has been destroyed and can't be re-examined. Its record and measurements are kept."

The **Details** panel repeats the status with a line saying what it means for anyone hoping to re-examine the specimen.

## Parents and subsamples

A sample can be a subsample of another, such as a thin section cut from a rock or a subsample taken from a core. The sample it was cut from is its **Parent sample**. The **Related samples** panel on each page lists both directions, labels each one as **Parent sample** or **Subsample**, and names the other sample's dataset when it is a different one from this sample's.

The portal's pages show these links and do not edit them. Someone who administers the portal records them in its administration interface. A related sample in a dataset you may not open is never named. The panel counts it instead, as in "1 related sample belongs to a dataset that hasn't been published yet."

A sample can't be its own parent, and two samples can't be each other's parent.

## Locations

A sample's location is where it was taken. It is a latitude and a longitude in decimal degrees on the WGS 84 datum, with two optional extras:

- the **elevation**, in metres above mean sea level, where a negative number is below it
- the **uncertainty**, in metres, the distance within which the true place lies

Elevation and uncertainty need a location. Each sample holds its own location and does not share it with any other record. The page shows a map with the point marked, then the coordinates to five decimal places.

A [measurement made on a sample](../measurements/measurements.md#locations) can borrow the sample's location.

## Deleting a sample

A sample is [deleted like any other record](../editing-a-record/editing-a-record.md#deleting-a-record), with one rule of its own. It cannot be deleted while measurements have been made on it, so those go first.

:::{admonition} Samples without a location
:class: note

A sample with no location has an empty **Latitude** and **Longitude** in its table and is left out of its dataset's map coverage. The measurements made on it have no sample location to borrow either.
:::
