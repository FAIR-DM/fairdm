# FS-019: Citations and metadata formats

**Serves**: G10 (Data and metadata are reachable by machines through a documented API), G14 (Dataset metadata is complete enough for a formal-publication addon to submit it unaided)

Every project, dataset, sample, measurement, person and organisation on a portal can be read in other formats: as JSON, as schema.org JSON-LD and as DataCite metadata, and, for a project, dataset, sample or measurement, as a citation in text, BibTeX and RIS. A reader opens a record's Metadata viewer from its page, sees each format with what it is for and the address it is served from, and copies it, opens it or downloads it. A reference manager or a script fetches a citation from an address of its own beside the record's page. A program fetches any format from the record's API address, or asks the record's page for one and is sent on to it, and a harvester finds every format listed in the page's `Link` header and head. Each format is written from the record whenever it is asked for: the citation formats from the same parts as the citation text, the DataCite formats with the citation's creators, year and publisher, and the page head's schema.org description is the record's JSON-LD format. A format answers whoever may open the record's page and nobody else. A portal developer adds a format once, in the portal's own code, and it is offered everywhere, and the portal's own sample and measurement types get every format with no work. A listing of a portal's public records that a search engine can walk, and a guide for administrators to what a portal tells machines, are declared and not built yet.

## User stories

### US-1 — A user reads a record's metadata in another format — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A reader on a dataset's page presses Metadata, reads its DataCite XML, copies the address it is served from and sends it to a colleague.

**Acceptance scenarios**

1. **Given** the page of a project, dataset, sample, measurement, person or organisation, **When** the reader presses Metadata in its header, **Then** a viewer opens with one tab per format the record's kind has, grouped by family (JSON, JSON-LD and DataCite JSON; DataCite XML; Citation, BibTeX and RIS) with a divider between families, on the format the reader used last in that browser, or on JSON the first time.
2. **Given** the viewer, **When** the reader chooses a tab, **Then** it shows what the format is for, a link to where the format is published where it has one, its media type, the address it is served from with a way to copy it, and the record as that address answers it.
3. **Given** a format on show, **When** the reader copies it, **Then** the clipboard holds the whole text and the viewer says it was copied.
4. **Given** a format on show, **When** the reader opens its address or downloads it, **Then** the address opened is the one shown, and the download is the same text saved as a file named after the record, with the format's extension.
5. **Given** a person's or an organisation's page, **When** the viewer opens, **Then** it offers JSON, JSON-LD and DataCite JSON, and no DataCite XML and no citation.
6. **Given** a page address ending in `#metadata-` and the key of a format the record has, **When** it is opened, **Then** the viewer opens on that format. **Given** a key the record does not have, **Then** the page is shown and the viewer stays closed. **When** the reader chooses another tab, **Then** the page's address follows it, and closing the viewer clears it.
7. **Given** the viewer, **When** the reader moves from tab to tab, by pointer or with the arrow keys, Home and End, **Then** the viewer keeps one size and stays where it is, the text scrolls inside it, and the tabs stay on one row, scrolling sideways with the chosen tab in view.
8. **Given** a format that cannot be read at that moment, because the reader has reached the API's request limit, may not read it, or the network failed, **When** its tab is chosen, **Then** the viewer says which it was and offers to try again, and the other tabs still work.
9. **Given** a browser with JavaScript turned off, **When** the reader follows Metadata, **Then** they reach the record's JSON at its API address. **Given** a click on Metadata with a modifier key, **Then** the browser follows it as a link.
10. **Given** a private record, **When** someone who may open its page opens the viewer, **Then** every format loads for them.

### US-2 — A user takes a record's citation into their reference manager — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A reader on a project's, dataset's, sample's or measurement's page wants to cite it. They open the Metadata viewer on its citation, switch to BibTeX or RIS, and download a file their reference manager imports as one entry, typing nothing.

**Acceptance scenarios**

