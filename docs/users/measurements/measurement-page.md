# The measurement page

A measurement's page gathers what the portal holds about one measurement: its result, how it was made, the sample it was made on and the people credited for it.

The heading is the measurement's name, or its portal ID when it has no name. Every measurement type's page shows the parts below, and a type can add panels of its own.

## Where to find it

Choose a measurement's name in [the measurements list](measurements-list.md), in the **Measurements** panel of [a sample's page](../samples/sample-page.md), or in the **Other measurements on this sample** panel of another measurement's page.

The address is `/measurements/` followed by the measurement's portal ID. The portal ID alone after the portal's address, such as `/` followed by the portal ID, is the measurement's permalink and opens the same page. The page has two tabs: **Overview**, which this page describes, and **Contributors**, described in [Contributors](../contributors/contributors-tab.md).

## Notices

A measurement whose dataset is not public shows, above the header, "Only people with access to this dataset can see this measurement until it is published."

## The header

The header is a band in the measurement's colour. An image fills its right-hand side, and on a phone it becomes a banner above the header. A measurement with no image shows the measurement icon on a ruled grid. The header shows:

- The measurement's type as a badge. When the portal describes the type, the badge is a button headed "About" and the type's name, which opens a dialog you close with **Close**.
- The measurement's name, or its portal ID.
- A line of key facts, each a link: **Measured on** the sample when you may open it, the **Dataset**, and the first identifier that resolves, such as a DOI, labelled with its type.
- Its keywords as badges, with **Edit** beside them, or **Add keywords** when there are none.
- The buttons **Metadata**, **Share** and, when you may change the measurement, **Edit**.

**Metadata** opens the measurement's metadata and its citation in other formats. **Share** opens a menu headed "Share this page" with Facebook, X / Twitter, Reddit, Pinterest, **Email** and **Copy link**, and every choice shares the measurement's permalink.

## Result

The foot of the header shows the measurement's result under **Result**: the value in large type, with its uncertainty and units when the type records them. It appears when the type defines a value. A type that records its result another way draws it here in its own form, with notes such as a detection limit beside the value.

## The type's own panels

A measurement type can add panels to the wide column above the procedure. They usually show properties, each a label over its value, with a dash where nothing is recorded. A type that adds nothing shows nothing here.

## How it was measured

A panel headed **How it was measured** lays the procedure out as a timeline with the date on the left of each step. Each step combines a date, the people credited in the matching role and the matching description:

| Step | Date | Role | Description |
|---|---|---|---|
| Set up | Setup date | Preparation | Preparation |
| Measured | none | Collection | Conditions |
| Taken down | Tear down date | none | Tear Down |

Steps with a date come first, in date order, and the others follow. A date recorded only to the year or month is shown as recorded.

### When nothing is recorded

A person who may change the measurement's dataset reads "Nothing is recorded about how this measurement was made. The setup and conditions are what let someone else judge whether the value is comparable with theirs." Anyone else reads "No details of how this measurement was made have been recorded."

## Notes

A panel headed **Notes** shows the measurement's description of type Other. It is left out when there is none.

## Measured on

A panel headed **Measured on** shows the sample the measurement was made on as a small version of the sample's own header: its image or icon, its type, its status badge, its name as a link, its local ID and its dataset.

- When the sample's dataset is not published you cannot open the sample, and the panel reads "The sample this was measured on belongs to a dataset that hasn't been published yet."
- When you may open the sample and it is in a different dataset from the measurement, a note adds "This measurement and its sample are recorded in different datasets. That's normal when one group measures specimens another group collected."

## Other measurements here

A panel headed **Other measurements on this sample** lists the other measurements made on the same sample, newest first, with a count beside the heading. The columns are **Measurement**, **Type**, **Dataset** ("This dataset" when it is the measurement's own) and **Added**. On a phone each row becomes a short entry. The table lists the first twelve, and "and" followed by a count and "more" stands for the rest. When you may open the sample, **See all** opens the sample's **Measurements** tab. You see only measurements whose own dataset you may see. The panel is left out when there are none.

## Citation

The **Citation**, **BibTeX** and **RIS** tabs of the **Metadata** window give the citation. The measurement is cited by the people credited with the Collection role, the year of its setup date or the year it was added, its name, its type and the sample, and its DOI link or its permalink when it has no DOI.

A measurement with no DOI reads "Most measurements are cited through their dataset. This citation points at this page." with a **Cite the dataset** link that opens the dataset's citation.

## Location

A panel at the top of the side column shows where the measurement was made.

- A measurement with a location of its own gets a panel headed **Where it was measured**, with a map and the coordinates.
- A measurement with none shows its sample's location under **Where the sample was taken**, when you may open the sample and the sample has one.
- With no location to show, the panel reads "No location has been recorded for the sample." or, when you may not open the sample, "The sample belongs to a dataset that has not been published, so its location is not shown."

The coordinates are **Latitude** and **Longitude** in decimal degrees (WGS 84) to five decimal places, then **Elevation** and **Uncertainty** in metres when they are recorded. The map's tile credits sit behind the (i) button in its corner.

## Details

A panel headed **Details** holds the measurement's facts, with a dash where a fact has no value. The first section has one row each for:

- **Project**, when the measurement's project is visible to you.
- **Dataset**.
- **Licence**, from the dataset. A dataset with no licence shows "None chosen yet" with the note "Nobody can safely reuse this data until a licence is chosen."
- **Added** and **Last updated**.

**Identifiers** follows. It lists each identifier the measurement carries with its type, and a DOI that starts with `10.` links to doi.org. Below them are the **Local ID** when it has one, the **Portal ID** and the **Permalink**, each with a button that copies it. Whoever may delete the measurement sees **Delete this measurement** as the last line.

## People

A panel headed **People** names the first six people credited with their roles and the organization they are credited from, then up to ten more as faces, each linked to their page, and counts the rest. With nobody credited it reads "No one is credited yet."

## What you can do here

- [Cite the measurement, copy its citation, or share the page](../metadata-formats.md).
- Open the measurement's sample, dataset and project, and the other measurements on the sample.
- [See everyone credited](../contributors/contributors.md) with **See all** on **People**, and change who is credited with **Manage**.
- Change the measurement from the **Edit** on the panel that shows each part, as [Editing a measurement](measurements.md#editing-a-measurement) lists.
- [Delete it with **Delete this measurement**](../editing-a-record/editing-a-record.md#deleting-a-record).
