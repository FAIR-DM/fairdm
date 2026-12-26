# The sample page

A sample's page gathers what the portal holds about one sample: its status, history, measurements, location, related samples and credits.

The heading is the sample's name. Every sample type's page shows the parts below, and a type can add panels of its own.

## Where to find it

Choose a sample's name in [the samples list](samples-list.md), in the **Measured on** panel of [a measurement's page](../measurements/measurement-page.md), or in the **Related samples** panel of another sample's page.

The address is `/samples/` followed by the sample's portal ID. The portal ID alone after the portal's address, such as `/` followed by the portal ID, is the sample's permalink and opens the same page. An older link ending in `/overview/` leads here too. The page has three tabs: **Overview**, which this page describes, **Contributors**, described in [Contributors](../contributors/contributors-tab.md), and **Measurements**.

## Notices

Notices appear above the header.

- A destroyed sample shows "This specimen has been destroyed and can't be re-examined. Its record and measurements are kept."
- A sample whose dataset is not public shows "Only people with access to this dataset can see this sample until it is published."

## The header

The header is a band in the sample's colour. An image fills its right-hand side, and on a phone it becomes a banner above the header. A sample with no image shows the sample icon on a ruled grid. The header shows:

- The sample's type as a badge. When the portal describes the type, the badge is a button headed "About" and the type's name, which opens a dialog you close with **Close**.
- The custody status as a second badge: **Available**, **In Use**, **Stored**, **Destroyed**, or **Status unknown**.
- The sample's name.
- A line of key facts: the **Dataset**, linked, the **Local ID** when it has one, its IGSN or DOI when it has one that resolves, and **Taken at** with the coordinates to four decimal places when it has a location.
- Its keywords as badges, with **Edit** beside them, or **Add keywords** when there are none.
- The buttons **Metadata**, **Share** and, when you may change the sample, **Edit**.

**Metadata** opens the sample's metadata and its citation in other formats. **Share** opens a menu headed "Share this page" with Facebook, X / Twitter, Reddit, Pinterest, **Email** and **Copy link**, and every choice shares the sample's permalink.

## Sample at a glance

Three figures along the foot of the header: **Measurements**, **Related samples** and **People credited**. Each is a count, and each shows 0 when there is nothing to count. The related samples figure carries a line such as "1 parent · 2 subsamples", or "None recorded".

## Notes

A panel headed **Notes** shows the sample's description of type Other. It is left out when the sample has none.

## History

A panel headed **History** lays the sample's life out as a timeline with the date on the left of each step. Each step combines a date, the people credited in the matching role and the matching description:

| Step | Date | Role | Description |
|---|---|---|---|
| Created | Creation date | none | none |
| Collected | Collection date | Collector | Collection |
| Prepared | Preparation date | Preparer | Preparation |
| Archived | Storage date | Archivist | Storage |
| Returned | Return date | none | none |
| Restored | Restoration date | Restorer | none |
| Destroyed | Destruction date | Destroyer | Destruction |

Steps with a date come first, in date order, and the others follow. A date recorded only to the year or month is shown as recorded.

### When nothing is recorded

A person who may change the dataset reads "Nothing is recorded about how this specimen was collected, prepared or stored. Those dates and notes are what lets someone else trust and reuse its measurements." Anyone else reads "No history has been recorded for this specimen."

## Measurements

A panel headed **Measurements** lists the measurements made on the sample, newest first, with a count beside the heading. Each row has the measurement's name, its type, the date it was added and, when it belongs to another dataset, that dataset's name. The panel lists the first thirty and says "and" followed by a count and "more" for the rest. **See all** opens the **Measurements** tab. You see only measurements whose own dataset you may see.

When the measurements are of more than one type, a row of buttons filters the list: **All**, then one button for each type with its count, the most measured type first.

With none, the panel reads "No measurements have been made on this sample yet."

## The type's own panels

A sample type can add panels to the wide column above **Notes**. They usually show properties, each a label over its value, with a dash where nothing is recorded. A type that adds nothing shows nothing here.

## Location

A panel headed **Location** sits at the top of the side column. It shows a map with the point marked, then **Latitude** and **Longitude** to five decimal places, and **Elevation** and **Uncertainty** in metres when they are recorded. The coordinates are decimal degrees in WGS 84. The map's tile credits sit behind the (i) button in its corner.

With no location it reads "No location has been recorded for this sample."

## Details

A panel headed **Details** holds the sample's facts, with a dash where a fact has no value. The first section has one row each for:

- **Project**, when the sample's project is visible to you.
- **Dataset**.
- **Licence**, from the dataset. A dataset with no licence shows "None chosen yet" with the note "Nobody can safely reuse this data until a licence is chosen."
- **Status**, with a line saying what the status means.
- **Added** and **Last updated**.

**Identifiers** follows. It lists each identifier the sample carries with its type, and a DOI or IGSN that starts with `10.` links to doi.org. Below them are the **Local ID** when it has one, the **Portal ID** and the **Permalink**, each with a button that copies it. Whoever may delete the sample sees **Delete this sample** as the last line.

## Citation

The **Citation**, **BibTeX** and **RIS** tabs of the **Metadata** window give the citation. The sample is cited by the people credited as Collector, the year of its collection date or the year it was added, its name and type, and its IGSN link or its permalink when it has no IGSN. A sample with no IGSN reads "This sample has no IGSN, so the citation points at this page. An IGSN gives the physical specimen an identifier that outlives the portal."

## Related samples

A panel headed **Related samples** lists the samples this one is a parent or a subsample of, with the relation (**Parent sample** or **Subsample**) and the other sample's dataset when it differs. A count sits beside the heading.

A sample in a dataset you may not see is not named. The panel counts it, as in "1 related sample belongs to a dataset that hasn't been published yet." With nothing related it reads "No related samples have been recorded."

## People

A panel headed **People** names the first six people credited with their roles and the organization they are credited from, then up to ten more as faces, each linked to their page, and counts the rest. With nobody credited it reads "No one is credited yet."

## What you can do here

- [Cite the sample, copy its citation, or share the page](../metadata-formats.md).
- Open the sample's dataset, project, related samples and measurements from the header and the panels.
- [See everyone credited](../contributors/contributors.md) with **See all** on **People**, and change who is credited with **Manage**.
- Change the sample from the **Edit** on the panel that shows each part, as [Editing a sample](samples.md#editing-a-sample) lists.
- [Delete it with **Delete this sample**](../editing-a-record/editing-a-record.md#deleting-a-record).
