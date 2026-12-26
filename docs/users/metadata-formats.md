# Metadata formats

Any record page can hand you its metadata in the form a repository, a search engine or a reference manager reads, and a portal offers the same forms to programs without your help.

A project, a dataset, a sample, a measurement, a person and an organization each hold the same facts once, and the portal writes them out in several formats. You choose a format when you need to paste a citation into a manuscript, load a record into Zotero, or check what a data publisher would receive. A program asks for the same text from an address, so you never convert anything by hand.

## The formats

A record offers the formats of its kind. A person or an organization offers the first three. The other four kinds offer all seven.

| Format | What it is for | Kinds |
| --- | --- | --- |
| **JSON** | Everything the portal holds on the record, as its API serves it. | All |
| **JSON-LD** | schema.org, the form search engines and Google Dataset Search read. | All |
| **DataCite JSON** | The metadata a DOI is registered with, as JSON. | All |
| **DataCite XML** | The same metadata as XML, the form repositories harvest. | Project, dataset, sample, measurement |
| **Citation** | The citation as a reader writes it, to paste into a reference list. | Project, dataset, sample, measurement |
| **BibTeX** | The citation, for LaTeX and most reference managers. | Project, dataset, sample, measurement |
| **RIS** | The citation, for EndNote, Zotero and Mendeley. | Project, dataset, sample, measurement |

Each format has a short key that addresses and scripts use: `json`, `jsonld`, `datacite`, `datacite-xml`, `text`, `bibtex` and `ris`. The DataCite formats follow the [DataCite metadata schema](https://schema.datacite.org/meta/kernel-4/), which is what a DOI registration carries. A record's DataCite metadata gives the address of its page and keeps its permalink as a related identifier. A sample or measurement with a location of its own gives it as a point, and a measurement without one gives none, even when its sample has one, because you may not be allowed to open that sample. The [reading records guide](api/reading-records.md) shows how a script gets each format.

## Read a format

Anyone who can see a page can read its metadata, signed in or not.

1. Open the page of the record and choose **Metadata** in the page's header, beside **Share**. A window opens on the format you used last, or on JSON the first time.
2. Choose a format in the row of tabs. The row scrolls sideways when the formats do not fit. A line separates the JSON formats, the XML format and the citation formats.
3. Read what the format is for under the tabs. The address beside it is where a program gets the same text. Where the format has a published specification, **About the format** opens it.
4. Use the text with one of the buttons:
   - **Copy** puts the whole text on your clipboard, and **Copied** appears when it is there.
   - **Download** saves it as a file named after the record, such as `seismic-survey.bib`.
   - **Open** shows the text at its own address in a new tab.
   - The copy button beside the address copies the address and not the text.

The file's name is the record's name in lower case with hyphens, cut at 60 characters. A record whose name has no letters or digits is named by its portal ID. When a format cannot be loaded, the window says so, for example **Too many requests just now. Try again in a minute.**, and offers **Try again**. The other tabs keep working.

A citation format gives the same text as the citation beside the record's page. When the citation points at the portal's page and not at a DOI, the window says why under the format's description.

## Link to a format

Add a fragment to a page's address, and whoever follows the link sees the viewer open on that format:

- `#metadata-` and a key opens that format, for example the dataset's address followed by `#metadata-datacite-xml`.
- `#cite` opens the citation.
- A key the record does not have leaves the viewer closed and shows the page.

Choosing a tab writes its fragment into the address bar, so copying the address gives you the link.

## What machines read

A portal describes every record you can open to programs as well as to people, and it never describes a record a stranger could not open.

**Formats by address.** A program adds `?format=` and a key to a record's page address, or sends the format's media type in its `Accept` header. The portal answers with a redirect to the address that holds the text. A browser asking for the page, or a request that names no format, gets the page itself.

**A description in the page.** The head of each record's page holds its schema.org description as JSON-LD, which search engines read. It is the text of the **JSON-LD** format.

**A `Link` header.** A page's response lists the record's permanent address and every format the record has, so a program that has fetched the page knows where to find the others.

**A place in the sitemap.** The portal lists every public project, dataset, sample and measurement in a sitemap at `/sitemap.xml`, which crawlers walk to find records no page links to. A dataset is listed once it is public and no private project hides it, and its samples and measurements are listed once the dataset is also published. People and organizations are not listed.

A record that is missing from the [sitemap](../framework/reference/sitemap.md) is a record a stranger cannot open. Asking for a private record's page or any of its formats gets the answer that nothing is there, the same answer as for a record that does not exist. The JSON and JSON-LD formats carry no email address.
