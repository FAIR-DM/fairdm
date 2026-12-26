---
myst:
  html_meta:
    "description lang=en": "Every metadata format a FairDM record can be read in, what each is for, and how to ask for it by key or media type"
    "keywords": "FairDM, metadata formats, DataCite, JSON-LD, BibTeX, RIS, citation"
---

# Metadata formats

Your record's metadata comes in seven formats, so you can hand a repository, a search engine or a reference manager exactly what it reads.

Each project, dataset, sample, measurement, person and organization holds its facts once, and you can read them in any format its kind offers. You can [copy or download any of them](../guides/metadata-formats.md#copy-or-download) from **Metadata** on a record's page, and a script asks for one by its key or its media type, at the record's address in the API.

## JSON

- **Key**: `json`
- **Media type**: `application/json`
- **File extension**: `.json`
- **Records**: All six kinds.
- **What it's for**: Everything the portal holds on the record, as the API serves it. Use it in your own scripts and analysis.

Example: `https://portal.example.org/api/v1/datasets/dV4DYUk6ohGJdizhxJotoZ8/?format=json`

## JSON-LD

- **Key**: `jsonld`
- **Media type**: `application/ld+json`, also accepted with `profile="https://schema.org/"`
- **File extension**: `.jsonld`
- **Records**: All six kinds.
- **What it's for**: The record described in schema.org terms, the form search engines and Google Dataset Search read. The same text sits in the head of the record's page.

Example: `https://portal.example.org/api/v1/datasets/dV4DYUk6ohGJdizhxJotoZ8/?format=jsonld`

## DataCite JSON

- **Key**: `datacite`
- **Media type**: `application/vnd.datacite.datacite+json`
- **File extension**: `.json`
- **Records**: All six kinds.
- **What it's for**: The metadata a DOI is registered with, following the [DataCite metadata schema](https://schema.datacite.org/meta/kernel-4/), as JSON. Use it to check what a data publisher would receive.

Example: `https://portal.example.org/api/v1/datasets/dV4DYUk6ohGJdizhxJotoZ8/?format=datacite`

## DataCite XML

- **Key**: `datacite-xml`
- **Media type**: `application/vnd.datacite.datacite+xml`
- **File extension**: `.xml`
- **Records**: Projects, datasets, samples and measurements.
- **What it's for**: The same DataCite metadata as XML, the form repositories harvest.

Example: `https://portal.example.org/api/v1/datasets/dV4DYUk6ohGJdizhxJotoZ8/?format=datacite-xml`

## Citation

- **Key**: `text`
- **Media type**: `text/x-bibliography`
- **File extension**: `.txt`
- **Records**: Projects, datasets, samples and measurements.
- **What it's for**: The citation as a reader writes it, to paste into a manuscript's reference list. It's the same citation the record's page shows.

Example: `https://portal.example.org/api/v1/datasets/dV4DYUk6ohGJdizhxJotoZ8/?format=text`

## BibTeX

- **Key**: `bibtex`
- **Media type**: `application/x-bibtex`
- **File extension**: `.bib`
- **Records**: Projects, datasets, samples and measurements.
- **What it's for**: The citation for LaTeX and most reference managers.

Example: `https://portal.example.org/api/v1/datasets/dV4DYUk6ohGJdizhxJotoZ8/?format=bibtex`

## RIS

- **Key**: `ris`
- **Media type**: `application/x-research-info-systems`
- **File extension**: `.ris`
- **Records**: Projects, datasets, samples and measurements.
- **What it's for**: The citation for EndNote, Zotero and Mendeley.

Example: `https://portal.example.org/api/v1/datasets/dV4DYUk6ohGJdizhxJotoZ8/?format=ris`

## Asking for a format

You can ask for a format in four ways, and each gives the same text.

| Ask with | Example |
|---|---|
| `format` and the key, at the record's API address | `/api/v1/samples/sediment-samples/sxXGUGgXRVStFw3jbpBWQeM/?format=ris` |
| The media type in an `Accept` header, at the record's API address | `Accept: application/vnd.datacite.datacite+xml` |
| `format` or an `Accept` header at the record's page address | `/datasets/dV4DYUk6ohGJdizhxJotoZ8/?format=bibtex` |
| `#metadata-` and the key after the page address, in a link you share | `/datasets/dV4DYUk6ohGJdizhxJotoZ8/#metadata-datacite-xml` |

A page address answers a format request with `303 See Other` and the address that holds the text, so a program that follows redirects gets the text. A browser asking for the page gets the page. A shared link with `#metadata-` opens the page with that format showing, and `#cite` opens it on the citation.

Add `download=1` to an API address to receive the text as a file, named after the record in lower case with hyphens and cut at 60 characters, such as `lake-aurelia-sediment-cores.bib`.

For example, this saves a dataset's RIS file for Zotero:

```bash
curl -s -OJ "https://portal.example.org/api/v1/datasets/dV4DYUk6ohGJdizhxJotoZ8/?format=ris&download=1"
```

## When it's refused

| Answer | Why |
|---|---|
| `404 Not Found` | No format has that key, the record is private and you may not open it, or you asked a list for a format. A list answers in JSON only. |
| `406 Not Acceptable` | The record's kind doesn't have the format, such as DataCite XML for a person. The answer names the kind and the format. |
| `429 Too Many Requests` | You've sent too many requests. Format requests count towards your portal's limits. Wait the seconds in `Retry-After`. |

A private record answers a stranger exactly as a record that doesn't exist would, in every format. The JSON and JSON-LD formats never carry an email address.
