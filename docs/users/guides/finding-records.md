# Finding records

Type part of a name, even with a typo, and you'll find the record you're after.

Your portal soon holds more projects, datasets, samples and measurements than anyone can scroll through. You search, filter and sort every list in the same way, so once you've used one you can use them all, and you can find any kind of record from any page with the search in the header. Whatever you narrow a list to stays in the page's address, so you can bookmark it or pass it on.

Everyone sees the same lists, signed in or not, so your own private and unpublished work [isn't in them](access.md#your-work-in-lists). You find it on **Home** once you've signed in, or with the search in the header, which finds private records you hold a level on.

## Search a list

1. Open the list you want from the navigation menu, such as **Datasets**.
2. Type in the search box and select **Search**.

You don't have to spell a word in full or get it exactly right. A word you type matches when it appears inside a field, when it starts a word, or when it's one letter off. `basa` and `basalr` both find a dataset about basalt, and capitals don't matter.

When you type several words, a record matches if any one of them does. Records that match more of your words, or match them more closely, come first. Only the first ten words you type count.

In each list, you search the fields that matter for its kind of record:

- **Projects**: name, portal ID and identifiers.
- **Datasets**: name, portal ID, identifiers, descriptions and keywords.
- **Samples and measurements**: name, local ID, portal ID and the extra fields that kind of sample or measurement has.
- **People and organizations**: name and other names they're known by.

```{admonition} Identifiers must be exact
:class: note
A portal ID or a local ID only matches when you type it exactly. A near miss would point to a different record, so you get no guesses.
```

The count above the list says how many records match, or **No results** when nothing does.

### How fast a search answers

The first page of a search comes back within 2 seconds. That was measured on a portal holding 25,000 samples, the largest kind of list, searching by a name cut short, a name with a letter wrong, a local ID and a word no name holds. Smaller portals answer faster. A test in the suite repeats the measurement and fails when a search takes longer.

The framework indexes the fields it searches for every kind of record. A field that a portal's own sample or measurement type adds to its search is not indexed, so searching it on a very large table is slower. Portal developers can index such a field: see the [portal developer guides](../../portal-developers/index.md).

## Filter a list

Filters keep only the records you care about, such as the datasets under one licence or the people in one country.

1. Choose a filter in the toolbar above the list. The ones you'll use most sit there.
2. For the rest, select **Filters**, set what you need and select **Apply**. **Clear** empties the panel.

Each filter you set appears under the toolbar as a button showing its name and value. Select one to remove it, or select **Clear all** to remove every filter at once. A record has to match every filter you set.

What you can filter by depends on the list. Projects offer status, owner, tags and contributor. Datasets offer licence and project. People offer city, country and affiliation, and organizations offer city and country.

## Sort a list

Choose an order from the sort control:

- **Name (A-Z)** or **Name (Z-A)**
- **Date added (newest first)** or **Date added (oldest first)**
- **Recently updated**, for projects and datasets
- **Country (A-Z)** or **Country (Z-A)**, for organizations

Choosing an order replaces the closest-match order a search gives you.

## Samples and measurements

Each kind of sample and each kind of measurement has a table of its own. Open **Samples** or **Measurements** in the navigation menu and choose a kind. Switch between kinds with the tabs above the table.

Search, filter and sort work as in any list, with two differences. You sort by selecting a column heading, and select it again to reverse the order. Some tables also offer **Status**, **Dataset** or **Sample** filters in the toolbar. To take the rows away in a file, use **Export** in the toolbar.

A measurement's **Sample** column reads **Not shown** when the sample belongs to a dataset you can't open yet.

## Search from anywhere

1. Select the search field in the header, or press Ctrl K (Cmd K on a Mac).
2. Type what you're looking for. You see up to four matches for each kind of record: projects, datasets, samples, measurements, people, organizations and literature.
3. Use the arrow keys to move and Enter to open a match. Esc closes the search.

To see more, select **See every result for** and your words. The results page groups matches by kind. Select **More in** and a kind to see all of that kind, or use **What to show** to keep only one kind. If nothing matches, try fewer words or part of a title.

The header search finds exactly what each list's own search would find, among the records you're allowed to open.

Visitors who haven't signed in can only search so often. If they go over the limit, they see **Too many searches. Try again in a moment.** Once you've signed in, there's no limit.

## Share a link

Every project, dataset, sample, measurement, person and organization has a **Permalink**, made from the portal's address and the record's portal ID. It keeps working when the record's name changes, so you can use it in a paper, an email or a lab notebook.

1. Open the project, dataset, sample or measurement.
2. Find **Permalink** among the record's **Details**.
3. Select the copy button beside it.

To share a narrowed list, copy the address from your browser's address bar after you've searched, filtered and sorted. Your colleague sees the same list, but only the records they're allowed to open, so it may be shorter than yours. Someone who follows a link to a private record they can't open sees a not-found page.
