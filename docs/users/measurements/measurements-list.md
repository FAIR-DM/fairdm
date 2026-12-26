# The measurements list

The measurements list is a table of every published measurement of one type, under tabs that switch between the portal's measurement types.

A portal registers its own measurement types, so it has one table for each type, and all of them are built the same way. This page describes the parts they share.

## Where to find it

Open **Measurements** in the navigation menu. It holds one entry for each measurement type the portal has registered, named with the type's plural name. A portal with no measurement types has no **Measurements** entry.

A type's table is at `/collections/measurements/` followed by the type's name in lowercase, such as `/collections/measurements/xrfmeasurement/`.

## Which rows it shows

The table lists the measurements held in published datasets, and the same rows for every visitor, signed in or not. Your own unpublished measurements are not mixed in.

## The toolbar

The toolbar sits above the table and holds:

- A row of tabs, one for each measurement type, each with its number of published records, most first. The tab of the type you are on is marked. A type with no published records has a tab with a count of 0.
- A search box. It looks in the measurement's name, Local ID and portal ID, and in the other fields the type lists for search.
- A filter for the measurement's dataset, which offers only published datasets.
- A filter for the sample the measurement was made on, which offers only samples in published datasets.
- An **Export** menu, where the portal allows it.
- A **Filters** button that opens the filter panel beside the table, with the number of filters applied.

### The filter panel

Every measurement type has **Measurement Type**, which reads **Any type** when nothing is chosen, **Description contains**, **Date after** and **Date before**. The two date filters take a year, a year and month, or a full date. A type adds one filter for each field it lists. A date field takes a range, a field with fixed choices takes a menu, a number field takes a range and a text field takes a text box.

## The table

Each row is one measurement. From the left, the columns are:

- A dataset icon with no heading, which stays in view while the table scrolls sideways. It links to the measurement's dataset, and a dataset you may not open leaves the icon without a link.
- **Name**, which links to the measurement's page and also stays in view.
- **Sample**, which links to the sample the measurement was made on. When the sample's dataset is not published the cell reads "Unpublished" and has no link.
- The type's own fields, in the order its registration lists them.
- **Latitude** and **Longitude**, in decimal degrees to five decimal places. They give the measurement's own location, or its sample's when it has none and you may open the sample. Both are empty otherwise.

A column heading sorts the table by that column. The table shows up to 100 rows a page, with a pager beneath it.

### When there are no rows

The table reads "No published" followed by the type's plural name and "yet", such as "No published XRF measurements yet".

## What you can do here

- [Open a measurement by choosing its name](measurements.md).
- Open the sample a measurement was made on, from its **Sample** cell.
- Switch to another type with the tabs. For samples, open **Samples** in the navigation menu.
- [Narrow the rows with the search box and the filters](../lists-and-search.md).
