# Feature Specification: Read a record's metadata in other formats

**Feature Branch**: `049-record-metadata-formats`

**Created**: 2026-12-11

**Status**: Draft

**Goals**: G10: data and metadata are reachable by machines through a documented API. G14: dataset
metadata is complete enough for a formal-publication addon to submit it unaided.

**Roadmap**: none. No roadmap item covers a record's metadata formats.

**Input**: #854. From the overview page of a project, dataset, sample, measurement, person or
organization, a reader can see the record's metadata in other formats (JSON, JSON-LD, DataCite JSON
and DataCite XML) and its citation (text, BibTeX and RIS), and copy or download any of them.
Programs reach the same formats from the record's API address and from its page. A portal
developer adds a format once and it is offered everywhere. The screens and decisions come from an
accepted prototype (#847).

## What exists, and what this specification changes

Today a record's metadata reaches a reader or a program in these ways, and no others:

- The API (specification 011) answers a record's address in JSON, and with browsable pages for a
  person using a browser. Any other format is refused: `?format=` naming one is not found, and an
  `Accept` header naming one is not acceptable.
- A project, dataset, person or organization page carries a schema.org description in its head.
  A sample or measurement page carries none.
- A project, dataset, sample or measurement page offers its citation as text, BibTeX and RIS in the
  Cite panel, each also at an address of its own beside the page (specification 036).
- The fact sheet ends with the record's API address and a "metadata downloads" placeholder shown as
  not available yet. On a sample or measurement page the API address is missing, because those
  pages look for an address that no route has: each sample and measurement type has its own.
- A person or organization page has a "REST API" button in its header.
- A record's page answers `?format=` and every `Accept` header with the page itself.
- Dataset publishing can render a dataset's DataCite XML, but no route serves it.

After this feature:

- Every record page has a **Metadata** button in its header that opens a viewer: one tab per
  format, the record in that format, and ways to copy it, copy its address, open it and download
  it. A project, dataset, sample or measurement's citation formats are the viewer's last tabs.
- A link to a record page can open the viewer on a chosen format.
- A record's API address answers in every format its kind of record has.
- A record's page sends a program that asks it for a format on to that format's address, and lists
  every format in its HTTP headers and its HTML head, so a harvester finds them.
- A portal developer adds a format in one place, and it is offered on the API, in the viewer and
  in the page's links.
- The page head's schema.org description is the record's JSON-LD format, on all six kinds of page.
- Dataset publishing's DataCite XML is the dataset's DataCite XML format.

## Rules this changes

None. The README's *Scope & philosophy*, `GOALS.md` and every article of `CONSTITUTION.md` were read
for a line these stories contradict, and none was found. The feature serves G10 and G14 and
Article XI's call for metadata exposed through the interface and machine-readable endpoints. The
Metadata button is a plain link to the record's first format, so no page depends on JavaScript
(README, "Not a JavaScript application"; Article XIII). The new test-only dependency is weighed in
the plan against Article VII's preference for the shared toolchain bundle, which does not rule it
out.

## Clarifications

### Session 2026-12-11

- Q: Where does a link ending in `#cite` land? → A: It opens the viewer on the citation, as the
  prototype does. The page has no Cite button and no Cite panel.
- Q: Which creators, year, publisher and identifier do the DataCite formats give? → A: The ones the
  record's citation gives: the same people, the same year and the portal as publisher. A record
  with a DOI gives its DOI as its identifier. A record without one gives its permalink, with the
  identifier type `URL`. A sample or measurement whose citation names nobody is credited to its
  dataset's creators. Every other identifier the record carries is carried too.
- Q: Which version of DataCite's schema is the output checked against? → A: The current version
  of DataCite's kernel-4 schema, the first to have a resource type for a project. Dataset
  publishing's DataCite XML moves to it, because it becomes the same output.
- Q: What does a request for a format the record's kind does not have get? → A: The API address
  refuses it as not acceptable, naming the format and the kind of record. The page ignores it and
  is shown as usual, as it is for a format nobody has registered.
- Q: Who may read a private record's formats? → A: Whoever may open the record's page. The viewer
  reads the formats as the person reading the page. Anyone else gets "not found" from every format
  address, as from the page.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A reader takes a record's metadata or citation in the format they need (Priority: P1)

A reader on the page of a project, dataset, sample, measurement, person or organization presses
**Metadata** in the header. A viewer opens on the format they used last, or on JSON the first time.
Its tabs are the record's formats, grouped by family: JSON, JSON-LD and DataCite JSON; DataCite
XML; then the citation, BibTeX and RIS. Each tab says what the format is for, shows the address it
is served from with a way to copy it, and shows the record in that format. The reader copies the
text, opens the address, or downloads it as a file. To point a colleague at a format, the reader
shares the page's address ending in `#metadata-` and the format's key. A link ending in `#cite`
opens the viewer on the citation.

**Why this priority**: This is the way a person sees that the record is available to machines,
and the only way to read its DataCite description without a program.

**Independent Test**: Load the development data. Open a dataset's page and press Metadata. Switch
to each tab and check the text shown is what the tab's address answers. Copy one, download one,
close the viewer, reload the page and press Metadata again: the viewer opens on the last format
used. Open the page with `#metadata-datacite-xml` and with `#cite`, and check where each opens.

**Acceptance Scenarios**:

1. **Given** a record page of any of the six kinds, **When** the reader presses Metadata, **Then**
   the viewer opens with one tab per format the record's kind has, in the agreed order and
   grouped by family, on the format used last, or on JSON when none has been used.
2. **Given** the viewer is open, **When** the reader chooses a tab, **Then** the viewer shows what
   the format is for, the address it is served from, and the record as that address answers it.
3. **Given** a format on show, **When** the reader copies it, **Then** the clipboard holds the
   whole text, and the reader is told it was copied.
4. **Given** a format on show, **When** the reader copies its address, opens it or downloads it,
   **Then** the address copied or opened is the one shown, and the download is the same text saved
   as a file whose type matches the format.
5. **Given** a project, dataset, sample or measurement, **When** the reader opens a citation tab,
   **Then** it shows the same citation the record's citation address serves, with the note saying
   why the citation points at this page or at the dataset, where the citation has one.
6. **Given** a person or organization page, **When** the viewer opens, **Then** it offers JSON,
   JSON-LD and DataCite JSON only, with no DataCite XML and no citation.
7. **Given** a page address ending in `#metadata-<key>` for a format the record has, **When** it is
   opened, **Then** the viewer opens on that format. **Given** one ending in `#cite` on a record
   with a citation, **Then** the viewer opens on the citation.
8. **Given** a page address ending in `#metadata-` and a key the record does not have, **When** it
   is opened, **Then** the page is shown and the viewer stays closed.
9. **Given** the viewer is open, **When** the reader moves from tab to tab, **Then** the viewer
   keeps one size and stays where it is, the text scrolls inside it, and the tabs stay on one row,
   scrolling sideways with the chosen tab in view.
10. **Given** a format that cannot be read at that moment (the reader has reached the API's request
    limit, or the network failed), **When** its tab is chosen, **Then** the viewer says it could not
    be loaded and offers to try again, and the other tabs still work.
11. **Given** a browser with JavaScript turned off, **When** the reader follows Metadata, **Then**
    they reach the record's JSON at its API address.
12. **Given** a private record, **When** a person who may open it opens the viewer, **Then** every
    format loads for them.

---

### User Story 2 - A program or harvester fetches a record's metadata in a format (Priority: P2)

A program has a record's API address, or only its page's address. From the API address it asks
for a format by `?format=<key>` or by the format's media type in an `Accept` header, and gets the
record in that format. From the page's address it does the same and is sent on (303 See Other) to
the format's address, as DOI content negotiation does. A harvester that requests the page finds
every format, by media type, in the page's `Link` header and in `<link rel="describedby">`
elements in its head, with the page's permanent address as `cite-as` (FAIR Signposting, Level 1).
A program that wants a file adds `download=1`.

**Why this priority**: A machine is the reader this metadata is written for. It comes after the
viewer in value to a person, but the viewer reads the same addresses, so it is built first.

**Independent Test**: Load the development data. For each kind of record, request its API address
with each format's key and with each format's media type, and check the answers. Request a
record's page with `?format=datacite` and with `Accept: application/vnd.datacite.datacite+json`,
and check each is a 303 to the DataCite JSON address. Request the page's headers and check the
`Link` header lists every format with its media type.

**Acceptance Scenarios**:

1. **Given** a record's API address, **When** a program asks for a format the record's kind has,
   by key or by media type, **Then** it gets the record in that format, labelled with that media
   type.
2. **Given** a record's API address, **When** a program asks for JSON, or asks with no format,
   **Then** it gets the JSON it gets today, and a browser still gets the browsable page.
3. **Given** a record's API address, **When** a program asks for a format its kind does not have,
   such as DataCite XML for a person, **Then** it is refused as not acceptable, with a message
   naming the format and the kind of record.
4. **Given** a record's API address, **When** a program asks for a key no format has, **Then** it is
   answered "not found", as today.
5. **Given** a format's address with `download=1`, **When** it is requested, **Then** the answer
   asks to be saved as a file named after the record, with the format's extension.
6. **Given** a record's page, **When** a program asks it for a format the record has, by
   `?format=<key>` or by an `Accept` header naming the format's media type and not HTML, **Then**
   the page answers 303 See Other to that format's address.
7. **Given** a record's page, **When** a browser requests it, or a request names an unknown format
   or one the record's kind does not have, **Then** the page is shown as usual.
8. **Given** a record's page, **When** it is requested by anyone who may open it, **Then** its
   `Link` header and its HTML head list each of the record's formats with its media type as
   `describedby`, and the record's permalink as `cite-as`.
9. **Given** a project, dataset, sample or measurement, **When** a program reads its DataCite XML or
   DataCite JSON, **Then** the output is valid against DataCite's published kernel-4 schema.
   **Given** a sample or measurement with a location of its own, **When** a program reads either
   format, **Then** the location is there as a point and the dataset is named with `IsPartOf`.
10. **Given** a sample or measurement of any type the portal registers, **When** a program asks its
    API address for a format, **Then** the address answers for that type, with no work by the
    portal developer.
11. **Given** a private record, **When** a program that may not open it asks the page or any format
    address, **Then** it is answered "not found", as the page is.

---

### User Story 3 - A portal developer adds a metadata format (Priority: P3)

A portal developer whose community needs another format (a domain standard, say) adds it to the
portal's format list once: its key, its name, its media type, what it is for, which kinds of record
have it, and how a record is written in it. From then on the format is served at each of those
records' API addresses, has a tab in the viewer, is listed in the page's `Link` header and head,
and a request to the page for it is sent on to it.

**Why this priority**: The shipped formats serve most portals. A community with its own standard
needs this, and it is what keeps every surface in step.

**Independent Test**: Add a format for datasets only in the portal's own code. Request a dataset's
API address with its key and its media type, open the dataset page's viewer, and read the page's
`Link` header: the format is in each. Check a project offers it nowhere.

**Acceptance Scenarios**:

1. **Given** a format the portal developer adds for some kinds of record, **When** the portal
   runs, **Then** each record of those kinds offers it at its API address, in its viewer, in its
   page's `Link` header and head, and through its page's redirect, and no other record offers it.
2. **Given** a portal developer adds a format with a key or media type a format already has,
   **When** the portal starts, **Then** it stops with a message naming both formats.
3. **Given** the shipped formats, **When** a portal developer reads the documentation, **Then** it
   shows how to add a format, with a working example.

---

### Edge Cases

Checked against `main` on 2026-12-11, by reading the code or requesting the address:

- A sample or measurement type's API address is under its type's own route. Today the overview
  page asks for a route that does not exist and shows no API address, and the record's own method
  for its API address fails for every sample and measurement type. Every record has one API
  address after this feature, and the page, the viewer and the formats all use it.
- The API answers `?format=` with a key no renderer has as "not found", and an `Accept` header it
  cannot meet as "not acceptable". Both stay as they are for keys and media types no format has.
- A record's page today answers `?format=json` and `Accept: application/json` with the HTML page.
  After this feature both are sent on to the record's JSON.
- A browser's `Accept` header names HTML, and a script's default (`*/*`) names nothing in
  particular. Both get the page.
- The citation addresses already answer as a file to save, and answer whoever may not open the
  record's page as the page does. The viewer's citation tabs read them as they are.
- A person or organization whose name is withheld is given the placeholder name in every format,
  because withholding replaces the name on the profile itself.
- No format of a person carries an email address, as no page or API answer does today.
- The schema.org description in a page's head carries nothing the viewer could not read on the
  page (specification 018, FR-056). The JSON-LD format, which becomes that description, keeps to
  it: on a public, unpublished dataset it names the variables measured but gives no values.
- A project credited to a person and an organization converts to DataCite JSON today, and each
  credit gives the real person or organization. The formats build on that conversion.
- A sample or measurement whose dataset is private is private: every format address answers a
  stranger "not found".
- The API counts each tab a reader opens against the reader's request limit. The page itself does
  not count.

## Requirements *(mandatory)*

### Functional Requirements

**The formats**

- **FR-001**: The portal MUST offer these formats, each with a key, a name, a media type and what
  it is for. (US1, US2)

  | Key | Name | Media type | Records |
  |---|---|---|---|
  | `json` | JSON | `application/json` | all six kinds |
  | `jsonld` | JSON-LD | `application/ld+json`, schema.org profile | all six kinds |
  | `datacite` | DataCite JSON | `application/vnd.datacite.datacite+json` | all six kinds; a person or organization as a DataCite creator |
  | `datacite-xml` | DataCite XML | `application/vnd.datacite.datacite+xml` | project, dataset, sample, measurement |
  | `text` | Citation | `text/x-bibliography` | project, dataset, sample, measurement |
  | `bibtex` | BibTeX | `application/x-bibtex` | project, dataset, sample, measurement |
  | `ris` | RIS | `application/x-research-info-systems` | project, dataset, sample, measurement |

- **FR-002**: Every format MUST be defined in one list. The API, the viewer, the page's redirect,
  its `Link` header and its `<link>` elements MUST all read that list. (US2, US3)
- **FR-003**: JSON MUST be the record as the API's JSON gives it today. The citation formats MUST be
  the ones the record's citation addresses serve (specification 036). (US1, US2)
- **FR-004**: DataCite JSON and DataCite XML MUST describe the same record with the same values,
  and each MUST be valid against DataCite's published kernel-4 schema, XML and JSON respectively.
  A person or organization's DataCite JSON MUST be valid as a DataCite creator. (US2)
- **FR-005**: The DataCite formats MUST give the creators, year and publisher the record's citation
  gives, and the record's DOI as its identifier, or its permalink with the identifier type `URL`
  where it has no DOI. Every other identifier the record carries MUST be carried too. A sample or
  measurement whose citation names nobody MUST be credited to its dataset's creators. Contributors
  the record credits beyond its creators MUST be given with their roles: a role that has a DataCite
  contributor type gives that type, and any other role gives `Other`. DataCite JSON MUST also give
  the address of the record's page, absolute, as `url`, on a project, dataset, sample and
  measurement, and keep the permalink as a related identifier whose relation type is
  `IsVariantFormOf`. DataCite XML has no element for it and is unchanged. (US2)
- **FR-005a**: A sample or measurement with a location of its own MUST give it as one
  `geoLocationPoint` in `geoLocations`. A measurement with no location of its own gives none, and
  never its sample's, since the reader may not be allowed to open the sample (ADR 0033). A sample
  or measurement MUST name its dataset with a related identifier whose relation type is `IsPartOf`,
  the dataset's DOI with the type `DOI` where it has one, else its permalink with the type `URL`.
  (US2)
- **FR-005b**: A dataset MUST name its project with a related identifier whose relation type is
  `IsPartOf`, given as a dataset names itself, and MUST leave it out for a reader who may not open
  the project. A measurement MUST name its sample with a related identifier whose relation type is
  `IsDerivedFrom`, the sample's DOI with the type `DOI` where it has one, else its permalink with
  the type `URL`, and MUST leave it out for a reader who may not open the sample (ADR 0033). (US2)
- **FR-006**: A project MUST be DataCite's `Project`, a dataset `Dataset`, a sample
  `PhysicalObject` with its sample type as its resource type, and a measurement `Dataset` with its
  measurement type as its resource type. (US2)
- **FR-007**: A person or organization MUST have no DataCite XML. DataCite describes them only
  inside a record's metadata, with no resource of their own. (US1, US2)
- **FR-008**: The JSON-LD format MUST describe the record in schema.org terms and MUST carry
  nothing the reader could not read on the record's page. (US1, US2)
- **FR-008a**: Every kind's JSON-LD MUST give the address of the record's page as `@id` and `url`.
  A dataset, sample or measurement MUST give its creators and the other people and organizations
  credited on it as `creator` and `contributor`, each with its ORCID iD or ROR ID as `@id` and the
  affiliation its page shows, and MUST give the publisher its citation names. A project MUST give
  its creators and its publisher by the same citation rules, and everyone else credited on it as
  `contributor`. A measurement MUST be a schema.org `Dataset` whose `measurementTechnique` is its
  measurement type, and a sample a `Thing` whose `additionalType` is its sample type. A dataset MUST name
  its project, and a sample or measurement its dataset, as a node with its own `@id`, and a project
  the reader may not open MUST be left out. A sample, or a measurement the reader may see the
  location of, MUST give it as `spatialCoverage`. (US1, US2)
- **FR-009**: No format of a person may carry an email address, a credential or any account detail.
  A withheld name MUST be given as the page gives it. (US1, US2)

**The API**

- **FR-010**: Every project, dataset, sample, measurement, person and organization MUST have one
  API address, used by the page, the viewer, the formats and the `Link` header. A sample or
  measurement's MUST be its type's own address. (US1, US2)
- **FR-011**: A record's API address MUST answer in any format its kind has, chosen by
  `?format=<key>` or by the format's media type in `Accept`, labelled with that media type. JSON and
  the browsable pages MUST answer as they do today. (US2)
- **FR-012**: A record's API address asked for a format its kind does not have MUST answer "not
  acceptable", naming the format and the kind. A key no format has MUST be answered "not found".
  (US2)
- **FR-013**: `download=1` on a format's address MUST ask for the answer to be saved as a file named
  after the record, with the format's extension. (US1, US2)
- **FR-014**: A format's address MUST answer whoever may not open the record as the API and the
  page answer them today. (US1, US2)

**The record's page**

- **FR-015**: A record's page asked for a format its kind has, by `?format=<key>` or by an `Accept`
  header that names the format's media type and not HTML, MUST answer 303 See Other to the
  format's address. Any other request MUST get the page. (US2)
- **FR-016**: The answer MUST vary by `Accept`, so a cache never serves a format to a browser or the
  page to a program. (US2)
- **FR-017**: Every record page MUST send a `Link` header and carry `<link rel="describedby">`
  elements listing each format the record has, with its media type, and with its profile where it
  has one, and MUST give the record's permalink as `cite-as`. (US2)
- **FR-018**: The schema.org description in a page's head MUST be the record's JSON-LD format, on
  the page of every one of the six kinds, samples and measurements included. (US2)

**The viewer**

- **FR-019**: Every record page's header MUST have a Metadata button, beside the actions it has
  today. It MUST be a link to the record's JSON, and MUST open the viewer directly at every width,
  with no menu. (US1)
- **FR-020**: The viewer MUST have a tab for each format the record has, in the order JSON,
  JSON-LD, DataCite JSON, DataCite XML, Citation, BibTeX, RIS, with a divider between JSON-family,
  XML and citation formats. A format a portal adds MUST take its place in its family. (US1, US3)
- **FR-021**: Each tab MUST show what the format is for, the address it is served from with a way
  to copy it, and the record as that address answers it, with ways to copy the text, open the
  address and download the file. A citation tab MUST show the citation's note where it has one.
  (US1)
- **FR-022**: The viewer MUST open on the format the reader used last in that browser, or on JSON
  when there is none. (US1)
- **FR-023**: A page address ending in `#metadata-<key>` MUST open the viewer on that format, and
  one ending in `#cite` on the citation. A key the record does not have MUST leave the viewer
  closed. (US1)
- **FR-024**: The viewer MUST keep one size whichever format is shown, with the text scrolling
  inside it. Its tabs MUST stay on one row, scrolling sideways, with the chosen tab kept in view.
  (US1)
- **FR-025**: A format that cannot be loaded MUST show that it could not be loaded and a way to try
  again, without closing the viewer. (US1)
- **FR-026**: The viewer MUST be built from the portal's existing components, with no look of its
  own beyond its size, its loading, error and ready states, and the colours of its highlighting.
  Its screens MUST match the prototype's. (US1)
- **FR-027**: Everything the viewer shows a reader MUST be translatable, and it MUST be usable by
  keyboard and assistive technology. (US1)

**Adding a format**

- **FR-028**: A portal developer MUST be able to add a format in the portal's own code by giving
  its key, name, media type, what it is for, the kinds of record that have it and how a record is
  written in it, and nothing else. (US3)
- **FR-029**: A format whose key or media type another format already has MUST stop the portal at
  start-up with a message naming both. (US3)

**Dataset publishing**

- **FR-030**: Dataset publishing's DataCite XML MUST be the dataset's DataCite XML format. (US2)

**Documentation and other specifications**

- **FR-031**: The documentation MUST describe the viewer for readers, the formats and the page's
  redirect and links for anyone writing a program, and adding a format for portal developers, with
  a working example. The documentation of dataset publishing's DataCite XML MUST say where its
  year, publisher and identifier now come from. `CONTEXT.md` MUST define a metadata format, and
  the changelog MUST record the feature. (US1, US2, US3)
- **FR-032**: Specifications 011, 018, 019 and 036 MUST read as the portal is after this feature:
  011 that a record's address answers in its metadata formats; 018 and 019 that the header
  offers Metadata, and that sample and measurement pages carry a schema.org description; 036 that
  the citation formats are also the viewer's citation tabs. They are amended in this feature's pull
  request. (US1, US2)

### Key Entities

- **Metadata format**: One way to write a record for a reader or a program: a key used in
  addresses, a name, a media type (with a profile where the media type needs one), a file
  extension, what it is for, the kinds of record that have it, and how a record is written in it.
  Not to be confused with an export, which is a table's rows as a file.
- **Format list**: The one list of metadata formats the portal offers, the shipped ones and the
  ones its developer adds.

## Boundary

- **The publishing template's schema errors** are fixed by #852. This feature builds on whichever
  version of it is on `main` when it is built.
- **Reading other formats in** stays with #176, and #245 stays open.
- **A record's full data as a file** is the tables' Export menu and the dataset's data package, not
  a metadata format.
- **Signposting beyond Level 1** (a link set of its own) is not part of this feature.
- **Content negotiation on lists**: a list answers in JSON only.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: On every record of the six kinds in the development data, every format the record
  has opens in the viewer and matches what its address answers.
- **SC-002**: The DataCite JSON and DataCite XML of every project, dataset, sample and measurement
  in the development data are valid against DataCite's published kernel-4 schemas, stored with the
  tests.
- **SC-003**: A program holding only a record's page address reaches any of its formats in two
  requests, and a program holding its API address in one.
- **SC-004**: A format added in one place is offered on the API, in the viewer, in the `Link`
  header, in the head and through the redirect, with no other change.
- **SC-005**: Dataset publishing's DataCite XML for a dataset is identical to the dataset's DataCite
  XML format.
- **SC-006**: Every record page of the six kinds lists all its formats in its `Link` header and its
  head, and the API address it names answers for every sample and measurement type in the
  development data.

## Assumptions

- Formats are written from the record on each request. Nothing is stored.
- The development data reaches every kind of record and every state the viewer has, except a
  private record, which the tests create.
- The API's request limits stay as they are. A reader opening many tabs in a minute may reach
  them, and the viewer says so (FR-025).
- The prototype's highlighting of the text shown is good enough to read, and is ported as it is.
