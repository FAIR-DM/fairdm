# FS-019 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/036-citation-downloads/research.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/049-record-metadata-formats/research.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/003-core-projects/research.md (the opening and "Export"; the opening is also FS-007's and FS-011's, and the other sections are FS-007's, FS-008's and FS-011's)

Each section below keeps its own N-numbers, R-numbers and D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 036 (citation downloads) and 049 (a record's metadata formats), which this specification replaces whole, and 003 (the project record), 004 (the dataset record), 009 (contributors and contributions) and 018 (the record overview pages), whose sections on export, citations and machine-readable metadata are here. The rest of 003 is in FS-007, FS-008 and FS-011; of 004 in FS-007, FS-008 and FS-012; of 009 in FS-004, FS-005, FS-006 and FS-008; of 018 in FS-008, FS-009, FS-011 to FS-017 and FS-024. Where a section names 011 it means the REST API's specification (now FS-020), 019 the person and organisation pages (now FS-004 and FS-005), 034 the permalink (now FS-007) and 014 and 015 the dataset pages and an image field specification later withdrawn (now FS-012 and FS-007). A bare `#NNN` is an issue or pull request on https://github.com/FAIR-DM/fairdm.

## A record's citation

From 036.

### Assumptions checked

Run against `main` at `2267f6e0` while the specification was written, and again against `main` at
`6de326b8` (after the shared overview page and the project page merged, #685) before planning.

| What the specification assumes | Result |
|---|---|
| Each of the four overview pages writes the record's text citation, with a note when it points at the permalink | Holds. `get_citation_details` on the project, dataset, sample and measurement overview plugins, with `get_citation` in `fairdm/core/plugins.py` |
| The parts of the text citation (people, year, title, publisher, link) can be had apart from the text, so the formats need not parse it | Holds. Each `get_citation_details` gathers them before calling `get_citation`. The build exposes them rather than the text alone |
| A record with no DOI or IGSN is cited by its permalink | Holds. Every plugin calls `get_permalink` from `fairdm/views/permalink.py` (FS-007) |
| A dataset with a data publication is cited as that publication | Holds. `Dataset.reference`, a one-to-one link to a `literature.Item`, and the dataset plugin uses `str(reference)` as the text. The item has its own CSL type, authors (`Item.authors`), `year`, `title`, `publisher` and `doi` |
| The Cite panel exists in `main` | Holds since #685: `fairdm/templates/cotton/overview/cite.html`, placed by `fairdm/templates/overview/page.html` in the block `overview.cite`, with the copy script in `fairdm/static/js/overview.js` and its styles in `fairdm/static/css/fairdm.css` |
| A package already installed writes BibTeX or RIS | Not as a runtime dependency. `pybtex` and `latexcodec` are in the lock file for the documentation build only. `bibtexparser` 1.4 is installed through `django-literature`, which reads BibTeX with it. No RIS writer is installed |

### Planning notes

#### N1. The prototype this feature was specified from

**Adopted.** `PROTOTYPE.md` on `prototype-overview-pages`, part F1, read. Its screens: the Cite
panel at the head of the side column on every page, with the Text, BibTeX and RIS switch, Copy and
Download. Nothing is merged or cherry-picked from the branch.

#### N2. What this feature builds: the citation formats

**Adopted.** The prototype's `citation_formats` (`fairdm/core/overview_proto.py`) builds BibTeX and
RIS from the citation text, reads the year back out of it, and names "creators, else everyone
credited". All three are replaced: each overview plugin builds one `Citation` from the parts it
already gathers for the text, and the text, the BibTeX and the RIS are written from that one object.
The people are the ones the text names (decisions D1).

#### N3. What this feature reuses

**Adopted.** The Cite panel component, the copy script (`initCopy`), the jump to the panel
(`initJumpToCite`) and the panel's styles from #685 are reused. The panel is not ported again: the
format switch and Download are added to it.

#### N4. The look is ported, never redrawn

**Adopted.** The prototype's `fairdm/templates/cotton/ov/cite.html` (the switch in the panel's
head, the `<pre>` that holds the citation, Copy, Download) is ported into
`fairdm/templates/cotton/overview/cite.html`. `initCite` from the prototype's
`fairdm/static/js/overview.js` is ported into `fairdm/static/js/overview.js`. The `.ov-seg` rules
and the monospace rule for BibTeX and RIS are ported from the prototype's `overview.css` into
`fairdm/static/css/fairdm.css` beside the existing `.ov-cite__text`. Two changes, each named in the
plan: Download is a link to the format's address rather than a button that saves the panel's text
(D5), and the switch answers the arrow keys (D11).

#### N5. Design rules from the prototype

**Adopted.** Every badge is a pill and there is no Manage menu: this feature adds neither. The swap
rule holds by construction: the switch replaces the text inside the same `<pre>`, so the panel
keeps its place and the element its position.

#### N6. Look for a package before writing a BibTeX or RIS writer

**Adopted: `pybtex` writes BibTeX and `rispy` writes RIS.**

- **BibTeX: `pybtex` 0.26.** The standard Python BibTeX library, maintained, MIT, already in the
  lock file. Its writer serialises an entry, joins names with `and`, writes "Family, Given" and
  passes every value through `latexcodec`, which escapes `& % # _ ~` and keeps any other letter as
  UTF-8. It leaves `\ { } $ ^` alone, because it assumes the value may already be LaTeX, and it
  refuses a value whose braces do not balance. So the build escapes those five first (D10). Tried:
  a title holding `Müller & Søn {50%} $x_1$ #2 ~a^b\c 東京` is written, and read back by `pybtex`'s
  own parser as one entry, once those five are escaped.
- **`bibtexparser` 1.4**, installed already: not adopted for writing. Its `string_to_latex` loses
  braces and spacing on the way back, and its 1.x parser drops a `@dataset` entry as non-standard.
- **RIS: `rispy` 0.10.** Maintained, MIT, small, reads and writes RIS with the tag names reference
  managers use. Its writer puts a counter line (`1.`) before each entry, which the build turns off
  through the writer's own option or a subclass.
- **Reading back in tests.** BibTeX: `pybtex`'s parser for the entry and its fields, then
  `latexcodec` (`codecs.decode(value, "ulatex")`, installed with `pybtex`) to turn the field values
  back into text. It decodes `& % # _ ~` and letters outside English as `pylatexenc` does, and
  leaves `\textbackslash{}` and `\$` as written, so those, the caret and the brace commands are
  asserted by their written form. No `pylatexenc`. (Tried earlier: `pylatexenc`
  decodes every escape the writer uses except `\textasciicircum{}`, which it reads as the modifier
  letter `ˆ`, and `\textbraceleft{}` and `\textbraceright{}`, which it drops. Those three are
  asserted by their written form.) RIS: `rispy.loads`.
- **DOI and URL in BibTeX.** `pybtex`'s writer encodes every field, so a DOI holding `_` or `#` is
  written as `\_` or `\#` and read back so. `doi` and `url` are written unencoded by a subclass of
  its `Writer` (`CitationWriter`).
- **No counter line in RIS.** `rispy` 0.10 has no option for it. A `RisWriter` subclass whose
  `set_header` returns `""` drops it (`rispy/writer.py`, `BaseWriter._format_reference` skips an
  empty header).

### Entry types

| Record | BibTeX | RIS |
|---|---|---|
| Project | `@misc` | `GEN` |
| Sample | `@misc` | `GEN` |
| Dataset | `@dataset` | `DATA` |
| Measurement | `@dataset` | `DATA` |
| Dataset cited as its data publication | the publication's own type | the publication's own type |

`@dataset` is BibLaTeX's type. Zotero, JabRef and biber read it from a `.bib` file. The
publication's own type comes from its CSL type through an explicit mapping in `citation.py`, else
`@misc` and `GEN`. Reading `django-literature`'s import tables in reverse was tried and gives wrong
types: `REFERENCE_TYPE_TABLE` lists `ABST` before `JOUR` and `AGGR` before `DATA`, and
`ENTRY_TYPE_TABLE` gives `bookinbook` for a chapter. The tables are the test's independent check
instead: each mapped type imports back as the same CSL type.

### Access

Every overview plugin decides access with its own `check`: `project_is_visible`,
`dataset_is_visible`, and for a sample or measurement the visibility check `TypedOverviewPlugin`
installs for its `base_model`. A viewer who may not open a record gets a 404 from
`PrivateRecordNotFoundMixin.handle_no_permission` (project, dataset) or
`TypedOverviewPlugin.handle_no_permission` (sample, measurement). An address mounted as an
additional view of the plugin (`extra_views`) takes nothing from it: `Plugin.as_view` binds the
owning plugin as `plugin_class`, and access is read only from the view's own `check`. So the
format's address asks the owning plugin for its decision rather than repeating it (plan, "The
address").

### What already exists

| New piece | Where the search stopped | Found |
|---|---|---|
| The parts of a citation as one object | This repo | Gathered in each `get_citation_details`, never kept together. A small dataclass holds them |
| BibTeX writer | A maintained package | `pybtex` |
| RIS writer | A maintained package | `rispy` |
| Escaping TeX's special characters | An installed package, partly | `latexcodec`, inside `pybtex`, escapes `& % # _ ~`. The five it leaves alone (`\ { } $ ^`) are new code: a mapping of five characters |
| BibTeX and RIS entry types for a publication | New code | A mapping of nine CSL types, checked against `django-literature`'s import tables |
| Who may fetch a format | This repo | The owning overview plugin's `has_permission` and `handle_no_permission` |
| Mounting an address beside the record's page | This repo | `Plugin.extra_views` and the `plugin_class` binding |
| `Content-Disposition` with a non-ASCII name | Django | `django.utils.http.content_disposition_header` |
| File name from a title | Django | `django.utils.text.slugify` |
| Publisher name | This repo | `request.site.name`, read today inside `get_citation` |
| Copy | This repo | `initCopy` in `overview.js` |
| The format switch | The prototype | `initCite`, ported |
| Keeping the reader's chosen format | The browser | `localStorage`, as the prototype does |
| Saving a format's answer as a file | The browser | An `<a download>` pointing at the format's address |
| Reading BibTeX back in tests | An installed package | `pybtex`'s parser and `latexcodec` |
| BibTeX without encoding a DOI or URL | New code | A `pybtex` `Writer` subclass overriding one method |
| RIS with no counter line | New code | A `rispy` `RisWriter` subclass overriding `set_header` |
| Reading RIS back in tests | A maintained package | `rispy` |

## A record's metadata formats

From 049. Checked on 2026-12-12 against `main` at `dfbd95936` (which carries #852), by reading the code and
the schema publisher's site. The assumptions the specification made on 2026-12-11 are in the first
section and hold as written there, except where a row says otherwise.

### Assumptions checked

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

### DataCite's schemas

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

### What the prototype is, as evidence

Read with `git show origin/prototype-record-formats:<path>`. Its behaviour is rebuilt test-first;
its look is ported (`## The look`).

- `fairdm/contrib/formats/registry.py` (314 lines): the format entries, `api_detail_url`, the
  Link header and the page redirect. Evidence of the shape of a format and of the answers.
- `fairdm/contrib/formats/exporters.py` (406 lines): one builder per format. `_real` and `_credits`
  were for the contributor class main already gives (#853).
- `fairdm/contrib/formats/api.py` (83 lines): the renderers and negotiation on the API.
- `fairdm/core/plugins.py` (37 lines changed) and `fairdm/api/viewsets.py` (7 lines): where the
  page's redirect and the API's renderers attach.

### What already exists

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

### Planning notes, answered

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

### The look, the files and where each lands

| Prototype file | Lands in |
|---|---|
| `cotton/overview/formats.html` | `fairdm/templates/cotton/overview/formats.html` |
| `cotton/overview/formats_dialog.html` | `fairdm/templates/cotton/overview/formats_dialog.html` |
| `static/js/record-formats.js` | `fairdm/static/js/record-formats.js` |
| the "record formats (prototype)" block of `fairdm.css` | the end of `fairdm/static/css/fairdm.css`, named for the viewer, rebased on main's CSS from #852 |
| `overview/page.html` | the Metadata button beside Cite and Share, the `<link rel="describedby">` elements, the script |
| `person.html`, `organization.html` | the Metadata button beside the "REST API" button |

The prototype's sheet change and its raised API throttle are not carried.

### Tests that reach the change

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

## Exporting a project's metadata

From 003. What the surrounding machinery already provides, and what it constrains. Every claim here was read
out of the repository on 2026-08-18 and carries its citation.

### Export

What exists are two administrative actions using nothing but `json.dumps`. `export_json` emits six
scalar fields (`fairdm/core/project/admin.py:129`); `export_datacite` emits a title, a publication
year and a resource type (`:154`). Neither touches a related record, and neither has a test.

Elsewhere in the package there is a DataCite **XML** path, but it is dataset-scoped and template-driven
(`fairdm/contrib/import_export/utils.py:38`, rendering `publishing/datacite44.xml`). There is JSON-LD,
but only for contributors (`fairdm/contrib/contributors/utils/transforms.py:218`). No DataCite library
is in the dependency set, and none is needed — the output is a dictionary.

`rdflib` is present transitively through `django-research-vocabs`, so JSON-LD can be validated in a
test without adding a dependency.
