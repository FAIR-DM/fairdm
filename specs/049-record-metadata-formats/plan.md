# Implementation Plan: Read a record's metadata in other formats

**Branch**: `049-record-metadata-formats` | **Spec**: [spec.md](spec.md) |
**Research**: [research.md](research.md) | **Decisions**: [decisions.md](decisions.md)

## Summary

One list of metadata formats, kept in a new app `fairdm/contrib/formats/`, is read by every
surface: the API's renderers, the record page's redirect and its `Link` header and `<link>`
elements, the page head's schema.org description, dataset publishing's DataCite XML, and the
viewer. Each format has a key, name, media type, file extension, summary, family, the kinds of
record that have it and a writer. The six shipped formats are written from the record on each
request, built on the conversions `main` already has (contributor transforms, the project
transforms, the dataset publishing helpers). The viewer and its Metadata button are ported from
the prototype, cleaned to the repository's standards. Nothing is stored and there is no migration.

## Technical Context

- **Language and framework**: Python, Django, Django REST framework, django-mvp's Cotton
  components.
- **Tests**: pytest with the repository's `tests/` tree mirroring `fairdm/`. New tests live in
  `tests/test_contrib/test_formats/`, with the schemas in its `schemas/` folder.
- **Dependencies**: `xmlschema` and `jsonschema` added to the dev group. No runtime dependency.
- **Performance**: a format is built per request, as the API's JSON is. The viewer reads one
  format per tab and the throttle counts it.
- **Scale**: six kinds of record, seven shipped formats.

## Constitution Check

Read `CONSTITUTION.md` in full, including the quality bar.

- **Article VII (shared toolchain)**: `xmlschema` is not in the shared bundle. It is a dev-only
  dependency, needed because DataCite's XML schema has includes and only a schema validator reads
  them. Nothing at runtime depends on it. `jsonschema` is already in the lock and is declared.
- **Article XI (metadata exposed through the interface and machine-readable endpoints)**: this
  feature is that article's delivery for the six kinds.
- **Article XIII and the README's "Not a JavaScript application"**: the Metadata button is a link
  to the record's JSON, so no page depends on a script.
- **Quality bar**: coverage floors are kept by the tests below; the README and `CHANGELOG.md`
  change in this pull request (see Documentation); lint, types and `deptry` pass.
- **Rules this changes**: none.

## Modules

### `fairdm/contrib/formats/` (new app)

- `registry.py`: `MetadataFormat` (a frozen dataclass), `FormatList` with `register`,
  `get(key)`, `by_media_type`, `for_record(record)` in family order, and `formats`, the one
  list. A duplicate key or media type raises `ImproperlyConfigured` naming both formats
  (FR-029). A portal registers in its app's `ready()`. A format's `kinds` is a tuple of the six
  kind names, and `kind_of(record)` gives the name of a record's kind (a six-kind key; no existing helper gives one).
- `apps.py`: `FormatsConfig.ready()` registers the shipped formats.
- `shipped.py`: the seven shipped entries (FR-001).
- `writers/`: one module per family: `jsonld.py` (six kinds), `datacite.py` (the DataCite
  dictionary of a record and the XML rendered from the same dictionary), `citation.py` (the
  three entries that give a citation address instead of a writer). The DataCite writer takes the
  creators, year and publisher from the record's citation (decisions), gives the DOI or the
  permalink with identifier type `URL`, and carries every other identifier. A project, dataset,
  person and organization call the existing transforms; a sample and measurement are built on the
  dataset's builder, credited to their dataset's creators when their citation names nobody. A
  sample is `PhysicalObject` with its sample type as its resource type; a comment at that line
  says the type is checked again when IGSN is reworked. A measurement is `Dataset`.
- `rendering.py`: `FormatRenderer`, a DRF renderer made per format from the registry (the three
  citation formats too: it writes the text the citation address serves, labelled with FR-001's
  media type, so `?format=bibtex` and its `Accept` answer at the API address; the `json` entry adds
  no second renderer beside the API's own JSON renderer; the bare media type is matched and a
  format's profile is carried separately), and
  `FormatsViewSetMixin` that puts those renderers on every record viewset, for the retrieve action
  only, so a list answers JSON alone (`ProjectViewSet`,
  `DatasetViewSet`, `PersonViewSet`, `OrganizationViewSet` and the generated sample and
  measurement viewsets), turns an unavailable format into a 406 naming the format and the kind,
  and sets `Content-Disposition` for `download=1`.
- `negotiation.py`: `FormatRedirectMixin` for the record's overview page view: a request with
  `?format=<key>` or an `Accept` naming a format's media type and not HTML gets a 303 to the
  format's address; every response varies on `Accept` and carries the `Link` header (FR-015 to
  FR-017).
- **Where a writer gets its inputs.** A writer takes `(record, request)`. For a project, dataset,
  sample or measurement it reads the citation and the schema.org data from the record's overview
  plugin set up for the request, as `CitationFile.setup` does in `fairdm/core/plugins.py`, so the
  page, the citation address and every format read one source. A person and an organization's
  JSON-LD is `Contributor.to_public_schema_org`, which leaves the email out.
- **Order of checks.** The page's redirect and `Link` header are decided in `get()` after the
  permission check, so a stranger asking a private record's page with a format gets 404 and no
  `Location`.
- **Download name.** The same slug rule as `Citation.filename` for every kind.
- **Citation media type.** `CitationFile` serves FR-001's media type for `text`, a change specification
  036's amendment records; the `Link` entry's type equals the address's Content-Type.
- `addresses.py`: `format_address(record, fmt, download=False)`: the API address with `?format=`,
  or the citation address beside the page.

