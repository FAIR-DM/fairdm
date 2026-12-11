# Prototype: a record's metadata in other formats

Branch `prototype-record-formats`, issue https://github.com/FAIR-DM/fairdm/issues/847. It is never merged. This document is what the specifications
and plans read.

## The idea

From the overview page of a project, dataset, sample, measurement, person or organization, a
reader can see the record's metadata in other representations, such as JSON, and in the formats
the API serves now and in future. A button lists the formats, each linked to the API. A request
for the page with `?format=json` redirects to the API. Tables already have their own Export menu,
so this covers the record's metadata.

## Principles, with their sources

- **The landing page tells machines where its metadata is, by media type.** FAIR Signposting
  Profile, Level 1 ([signposting.org/FAIR](https://signposting.org/FAIR/)): `describedby` links
  carrying the `type` of each metadata format, and `cite-as` to the persistent address, both as an
  HTTP `Link` header and as HTML `<link>` elements. The profile's list of media types sets the
  ones used here: `application/vnd.datacite.datacite+json`, `…+xml`, `application/x-bibtex`,
  `application/x-research-info-systems`, and `application/ld+json` with a `profile`.
- **One address answers in every format, and the identifier redirects.** DOI content negotiation
  ([DataCite content negotiation](https://support.datacite.org/docs/datacite-content-resolver)): a
  request to a DOI with an `Accept` header for a metadata type gets a 303 to that metadata. The
  record's page does the same, and `?format=` is the readable form of it.
- **Formats are listed where the record is, each with what it is for.** Zenodo lists export
  formats on every record. Dataverse has an "Export Metadata" button on the dataset page
  ([Dataverse metadata export](https://guides.dataverse.org/en/latest/admin/metadataexport.html)).
  Both show the format before it is downloaded. Here, each format is named with who reads it.
- **What the viewer shows is what a program gets.** The viewer fetches the same address a program
  would, so the page never shows a version the API doesn't serve.
- **One list of formats.** Each format is a single registry entry. The API, the viewer,
  the redirects and the `Link` header all read that list, so a new format appears everywhere at once.

## What it does

| Who | Can now | Try it |
|---|---|---|
| Reader of any record page | Press **Metadata** in the header to open the viewer on the last format used (JSON, the first time) | `/datasets/dBDKpM7fHs4tfRyQze2wgud/` |
| Reader | Switch formats, copy the text, copy the address, download the file, open the raw address | `/datasets/dBDKpM7fHs4tfRyQze2wgud/#metadata-datacite` |
| Reader | Cite the record: the citation as text, BibTeX or RIS are the viewer's first three tabs. The Cite button and the Cite card are gone | `/projects/pmS7H7edhBpw57dFTCvcPdn/#cite` |
| Reader | Share a link that opens the viewer on a format | `#metadata-<key>` on any record page; `#cite` opens it on the citation |
| Program | Ask the record's API address for a format by `?format=<key>` or `Accept` | `/api/v1/datasets/<uuid>/?format=datacite-xml` |
| Program | Ask the record's *page* for a format and be redirected (303) to it | `/datasets/<uuid>/?format=jsonld`, or the page with `Accept: application/vnd.datacite.datacite+json` |
| Harvester | Find every format from the page's `Link` header and `<link rel="describedby">` elements | `curl -I` any record page |

### Formats

| Key | Label | Media type | Records | Served by |
|---|---|---|---|---|
| `text` | Citation | `text/x-bibliography` | project, dataset, sample, measurement | the existing citation file, `<record>/cite/text/` |
| `bibtex` | BibTeX | `application/x-bibtex` | project, dataset, sample, measurement | the existing citation file, `<record>/cite/bibtex/` |
| `ris` | RIS | `application/x-research-info-systems` | project, dataset, sample, measurement | the existing citation file, `<record>/cite/ris/` |
| `json` | JSON | `application/json` | all six | the API's own serializer |
| `jsonld` | JSON-LD | `application/ld+json` (profile schema.org) | all six | the API |
| `datacite` | DataCite JSON | `application/vnd.datacite.datacite+json` | all six (a person or organization as a DataCite creator) | the API |
| `datacite-xml` | DataCite XML | `application/vnd.datacite.datacite+xml` | project, dataset, sample, measurement | the API |

`&download=1` on an API format address adds `Content-Disposition: attachment`.

## The feature

This is one new way to work with a record: reading it in another format. Its stories:

1. A reader opens a record's metadata or citation in a format from the page and copies or downloads it.
2. A reader shares a link that opens on a format.
3. A program asks a record's API address for a format.
4. A program or harvester asks the record's page for a format, or reads the page's `Link`
   header, and is sent to it.
5. A portal developer registers a new format once and it appears on the API, the viewer and the
   page's links.

Build order: the registry and the API formats (3, 5), then the page's redirect and `Link` header
(4), then the Metadata button and viewer (1, 2).

Changes to what exists, not part of the feature: removing the Cite button, the Cite card and the
fact sheet's "For machines" section, and replacing the "REST API" button on the person and
organization pages with the Metadata button.

## The shared pieces

| Pattern | Where | Should become |
|---|---|---|
| The record's API address, by kind, including sample and measurement types | `fairdm/contrib/formats/registry.py` `api_detail_url`; each overview plugin's own `api_url` (`core/sample/plugins.py:181` uses `api:sample-detail`, which matches no route, so samples have no API link today) | one method on the record (`get_api_url` in `core/abstract.py:96` already exists and is wrong for typed samples and measurements) |
| Credited contributors as their real class | `formats/exporters.py` `_real`/`_credits` | the contribution's own accessor. `core/project/transforms.py` calls `to_datacite()` on the base `Contributor` and raises `AttributeError` for every project with a credit |
| The citation's formats | `core/plugins.py` `get_citation_formats` (the Cite card's) and the `text`, `bibtex`, `ris` registry entries | the registry entries only, once the Cite card is gone |
| Copy with a "Copied" status | `overview.js` `initCopy`, `record-formats.js` Copy | one script |
| schema.org JSON-LD for the page head | `core/dataset/plugins.py` `get_schema_org`, `core/project/transforms.py`, `formats/exporters.py` `schema_org` | the exporter only. The page head reads the registry's JSON-LD |

## The look

| File | What it carries | Port into |
|---|---|---|
| `fairdm/templates/cotton/overview/formats.html` | the Metadata button (`c-button`) | the viewer story |
| `fairdm/templates/cotton/overview/formats_dialog.html` | the viewer: `c-modal`, `c-tabs` (boxed), `c-badge`, `c-loading`, `c-alert`, `c-button`, the identifier row's `.ov-id`/`.ov-copy` and the Cite card's `.ov-cite__text` box | same |
| `fairdm/static/js/record-formats.js` | viewer behaviour, highlighting, `#metadata-` and `#cite` links | same |
| `fairdm/static/css/fairdm.css`, the "record formats (prototype)" block at the end | dialog size, the three states, highlight colours, the phone layout | same |
| `fairdm/templates/overview/page.html` | the button in the header actions in place of Cite, no Cite card, `<link rel="describedby">` in the head, the script | the viewer story and the changes to existing pages |
| `fairdm/templates/cotton/overview/sheet.html` | no "For machines" section | the changes to existing pages |
| `contributors/overview/person.html`, `organization.html` | the button in place of the REST API button | the changes to existing pages |

Screens, with the seeded demo data (no prototype seed is needed: the feature stores nothing):

- Project, viewer: `/projects/pmS7H7edhBpw57dFTCvcPdn/#metadata-datacite`
- Dataset with a DOI: `/datasets/dtfYZBeLjmb342zJkpbCngP/#metadata-datacite-xml`
- Dataset: `/datasets/dBDKpM7fHs4tfRyQze2wgud/#metadata-jsonld`
- Sample: `/samples/ssBxxe75ez79rzUMWqPG3bG/#metadata-datacite`
- Measurement: `/measurements/mD28BkuhNq6byS6NgKf5egR/#metadata-json`
- Person: `/contributor/cL7UgvvyXyb4LVRSwZh4suc/#metadata-jsonld`
- Organization: `/contributor/cPErW9t55K9RAvDbmfiLMx3/#metadata-datacite`

Widths: 390 and 1280. Signed out, and as `regular.user@example.com`.

## The data model

None. The registry is code. Formats are built from the records on each request.

## Decided on my own

- **The API serves the formats, and the page redirects to them.** Sam asked for one or the other.
  It is both: the API is the one place a format is built, and the page answers `?format=` and
  `Accept` with a 303 to it, as a DOI does. The viewer reads the API address.
- **A viewer, not a bare link.** The Metadata button is still a link to the first format, so
  opening it in a new tab goes to the raw address.
- **The viewer opens on the last format used, and on JSON the first time.** `#cite`, which other
  pages link to, opens it on the citation.
- **The citation's note** (why it points at this page, or at the dataset) shows under the
  description of the three citation formats.
- **The viewer is built from the project's components** (see "The look"). Its own styles are only
  the dialog's size, its loading, error and ready states, and the highlight colours.
- **A measurement is DataCite `Dataset`**, with its type as `resourceType`.
- **A sample or measurement with no creators of its own is credited to its dataset's creators.**
- **The "REST API" header button on person and organization pages is replaced** by the Metadata
  button, whose JSON tab is the same address.

## Decisions

- 2026-12-11. Sam: the Metadata button opens the viewer directly at every width, with no menu.
- 2026-12-11. Sam: the citations live in the viewer. The Cite button and the Cite card are removed.
- 2026-12-11. Sam: the fact sheet's "For machines" section is removed, because it repeated the viewer.
- 2026-12-11. Sam: use the project's Cotton components for the viewer, with no new look of its own.
- 2026-12-11. Sam accepted: no DataCite XML for a person or organization. DataCite describes them
  only as the creators, contributors and affiliations inside a record, with no resource of their
  own. The reason is recorded at the format's entry in `fairdm/contrib/formats/registry.py`.
- 2026-12-11. Sam accepted: a sample is DataCite `PhysicalObject`. IGSN is being reworked, so check
  how samples are registered then. Noted in `fairdm/contrib/formats/exporters.py`.
- 2026-12-11. Sam: without a DOI, the identifier is the record's permalink.
- 2026-12-11. Sam: tab order JSON, JSON-LD, DataCite JSON | DataCite XML | Citation, BibTeX, RIS,
  with a divider between each family.
- 2026-12-11. Sam: the tabs never wrap. They stay on one row that scrolls sideways, with no scroll
  bar, and the chosen tab is scrolled into view.
- 2026-12-11. Sam: the viewer has one fixed height, so switching formats never resizes or moves it.
  The content scrolls inside.
- 2026-12-11. Sam: the rebuild checks the DataCite output against DataCite's published schemas.

## Faked or skipped

- **No tests.** Every behaviour above was used in a browser only.
- **DataCite output is not validated against the schema.** The rebuild adds tests that validate the
  XML against DataCite's kernel-4 XSD and the JSON against its JSON schema. Without a DOI, the
  record's permalink is the identifier, with `identifierType` `URL`.
- **Highlighting is a few regular expressions**, good enough to read.
- **The throttle is raised in `config/settings.py` when `DEBUG` is on**, for the browser checks.
  It isn't part of the feature.
- **schema.org has no type for a physical specimen.** A sample is a `Thing` with an
  `additionalType`. A domain vocabulary may serve better.
- **Private records:** the viewer fetches with the reader's session, so a team member sees a
  private record's formats. A stranger never sees the page. This was not tested with a private
  record, because the demo data has none.
- **The `Link` header lists every format on every page view**, with no Link Set (Signposting Level 2).

## What it replaces

- The fact sheet's "For machines" section, with its "REST API" button and "Metadata downloads" placeholder.
- The Cite button and the Cite card (`cotton/overview/cite.html`), with `initCite` and the
  `data-jump-cite` handler in `static/js/overview.js`. The `overview.cite` block stays empty, and
  the sample and measurement templates that extend it still name it.
- The person and organization pages' "REST API" header button.
- Possibly the page-head JSON-LD builders listed under the shared pieces.

## The split, as approved (2026-12-11)

Built in this order:

1. https://github.com/FAIR-DM/fairdm/issues/853 was closed as not reproducible: credited contributors already come back as their real class through the contribution, and a credited project converts to DataCite. The hand-over's `AttributeError` came from the prototype's own code, not `main`.
2. https://github.com/FAIR-DM/fairdm/issues/854: the feature, specification 049, all five stories in one pull request. It also:
   - makes the format list the one DataCite XML builder, with dataset publishing (`build_metadata`) produced from it. https://github.com/FAIR-DM/fairdm/pull/852 fixes the publishing template's schema errors (https://github.com/FAIR-DM/fairdm/issues/633) first, and a record without a DOI then uses its permalink as the identifier
   - builds on `fairdm/contrib/contributors/utils/transforms.py` and `fairdm/core/project/transforms.py`, rather than beside them
   - checks DataCite output against the kernel-4 XML and JSON schemas stored with the tests, adding `xmlschema` as a dev dependency
   - gives every record one API address, which fixes it for sample and measurement types
   - takes the page head's JSON-LD from the format list
3. https://github.com/FAIR-DM/fairdm/issues/855, after the feature merges: remove the Cite button and card, `get_citation_formats`, the "For machines" section and the person and organization "REST API" button, with one shared copy script, and update every doc, test and specification that names them.

The raised API rate limit in `config/settings.py` is not carried over. https://github.com/FAIR-DM/fairdm/issues/176 stays open for reading other formats in, and https://github.com/FAIR-DM/fairdm/issues/245 stays open.
