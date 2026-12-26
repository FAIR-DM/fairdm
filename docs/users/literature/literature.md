# Literature

A portal keeps one catalogue of the publications its datasets rely on, so a paper is entered once and cited wherever it matters.

Every dataset sits within a research story told in papers, reports and theses. The catalogue holds those references in one place, with their authors, journals, identifiers and abstracts, so a reader can move from a dataset to the paper that describes it and a reference manager can take the paper away. Anyone can read the catalogue. Adding, changing and deleting references needs a permission that a portal gives to its Data Curators, so most of this guide is for them.

## Find a publication

Choose **Literature** in the navigation menu to open [the publications list](publications-list.md). It shows a table with one row for each reference. Type in the search box and choose **Search** to find a reference by its title, its citation key, the journal, the name of any author or editor, or an identifier. A DOI pasted with its `https://doi.org/` address or a `doi:` label in front finds the reference that stores the bare DOI.

The **Type**, **Year** and **Language** menus narrow the table. **Type** and **Language** are tick lists that show how many references each value holds, and ticking several widens the match, so "articles or chapters" finds both. **Year** takes a range, such as 2019 to 2023, and leaves out references with no issued date. Select a column heading to sort by it, and again to reverse the order. The search works as every [list in the portal](../lists-and-search.md) does, and the header search finds publications too.

Choose a title to open [the publication page](publication-page.md). It shows the reference in full and offers it for download as BibTeX, RIS or CSL JSON, for your reference manager.

## Link a dataset

A dataset names the publication that describes it as its **Data publication**. Open the dataset's **Edit details** screen, choose a reference in the **Data publication** field and save. The field searches the catalogue by title, authors or DOI after you type two letters, and it is empty by default. A dataset has one data publication, and the dataset's page then cites it.

A dataset's page lists other publications related to it too, each worded from the publication's side, such as one that refers to the dataset. Those relations are set by a portal's administrators and not on the page.

If the publication is not in the catalogue yet, a Data Curator adds it first.

## Add a reference

You need the permission to add references. When you have it, the publications list shows **Add** and **Import**. Without it, the buttons are not drawn, and opening their addresses is refused.

1. Choose **Add**. The page is headed **Add a reference**.
2. Paste what you have into the box that reads **A DOI, ISBN, PubMed or arXiv id, a link, or a BibTeX or RIS entry**, and choose **Find**. To add several at once, put one on each line. The portal looks each one up and fills in the rest, with a line **Filled in from** naming the source.
3. To type it yourself instead, choose **or enter it yourself** and pick the **Reference type**.
4. Check the fields. The title, the credited people in the order the work lists them, the journal or publisher, the date, the identifiers and the abstract all sit on the page, and anything else the type holds is under **More details**. Paste a whole author list into a name box, or choose **Paste a list of names**, to add everyone at once.
5. Leave **Citation key** on **automatic**, or type your own. The line **How it will be cited** shows the result.
6. Choose **Add to catalogue**. The page warns **Unsaved changes** until you do, and Ctrl S saves.

The page needs JavaScript. Without it, it says so and cannot add or change a reference.

## Import a bibliography

To bring in a whole bibliography from a reference manager, choose **Import** instead of adding each one.

1. Export a `.bib` or `.ris` file from your reference manager. The page lists where to find the export in Zotero, Mendeley, EndNote and Google Scholar.
2. Drop the file on the page, or choose one. The format is chosen from the file's name, and **Read it as** lets you change it.
3. Choose **Preview the import**. The **Review import** page shows what the file holds, with counts of new, flagged, skipped and failed entries. Nothing is saved yet.
4. Entries the catalogue already holds are flagged and ticked to be skipped. Untick any that are not the same reference. **Review them**, **Skip them all** or **Add them all** works on the flagged ones together.
5. Choose the **Add** button that names how many references will be added. The **Import finished** page reports how many were created, skipped and failed, with **Back to the catalogue** and **Import another file**.

**Import without a preview** skips step 3 and adds everything that is new.

## Change or delete

On a publication page, **Edit** opens the same editor, headed **Edit reference**, with **Save changes** in place of **Add to catalogue**. A line **Check it over, then save.** reminds you to look. A reference with a DOI can be checked against the record the DOI names, and the editor offers to refill fields from it.

**Delete** on the page, or **Delete this reference** in the editor, opens **Delete reference**. It says **This deletes the reference for good.** and lists the credited names, dates and identifiers that go with it. The people themselves stay in the catalogue. Confirming shows **Reference deleted.**

```{admonition} Deleting can unlink a dataset
:class: warning
A reference that is a dataset's **Data publication** is removed from that dataset when you delete it, and the dataset's citation falls back to the portal's own citation. Link another reference first if you want the dataset to keep one.
```
