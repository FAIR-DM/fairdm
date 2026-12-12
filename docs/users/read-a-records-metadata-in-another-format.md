# How to read a record's metadata in another format

A record's page can show the record as DataCite, JSON-LD, a BibTeX entry or one of the other formats the portal writes. Use it when you need the record in the form a repository, a search engine or a reference manager reads, or when you want to copy a citation.

## Before you start

- Open the page of a project, dataset, sample, measurement, person or organization. Anyone who can see the page can read its metadata, signed in or not.
- A person or an organization offers JSON, JSON-LD and DataCite JSON. The other kinds offer DataCite XML and the citation formats as well.

## Steps

1. Choose **Metadata** in the page's header, beside **Cite** and **Share**. A window opens on the format you used last, or on JSON the first time.
2. Choose a format in the row of tabs. The row scrolls sideways when the formats do not fit, and the tab you chose stays in view. A line separates the JSON formats, the XML format and the citation formats.
3. Read what the format is for under the tabs. The address under it is where a program gets the same text. Where the format has a published specification, choose **About the format** to open it.
4. To use the text, choose one of:
   - **Copy** to put the whole text on your clipboard. **Copied** appears when it is there.
   - **Download** to save it as a file named after the record's identifier.
   - **Open** to see the text at its own address in a new tab.
   - the copy button beside the address, to copy the address and not the text.

If a format cannot be loaded, the window says so and offers **Try again**. The other tabs keep working.

## Share a link to a format

Add a fragment to the page's address, and whoever follows it sees the viewer open on that format:

- `#metadata-<key>` opens the format with that key, such as the dataset address followed by `#metadata-datacite-xml`. The keys are `json`, `jsonld`, `datacite`, `datacite-xml`, `text`, `bibtex` and `ris`.
- `#cite` opens the citation.
- A key the record does not have leaves the viewer closed and shows the page.

Choosing a tab writes its fragment into the address bar, so copying the address gives you the link.

## The result

You have the record's metadata in the format you chose, the same text a program gets from the address under the tabs. To get it from a script, see [How to read a record in another metadata format](api/read-a-record-in-another-format.md).