1. **Given** the page of a project, dataset, sample or measurement, **When** a reader opens its address ending in `#cite`, **Then** the viewer opens on the citation as text.
2. **Given** the viewer on the Citation, BibTeX or RIS tab, **When** it is read, **Then** it shows the citation the record's citation address serves in that format, with the citation's note where it has one, such as why it points at the record's own page or that a measurement is usually cited through its dataset.
3. **Given** a project, **When** its citation is read, **Then** it names the people and organisations credited as its creators, the year its work started, else the year it was added, and its name. **Given** a dataset, **Then** it is cited as FS-012 sets, and a sample as FS-013 sets. **Given** a measurement, **Then** it names those credited with making it, the year it was set up, else the year it was added, and a title of its name, its measurement type and the sample it was made on, or "an unpublished sample" for a reader who may not open the sample. **Given** someone whose credit is kept out of the citation (FS-008), **Then** no format names them.
4. **Given** a record, **When** its BibTeX or RIS is read back by a parser for that format, **Then** it gives the same people in the same order, year, title, publisher and DOI or address as the record's text citation. **Given** a text citation naming one, two or several creators, **Then** each is written as family name and initial, joined by commas with an ampersand before the last.
5. **Given** a record with no DOI or IGSN, **When** its BibTeX or RIS is read, **Then** it gives the record's permalink as its address and no DOI. **Given** a project, dataset or measurement with a DOI, or a sample with an IGSN, **Then** it gives that identifier and its resolver's address. **Given** a sample with a legacy IGSN that does not resolve, **Then** no format gives a DOI or an address, as its text gives no link.
6. **Given** a dataset with a data publication, **When** any of its citation formats is read, **Then** it cites the data publication: its authors, year, full title, publisher and DOI, under the publication's own entry type.
7. **Given** a dataset or a measurement, **When** its BibTeX or RIS is read, **Then** its entry type is data (`@dataset`, `DATA`). **Given** a project or a sample, **Then** it is the general type (`@misc`, `GEN`).
8. **Given** a record whose citation names nobody, **When** its BibTeX or RIS is read, **Then** it has no author and is otherwise complete. **Given** a portal whose site has no name, **Then** the text and both formats give no publisher.
9. **Given** a name or title holding characters BibTeX or RIS treat as markup, such as braces, percent signs, dollar signs, a backslash or a caret, or letters outside English, **When** it is read back, **Then** it reads as written on the record, and an organisation stays one name. **Given** a line break in a title, **Then** it reads back as a space.
10. **Given** a reader using the portal in another language, **When** they take a citation, **Then** it is the same in each format: the formats' own field names are never translated and the record's values never altered.

### US-3 — A reference manager or a script fetches a record's citation from its own address — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A reader's reference manager, or a script citing many records, fetches a citation without opening the record's page.

**Acceptance scenarios**

1. **Given** a record a visitor may open, **When** they open `cite/text/`, `cite/bibtex/` or `cite/ris/` below the record's address, **Then** the answer is the citation in that format, marked as that kind of file, the same citation the viewer shows, and it asks a browser to save it as a file named after the record, with the format's extension.
2. **Given** two records with the same title, **When** their files are saved, **Then** they have the same name and a reference manager imports both, because nothing in a file depends on its name. **Given** a title with no Latin letters, **Then** the file name keeps its own script, and **given** an empty title, **Then** it is the record's portal ID.
3. **Given** a private record, **When** someone who may not open its page opens one of its citation addresses, **Then** the answer is the same as for its page. **When** someone who may open the page does, **Then** they get the citation.
4. **Given** a citation address for a record that does not exist, or naming a format that is not a citation format, **When** anyone opens it, **Then** they get the portal's not-found answer.

### US-4 — An API client fetches a record's metadata in a format — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A program holding a record's API address asks it for a format. A program holding only the record's page address asks the page and is sent on, as DOI content negotiation does.

**Acceptance scenarios**

