# The dataset page

A dataset's page says what the dataset is, whether its data is published, under which licence, what it holds, when each step of its life happened and how to cite it.

Its heading is the dataset's name. Open it from a card on [the datasets list](datasets-list.md), from a project's page, from a link on a person's or organization's page, or by saving a new dataset. The dataset's portal ID after the portal's address also opens it, as `/` followed by the ID. The people who work on the dataset see more of the page than a visitor does, and the sections below say where.

Who may open the page depends on the dataset's visibility, its project and the level you hold on it. A private dataset answers a stranger as though it didn't exist, and so does a dataset in a private project, whatever its own visibility. Any other public dataset opens for everyone, but its samples and measurements stay hidden from everyone but its team until it is published. [Access](access.md) and [Publication](publication.md) explain both rules.

## The tabs

A row of tabs sits under the header:

- **Overview** is the page described here.
- **Contributors** lists the people and organizations credited on the dataset, on the [Contributors tab](../contributors/contributors-tab.md).
- **Samples** and **Measurements** list the dataset's records, in [tables by type](browse-samples-and-measurements.md). They are shown only to people who may see the records.

## The header

The header is a band in the dataset's colour. It shows:

- a **Dataset** badge and a badge for the dataset's state: **Published**, **Unpublished** for a public dataset whose data isn't published, or **Private**
- the dataset's name
- the dataset's creators, the people credited as Creator, each linked to their page
- a line of key facts: its **Project**, linked to its page and left out when the dataset has none or you may not see it, its **Licence** (a dash when none is chosen) and its DOI linked to doi.org when it has one
- the dataset's keywords
- a **Metadata** button, which opens the dataset's citation and its metadata in [other formats](../metadata-formats.md)
- a **Share** menu, which shares the dataset's permalink

The citation reads Creators (Year). Title. Publisher. Identifier. The year is the publication date, else the date it became available, else the year the dataset was added. The identifier is the DOI link or, with no DOI, the dataset's permalink. When the dataset has a data publication, the citation is of that publication and says to cite it and not the page. With neither a DOI nor a data publication, a note says the citation points at the page and will use the DOI once one is recorded.

A dataset with an image shows it filling the header's right-hand side, and above the header on a phone. Selecting it opens it at full size. A dataset without an image shows the dataset icon on a ruled grid.

People who may change the dataset also see an **Edit** button, which opens [Edit details](edit-details.md), and **Edit** beside the keywords, or **Add keywords** when there are none. There is no menu of editing screens. Each part of the dataset is edited from the panel that shows it.

## The notices

Notices appear above the header.

- People who may change a private dataset see "This dataset is private. Only people with access to it can open this page." with a **Change visibility** button that opens Edit details.
- On a public dataset that isn't published, people who may change it see "Anyone can read this description, but the records stay hidden until the dataset is published." Everyone else sees "The data in this dataset hasn't been published yet. You can read its description now, and the records open to everyone once the dataset is published."
- A dataset with a withdrawal date says "This dataset was withdrawn on" followed by the date, and "It is kept here so existing citations still resolve."

## The figures

Four figures sit along the foot of the header: **Samples**, **Measurements**, **Contributors** and **Related publications**. The sample and measurement figures link to their tabs and count the records you may see. When you may not see the dataset's records, the page leaves those two figures out. **Contributors** links to the Contributors tab, and **Related publications** to the panel of that name. The page never lists a sample or measurement itself.

## The content column

The wide column holds these panels, from the top:

- **Descriptions** shows the dataset's descriptions, with a tab for each type when there are several. Long text folds behind **Read more**. With none, the panel is titled **About** and says "No description has been added yet." People who may change the dataset see an explanation and a **Write a description** button instead.
- **Timeline** shows the dataset's key dates in the order they happened: Collected with its end date or "ongoing", Added to the portal, Submitted, Published, Available from and Withdrawn. A step with no date is left out, except Added to the portal, which is always there. Until a publication date is recorded, **Published** still appears, as "Not yet" while the data isn't published. A date appears as precisely as it was entered, as a day, a month and year, or a year.
- **What it holds** appears while the dataset holds no samples or measurements. It says so and offers people who may import into the dataset an **Import data** button. Once the dataset holds records, the panel shows **Records by type**, a bar for each sample and measurement type with its count, and **Growth**, a line chart of the running total by month that needs records from two months or more. Both are left out when you may not see the dataset's records.
- **Where the samples come from** is a map of every sample you may open that has a location, grouped into numbered clusters where they crowd. Select a cluster to zoom in and a point to see the sample's name, type and dataset. It says how many samples are mapped and how many have no location. It is left out when no sample has a location, and when you may not see the records.
- **Recent activity** lists the newest eight things that happened to the dataset, grouped by day: that it was created, published or edited, that someone joined it, and how many samples and measurements were added. You see the sample and measurement counts only while you may see the dataset's records. **See all** opens the full list. Changes to keywords and tags, and changes to a sample's or measurement's own details, are not shown.

## The side column

The narrow column holds these panels, from the top:

- **Ready to publish?** is for people who may change the dataset, and it stays until the dataset is both public and published. A ring shows how many of ten items are in place, and the panel says "Everything required is in place." or how many required items are missing. Each missing item has a **Fix** link where a screen fixes it, and the recommended items are marked "recommended". The [items](datasets.md#what-complete-means) follow what a repository needs. Beside the list sits a **Publish** button that is [disabled](publication.md#visibility-and-publication).
- **Details** holds the dataset's facts in sections. A fact with no value shows a dash. The first section gives the **Project** with a note such as "2 other datasets in this project", the **Licence** linked to its text, which reads "None chosen yet" with a warning when none is chosen, and **Last updated**. **Identifiers** gives the DOI, the **Portal ID** and the **Permalink**, each with a button that copies it. People who may delete the dataset see **Delete this dataset** as the last line.
- **People** names everyone credited on the dataset. The first six appear with their roles and organization, up to ten more as faces, and a link counts the rest. **See all** opens the **Contributors** tab, and managers see **Manage** instead. With nobody credited it says "No one is credited yet."
- **Related publications** counts the literature linked to the dataset. Each entry says how it relates, such as "Describes this dataset", with its year and its title linked to its DOI. With none, people who may change the dataset see "No publications linked. The paper that describes this data is the one reusers look for first." and everyone else sees "No publications are linked to this dataset."

## What you can do here

- [Change the dataset's own fields](edit-details.md) with **Edit** in the header.
- [Write the descriptions](../editing-a-record/editing-a-record.md), add keywords, record dates and a DOI from the panel that shows each.
- [Credit people](../contributors/contributors.md) and [decide who may open the dataset](access.md) from **Contributors**.
- [Add records with **Import data**](importing-records.md).
- [Delete the dataset with **Delete this dataset**](../editing-a-record/editing-a-record.md).
