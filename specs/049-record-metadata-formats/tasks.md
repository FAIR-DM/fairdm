# Tasks: Read a record's metadata in other formats

**Input**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md),
[decisions.md](decisions.md)

**Tests first**: test tasks come first and each is seen to fail for the right reason before the
code that makes it pass is written. Wording and appearance get no tests.

**Standards in every task**: no leading-underscore names, line length 88, no compatibility
aliases, Cotton components and never `{% include %}`, a Google-style docstring on every new public
name, translatable strings, a `verbose_name` and `help_text` on every model field. A group that
adds a public name writes its documentation in the same group.

**Format**: `[ID] [Story] Description`.

## Phase 1: Foundational

### Group 1

- [ ] T001 Tests in `tests/test_core/test_abstract.py` and
  `tests/test_contrib/test_contributors/`: `get_api_url` answers the record's own address for a
  project, dataset, person, organization, and for a sample and a measurement of each registered
  type (the typed route), and the overview page's sheet shows it for a sample and a measurement.
  A record whose class has no route gives no address and the page omits it. They fail because typed records raise `NoReverseMatch` and contributors have no method.
- [ ] T002 `get_api_url` on the record base class and on the contributor base class, and the
  overview plugins' `api_url` context keys reading it instead of their own reverse.
- [ ] T003 Tests in `tests/test_contrib/test_formats/test_registry.py`: a format registered is
  found by key and by media type, `for_record` returns a kind's formats in family order, a kind a
  format lacks is left out, a duplicate key and a duplicate media type each stop with a message
  naming both formats.
- [ ] T004 The app `fairdm/contrib/formats/` with `MetadataFormat`, the registry and its
  `register`, `get`, `by_media_type` and `for_record`, `kind_of`, `FormatsConfig`, its entry in the
  installed apps, and the `CONTEXT.md` definition of a metadata format.

## Phase 2: User Story 2 — A program or harvester fetches a record's metadata in a format (P2)

### Group 2

