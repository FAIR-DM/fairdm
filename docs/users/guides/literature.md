# Literature

Find the papers behind a dataset, take them into your reference manager, and point your own dataset at the publication that describes it.

Your portal keeps one catalogue of the papers, reports, theses and books its datasets rely on. A reference is entered once and every dataset can point to it, so a reader can move from your data to the paper that explains it, and from the paper to the data. Anyone can read the catalogue without signing in. Adding, changing and deleting references needs a permission that portals usually give to their Data Curators. If you don't see **Add** on the catalogue, ask one of them to add the paper you need.

## Find a publication

1. Select **Literature** in the navigation menu.
2. Type in the box that says **Search titles, names, DOIs** and select **Search**. You can search by title, by the name of any author or editor, by the journal, by the citation key or by an identifier.
3. Narrow the table with **Type**, **Year** and **Language** if you need to. Ticking several types finds any of them, so ticking articles and chapters finds both. **Year** takes a range in **From** and **To**, and leaves out references with no date.
4. Select a column heading to sort by it. Select it again to reverse the order.
5. Select a title to open the reference.

A DOI finds its reference whether you paste it bare, with `https://doi.org/` in front or with `doi:` in front. The [search in the header](finding-records.md#search-from-anywhere) finds publications too, alongside every other kind of record.

## Cite a publication

Open the reference first. Where the catalogue has an address for the paper, select **Read online** to read it.

- **To take it into your reference manager**, use the buttons under **For a reference manager**. **BibTeX** suits LaTeX and most reference managers, **RIS** suits EndNote, Zotero and Mendeley, and **CSL JSON** suits writing tools that format citations themselves.
- **To paste a citation into a manuscript**, use the **Preview** bar at the foot of the window. Choose a citation style, then copy the citation or its in-text form.
- **To copy an identifier**, use the copy button beside it under **Find it**.

Select an author's name to see everything else of theirs in the catalogue.

## Link a publication

When a paper or report describes your dataset, make it the dataset's **Data publication**. Your dataset page then cites the paper, and readers are asked to cite it rather than the page. You need **Can edit** on the dataset, and the paper has to be in the catalogue already.

1. Open your dataset and select **Edit** in its header.
2. In **Data publication**, type at least two letters of the title, an author or the DOI.
3. Choose the paper from the list.
4. Select **Save & continue**.

A dataset has one data publication. Your dataset page can also list other publications related to it, such as papers that use the data, but those links are set by the people who run your portal.

## Add a reference

Only people with permission to add references see **Add** and **Import** on the catalogue. The editor needs JavaScript.

1. On the catalogue, select **Add**.
2. Paste what you have into the box that says **A DOI, ISBN, PubMed or arXiv id, a link, or a BibTeX or RIS entry**, and select **Find**. Put one on each line to add several at once. Each one is looked up and the rest filled in for you, and **Filled in from** names where the details came from.
3. To type a reference in by hand, select **or enter it yourself** and pick the **Reference type**.
4. Check the details. Authors go in the order the work lists them. To add a whole author list at once, paste it into a name box or select **Paste a list of names**. You'll find any field beyond the usual ones under **More details**.
5. Leave **Citation key** on automatic, or type your own. **How it will be cited** shows the result.
6. Select **Add to catalogue**.

Until you save, you see a warning about **Unsaved changes**.

## Import a bibliography

If your references already live in a reference manager, import them together instead of one by one.

1. Export a `.bib` or `.ris` file from your reference manager. The page tells you where the export is in Zotero, Mendeley, EndNote and Google Scholar.
2. On the catalogue, select **Import**.
3. Drop the file on the page, or choose it. The format is read from the file's name, so change **Read it as** if it's wrong.
4. Select **Preview the import**. Nothing is saved yet.
5. Look over the entries flagged as already in the catalogue. They're ticked to be skipped. Untick any that are a different reference, or use **Skip them all** or **Add them all**.
6. Select the button that says how many references will be added.

You then see how many references were created, skipped and failed. If you trust the file, **Import without a preview** skips the review and adds everything that's new.

## Change or delete one

1. Open the reference and select **Edit**.
2. Change what you need. If the reference has a DOI, the editor can check it against the record the DOI names and offer to refill fields from it.
3. Select **Save changes**.

To delete a reference, select **Delete** on its page and confirm. The confirmation page says **This deletes the reference for good.** and lists what goes with it. The authors themselves stay in the catalogue.

```{admonition} Deleting can unlink a dataset
:class: warning
If the reference is some dataset's **Data publication**, deleting it removes it from that dataset, and the dataset's citation goes back to citing the dataset page. Link the dataset to another reference first if it should keep one.
```
