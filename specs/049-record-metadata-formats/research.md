# Research: Read a record's metadata in other formats

Checked on 2026-12-12 against `main` at `dfbd95936` (which carries #852), by reading the code and
the schema publisher's site. The assumptions the specification made on 2026-12-11 are in the first
section and hold as written there, except where a row says otherwise.

## Assumptions checked

| Assumption | Result |
|---|---|
| A project or dataset's API address answers JSON, `?format=json` too | Holds: 200, `application/json` |
| The API answers a `?format=` key it has no renderer for with "not found" | Holds: 404 |
| The API answers an `Accept` header it cannot meet with "not acceptable" | Holds: 406 for `application/xml` |
| A browser asking the API gets the browsable page | Holds: 200, `text/html` |
| A private dataset answers a stranger "not found" on the API and on its page | Holds: 404 on both |
| A person's API address answers | Holds: 200 at `/api/v1/people/<portal ID>/` |
| A record's page answers `?format=json` and `Accept: application/json` with the page | Holds: 200, `text/html`. This feature changes it to a 303 |
| A record's page sends no `Link` header | Holds |
| A record's citation addresses (`cite/text/` and the rest) answer as a file to save | Holds: `Content-Disposition: attachment`, named after the record. `CitationFile` in `fairdm/core/plugins.py` serves them at `<record>/cite/<format>/` |
| `get_api_url` gives a sample or measurement type's API address | **Fails**: `NoReverseMatch` for every registered type, whose routes are `samples-<plural name>-detail` and `measurements-<plural name>-detail`. FR-010 fixes it |
| The sample and measurement overview pages show the record's API address | **Fails**: they reverse `api:sample-detail` and `api:measurement-detail`, which match no route. FR-010 fixes it |
| A person or organization has a `get_api_url` | **Fails**: `AttributeError`, contributors do not share the record base class. FR-010 gives them one |
| A credited project converts to DataCite | Holds: a project credited to a person and an organization converts, and its contributions give the real `Person` and `Organization`. #853 was closed as not reproducible |
| Project, dataset, person and organization pages carry schema.org in their head | Holds. Sample and measurement pages carry none. FR-018 adds it |
| Dataset publishing's DataCite XML is served at an address | It is not: only `build_metadata` and the data package's `metadata.xml` produce it |
| DataCite's kernel 4.4 has a resource type for a project | **Fails**: `Project` was added in kernel 4.6 |
| A withheld name reaches every reader as the placeholder | Holds by design |

## DataCite's schemas

DataCite publishes its XML schema for every kernel-4 version at
`https://schema.datacite.org/meta/kernel-4.<n>/metadata.xsd` with the files it includes. The
current version is **4.7** (2026-03-03). `Project` and `Award` came in 4.6, and `Poster` and
`Presentation` in 4.7. The template of dataset publishing names 4.4 and moves to 4.7.

**DataCite's JSON schema stops at 4.3.** Its repository
(`datacite/schema`, `source/json/kernel-4.3/datacite_4.3_schema.json`) holds JSON schemas for 4.2
and 4.3 and none after. Its `resourceTypeGeneral` list is closed over the 4.3 values, so a project's
`Project` fails it. The tests therefore check the JSON against the 4.3 schema with the one list
widened, and every other closed list in its definitions (relation, related identifier, contributor and date types) with it, to the values the 4.7 XSD gives (`decisions.md`, D1). Everything else in the schema is
checked as published. The 4.3 schema requires `identifiers`, `creators`, `titles`, `publisher`,
`publicationYear`, `types` and `schemaVersion`, and `types` requires `resourceType` and
`resourceTypeGeneral`: the JSON format fills every one of them. A person or organization's DataCite
JSON is checked as a creator: the test wraps it as the one creator of a minimal valid record and
validates the whole.

`xmlschema` reads the XSD with its includes from files stored beside the tests. `jsonschema` is
already locked (a dependency of another package); the test imports it directly, so it is declared
in the dev group beside `xmlschema`.

## What the prototype is, as evidence

Read with `git show origin/prototype-record-formats:<path>`. Its behaviour is rebuilt test-first;
its look is ported (`## The look`).

- `fairdm/contrib/formats/registry.py` (314 lines): the format entries, `api_detail_url`, the
  Link header and the page redirect. Evidence of the shape of a format and of the answers.
- `fairdm/contrib/formats/exporters.py` (406 lines): one builder per format. `_real` and `_credits`
  were for the contributor class main already gives (#853).
- `fairdm/contrib/formats/api.py` (83 lines): the renderers and negotiation on the API.
- `fairdm/core/plugins.py` (37 lines changed) and `fairdm/api/viewsets.py` (7 lines): where the
  page's redirect and the API's renderers attach.

## What already exists

One line per piece of new code, with the first place on the search order where the search stopped.

| New piece | Where the search stopped |
|---|---|
| A record's API address for all six kinds | This repo: `AbstractRecord.get_api_url` (`fairdm/core/abstract.py`) exists and is fixed; contributors get the same method on their base class |
| DataCite JSON of a person or organization | This repo: `DataCiteTransform` and `contributor_to_datacite` in `fairdm/contrib/contributors/utils/transforms.py` |
| schema.org of a person or organization | This repo: `Contributor.to_public_schema_org`, which leaves the email out (`SchemaOrgTransform` does not) |
| DataCite JSON and schema.org of a project | This repo: `ProjectDataCiteTransform`, `ProjectSchemaOrgTransform`, `to_datacite`, `to_json_ld` in `fairdm/core/project/transforms.py` |
| DataCite JSON, schema.org of a dataset | This repo: `build_metadata`'s inputs in `fairdm/contrib/import_export/utils.py` (`datacite_dates`, `recorded_doi`) and `get_schema_org` in `fairdm/core/dataset/plugins.py` |
| DataCite and schema.org of a sample and measurement | New code, built on the dataset's builders. No sample or measurement conversion exists |
| DataCite XML | Dataset publishing's template `datacite44.xml` is the starting point; new code renders the one dict the DataCite JSON builder returns (below) |
| The citation's creators, year and publisher | This repo: `CitationFile` and `fairdm/core/citation.py` and the overview plugins' `get_citation` in `fairdm/core/plugins.py` |
| The JSON format | The API's own serializers, as they are |
| The three citation formats | This repo: `CitationFile`, served at their own addresses; the registry entries only name the address |
| Content negotiation on the API | An installed package: Django REST framework's `BaseRenderer`, `ContentNegotiation`, and the `format` query parameter it already reads (`URL_FORMAT_OVERRIDE`) |
| Page redirect and `Link` header | Django: `HttpResponseRedirect` with status 303, `django.views.decorators.vary.vary_on_headers`, and the `Link` header set on the response. Nothing to install |
| A registry with a duplicate check | This repo: `fairdm/registry` for samples and measurements checks a duplicate at registration and raises `ImproperlyConfigured`. The format list follows the same shape and the same exception |
| The tabs, modal, badge, button, alert, loading components | An installed package: django-mvp's Cotton components (`c-modal`, `c-tabs`, `c-badge`, `c-loading`, `c-alert`, `c-button`) |
| The viewer's script and look | The prototype's files, copied and cleaned |
| Copy to clipboard with a "Copied" status | This repo: `initCopy` in `fairdm/static/js/overview.js`. The viewer's script has its own copy for now; #855 joins them |
| Syntax highlighting | New code: a few lines in the viewer's script, as the prototype has. A library for it was weighed and refused: it would be a new front-end dependency for the colouring of four formats, and the project does not build a bundle |
| Validating DataCite output | A maintained package: `xmlschema` (dev group only); `jsonschema` is already in the lock |
| A sample's schema.org type | New code: a sample is a schema.org `Thing` with `additionalType` as the prototype has it (`decisions.md`, D2) |

## Planning notes, answered

`planning-notes.md` is read as the plan's inputs. Each note, by name:

- **Built on what exists, not beside it: adopted.** The writers call the contributor and project
  transforms and the dataset's helpers, and dataset publishing's `build_metadata` calls the
  `datacite-xml` format. Details in the plan.
- **Shared piece 1, the record's API address: adopted.** `get_api_url` on the record base class and
  on the contributor base class, one reverse that knows the route names of typed samples and
  measurements. The overview plugins' own `api_url` goes.
- **Shared piece 2, credited contributors: adopted.** `Contribution.contributor` is used as it is.
  The prototype's helpers are not carried. The test of #853's branch is reused for the project
  credited to a person and an organization.
- **Shared piece 3, schema.org for the page head: adopted.** The head's JSON-LD is the `jsonld`
  format. `get_schema_org` on the dataset plugin and `ProjectSchemaOrgTransform` become the
  writer's own code or are called by it, so that one function builds each kind's JSON-LD.
- **The look: adopted as listed.** Each file is ported to the path named. The Cite button and
  panel and the "REST API" button stay, as the note says.
- **The DataCite schemas in the tests: adopted with one change.** XML against 4.7. JSON against
  the 4.3 schema with the resource type list widened, because DataCite has not published a newer
  JSON schema (above).
- **schema.org for a sample: adopted.** A `Thing` with `additionalType`.
- **IGSN: adopted.** A comment at the place the type is chosen, as the note asks.

## The look, the files and where each lands

| Prototype file | Lands in |
|---|---|
| `cotton/overview/formats.html` | `fairdm/templates/cotton/overview/formats.html` |
| `cotton/overview/formats_dialog.html` | `fairdm/templates/cotton/overview/formats_dialog.html` |
| `static/js/record-formats.js` | `fairdm/static/js/record-formats.js` |
| the "record formats (prototype)" block of `fairdm.css` | the end of `fairdm/static/css/fairdm.css`, named for the viewer, rebased on main's CSS from #852 |
| `overview/page.html` | the Metadata button beside Cite and Share, the `<link rel="describedby">` elements, the script |
| `person.html`, `organization.html` | the Metadata button beside the "REST API" button |

The prototype's sheet change and its raised API throttle are not carried.

## Tests that reach the change

Searched on 2026-12-12 for every name the plan changes:

- `tests/test_core/test_overview.py`, `tests/test_core/test_plugins.py`, `tests/test_core/test_citation.py`:
  the overview page's header actions, its `json_ld` context and the citation addresses.
- `tests/test_contrib/test_import_export/`: `build_metadata` and the data package's `metadata.xml`.
- `tests/test_contrib/test_contributors/`: the DataCite and schema.org transforms.
- `tests/test_api/test_viewsets.py`, `test_urls.py`, `test_router.py`, `test_schema.py`: the
  generated viewsets, their routes and the OpenAPI schema (a renderer list change reaches it).
- `tests/test_api/test_throttling.py`: the throttle a viewer's tabs count against.
- `tests/test_core/test_dataset/test_plugins.py`, `tests/test_core/test_project/test_plugins.py`, `tests/test_core/test_project/test_transforms.py`: `json_ld`, `get_schema_org` and `to_json_ld`.
- `tests/test_templates/`: any guard that lists the static files or the overview components.

Each group's brief names the ones its tasks reach.
