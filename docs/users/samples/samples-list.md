# The samples list

The samples list is a table of every published sample of one type, under tabs that switch between the portal's sample types.

A portal registers its own sample types, so it has one table for each type, and all of them are built the same way. This page describes the parts they share.

## Where to find it

Open **Samples** in the navigation menu. It holds one entry for each sample type the portal has registered, named with the type's plural name. A portal with no sample types has no **Samples** entry.

A type's table is at `/collections/samples/` followed by the type's name in lowercase, such as `/collections/samples/rocksample/`.

## Which rows it shows

The table lists the samples held in published datasets, and the same rows for every visitor, signed in or not. Your own unpublished samples are not mixed in.

## The toolbar

The toolbar sits above the table and holds:

- A row of tabs, one for each sample type, each with its number of published records, most first. The tab of the type you are on is marked. A type with no published records has a tab with a count of 0.
- A search box. It looks in the sample's name, Local ID and portal ID, and in the other fields the type lists for search.
- A status filter, which narrows the rows to one custody status. A type whose filters leave it out does not show it.
- A filter for the sample's dataset, which offers only published datasets.
- An **Export** menu, where the portal allows it.
- A **Filters** button that opens the filter panel beside the table, with the number of filters applied.

### The filter panel

Every sample type has **Description contains**, **Date after**, **Date before** and a filter for the sample type. **Date after** and **Date before** take a year, a year and month, or a full date. A type adds one filter for each field it lists. A date field takes a range, a field with fixed choices takes a menu, a number field takes a range and a text field takes a text box.

## The table

Each row is one sample. From the left, the columns are:

- A dataset icon with no heading, which stays in view while the table scrolls sideways. It links to the sample's dataset, and a dataset you may not open leaves the icon without a link.
- **Name**, which links to the sample's page and also stays in view.
- The type's own fields, in the order its registration lists them.
- **Latitude** and **Longitude**, in decimal degrees to five decimal places. Both are empty for a sample with no location.

A column heading sorts the table by that column. The table shows up to 100 rows a page, with a pager beneath it.

### When there are no rows

The table reads "No published" followed by the type's plural name and "yet", such as "No published rock samples yet".

## What you can do here

- [Open a sample by choosing its name](samples.md).
- Switch to another type with the tabs. For measurements, open **Measurements** in the navigation menu.
- [Narrow the rows with the search box and the filters](../lists-and-search.md).
