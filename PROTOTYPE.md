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
- **One list of formats.** Each format is a single registry entry. The API, the menu, the viewer,
  the redirects and the `Link` header all read that list, so a new format appears everywhere at once.

## What it does

| Who | Can now | Try it |
|---|---|---|
| Reader of any record page | Open **Metadata** in the header and pick a format | `/datasets/dBDKpM7fHs4tfRyQze2wgud/` |
| Reader | See the record in that format in a viewer: switch formats, copy the text, copy the address, download the file, open the raw address | `/datasets/dBDKpM7fHs4tfRyQze2wgud/#metadata-datacite` |
| Reader | Share a link that opens the viewer on a format | `#metadata-<key>` on any record page |
| Reader | Reach the formats from the fact sheet's "For machines" row | the Details panel of any project, dataset, sample or measurement |
| Program | Ask the record's API address for a format by `?format=<key>` or `Accept` | `/api/v1/datasets/<uuid>/?format=datacite-xml` |
| Program | Ask the record's *page* for a format and be redirected (303) to it | `/datasets/<uuid>/?format=jsonld`, or the page with `Accept: application/vnd.datacite.datacite+json` |
| Harvester | Find every format from the page's `Link` header and `<link rel="describedby">` elements | `curl -I` any record page |

### Formats

| Key | Label | Media type | Records | Served by |
|---|---|---|---|---|
| `json` | JSON | `application/json` | all six | the API's own serializer |
| `jsonld` | JSON-LD | `application/ld+json` (profile schema.org) | all six | the API |
| `datacite` | DataCite JSON | `application/vnd.datacite.datacite+json` | all six (a person or organization as a DataCite creator) | the API |
| `datacite-xml` | DataCite XML | `application/vnd.datacite.datacite+xml` | project, dataset, sample, measurement | the API |
| `bibtex` | BibTeX | `application/x-bibtex` | project, dataset, sample, measurement | the existing citation file, `<record>/cite/bibtex/` |
| `ris` | RIS | `application/x-research-info-systems` | project, dataset, sample, measurement | the existing citation file, `<record>/cite/ris/` |

`&download=1` on an API format address adds `Content-Disposition: attachment`.

## The feature

This is one new way to work with a record: reading it in another format. Its stories:

1. A reader opens a record's metadata in a format from the page and copies or downloads it.
2. A reader shares a link that opens on a format.
3. A program asks a record's API address for a format.
4. A program or harvester asks the record's page for a format, or reads the page's `Link`
   header, and is sent to it.
5. A portal developer registers a new format once and it appears on the API, the menu and the
   page's links.

Build order: the registry and the API formats (3, 5), then the page's redirect and `Link` header
(4), then the menu and viewer (1, 2).

Changes to what exists, not part of the feature: replacing the "Metadata downloads" placeholder in the fact sheet's
"For machines" row, and replacing the "REST API" button on the person and organization pages with
the Metadata menu.

## The shared pieces

| Pattern | Where | Should become |
|---|---|---|
| The record's API address, by kind, including sample and measurement types | `fairdm/contrib/formats/registry.py` `api_detail_url`; each overview plugin's own `api_url` (`core/sample/plugins.py:181` uses `api:sample-detail`, which matches no route, so samples have no API link today) | one method on the record (`get_api_url` in `core/abstract.py:96` already exists and is wrong for typed samples and measurements) |
| Credited contributors as their real class | `formats/exporters.py` `_real`/`_credits` | the contribution's own accessor. `core/project/transforms.py` calls `to_datacite()` on the base `Contributor` and raises `AttributeError` for every project with a credit |
| A format menu with a hint per entry | `cotton/overview/formats.html`, `cotton/import/export_menu.html` | one Cotton menu component, used by both |
| Segmented switch | `.ov-seg` (Cite panel), `.rf-switch` (viewer) | one component |
| Copy with a "Copied" status | `overview.js` `initCopy`, `record-formats.js` Copy | one script |
| schema.org JSON-LD for the page head | `core/dataset/plugins.py` `get_schema_org`, `core/project/transforms.py`, `formats/exporters.py` `schema_org` | the exporter only. The page head reads the registry's JSON-LD |

## The look

| File | What it carries | Port into |
|---|---|---|
| `fairdm/templates/cotton/overview/formats.html` | the Metadata menu | the menu-and-viewer story |
| `fairdm/templates/cotton/overview/formats_dialog.html` | the viewer | same |
| `fairdm/static/js/record-formats.js` | viewer behaviour, highlighting, `#metadata-` links | same |
| `fairdm/static/css/fairdm.css`, the "record formats (prototype)" block at the end | menu and viewer styles | same |
| `fairdm/templates/cotton/overview/sheet.html`, "For machines" | format buttons and Browse the API | the changes to existing pages |
| `fairdm/templates/overview/page.html` | the menu in the header actions, `<link rel="describedby">` in the head, the script | the menu-and-viewer story |
| `contributors/overview/person.html`, `organization.html` | the menu in place of the REST API button | the changes to existing pages |

Screens, with the seeded demo data (no prototype seed is needed: the feature stores nothing):

- Project, menu open and viewer: `/projects/pmS7H7edhBpw57dFTCvcPdn/#metadata-datacite`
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
  `Accept` with a 303 to it, as a DOI does. The menu links to the API address.
- **A viewer, not a bare link.** Clicking a format opens it in a viewer on the page. The entry is
  still a link, so opening it in a new tab or saving it goes to the raw address.
- **On a phone, Metadata opens the viewer straight away**, on the last format used. The viewer's
  switch lists every format with what it is for, and a menu that tall sat under the bottom bar.
- **The menu is called "Metadata"** and sits beside Cite and Share. It reuses the records tables'
  Export menu styles, so the two read as one family.
- **BibTeX and RIS are listed under "Citation"**, pointing at the citation files that exist now.
- **DataCite XML is not offered for a person or organization.** DataCite describes them only as
  part of a record.
- **A sample is DataCite `PhysicalObject`**, as IGSN registration with DataCite does. A measurement
  is `Dataset`, with its type as `resourceType`.
- **A sample or measurement with no creators of its own is credited to its dataset's creators.**
- **The "REST API" header button on person and organization pages is replaced** by the menu, whose
  JSON entry is the same address.

## Faked or skipped

- **No tests.** Every behaviour above was used in a browser only.
- **DataCite output is not validated against the schema.** The rebuild validates the XML against
  kernel-4 and the JSON against DataCite's JSON schema. The record's landing page stands in for a
  DOI when it has none, with `identifierType` `URL`, which DataCite registration would refuse.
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

- The "Metadata downloads" placeholder in the fact sheet's "For machines" row.
- The person and organization pages' "REST API" header button.
- Possibly the page-head JSON-LD builders listed under the shared pieces.