### `fairdm/core/abstract.py` and the contributor base class

`get_api_url` returns `None` for a record whose class has no API route (the page then omits the
address, the formats' `Link` entries and the Metadata button), and otherwise reverses the record's own address, including the typed routes
`samples-<plural name>-detail` and `measurements-<plural name>-detail`, and Person and
Organization gain it (FR-010). The overview plugins' `api_url` context keys (`core/sample`,
`core/measurement`, `core/project`, `core/dataset` plugins) read it, and the sheet's address
works for samples and measurements.

### API: `fairdm/api/viewsets.py`

`BaseViewSet`, `PersonViewSet`, `OrganizationViewSet` take `FormatsViewSetMixin`; `generate_viewset`
inherits it through `BaseViewSet`. No other change; the OpenAPI schema reads the renderers.

### Page: `fairdm/core/plugins.py` and the contributor overview plugin

`RecordOverviewPlugin` (project, dataset, sample, measurement) and the contributor `Overview` take `FormatRedirectMixin`. The page's `json_ld` context is the
`jsonld` format of the record on all six kinds; `get_schema_org` on the dataset plugin and
`ProjectSchemaOrgTransform` are called by the writer, so one function builds each kind's JSON-LD.

### Dataset publishing: `fairdm/contrib/import_export/utils.py`

`build_metadata(dataset, request)` returns the `datacite-xml` format's text for the dataset, and
`datacite44.xml` and its partial `datacite/contributor.xml` are removed, and the download view's `template_name` goes with them. The publisher changes source from the portal's identity name to the citation's site name; the changelog says so. The schema version is 4.7. The year, publisher and
identifier follow the citation (FR-030, SC-005).

### Templates, script and styles (ported from the prototype)

- `fairdm/templates/cotton/overview/formats.html` (the Metadata button) and `formats_dialog.html`
  (the viewer), `fairdm/static/js/record-formats.js`, the viewer's block at the end of
  `fairdm/static/css/fairdm.css`.
- `fairdm/templates/overview/page.html`: the Metadata button beside Cite and Share, the
  `<link rel="describedby">` elements and the script. `person.html` and `organization.html`: the
  button beside "REST API".
- Cleaned to the repository's standards on the way in: no leading underscores, line length 88,
  Cotton components, no inline script, translated strings, labelled controls.

## Tests

- `tests/test_contrib/test_formats/test_registry.py`: lookup, order and families, duplicate key and
  duplicate media type refused naming both, kinds filter.
- `test_datacite.py`: each kind's DataCite JSON and XML in the development data is valid against
  the stored schemas, the two have the same values, the credited project test from the #853
  branch, a sample credited to its dataset's creators, DOI against permalink identifier,
  withheld name.
- `test_jsonld.py`, `test_api.py` (by key and by media type, 406 for a missing kind, 404 for an
  unknown key, download header, private record 404, the generated type routes for a sample and a
  measurement type), `test_page.py` (303 for key and media type, browser gets the page, unknown
  gets the page, `Vary`, `Link` header, head links, the head's JSON-LD on six kinds).
- `test_registering.py`: a format added for datasets only is on the dataset's API, redirect, `Link`
  header and viewer data and nowhere on a project.
- Each behaviour is checked in one sweep over the kinds and formats in the development data (SC-001, SC-006) plus one case per distinct branch; a shared mixin is tested once against the base. One 429 case covers the throttle.
- Viewer: rendered-HTML assertions on the pages (the button on six kinds, its target, the dialog's
  tabs in family order for each kind, no DataCite XML or citation tab for a person), and a
  browser test of the script's behaviour where the repository's browser tests reach it. No test
  of wording, widths or layout.
- Mutation pass on the viewer's and the page's tests before the review.

## Documentation

- **README**: the "what a portal gives you" list gains the metadata formats (the quality bar).
- **CHANGELOG.md**: an `### Added` entry for the formats and the viewer, and a `### Changed` entry
  for dataset publishing's DataCite XML (kernel 4.7, citation's year and publisher, the permalink as
  identifier) and for the sample and measurement API address.
- **Readers**: a how-to under `docs/users/` on reading a record's metadata in another format.
- **People writing programs**: a how-to under `docs/users/api/` on the formats, `?format=`,
  `Accept`, the page's redirect and the `Link` header, and a reference table of formats.
- **Portal developers**: a how-to under `docs/portal-developers/how-to/forms-filters-and-the-api/`
  on adding a format, with a working example that the registering test runs.
- `docs/users/explanation/publication-and-dois.md`: where year, publisher and identifier now come
  from, and that DataCite 4.7 is the version.
- `CONTEXT.md`: the term "metadata format".
- Specifications 011, 018, 019 and 036 amended as the spec says (FR-032), each in the group that
  changes the behaviour it describes.
- An ADR for the format list as the one place a record's formats are defined, if the build keeps
  to it (the plan's ADR number is claimed at the merge gate).

## Complexity Tracking

| Choice | Why |
|---|---|
| `xmlschema` dev dependency | `lxml` is not installed and DataCite's XML schema includes other files; `xmlschema` reads them directly |
| A new app `fairdm/contrib/formats/` | The list is read by the API, the page, publishing and the viewer, and belongs to none of them |
| JSON checked against the 4.3 schema with a widened list | DataCite published no JSON schema after 4.3; decision D1 |

## Risks

- Transforms for a person and a project are checked only for their existing tests; the new schema
  tests may find faults in them. A fault found is fixed in the transform with its own test.
- The throttle counts each tab; a reader opening many tabs may reach it. The viewer says so
  (FR-025).
- `Link` header size on a portal with many formats; the header is short for seven formats.