1. **Given** a record's API address, **When** a program asks for a format the record's kind has, by `?format=<key>` or by the format's media type in an `Accept` header, **Then** it gets the record in that format, labelled with that media type.
2. **Given** a record's API address, **When** a program asks for JSON or names no format, **Then** it gets the API's own JSON, and a browser still gets the browsable page (FS-020).
3. **Given** a record's API address, **When** a program asks for a format its kind does not have, such as DataCite XML for a person, **Then** it is refused as not acceptable, in JSON, with a message naming the format and the kind of record. **When** it asks for a key no format has, **Then** it is answered not found.
4. **Given** a format's address with `download=1`, **When** it is requested, **Then** the answer asks to be saved as a file named after the record, with the format's extension.
5. **Given** a list address of the API, **When** a program asks it for a format, **Then** the list answers in JSON alone, and a format key on a list is not found.
6. **Given** a record's page, **When** a program asks it for a format the record has, by `?format=<key>` or by an `Accept` header that names the format's media type and not HTML, **Then** the page answers 303 See Other to that format's address. **Given** any answer of the page, **Then** it varies by `Accept`, so a cache never serves a format to a browser or the page to a program.
7. **Given** a record's page, **When** a browser requests it, or a request names HTML, names nothing in particular (`*/*`), or names an unknown format or one the record's kind does not have, **Then** the page is shown as usual.
8. **Given** a record's page, **When** anyone who may open it requests it, **Then** its `Link` header and its head list each of the record's formats with its media type, and its profile where it has one, as `describedby`, and the record's permalink as `cite-as`.
9. **Given** a private record, or a sample or measurement in a private dataset, **When** a program that may not open it asks its page or any format address, **Then** it is answered not found, as the page is.
10. **Given** a person, **When** any of their formats is read, **Then** it carries no email address, credential or account detail, and a withheld name is given as their page gives it.

### US-5 — An API client reads a record's DataCite metadata — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A program that registers DOIs, or a publication addon, reads a record's DataCite metadata and finds everything it needs.

**Acceptance scenarios**

1. **Given** a project, dataset, sample or measurement, **When** a program reads its DataCite JSON and its DataCite XML, **Then** both describe the record with the same values, and each is valid against DataCite's published kernel-4 schema.
2. **Given** a record, **When** its DataCite metadata is read, **Then** its creators, year and publisher are the ones its citation gives, and its identifier is its DOI, or its permalink with the identifier type `URL` where it has no DOI. **Given** other identifiers on the record, **Then** each is there too. **Given** a sample or measurement whose citation names nobody, **Then** it is credited to its dataset's creators.
3. **Given** a record crediting people and organisations beyond its creators, **When** its DataCite metadata is read, **Then** they are its contributors with their roles: a role that has a DataCite contributor type gives that type, any other role gives `Other`. **Given** a project credited to a person and an organisation, **Then** each credit gives the real person or organisation.
4. **Given** a project, **When** its DataCite metadata is read, **Then** it is a `Project`; a dataset is a `Dataset`; a sample is a `PhysicalObject` with its sample type as its resource type; a measurement is a `Dataset` with its measurement type as its resource type.
5. **Given** a project with descriptions, dates, identifiers, credits and funding, **When** its DataCite JSON is read, **Then** each of them is there, every award included where it has several. **Given** a project with nothing beyond what it must have, **Then** absent parts are left out rather than given empty.
6. **Given** a sample or a measurement with a location of its own, **When** its DataCite metadata is read, **Then** the location is one point under its geolocations. **Given** a measurement with no location of its own, **Then** it gives none, never its sample's.
7. **Given** a sample or a measurement, **When** its DataCite metadata is read, **Then** it names its dataset as a related identifier with the relation `IsPartOf`, by the dataset's DOI where it has one and else by its permalink. **Given** a dataset, **Then** it names its project the same way, unless the reader may not open the project. **Given** a measurement, **Then** it names its sample with the relation `IsDerivedFrom`, unless the reader may not open the sample.
8. **Given** a record's DataCite JSON, **When** it is read, **Then** it gives the absolute address of the record's page as `url`, and keeps the permalink as a related identifier with the relation `IsVariantFormOf`. **Given** its DataCite XML, **Then** it has no element for the page's address.
9. **Given** a person or an organisation, **When** a program reads its DataCite JSON, **Then** it is a valid DataCite creator, and the record has no DataCite XML.
10. **Given** a dataset, **When** dataset publishing writes its DataCite XML, **Then** it is the dataset's DataCite XML format, word for word (FS-016).