- [ ] T005 [US2] Tests in `test_datacite.py`: add `xmlschema` and `jsonschema` to the dev group,
  store the 4.7 XML schema with its included files and the 4.3 JSON schema in
  `tests/test_contrib/test_formats/schemas/`; every project, dataset, sample and measurement in the
  development data gives DataCite JSON and XML valid against them, the two carry the same values,
  a person and an organization give JSON valid as a creator, the creators/year/publisher are the
  citation's, a DOI is the identifier or the permalink with type `URL`, a sample or measurement
  whose citation names nobody is credited to its dataset's creators, a project credited to a person
  and an organization converts (the test on the #853 branch), a withheld name is the placeholder, and
  no person's output carries an email address, a dataset's other identifiers and a contributor beyond the creators (with its contributor type) are carried, a sample's types are `PhysicalObject` with its sample type and a measurement's `Dataset` with its measurement type. The credited-project case is written out here: a project credited to one person and one organization converts and gives both. Schemas are checked over the development data, loaded per module. They fail because the writer does not exist.
- [ ] T006 [US2] `fairdm/contrib/formats/writers/datacite.py`: the DataCite dictionary of the six
  kinds built on the existing transforms and the dataset's helpers, the XML rendered from the same
  dictionary, the resource types of FR-006, the IGSN comment, the `datacite` and `datacite-xml`
  entries registered with their summaries.
- [ ] T007 [US2] `build_metadata` returns the dataset's `datacite-xml` text, the template
  `datacite44.xml` and its callers move to the 4.7 output, the existing import-export tests that
  name the old output are changed to the new one and recorded in `decisions.md`, and
  `docs/users/explanation/publication-and-dois.md` says where year, publisher and identifier come
  from.

### Group 3

- [ ] T008 [US2] Tests in `test_jsonld.py`: each of the six kinds gives schema.org JSON-LD, a
  sample and a measurement included, a sample is a `Thing` with its sample type, an unpublished
  public dataset names its variables and gives no values, no email, a withheld name as the
  placeholder, and the page head's schema.org script of all six kinds equals the format's output.
- [ ] T009 [US2] `writers/jsonld.py` calling the existing schema.org builders and adding the
  sample and measurement ones, the `json` and `jsonld` entries registered, the overview page's
  `json_ld` context taken from the format on all six kinds, the dataset plugin's
  `get_schema_org` and the project transform's duplicate builder removed or made the writer's own
  code, and specification 018 amended where the schema.org description now reaches samples and
  measurements.

### Group 4

- [ ] T010 [US2] Tests in `test_api.py`: each kind's API address answers each format its kind has
  by `?format=<key>` and by `Accept`, labelled with the media type; JSON and no format answer as
  they do; the browser still gets the browsable page; a format the kind lacks is 406 naming the
  format and the kind; an unknown key is 404; `download=1` sets `Content-Disposition` with the
  record's name and the format's extension; the citation formats (`bibtex`, `ris`, `text`) answer by key and by media type with the Content-Type the citation address gives; a list answers JSON alone and `?format=datacite` on it is 404; JSON-LD matches `application/ld+json` without its profile; a private record is 404 to a stranger on every format;
  a registered sample type and measurement type answer; one request past the limit is 429. Each behaviour is one sweep over the kinds and formats plus one case per branch.
- [ ] T011 [US2] `rendering.py` with `FormatRenderer` and `FormatsViewSetMixin`, the mixin on
  the six viewsets and the generated ones, `fairdm/api/settings.py` unchanged unless the renderer
  list needs it, the OpenAPI schema test updated if the renderer list reaches it, and specification
  011 amended to say a record's address answers in its metadata formats.
- [ ] T012 [US2] The how-to for people writing programs under `docs/users/api/` with the
  reference table of formats, media types and kinds.

### Group 5

- [ ] T013 [US2] Tests in `test_page.py`: a record's page answers 303 to the format's address for
  `?format=<key>` and for an `Accept` naming the media type and not HTML; a browser, an unknown
  key and a format the kind lacks get the page; every response varies on `Accept`; the `Link`
  header and the `<link rel="describedby">` elements list every format of the record with its
  media type and profile, and the permalink as `cite-as`; a stranger asking a private record's page with a format in the key or the `Accept` gets 404 and no `Location`; each citation format's `Link` type equals its address's Content-Type.
- [ ] T014 [US2] `negotiation.py` with `FormatRedirectMixin` on the overview views of the six
  kinds, `addresses.py`, the three citation entries registered, the `<link rel="describedby">`
  elements and `cite-as` in `overview/page.html`'s head, and the page of a person and an
  organization covered.
- [ ] T015 [US2] The page's redirect and `Link` header written up in the how-to of T012.

## Phase 3: User Story 3 — A portal developer adds a metadata format (P3)

### Group 6

- [ ] T016 [US3] Test `test_registering.py`: a format registered for datasets only through
  the public `register` call appears at a dataset's API address by key and media type, in its
  page's `Link` header and head and redirect, and on no project, and the
  docs example runs as written.
- [ ] T017 [US3] The how-to for portal developers under
  `docs/portal-developers/how-to/forms-filters-and-the-api/` with a working example the test
  runs, and its entry in the section's index.

## Phase 4: User Story 1 — A reader takes a record's metadata or citation in the format they need (P1)

### Group 7

- [ ] T018 [US1] Tests on the rendered pages: each of the six kinds has the Metadata button as a
  link to the record's JSON in its header, the dialog lists each format of the kind in family
  order with its address, a person and an organization have no DataCite XML or citation tab, a
  citation tab carries the note where the citation has one, a registered format appears in the viewer's tab list, and a private record's formats load for a person who may open it. They fail because the button and the viewer do not exist.
- [ ] T019 [US1] The Cotton components `formats.html` and `formats_dialog.html`, the viewer's block
  at the end of `fairdm.css`, the button and script and the dialog in `overview/page.html`, the
  buttons on `person.html` and `organization.html`, and the context that gives the viewer its
  tabs, ported from the prototype and cleaned to the standards above.

### Group 8

- [ ] T020 [US1] Tests of the script's behaviour in the repository's browser tests: switching a
  tab loads that address's text, the last format used is reopened, `#metadata-<key>` and `#cite`
  open the right tab, an unknown key leaves the viewer closed, copy puts the text on the clipboard,
  download is the same text, and a failed load shows the error and a retry. They fail because the
  script does not exist.
- [ ] T021 [US1] `fairdm/static/js/record-formats.js` ported and cleaned, including the tab row
  that scrolls sideways with the chosen tab in view and the one fixed size.
- [ ] T022 [US1] The how-to for readers under `docs/users/`, specifications 018 and 019 amended
  where the header offers Metadata, specification 036 amended where the citation formats are the
  viewer's tabs, the README, and the `CHANGELOG.md` entries.

## Phase 5: Fixes found checking the viewer against the accepted prototype

### Group 9

- [ ] T023 [US1] Test and fix: the DataCite JSON and XML of a project, a dataset with a DOI and a
  sample in the development data answer 200. Today they fail with `'Contributor' object has no
  attribute 'DEFAULT_IDENTIFIER'` where a credit's contributor is the base class and not its
  person or organization. The credit's contributor is read as its real person or organization
  wherever a transform needs its identifiers, and a test builds a credit whose contributor is the
  base class. The slow test over the development data must cover the same records the demo
  holds.
- [ ] T024 [US1] The failed-load alert's "Try again" button sits at the alert's right edge as in the
  prototype, and the alert is the prototype's height at 390 wide.
- [ ] T025 [US1] The viewer is the prototype's height at 390 wide (its code block and footer
  buttons), and each format's description under the tabs reads as in the prototype.
