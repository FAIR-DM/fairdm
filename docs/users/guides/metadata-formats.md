# Metadata formats

When a repository, a reference manager or a colleague's script needs your record's details in its own format, you can copy them straight from the record's page.

You describe a project, dataset, sample or measurement once, and you can take that description in several formats. You might need a citation for a manuscript, a BibTeX entry for your reference manager, or the DataCite metadata a data repository will ask for when it registers a DOI. Each one is a few clicks from the record's page, and you never convert anything by hand.

## Pick a format

Choose the format by what you'll do with it:

- **Citation** gives you the citation as it would appear in a reference list, ready to paste into a manuscript.
- **BibTeX** or **RIS** load the record into a reference manager. BibTeX suits LaTeX, and RIS suits EndNote, Zotero and Mendeley.
- **DataCite JSON** or **DataCite XML** is what a data repository reads when it registers a DOI. Use it to check what a repository would receive.
- **JSON-LD** is the description search engines, such as Google Dataset Search, read.
- **JSON** is everything the portal holds on the record, as its API gives it.

Projects, datasets, samples and measurements offer [all seven formats](../reference/metadata-formats.md). People and organizations offer **JSON**, **JSON-LD** and **DataCite JSON**.

## Copy or download

You can read a record's metadata whenever you can open its page, signed in or not.

1. Open the record and select **Metadata** in the page's header. The window opens on the format you used last, or on **JSON** the first time.
2. Select a format in the row of tabs. A line under the tabs says what the format is for, and **About the format** opens its published specification where it has one.
3. Use the text:
   - **Copy** puts it on your clipboard. **Copied** appears when it's there.
   - **Download** saves it as a file named after the record, such as `lake-aurelia-cores.bib`.
   - **Open** shows it on its own in a new tab.

The file's name is the record's name in lower case with hyphens, cut short at 60 characters. A record whose name has no letters or numbers is named by its portal ID instead.

The **Citation** format gives the same text as the citation on the record's page. When the citation points to the portal page because the record has no DOI, the window says so. Once you add a [DOI](publication.md#dois), the citation points to it instead.

If a format won't load, you're told why, for example **Too many requests just now. Try again in a minute.**, and offered **Try again**. The other tabs keep working.

## Link to a format

You can send someone a link that opens the record's page with its metadata already showing, for example a link to your dataset's DataCite XML for a repository's curator.

1. Open the record's metadata and select the format.
2. Copy the address from your browser's address bar.

Selecting a tab adds the format to the address, such as `#metadata-datacite-xml` at the end of your dataset's address. Whoever follows the link sees the page with that format open. A link ending `#cite` opens the citation.

## For scripts and repositories

Under the format's description you'll find the address a program can fetch the same text from. Select the copy button beside it to copy the address rather than the text. A harvester or a colleague's code can then read your record in that format without anyone opening the page, and your own scripts can [fetch any format](using-the-api.md) the same way.

Search engines read your record too. Every public record's page carries its **JSON-LD** description, which is how a public dataset can turn up in Google Dataset Search.

```{admonition} Private records stay private
:class: note
None of this opens a private record. A program asking for the metadata of a record it can't open gets the same not-found answer a person does, and private records never appear in the list the portal gives search engines. The **JSON** and **JSON-LD** formats never include anyone's email address.
```