### US-6 — A search engine reads a record's schema.org description — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a record of any of the six kinds, **When** its page is rendered, **Then** its head carries a schema.org description that is the record's JSON-LD format, with an explicit `@context`.
2. **Given** any record's JSON-LD, **When** it is read, **Then** it gives the address of the record's page as `@id` and `url`. **Given** a person or an organisation, **Then** their ORCID iD or ROR ID and the link they gave are `sameAs`.
3. **Given** a dataset, sample or measurement, **When** its JSON-LD is read, **Then** its creators and the others credited on it are `creator` and `contributor`, each with their ORCID iD or ROR ID as `@id` and the affiliation their page shows, and its publisher is the one its citation names. **Given** a project, **Then** its creators and publisher follow the same citation rules, and everyone else credited on it is a `contributor`.
4. **Given** a measurement, **When** its JSON-LD is read, **Then** it is a schema.org `Dataset` whose `measurementTechnique` is its measurement type. **Given** a sample, **Then** it is a `Thing` whose `additionalType` is its sample type.
5. **Given** a dataset, **When** its JSON-LD is read, **Then** it names its project as a node with its own `@id`, unless the reader may not open the project. **Given** a sample or measurement, **Then** it names its dataset that way. **Given** a sample, or a measurement whose location the reader may see, **Then** the location is its `spatialCoverage`.
6. **Given** any reader, **When** a record's schema.org description is written for them, **Then** it carries nothing they could not read on the page: no email address, credential or account detail of a person, a withheld name as the page gives it, and, on a dataset whose records the reader may not see, no variables (FS-012).

### US-7 — A search engine walks a listing of a portal's public records — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1024 (v0.12.0)

Issue: https://github.com/FAIR-DM/fairdm/issues/902

A dataset search engine finds a portal's records by crawling. The portal offers a listing of its public records that a crawler can walk, and each page it lists carries the record's schema.org description.

**Acceptance scenarios**

1. **Given** a portal, **When** a crawler asks for the listing of its records, **Then** it lists the address of the page of every public project, dataset, sample and measurement.
2. **Given** a private record, or a sample or measurement its dataset does not release (FS-008), **When** the listing is read, **Then** the record is not in it. Where a public dataset sits in a private project is FS-008 US-18.
3. **Given** a record in the listing, **When** a crawler opens its page, **Then** the page carries the record's schema.org description (US-6).

### US-8 — A portal administrator learns what the portal tells machines — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/1024 (v0.12.0)

Issue: https://github.com/FAIR-DM/fairdm/issues/903

**Acceptance scenarios**