- [ ] T026 [US1] "About the format" shows for the formats the prototype shows it for, with the
  prototype's addresses, hidden otherwise with no `href="#"`.
- [ ] T027 [US2] The `Link` header and the `<link rel="describedby">` elements give absolute
  addresses, and `cite-as` comes first in the header, as in the prototype.

### Group 10

- [ ] T028 [US3] Test and fix: a format a portal registers lands after the shipped formats of its
  family, so the Metadata button's link without a script and the viewer's first-time tab are JSON.
  The app that ships the formats is listed ahead of the portal's apps in the installed apps, and
  a test registers a JSON-family format before the shipped ones and expects JSON first.
- [ ] T029 [US2] Test and fix: a site with an empty name gives DataCite XML valid against the
  schema: the publisher is DataCite's "unavailable" value when the citation's publisher is empty,
  as the creators already are, and the test that pinned the empty publisher asserts it and
  validates the XML.
- [ ] T030 [US1] Test: a person who may open a private dataset, sample and measurement gets
  every format of each from the API address (200) and from the page (303), in one sweep.
- [ ] T031 [US2] Changelog and reference: a Changed entry names the removed project JSON-LD
  functions and what replaces them, the citation text's new Content-Type and the address method
  returning nothing for a record with no route, the data-model reference row says the same, and
  the empty lines splitting the Added bullets go.
- [ ] T032 [US2] The JSON-LD writer's functions that share the overview plugin and its page are
  one class with `describe()` as its entry point; `contributor_data` and `project_data` stay as
  they are.
- [ ] T033 [US3] Test: the shipped formats of a dataset are in the order JSON, JSON-LD, DataCite
  JSON, DataCite XML, Citation, BibTeX, RIS.
- [ ] T034 [US2] Count the queries of a dataset's `?format=datacite` with a few hundred samples;
  where the count grows with the rows, the writers read the citation and the team from the
  plugin's own `get_citation_details` and `get_contributions` and not the whole page context, and
  a test pins the count.
- [ ] T035 [US1] Small fixes: copy with nothing loaded does nothing and says nothing; a rejected
  clipboard write says so; the head's `<link rel="describedby">` carries the profile as FR-017
  asks; the viewer's download name uses the API's rule; the import of a leading-underscore helper
  across modules goes (the helper is renamed public where it is shared); the 406 message uses the
  kind's translated name; the Link header example in the API page lists jsonld first; and the
  added specification text is worded for a reader of the repository alone.
