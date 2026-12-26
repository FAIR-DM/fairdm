# Lists and search

Every list in the portal searches, filters and sorts the same way, and the search in the header finds a record from any page.

A portal holds more records than anyone reads in one sitting, so each list gives you a few controls to cut it down. The lists of projects, datasets, people and organizations show cards. The lists of one kind of sample or measurement show a table. Both put a search box, a count and the filters at the top, and both keep what you chose in the page's address, so you can bookmark or send a narrowed list.

## What a list shows

The lists of projects and datasets show public records only, and leave out a dataset inside a private project. The tables of samples and measurements go one step further: they list only records of published datasets, and leave out records in a private project. The [publication guide](datasets/publication.md) says what publishing means. Your own private records are on your [dashboard](home.md), and the header search also finds the private records you hold a level on.

Above the results, the toolbar holds the search box, a count and the controls. The count reads, for example, `12 datasets` while nothing is applied. Once you search or filter it reads `3 results`, or **No results** when nothing matches. When a list has more than one page, the foot shows **Showing** a range **of** the total, with page numbers, or two buttons and the page count on a narrow screen.

## Search tolerates typing

Type in the search box and choose **Search**. The list matches each word you typed against the words in the record's searchable fields. A word matches when it appears inside a field, when it is the start of a word, or when it is a word with a letter wrong. `basa` and `basalr` both find a dataset about basalt. Case does not matter.

When you type several words, a record matches if any of them matches, and records that match more of your words, or match closer, come first. The portal reads the first ten words you type.

Each kind of record searches its own fields:

| List | What the search reads |
| --- | --- |
| Projects | Name, portal ID, external identifiers |
| Datasets | Name, portal ID, external identifiers, descriptions, keywords |
| Samples | Name, local ID, portal ID, and any fields the sample type adds |
| Measurements | Name, local ID, portal ID, and any fields the measurement type adds |
| People | Name, alternative names |
| Organizations | Name, alternative names |

```{admonition} Identifiers match exactly
:class: note
A portal ID and a local ID match only as text you typed, never as something close. A mistyped identifier would name another record, so the search does not guess.
```

The same search runs behind the API's `q` parameter, so a script finds what you find. The [reading records guide](api/reading-records.md) shows it.

## Filters and sorting

The filters depend on the kind of record. A list of projects offers status, owner, tags and contributor, a list of datasets offers licence and project, a list of people offers city, country and affiliation, and a list of organizations offers city and country. The most used filters sit in the toolbar. The **Filters** button opens a panel with the rest. Choose **Apply** to use what you set there, and **Clear** to empty the panel.

Every filter you apply appears under the toolbar as a button that reads its name and value. Choose one to remove it. When more than one is applied, **Clear all** removes them together. Filters combine, so a record must match all of them.

The sort control orders the list by:

- **Name (A-Z)** or **Name (Z-A)**
- **Date added (newest first)** or **Date added (oldest first)**
- **Recently updated**, on the lists of projects and datasets
- **Country (A-Z)** or **Country (Z-A)**, on the list of organizations

A sort you choose replaces the search's closest-first order. In a table of samples or measurements you sort by selecting a column heading, and selecting it again reverses the order.

## Tables of one kind

The portal makes one table for every kind of sample and every kind of measurement it holds. Open **Samples** or **Measurements** in the navigation menu and choose a kind, or choose a row in the **Samples and measurements** section of [Home](home.md). A row of tabs above a table moves between the kinds of the same sort, and each tab carries the number of published records of that kind. The table's address is `collections/samples/` or `collections/measurements/` followed by the kind's name, and anyone may open it.

A table's toolbar holds a **Search** box and, depending on the kind, a **Status** menu that starts at **Any status**, and a **Dataset** or **Sample** filter. The **Filters** button holds the rest, such as the type and the dates. A table shows up to 100 records a page.

Its columns depend on the kind. A **Name** column links to the record's page, and a column with only a dataset icon links to the record's dataset, unless that dataset is private. **Latitude** and **Longitude** show the record's location and cannot be sorted. A measurement table also has **Sample**, which links to the measurement's sample when the sample's dataset is published and reads **Unpublished** when it is not. An **Export** menu in the toolbar downloads the rows. A kind with no published record shows **No published** and the plural name followed by **yet**, and a search that matches nothing shows **No** and the plural name followed by **match**, with **Try other words or fewer filters.** and a **Clear all** button.

## Searching from the header

The header search finds a record of any kind from any page. Choose the search field in the header or press Ctrl K, or Cmd K on a Mac, and type. Before you type, the dialog lists what it searches: projects, datasets, samples, measurements, people, organizations and literature. As you type, it shows up to four matches for each kind. Move with the arrow keys, press Enter to open a result and Esc to close the dialog.

Choose **See every result for** your words to open the **Search** page. It groups the results by kind, six in each group, with a link such as **More in** and the kind's name to see all of that group, 20 to a page. The row of choices headed **What to show** narrows the page to **Everything** or to one kind. When nothing matches, the page reads **Nothing found for** your words and **Try a different word, or part of a title.**

The header search runs each kind's own list search over the records you may open, so it never finds a record that the list of that kind would not, and it never ranks differently. The fields in the table above are the fields it reads. [Literature](literature/literature.md#find-a-publication) is searched by title, names, identifiers and DOIs.

A visitor who is not signed in may by default search 30 times a minute from the page, 120 times a minute from the dialog and 1,000 times a day. Past a limit the page answers **Too many searches. Try again in a moment.** A signed-in person has no limit.

## Permanent links

Every project, dataset, sample, measurement, person and organization has a link made of the portal's address and the record's portal ID, such as `https://portal.example.org/dV4DYUk6ohGJdizhxJotoZ8/`. It sends whoever follows it to the record's page. The record's page shows it as **Permalink**, with a copy button, and the **Share** button in the page's header shares it. Use it in a paper, a message or a script. A link to a record you may not open answers as if the record did not exist.

The address of a list with a search, filters and a sort is a link as well. Copy it from the address bar to give a colleague the same narrowed list. They see the records they may open, which can differ from yours.