1. **Given** a portal administrator, **When** they read the documentation for administrators, **Then** it explains what a portal exposes to machines (the metadata formats, the schema.org description in each page's head, the `Link` header and the listing of public records) and that only records a visitor may open are exposed.
2. **Given** the same documentation, **When** an administrator follows it, **Then** they can check for themselves what a record exposes, from its page and its addresses.

### US-9 — A portal developer adds a metadata format — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

A developer whose community needs another format, a domain standard say, adds it to the portal's format list once.

**Acceptance scenarios**

1. **Given** a format a portal developer registers with `formats.register(...)` from an app's `ready()`, giving its key, name, media type, file extension, what it is for, its family, the kinds of record that have it and how a record is written in it, **When** the portal runs, **Then** each record of those kinds offers it at its API address, in its viewer in its family's place, in its page's `Link` header and head, and through its page's redirect, and no other record offers it.
2. **Given** a format whose key or media type another format already has, **When** the portal starts, **Then** it stops with a message naming both formats.
3. **Given** a format naming a family or a kind of record the list does not know, **When** the portal starts, **Then** it stops with a message naming it.
4. **Given** the documentation for portal developers, **When** they read it, **Then** it shows how to add a format, with a working example.

### US-10 — A portal developer's own sample and measurement types get every format — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/906

**Acceptance scenarios**

1. **Given** a sample or measurement type a portal registers (FS-015), **When** a reader opens one of its records, **Then** the record's viewer offers every format its kind has and its citation addresses answer, with no work by the portal developer.
2. **Given** a record of such a type, **When** its page, its viewer, its `Link` header or its formats need its API address, **Then** it is the address of the type's own route, and a program asking that address for any format of the kind gets it.

## Behaviour

### The format list

- Every format is an entry of one list, `formats` in `fairdm/contrib/formats/registry.py`. An entry is a `MetadataFormat`: a `key` used in addresses, a `name`, a `media_type` (with a `profile` where the media type needs one, as JSON-LD's schema.org profile), a file `extension`, a `summary` of what it is for, a `family` (`json`, `xml` or `citation`), the `kinds` of record that have it, a `writer` called as `writer(record, request)`, and a `spec_url` where the format is published. The API's renderers, the page's redirect, its `Link` header and `<link>` elements, the page head's schema.org description, dataset publishing's DataCite XML and the viewer read this list and nothing else (ADR 0054).
- FairDM ships seven formats (`fairdm/contrib/formats/shipped.py`, registered by `FormatsConfig.ready()`):

  | Key | Name | Media type | Records |
  |---|---|---|---|
  | `json` | JSON | `application/json` | all six kinds |
  | `jsonld` | JSON-LD | `application/ld+json`, schema.org profile | all six kinds |
  | `datacite` | DataCite JSON | `application/vnd.datacite.datacite+json` | all six kinds; a person or organisation as a DataCite creator |
  | `datacite-xml` | DataCite XML | `application/vnd.datacite.datacite+xml` | project, dataset, sample, measurement |
  | `text` | Citation | `text/x-bibliography` | project, dataset, sample, measurement |
  | `bibtex` | BibTeX | `application/x-bibtex` | project, dataset, sample, measurement |
  | `ris` | RIS | `application/x-research-info-systems` | project, dataset, sample, measurement |

- `json` has no writer: it is the API's own JSON (FS-020). `FormatList.register` refuses a key or media type another entry has, naming both, with `ImproperlyConfigured`; `MetadataFormat` refuses an unknown family or kind the same way. `for_kind` and `for_record` list a kind's formats in family order, and `kind_of` names a record's kind. Nothing is stored: a record is written in a format on each request.
- `format_address` (`fairdm/contrib/formats/addresses.py`) gives a record's address for a format: a citation format is answered at `cite/<key>/` below the record's page; every other format at the record's API address with `?format=<key>`, and `download=1` for a file. A record with no API address, or a citation address the portal's plugin does not offer, has none for that format, and the format is left out of its viewer and its links.

### A record's citation

- Each overview plugin of a project, dataset, sample and measurement writes the record's citation in `get_citation_details`, in DataCite's form: creators (year). title. publisher. DOI link or permalink. Who is named, which year and what title differ by kind of record (US-2; a dataset's are FS-012's and a sample's FS-013's). `RecordOverviewPlugin.get_citation` writes the text, with `format_authors` (`fairdm/core/overview.py`) writing each name as family name and initial; `build_citation` gathers the same parts into one `Citation` (`fairdm/core/citation.py`), the `work` of the page's `citation` context, from which BibTeX and RIS are written. The publisher is the site's name (`get_publisher`), and none when it has none.
- A credit kept out of the citation (`in_citation`, FS-008) is left out of every citation format. A dataset with a data publication is cited as that publication in every format, with its authors (`CitedName.from_item_name`), year, full title, publisher, DOI and type (`publication_types`, from a mapping of CSL types, else `misc` and `GEN`). A dataset and a measurement take `@dataset` and `DATA`; a project and a sample `@misc` and `GEN`.
- `Citation.to_bibtex` writes with `pybtex` through `CitationWriter`, a subclass of its writer that leaves `doi` and `url` unencoded; `escape_tex` first writes `\ { } $ ^` as LaTeX's commands, braces paired by order, and `collapse_whitespace` turns a line break into a space. `Citation.to_ris` writes with `rispy` through `RisCitationWriter`, which drops the counter line. An organisation is braced as one name in BibTeX and written as its plain name in RIS. Letters outside English stay UTF-8.
- A sample with an IGSN is cited by the IGSN's link, and a legacy IGSN that does not resolve gives no link and no permalink in its place, in any format. A record with no DOI or IGSN is cited by its permalink (`get_permalink`, FS-007).
- `CitationFile` (`fairdm/core/plugins.py`), an extra view of every record's overview plugin named `overview-citation`, serves `cite/<format>/`. It asks the record's overview plugin, built for the request, whether the viewer may open the page and how to answer if not, and writes the file from that plugin's context with `written` (`fairdm/contrib/formats/writers/citation.py`), so the file is the citation the viewer shows. It answers a format outside the citation family with not found, labels the answer with the format's media type and asks for it to be saved as `file_stem` (an ASCII slug of the title cut at sixty characters, else a slug in the title's own script, else the portal ID) with the format's extension. A portal plugin that sets its own `extra_views` keeps the addresses only by listing `CitationFile`.

### The Metadata viewer

- Every record page's header has a Metadata button, `<c-overview.formats>` (`fairdm/templates/cotton/overview/formats.html`), beside Share (FS-009). It is a link to the record's first format, the JSON, so a browser without JavaScript reaches it, and with the script it opens `<c-overview.formats-dialog>` (`formats_dialog.html`), a modal of django-mvp's tabs, badge, loading and alert components. Person and organisation pages carry the same button (FS-004, FS-005). A record with no API address has no button.
- `viewer_tabs` (`fairdm/contrib/formats/viewer.py`) gives the template each format the record has an address for, with its relative and absolute address, its download address, its file name and how the text is highlighted. `fairdm/static/js/record-formats.js` fetches a tab's text from its address with the format's media type, so the viewer shows what a program gets, keeps what it fetched while the page is open, indents JSON, and lightly highlights JSON, XML, BibTeX and RIS. It remembers the last format chosen in the browser (`localStorage`, `fairdm.recordFormat`), opens on it or on the first format, follows `#metadata-<key>` and `#cite` in the page's address, writes the chosen tab into the address and clears it on closing. The tabs answer the arrow keys, Home and End. A failed load says whether the request limit was reached, the format is not available to the reader, or it could not be loaded, with Try again. Copy uses the page's shared copy script (`fairdm/static/js/overview.js`).
- The viewer's size, states and highlight colours are its own rules at the end of `fairdm/static/css/fairdm.css`. Every string it shows is marked for translation.
- Each tab the viewer opens is a request to the API, counted against the reader's request limit (FS-020). The page itself is not.

### Addresses for programs

- `FormatsViewSetMixin` (`fairdm/contrib/formats/rendering.py`) gives `BaseViewSet`, `PersonViewSet` and `OrganizationViewSet` (`fairdm/api/viewsets.py`) one `FormatRenderer` per format with a writer, for the retrieve action only, so a list answers in JSON. A format the record's kind lacks is refused with `FormatNotAvailable` (406), and the error is answered in JSON. `download=1` sets `Content-Disposition` to a file named after the record. Keys and media types no format has are answered as the API answers them, not found and not acceptable.
- Every record has one API address: `get_api_url` on the record base class (`fairdm/core/abstract.py`), which reverses each sample and measurement type's own route, and on the contributor base class (`fairdm/contrib/contributors/models.py`).
- `FormatRedirectMixin` (`fairdm/contrib/formats/negotiation.py`) is a base of `RecordOverviewPlugin` and of the contributor overview. In `get()`, after the permission check, a request with `?format=<key>`, or with an `Accept` naming a format's media type and neither `text/html` nor `application/xhtml+xml`, is answered `SeeOther` (303) to the format's address; any other request gets the page, with a `Link` header (`link_header`) of `cite-as` for the permalink and `describedby` for each format, and `format_links` for the head's `<link rel="describedby">` elements. Every answer varies on `Accept`. Signposting goes no further than this level: there is no link set of its own.

### DataCite

- `DataCite` (`fairdm/contrib/formats/writers/datacite.py`) builds one dictionary per record and request; `write_json` gives it as JSON and `write_xml` writes the XML from it, against kernel 4.7 (`XML_SCHEMA_LOCATION`). The record's creators, year and publisher are read from its overview plugin's citation (`overview_of`), with `(:unav)` where nothing is available; the titles, descriptions, dates, identifiers, contributors and funding references of a project come from `ProjectDataCiteTransform` (`fairdm/core/project/transforms.py`). A person or organisation is its `to_datacite()`, a DataCite creator.
- Resource types are `Project`, `Dataset`, `PhysicalObject` with the sample type and `Dataset` with the measurement type; the place the sample's type is chosen notes that IGSN, which registers samples, is being reworked. Related identifiers give the permalink (`IsVariantFormOf`), the dataset (`IsPartOf`), the project of a dataset (`IsPartOf`) and the sample of a measurement (`IsDerivedFrom`), each by DOI or else by permalink, each left out where the reader may not open it (ADR 0033). A sample or measurement's own location is one `geoLocationPoint`; its uncertainty and elevation are not written.
- The tests check every record of the development data, and each case, against DataCite's XML schema 4.7 and its JSON schema 4.3, the newest it publishes, with its closed lists widened to 4.7's values and `url` allowed (`tests/test_contrib/test_formats/schemas/`).
- `build_metadata` (`fairdm/contrib/import_export/utils.py`), which dataset publishing uses, returns the dataset's `datacite-xml` format.

### JSON-LD and the page head

- `JsonLd` (`fairdm/contrib/formats/writers/jsonld.py`) describes a project, dataset, sample or measurement from its overview page's context, and `contributor_data` describes a person or organisation, with `@context` set to schema.org. The page head's `<script type="application/ld+json">` is that description on every one of the six kinds (`json_ld` in each overview plugin's context, `fairdm/templates/overview/page.html`), and `write`, the `jsonld` format's writer, reads it from the same page context, so the two cannot differ.
- People are described with `people_of`, which reads their identifiers and affiliations in two queries however many there are. No description carries a person's email address; a withheld name is the placeholder the page shows. What the description says of a dataset's records follows what the reader may see (FS-012).

### The sitemap

- `/sitemap.xml` is a sitemap index (`fairdm/sitemaps.py`) leading to `/sitemap-projects.xml`, `/sitemap-datasets.xml`, `/sitemap-samples.xml` and `/sitemap-measurements.xml`, each paged at 50,000 addresses. Every entry carries the record's `get_absolute_url()` and its `modified` time. Addresses are written with the host the crawler asked, so a portal needs no site domain.
- Each list reads what a visitor who has not signed in may open, through the same queries the record pages use: public projects, `Dataset.all_objects.visible_to(None)`, and `visible_to(None)` on samples and measurements, which releases them once their own dataset is public and published (FS-008). No second filter exists. People and organisations are not listed. A portal serves no `robots.txt`, so the sitemap is not named in one.
- The administrators' documentation explains what a portal exposes to machines and how to check it (`docs/administrators/guides/search-engines-and-harvesters.md`).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **Every metadata format is defined once, in the format list** (ADR 0054), so a format added once is offered on the API, in the viewer, in the page's links and through its redirect.
- **The formats follow the citation.** BibTeX, RIS and DataCite name the people, year and publisher the text citation names, so one record is never cited two ways. A dataset with a data publication is cited as the publication in every format.
- **A format answers whoever may open the record's page, and nobody else**, with the same answer the page gives, so no address tells a visitor that a private record exists.
- **The viewer reads the addresses programs read**, so what a reader sees is what a program gets, and a download is the address's own answer.
- **The API refuses a format the record's kind lacks; the page ignores it**, so a program learns of its mistake and a reader is never shown an error for a stray `?format=`.
- **DataCite's current kernel-4 schema**, the first with a resource type for a project, is the one the output is checked against, and dataset publishing's DataCite XML is the dataset's format.
- **A sample is a schema.org `Thing` with its sample type, a measurement a `Dataset`**, because schema.org has no type for a physical specimen.
- **The text citation stays in DataCite's form.** Other styles, and other citation formats, would be more formats of the list.

## Out of scope

- What a dataset's and a sample's citation say and the notes each record's citation carries: FS-012 to FS-014. The permalink: FS-007. Keeping a credit out of the citation, and who may open a record: FS-008.
- The record page's anatomy and its Metadata and Share actions: FS-009. Person and organisation pages: FS-004, FS-005. Registering sample and measurement types: FS-015.
- The REST API itself, its JSON, its browsable pages, routes, tokens and request limits: FS-020. Exporting projects from the administration interface: FS-011.
- A table's rows as a file, and a dataset's data package: FS-018. Publishing a dataset and registering its DOI: FS-016.
- Reading metadata in from other formats, and one adapter base for converting in both directions (https://github.com/FAIR-DM/fairdm/issues/176). The contributor transforms' documented interface, their validation and a CSL-JSON format (https://github.com/FAIR-DM/fairdm/issues/245).
- Other citation styles, such as APA or Chicago, or a style switch for the text; and other citation formats, such as CSL JSON or EndNote XML, which a portal may add as formats of the list.
- Signposting beyond its first level (a link set of its own), content negotiation on lists, and turning a shipped format off. Harvesting protocols for portal-to-portal exchange (R29).

## Code

- `fairdm/contrib/formats/registry.py` (`MetadataFormat`, `FormatList`, `formats`, `kind_of`, `FAMILIES`, `KINDS`), `shipped.py` (`SHIPPED`), `apps.py` (`FormatsConfig`), `addresses.py` (`format_address`), `viewer.py` (`viewer_tabs`), `negotiation.py` (`FormatRedirectMixin`, `SeeOther`, `link_header`), `rendering.py` (`FormatsViewSetMixin`, `FormatRenderer`, `FormatNotAvailable`)
- `fairdm/contrib/formats/writers/__init__.py` (`overview_of`), `writers/datacite.py` (`DataCite`, `write_json`, `write_xml`), `writers/jsonld.py` (`JsonLd`, `write`, `contributor_data`, `project_data`, `people_of`), `writers/citation.py` (`CitationWriter`, `written`)
- `fairdm/core/citation.py` (`Citation`, `CitedName`, `CitationWriter`, `RisCitationWriter`, `escape_tex`, `collapse_whitespace`, `file_stem`, `publication_types`), `fairdm/core/plugins.py` (`CitationFile`, `RecordOverviewPlugin.get_citation`, `build_citation`, `get_publisher`), `fairdm/core/overview.py` (`format_authors`, `author_name`, `json_ld`), and each record's `get_citation_details` in `fairdm/core/project/plugins.py`, `fairdm/core/dataset/plugins.py`, `fairdm/core/sample/plugins.py` and `fairdm/core/measurement/plugins.py`
- `fairdm/core/abstract.py` and `fairdm/contrib/contributors/models.py` (`get_api_url`), `fairdm/api/viewsets.py`, `fairdm/core/project/transforms.py` (`ProjectDataCiteTransform`, `to_datacite`), `fairdm/contrib/import_export/utils.py` (`build_metadata`)
- `fairdm/templates/cotton/overview/formats.html`, `formats_dialog.html`, `fairdm/templates/overview/page.html`, `fairdm/static/js/record-formats.js`, `fairdm/static/js/overview.js`, `fairdm/static/css/fairdm.css`
- Tests: `tests/test_contrib/test_formats/`, `tests/test_core/test_citation.py`, `tests/test_browser/test_record_formats.py`, and the `TestOverviewCitation…` classes of each record's `test_plugins.py`
- Docs: `docs/users/read-a-records-metadata-in-another-format.md`, `docs/users/api/read-a-record-in-another-format.md`, `docs/portal-developers/guides/the-api.md`, `CONTEXT.md` ("Metadata format"), and `docs/adr/0033-a-measurement-borrows-its-samples-location-only-for-a-viewer-who-may-open-the-sample.md`, `0042-a-records-permalink-is-its-portal-id-at-the-root.md`, `0054-every-metadata-format-is-defined-once-in-the-format-list.md`
