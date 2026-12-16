# FS-019 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/036-citation-downloads/decisions.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/036-citation-downloads/spec.md (Clarifications, every question)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/049-record-metadata-formats/decisions.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/049-record-metadata-formats/spec.md (Clarifications, every question)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/spec.md (Clarifications, the question on the schema.org description in the page head; also FS-009's, and the other questions are FS-009's, FS-011 to FS-017's and FS-024's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/003-core-projects/decisions.md (the opening, D-012 and D-017; the opening is also FS-007's and FS-011's, and the other sections are FS-007's, FS-008's and FS-011's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/004-core-datasets/decisions.md (the opening and D-002; the opening is also FS-007's and FS-012's, and the other sections are FS-007's, FS-008's and FS-012's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/004-core-datasets/spec.md (Clarifications, the question on metadata export)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/009-fairdm-contributors/decisions.md (the opening, D11 and D19; the opening is also FS-004's and FS-005's, D19 is also FS-004's, and the other sections are FS-004's, FS-005's, FS-006's and FS-008's)

Each section below keeps its own N-numbers, R-numbers and D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 036 (citation downloads) and 049 (a record's metadata formats), which this specification replaces whole, and 003 (the project record), 004 (the dataset record), 009 (contributors and contributions) and 018 (the record overview pages), whose sections on export, citations and machine-readable metadata are here. The rest of 003 is in FS-007, FS-008 and FS-011; of 004 in FS-007, FS-008 and FS-012; of 009 in FS-004, FS-005, FS-006 and FS-008; of 018 in FS-008, FS-009, FS-011 to FS-017 and FS-024. Where a section names 011 it means the REST API's specification (now FS-020), 019 the person and organisation pages (now FS-004 and FS-005), 034 the permalink (now FS-007) and 014 and 015 the dataset pages and an image field specification later withdrawn (now FS-012 and FS-007). A bare `#NNN` is an issue or pull request on https://github.com/FAIR-DM/fairdm.

## A record's citation

From 036. Rationale too long for the specification, and every ambiguity resolved while it was written. The
feature was agreed from the prototype the maintainer had already seen
(https://github.com/FAIR-DM/fairdm/issues/668) and from #673. Each reading below was chosen without
putting it to him again, and each is open to his veto at the specification's review.

### Clarifications (036, session 2026-11-13)

The feature was agreed from the prototype the maintainer had already seen (#668), and each question
was answered from it and from the issue, without putting it to him again. The longer reasoning is below.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 036 files linked above.

- Q: The issue says the formats name "the people credited as creators, or everyone credited when no
  one is". The text citation names different people for a sample and a measurement. Which wins?
  → A: The formats name exactly the people the text citation names. Two citations of one record that
  disagree about who made it would be a defect, and 018 already settled who each kind of record credits (now FS-019, FS-012 and FS-013). The issue's wording came from the prototype, which builds every kind of record
  the same way.
- Q: A dataset with a data publication is cited as that publication. Is its BibTeX and RIS the
  publication's or the dataset's? → A: The publication's, so that all three formats cite the same
  work, and the viewer's note to cite the publication holds for each of them.
- Q: Which entry type does each kind of record take? → A: A dataset and a measurement are data in
  both formats. A project and a sample have no closer type in either format and take the general
  one. A dataset cited as its data publication takes the publication's own type.
- Q: Who may open a format's address? → A: Whoever may open the record's page. Anyone else gets the
  same answer as for the page, so the address tells nobody that a private record exists.
- Q: Is Download offered for the text? → A: No. Text is for pasting, and Download is offered for
  BibTeX and RIS only, as on the prototype.
- Q: Does the viewer remember the format a reader chose? → A: Yes. The prototype keeps it in the
  browser, so a reader who works in BibTeX sees BibTeX on the next record they open.
- Q: What does a format say for a record with no DOI or IGSN? → A: It gives the record's permalink as
  its address, as the text does, and no DOI.

### The agreed reading

A reader on any project, dataset, sample or measurement page can take its citation as BibTeX or RIS
as well as text: copied from the Cite panel or downloaded as a file. A reference manager or a script
can fetch either format from an address of its own. Both formats are built from the record and cite
the same work as the text citation. The Cite panel itself, its place and its text citation are
#672's. Contributor export formats are #245's. The other new panels on the redesigned pages are
#674 and #675.

### D1. The formats name whoever the text citation names

#673 describes the creators as "the people credited as creators, or everyone credited when no one
is". That is how the prototype builds every kind of record. Specification 018 (whose citation rules are now in FS-019, FS-012 and FS-013) sets the text citation differently for each kind: a sample names its collectors and a measurement the people who
made it, and nobody falls back to everyone credited. A record whose BibTeX named different people
from its text citation would be cited two ways at once. The formats follow the text, and the text
is unchanged.

**ADR:** none. It follows from the citation rules 018 already set, now in FS-019, FS-012 and FS-013.

### D2. A dataset with a data publication is cited as that publication in every format

FS-012 already cites such a dataset as its data publication and tells the reader to cite
the publication rather than the page. BibTeX and RIS of the dataset itself would contradict that
note. The publication carries its own type, people and identifier, so its BibTeX and RIS take them.

**ADR:** none. It follows from FS-012.

### D3. Entry types

RIS has a type for data (`DATA`), and so does BibLaTeX (`@dataset`), which the common reference
managers read in BibTeX files. It fits a dataset and a measurement. The build confirms the BibTeX
type against the reference managers it tests with. Neither has a type for a research project or a
physical sample, so both take the general type (`@misc`, `GEN`), as the prototype does. A dataset cited as its data publication takes
the publication's own type.

**ADR:** none. A mapping between two published vocabularies with no choice of note in it.

### D4. A format's address is answered as the record's page is

The address of a format answers a viewer who may not open the record exactly as the page does, and
an unknown record with not found. This is the rule the permalink already follows (FS-007, 034's D3): an answer that differs for a private record and a missing one tells a visitor the private
record exists.

**ADR:** none. Recorded in ADR 0042 for the permalink, and the same reasoning applies.

### D5. Download is for BibTeX and RIS only, and Download takes the format's address

The text is for pasting into a document, so it has nothing to import and no Download, as on the
prototype. The prototype saves what the panel shows. Here Download takes the file from the format's
address, so the file a reader saves and the file a tool fetches are one and the same.

**ADR:** none. Local to the Cite panel's script, and the page's other tabs already behave this way.

### D6. The panel remembers the reader's format

The prototype keeps the last format chosen in the reader's browser and shows it on the next record.
A reader who works in BibTeX would otherwise switch on every page. It is kept in the browser, never
on the server, so it needs no account and records nothing about the reader.

**ADR:** none. Behaviour taken from the agreed prototype.

### D7. Specification 018 is rewritten, not annotated

Specification 018 lists exporting a citation as not yet available (FR-016) and describes the
citation card as text with a way to copy it (FR-014). This feature's pull request rewrites both so
the specification reads as the pages are. #672 drops the placeholder from the pages, and this
feature makes the capability real.

**ADR:** none. Local to the Cite panel's script, and the page's other tabs already behave this way.

### D8. Two stories

The reader taking a citation from the panel, and a tool fetching it from its address, are two things
a person sets out to do. The second serves people who never open the page (a reference manager's
import by address, a script citing many records). Format choice, Copy, Download, records without a
DOI and private records are scenarios under them.

**ADR:** none. How this specification is divided, not how the code is built.

### D9. Goals

#673's footer claims G10 and G14. G10, data and metadata reachable by machines: each format has an
address a tool can fetch. G14, metadata complete enough for a publication addon: the formats carry
the same creators, year, title, publisher and identifier a publication needs. Both claims hold.

**ADR:** none. A record of which goals the feature serves.

### D10. TeX's special characters are escaped before the BibTeX writer sees them

`pybtex`'s writer passes values through `latexcodec`, which escapes `& % # _ ~` and keeps every
other letter as UTF-8, but leaves `\ { } $ ^` alone and refuses a value whose braces do not
balance. Those five are written first as LaTeX's own commands for them: `\textbackslash{}`, `\$`,
`\textasciicircum{}`, and `\{` `\}` for a brace with a partner in the value or
`\textbraceleft{}` `\textbraceright{}` for one without, which keeps every entry balanced. A line
break becomes a space, as BibTeX itself reads it. Letters outside English stay UTF-8, which every
current reference manager reads, rather than being turned into accent commands.

**ADR:** none. It is how this one writer is used, and nothing else depends on it.

### D11. The format switch answers the arrow keys

The prototype's switch is a `role="tablist"` whose buttons respond to clicks only. A tab list is
expected to move with the arrow keys, Home and End, as the description tabs on the same page
already do. The port adds that and nothing else.

**ADR:** none. Local to the Cite panel's script, and the page's other tabs already behave this way.

### D12. A format's address reads the page's own context

The address asks the record's overview plugin for its page context and takes the formats from it,
so the file and the panel cannot disagree, and access is the page's own decision. It costs the
page's queries for a file that is fetched rarely. A separate path that gathered only the
citation's inputs would need each kind of record to compute them twice, once for the page and once
for the file, and keep the two in step by hand.

**ADR:** none. **Revisit if** a reference manager or a harvester fetches the addresses in bulk.

### D13. A dataset cited as its data publication gets the publication's full citation as text

Today that text is the publication's title, cut at 80 characters, naming nobody. FS-012 says such a dataset's citation is the publication's citation, and FR-004 asks the BibTeX and RIS to
give the same people, year, title, publisher and DOI as the text and to cite the publication. Both
can only hold if the text is the publication's citation too, so it is written from the same
publication as the formats: its authors, year, full title, publisher and DOI. This brings the text to the rule FS-012 already sets, so the feature's boundary (the wording follows FS-012) stands. One existing test that pinned the shortened title changes.

**ADR:** none. It follows from FS-012 and changes one case of one plugin.

### D14. A legacy IGSN that does not resolve gives no link in any format

A sample whose IGSN is not a doi.org identifier gets no link in its text today, and no permalink
in its place. FR-004 asks the formats to follow the text and FR-005 asks them to give the IGSN.
The formats follow the text: no DOI and no URL. A test holds it so the choice is kept on purpose.

**ADR:** none. Local to this feature.

### D15. Review, carried as watch items

The plan was reviewed before any code was written. Its three blocking findings were fixed in the
plan: the dataset's publication case (D13), braces paired by order in the BibTeX escaping, and the
writers grouped as methods of the citation they write. These were also taken into the plan:
explicit publication types instead of reading the import tables in reverse, DOI and URL written
unencoded in BibTeX, a name's particle and suffix kept, the component's gallery annotations kept,
the owning plugin built once per request in the address's view, `latexcodec` in place of a second
TeX decoder in tests, and the plan's citation tests taking their expected values from their own
fixtures. Whoever builds it is told: no test may derive its expected people or title from `work`.

**ADR:** none. Review record.

### D16. The BibTeX writer overrides one protected method of pybtex

`pybtex`'s BibTeX writer encodes every field through `_write_field` and offers no public way to
leave a field alone. `CitationWriter` overrides that one method so `doi` and `url` are written as
given. The version bound (`<0.27`) and the read-back tests catch a change to it.

**ADR:** none. Local to one writer.

### D17. An organisation in RIS is written as its plain name

RIS has no way to mark a name as an organisation's. Some reference managers read an author holding
a comma as "Family, Given". An organisation's name is written as it is, which every reference
manager reads correctly unless the name itself holds a comma. BibTeX braces it, so it stays one name
there in every case.

**ADR:** none. Local to the RIS writer.

## A record's metadata formats

From 049. Decisions taken while specifying, where the request and the prototype left a gap. Each says what
was open, what was chosen and why it holds. The prototype's own decisions (#847 and `PROTOTYPE.md`
on the `prototype-record-formats` branch) are agreed and not repeated here.

### Clarifications (049, session 2026-12-11)

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 049 files linked above.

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

### Clarifications (018, session 2026-09-25)

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 018 files linked above.

- Q: The schema.org description in the page head is read by machines, not people. Does it follow
  the same visibility rules as the page? → A: Yes. It carries nothing the viewer could not read on
  the page. On a public, unpublished dataset it names the variables measured but gives no values.

### Three stories, not five

The prototype lists five: a reader opens a format, a reader shares a link, a program asks the API,
a program asks the page, a portal developer adds a format. Sharing a link is a way of opening a
format, so it is scenarios under the reader's story. Asking the API and asking the page are the
same thing a program sets out to do, from two starting addresses, so they are one story. The
portal developer's story stays apart from the readers' and programs'.

### The reader's story comes first, the program's second

The viewer is what a person sees, so it is P1. The viewer reads the API's format addresses, so the
build makes the program's story first, as the prototype's build order says.

### A link ending in `#cite` opens the viewer while the Cite panel is still there

The Cite panel stays until #855 removes it, and today `#cite` is its anchor. #854 gives `#cite` to
the viewer, and #855 says links to `#cite` keep working by opening the viewer. Having `#cite` open
the viewer from this feature on means the link means one thing throughout. The Cite button scrolls
to the panel by a script of its own, so it keeps working until it goes.

### The DataCite formats follow the record's citation

What year and publisher a DataCite record gives was open: dataset publishing today takes the year
it is rendered and leaves the publisher empty. The citation (018 and 036, now FS-019, FS-012 and FS-013) already settles creators, year and publisher for each kind of record, and a DataCite record that disagreed
with the citation on the same page would be wrong in one place or the other. So the DataCite
formats give the citation's creators, year and publisher. The prototype's decision that a sample or
measurement with no creators of its own is credited to its dataset's creators is kept, read as "a
sample or measurement whose citation names nobody". Contributors beyond the creators are given with
their roles, as the project conversion already does.

### A sample's sample type is its DataCite resource type

The maintainer decided a sample is `PhysicalObject` and a measurement is `Dataset` with its measurement type
as its resource type. The sample type is given as the sample's resource type the same way, so both
carry what kind of thing they are.

### DataCite's current kernel-4 schema, not 4.4

The publishing template names kernel 4.4, which has no resource type for a project. The output is
checked against DataCite's current kernel-4 schema, which has one. Dataset publishing's XML moves
to that version, because it becomes the same output. The plan names the exact version.

### A format the record's kind lacks: refused by the API, ignored by the page

The prototype's API answers "not acceptable" and its page shows the page as usual. Both are kept:
the API is where a program learns it asked for something that does not exist for that record,
and the page must never fail a reader whose address happens to carry `?format=`.

### A duplicate key or media type stops the portal at start-up

A format a portal developer adds with a key or media type already taken would make one of the two
unreachable without saying so. Stopping at start-up with both named is the safeguard. Replacing a
shipped format was not asked for, so it is not offered.

### The adder of a format is a portal developer

`CONTEXT.md` limits a portal developer to models, registration, forms, filters, admin classes,
settings, templates and a deployment. Adding a format is registration in the portal's own code,
so it is within that, and #854 names the portal developer. The documentation goes under
`docs/portal-developers/`.

### Sample and measurement pages gain a schema.org description

Specification 018 put schema.org metadata for samples out of scope. #854 makes the page head's
JSON-LD the format list's JSON-LD, which every kind of record has, so sample and measurement pages
carry it too. Specification 018 is amended to say so.

### Specifications amended in this pull request

Specification 011's FR-009, edge case and assumption on formats; 018's FR-025 and the out-of-scope
note on samples' schema.org metadata; 019's FR-015 and FR-025; 036's FR-009 and boundary. The Cite
panel's removal from 018 and 036 is #855's.

### D1 The DataCite JSON is checked against the 4.3 schema with its resource types widened

DataCite publishes its XML schema for every kernel-4 version, the current one being 4.7, but its
JSON schema only up to 4.3, whose list of general resource types stops before `Project`. The tests
check the DataCite JSON against the 4.3 schema with that one list widened to the values the 4.7 XML
schema gives, and check everything else as published. A person or organization's DataCite JSON is
checked as the creator of a minimal valid record. The spec's "valid against the published kernel-4
schema, XML and JSON respectively" is met for the XML as written and for the JSON as far as DataCite
publishes one.

**ADR:** none — a choice of how the tests validate, nothing downstream inherits it

### D2 A sample is a schema.org Thing with an additional type, a measurement a Dataset

schema.org has no type for a physical specimen. A sample's JSON-LD is a `Thing` whose
`additionalType` names its sample type, as the prototype has it. A domain vocabulary may serve
better and can replace it inside the one JSON-LD writer. A measurement is data, as DataCite
describes it, so its JSON-LD is a schema.org `Dataset` with its measurement type as
`measurementTechnique`.

**ADR:** none — local to the sample's JSON-LD writer

### D3 A portal registers a format in its app's `ready()`

The list is code, not settings and not a model. A portal calls `formats.register(...)` from its
app's `ready()`, the way Django registers signal handlers, so a mistake stops the portal at start-up.
Discovery of a module by name was weighed and not added: it is a convention a portal would need to
learn for one call.

**ADR:** none — follows the registration pattern the repository already has for sample and measurement types

### D4 Every closed list of the 4.3 JSON schema is widened

The 4.3 schema closes more lists than the resource types: relation types, related identifier types,
contributor types and date types as well. The tests widen each to the values of the 4.7 XML schema,
an independent source, and check everything else as published. This replaces D1's one list.

**ADR:** none — a choice of how the tests validate

### D5 A format's profile is carried beside its media type

JSON-LD's media type is `application/ld+json` with a schema.org profile. Matching an `Accept` header
compares the bare media type; the `Link` header and `<link>` elements give the profile.

**ADR:** none — local to the format list

### D6 A list answers JSON only

The format renderers apply to a record's retrieve action alone, as the specification's boundary says.

**ADR:** none — restates the specification

### D7 Dataset publishing's tests follow the dataset's DataCite XML format

Dataset publishing's XML is now the dataset's `datacite-xml` format (FR-030), so the tests that
pinned the old template's output change to what the format gives. Four assertions changed:

- A dataset with no DOI had no `identifier` element. It now has its permalink, with the identifier
  type `URL`, because the format never leaves the identifier out.
- The publisher was the portal's identity name and was empty when it had none. It is now the
  citation's site name, as the specification's clarification says. The three tests that set the
  identity page's name, the `SITE_NAME` setting and an empty name now set the site's own name; one
  of them checks that a name saved on the identity page no longer reaches the publisher.
- The helper that built a request now gives it a user and a site, because the format reads the
  citation from the dataset's overview, which needs both. A request made by the portal has them.

A test was added that `build_metadata` returns the `datacite-xml` format's text. The publication
year is no longer the day of rendering but the year the citation gives.

**ADR:** none — follows from FR-030 and the citation clarification

### D8 The format list is the one definition of every metadata format

The API, the page's redirect and links, the page head's schema.org description, dataset publishing
and the viewer read one list, so a format added once is offered everywhere.

**ADR:** docs/adr/0054-every-metadata-format-is-defined-once-in-the-format-list.md

## Exporting a project's metadata

From 003. The original specification was written on 2026-01-14, before most of the project app existed. It
described five layers at once: the domain model, the forms, the portal views, the admin, and a set
of cross-cutting concerns. Nineteen of its twenty-five requirements no longer match the code.

This file records what the old text said, what the code does, which way each disagreement was
settled, and why. It is the reason the specification now says what it says.

Every decision below was taken on 2026-08-18. Where a decision was settled without the maintainer
present it is marked **self-resolved**, and it stands unless he says otherwise.

### D-012 — Metadata export is kept and is largely unbuilt

**Self-resolved.**

The old FR-023 required machine-readable export carrying descriptions, dates, identifiers and
contributors. What exists are two administrative actions: one emitting six scalar fields
(`fairdm/core/project/admin.py:129`) and one emitting three (`:154`). Neither carries a related
record. There is no linked-data export for projects at all, and the export tab in the portal is an
empty page (`fairdm/core/project/plugins.py:35`).

Settled in the specification's favour. Export is the mechanism by which a project record becomes
findable outside the portal, which is most of why the metadata is collected. The requirement stands
and the work is real.

The empty portal export tab is out of scope here — it is a view.

### D-017 — The export mapping belongs in the transform layer that already exists

**Settled by the maintainer, 2026-08-18. This corrects a fault in the plan, not in the code.**

The plan called for a new module holding two functions. The package already has a transform layer for
this job — `BaseTransform` with `export()`, `import_data()` and `validate()`, and five concrete
adapters over it for DataCite, schema.org, CSL-JSON, ORCID and ROR
(`fairdm/contrib/contributors/utils/transforms.py`). The project export duplicated that structure one
model over, and called into it besides, so both mechanisms sat in the same call stack.

The mapping is unchanged and now lives in `fairdm/core/project/transforms.py` as
`ProjectDataCiteTransform` and `ProjectSchemaOrgTransform`.

Neither the review of the plan nor the review of the code caught this, because the plan presented the module as a fresh
requirement and both reviewers judged the framing rather than the repository. The lesson is narrow
and worth keeping: **a plan that introduces a mechanism should have to name what it looked at and
rejected**, or a reviewer has nothing to weigh it against.

Generalising `BaseTransform` beyond `Contributor`, and giving it a registry so a portal or an addon
can supply a format, is filed as #176 and is not attempted here.

## Export leaves the dataset record

From 004. The original specification was written on 2026-01-15, before most of the dataset app existed. It
described five layers at once: the domain record, the querysets, the forms, the filters and the
admin, plus a set of testing requirements. Its `tasks.md` reports 162 of 163 tasks complete and the
directory carries a file announcing the same, which is what prompted this rewrite.

Two of those five layers have since been specified properly and separately — FS-012 owns the pages and the forms, FS-007 owns the image field — so most of the
disagreement below is about which document owns what, and the rest is about which of the code and the
text was right.

This file records what the old text said, what the code does, which way each disagreement was
settled, and why. It is the reason the specification now says what it says.

Every decision was taken on 2026-08-18. Where one was settled without the maintainer present it is
marked **self-resolved**, and it stands unless he says otherwise.

### Clarifications (004, session 2026-08-18)

The original text was written on 2026-01-15, before most of the dataset app existed, and it
described five layers at once. Each disagreement with the code was settled and recorded in
`decisions.md`; the questions and answers below are the ones that shaped this document.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 004 files linked above.

- Q: Does it own metadata export? → A: No. No export exists today, and it is expected to become an
  addon rather than part of the core record (D-002).

### D-002 — Metadata export leaves this specification entirely

**Settled by the maintainer, 2026-08-18.**

The old text implied export in two places: FR-041 permitted bulk metadata export from the admin, and
the admin module's own docstring advertises "Bulk metadata export (JSON/DataCite format)" as
available.

No export exists. `admin.py` declares no actions at all, so both statements are false. The one piece
of export machinery in the repository is `templates/publishing/datacite44.xml`, rendered only by
`fairdm/contrib/import_export/views.py:283` and `utils.py:38`, neither of which is reachable —
`fairdm/contrib/import_export/urls.py` has every route commented out and ends with an empty
`urlpatterns`.

The maintainer's ruling is that export is not part of the core record and is expected to become an
addon. The requirement therefore leaves this specification rather than being kept and built, which is
the opposite of how the same question was settled for projects, and deliberately so: projects gained
an export because one was asked for, datasets get none because the mechanism is moving out of the
package.

What the specification keeps is the *reason* export exists — that the record's metadata be complete
and correctly typed, which is goal G14. An addon can only submit what the record holds.

## Contributor metadata and citations

From 009. Every disagreement between the specification written on 2026-02-18 and the code as it stands on
2026-08-20, and how each was settled. Decisions marked **ruled** were settled by the maintainer.
Decisions marked **self-resolved** were settled against the repository's own conventions, the
sibling specifications, or evidence in the code, and are recorded here for veto.

The original text was accompanied by a task list of 174 items, every one of them marked complete.
Those marks are not treated as evidence anywhere below. The clearest reason why: the whole of its
Phase 7, "Organisation Ownership by Authenticated Users", is marked complete, and the mechanism it
describes was deleted by migration `0017_remove_manage_organization_permission`.

### D11 — Metadata export and citations leave, and citations were never built

**Ruled** on the departure; **self-resolved** on the finding.

FR-011, FR-012, FR-012a and FR-012b covered DataCite and Schema.org export and a public interface for
defining further formats. FR-019 required formatted citations "following standard academic styles
(APA, Chicago)". Two findings go with them into the export specification, because they are that
specification's work and not this one's:

- **Nothing generates a citation.** There is no citation renderer, no CSL processor and no style
  handling anywhere in the repository. `CSLJSONTransform.export` (`utils/transforms.py:374`) emits a
  single CSL-JSON author fragment, which is an input to a citation processor rather than a citation.
  APA and Chicago appear only in the specification.
- **The documented interface does not exist.** `docs/portal-development/contributors.md:293`
  documents a `TransformRegistry` and `to_internal` / `to_external` class methods. No such name
  exists in the codebase; the real contract is instance methods `export` and `import_data`. Every
  code sample on that page would raise. The base class the page tells developers to subclass is also
  excluded from the package's advertised interface (`utils/__init__.py:52`).

Also carried across: the Schema.org output sets no `@context` (`utils/transforms.py:224`), so it is a
Schema.org-shaped fragment rather than the JSON-LD the requirement asks for, and the project-level
transform in the same repository does set one (`fairdm/core/project/transforms.py:193`). And
`BaseTransform.validate` returns `isinstance(data, dict)` (`utils/transforms.py:103`) with no
subclass overriding it, so malformed input passes validation and yields empty strings.

### D19 — Tests that assert a defect, or pass for the wrong reason, are rewritten

**Self-resolved.**

The audit reconciled each requirement against a passing test, and several tests turned out not to
cover what their names claim. Each is rewritten as part of the work that touches its subject:

- `test_models.py:76` asserts a person is not claimed after an email address is set. `is_claimed` is
  a plain field that nothing recomputes, so the assertion holds however the code behaves.
- `test_admin.py:223` claims to cover the sub-organisation inline and asserts that the page contains
  either "parent" or "sub". The parent form field alone satisfies it, so it passes with no inline
  present — which is the current state.
- `test_tasks.py:231` claims to cover a 500 from the ROR service. Its mock never raises on
  `raise_for_status`, so the retry path is never entered and the test passes through an unrelated
  branch. Carried to the synchronisation specification with the code it covers.
- `test_transforms.py:47` is named for exporting a person's affiliation and asserts nothing about
  affiliation, behind a comment saying affiliations are not exported. They are. Carried to the export
  specification.
- `test_managers.py:61` claims `claimed()` excludes inactive people. It filters on the claim value
  only, and the test passes because its fixture never sets that value.
- `test_transforms.py:218`, `:228` "validate" a stub by passing it well-formed dictionaries. They
  would pass if the method were deleted. Carried to the export specification.

`ghost()`, `invited()`, `real()` and `active()` have no tests at all, and no test links a credit to a
sample or a measurement.

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### A record's citation

- **The Cite panel is gone; the citation is read in the Metadata viewer** (036's research: "The Cite panel exists in `main`", N1 "the Cite panel at the head of the side column", N3 and N4 "the format switch and Download are added to it"; D5, D6 and D11, which speak of the Cite panel's script; 036's planning notes N3 to N5). "Remove the Cite card, the For machines section and the REST API button now the Metadata viewer is in" (#861, 52c3996c7) removed the Cite button, `<c-overview.cite>` and its script. The `overview.cite` block is still in `fairdm/templates/overview/page.html`, empty, because the sample and measurement templates name it. Text, BibTeX and RIS are the Citation, BibTeX and RIS tabs of the viewer (`fairdm/templates/cotton/overview/formats_dialog.html`, `fairdm/static/js/record-formats.js`), and a link ending in `#cite` opens the viewer on the Citation tab.
- **The citation's own list of formats is gone** (036's research N2 and "What already exists"; 049's planning notes: "the citation's own format list (`get_citation_formats` in `core/plugins.py`) … belong to issue 855"). #861 removed `get_citation_formats`, `get_citation_address`, `fairdm.core.citation.FORMATS` and `CitationFormat`. The citation formats are the `text`, `bibtex` and `ris` entries of the format list, and `written(citation, key)` in `fairdm/contrib/formats/writers/citation.py` writes one. Each overview plugin still builds one `Citation` with `build_citation`, as N2 decided.
- **Download is offered for the text too** (036's clarification "Is Download offered for the text? → A: No", D5, and the old FR-002). The viewer's Download is on every tab, the Citation tab included, and saves the `.txt` file that `cite/text/` serves. Why: the viewer offers every format the same way (049's FR-021: copy the text, open the address and download the file, on each tab).
- **One remembered choice for every format, and the viewer opens on JSON the first time** (036's FR-001: "show the text until the reader chooses another"; the clarification "Does the viewer remember the format a reader chose?" and D6). The viewer keeps the last tab chosen in the browser under `fairdm.recordFormat`, whatever its family, and opens on it, or on the record's first format, JSON. Why: 049's FR-022.
- **The switch's arrow keys are the viewer's tabs'** (D11). `record-formats.js` moves the choice with the left and right arrows, Home and End, wrapping at the ends; `tests/test_browser/test_record_formats.py` holds it. Copy, Download and the remembered format, which the review of 036 found untested because they are JavaScript, are held by the same browser tests.
- **A line break becomes a space** (036's edge case: "A title with characters BibTeX or RIS treat as markup, such as braces, percent signs or a line break, reads back as written"). D10 decided it, `collapse_whitespace` in `fairdm/core/citation.py` does it, and `test_a_line_break_reads_back_as_a_space` holds it for BibTeX and for RIS (`tests/test_core/test_citation.py`). The old specification was not amended.
- **A legacy IGSN that does not resolve gives no link** (036's FR-005: "a sample with an IGSN MUST give that identifier and its resolver's address"). D14 decided it: the sample's citation link is its IGSN's link, which a legacy IGSN does not have, and no permalink takes its place. `test_a_legacy_igsn_that_does_not_resolve_gives_no_link_and_no_doi` in `tests/test_core/test_sample/test_plugins.py` holds it. The old specification was not amended.
- **A dataset cited as its data publication is cited with the publication's full citation** (D13; the old specification was not amended). `get_citation_details` on the dataset's overview plugin writes the text from the publication's authors, year, full title, publisher and DOI, as D13 decided.
- **A portal plugin that sets its own `extra_views` loses the citation addresses** (036's FR-008: "without any work by the portal's developer"). `CitationFile` is one of `RecordOverviewPlugin.extra_views`; a plugin that sets its own list keeps the addresses only by listing it, as its docstring says. Without it the record's citation formats have no address, and `viewer_tabs` leaves them out of the viewer. `test_a_portal_plugin_without_the_view_gives_the_formats_no_address` in `tests/test_core/test_plugins.py` holds it.
- **The rewrite of specification 018 was made, and 018 has since been split** (D7 and the old FR-012). #678 rewrote 018's FR-014 and FR-016, and #861 rewrote FR-014 again for the viewer. 018's shared page is now FS-009, and each record's page and citation FS-011 to FS-014.
- **`pybtex` and `rispy` are runtime dependencies, bounded below their next versions** (N6, D16). `pyproject.toml` declares `pybtex>=0.26,<0.27` and `rispy>=0.10,<0.11`, as D16's version bound asks.

### A record's metadata formats

- **The Cite button and panel, the fact sheet's For machines section and the REST API button are gone** (049's "What exists" list, which these decisions answer; the decision "A link ending in `#cite` opens the viewer while the Cite panel is still there"; the planning notes' "the button added **beside** Cite and Share (Cite stays until issue 855)" and "beside the "REST API" button, which stays until issue 855"; research "The look": "the Metadata button beside Cite and Share"). #861 removed them, as https://github.com/FAIR-DM/fairdm/issues/855 asked. A record page's header actions are Metadata and Share (FS-009), and a person's or an organisation's header has Metadata where REST API was.
- **The viewer uses the page's one copy script** (research: "The viewer's script has its own copy for now; #855 joins them"; the planning notes: "This feature's viewer carries its own copy for now"). #861 made Copy a `data-copy-from` button on `fairdm/static/js/overview.js`, which tells the viewer when the browser refuses the clipboard.
- **DataCite JSON gives the page's address as `url`, and the stored JSON schema allows it** (D1 and D4: "check everything else as published"). "Give DataCite JSON a landing page url, and align project and measurement JSON-LD" (#868, 760c6d5e4) added `url`. The copy of the 4.3 schema stored with the tests (`tests/test_contrib/test_formats/schemas/datacite_4.3_schema.json`) was changed to allow `url` as an absolute address, because the stored schema describes the metadata block only and is closed; every other property is checked as before. 049's FR-005 was amended to say so.
- **A measurement's JSON-LD is a schema.org `Dataset`** (018's FR-056: "a sample and a measurement are each a schema.org `Thing` whose `additionalType` names its sample or measurement type and whose `isPartOf` names its dataset"; the prototype's choice). #868 made a measurement a `Dataset` whose `measurementTechnique` is its measurement type; a sample is still a `Thing` with `additionalType`, and both name their dataset with `isPartOf`. 049's D2 and FR-008a were amended to say so; 018 was not.
- **A visitor who may not see a dataset's records reads no variables in its schema.org description** (018's clarification on the schema.org description and 049's edge case: "on a public, unpublished dataset it names the variables measured but gives no values"). The description names the variables only for a reader who may see the dataset's records, and none to anyone else, as FS-012 records. Why: the rule of the record list tabs (old 023, now FS-013 and FS-014), under which a visitor who may not see a dataset's records is shown nothing drawn from them.
- **JSON-LD and DataCite carry the record's address, people and related records** (049's FR-005a, FR-005b and FR-008a, which were added after the decisions above). "Give a sample's and a measurement's DataCite its location and its dataset" (#864, 2dc73dcef) and "Give a record's JSON-LD and DataCite its address, people and related records" (#866, 223082949) built them, and amended 049. `jsonld.creators_of` became `jsonld.people_of`, and `jsonld.project_data` and `jsonld.contributor_data` take the request.
- **Dataset publishing's template is gone** (research: "Dataset publishing's template `datacite44.xml` is the starting point"; the planning notes' `fairdm/core/dataset/templates/publishing/datacite44.xml`). The `DataCite` writer builds one dictionary and writes the XML from it, and `build_metadata` returns the `datacite-xml` format. No `datacite44.xml` is left in the package.
- **A dataset's DataCite XML is now served** (research: "Dataset publishing's DataCite XML is served at an address: It is not"). It is the `datacite-xml` format at the dataset's API address. The publishing views in `fairdm/contrib/import_export/views.py` are still not routed; publishing a dataset is FS-016's.
- **The page's API address is the record's own** (research: "`get_api_url` gives a sample or measurement type's API address: Fails"; the planning notes' "Shared piece 1"). `get_api_url` on the record base class reverses each type's own route, and the contributor base class has one too. Each overview plugin's `api_url` entry is now read from `get_api_url`, and nothing on the page shows it since the fact sheet's For machines section went: the viewer's JSON tab gives the address.

### Exporting a project's metadata

- **The administration interface's project exports do not read the format list** (003's D-012 and D-017; ADR 0054: "dataset publishing's DataCite XML and the metadata viewer all read that list and nothing else"). "Export selected projects as DataCite JSON" (`ProjectAdmin.export_datacite`, `fairdm/core/project/admin.py`) writes `to_datacite(project)`, the parts `ProjectDataCiteTransform` maps, without the citation's creators, year and publisher, the page's `url`, the related identifiers and the types the `datacite` format adds. "Export selected projects as JSON" (`export_json`) writes each project's schema.org JSON-LD with `jsonld.project_data`, which is not the `json` format, the API's JSON. FS-011 owns the actions.
- **`ProjectSchemaOrgTransform` is gone** (D-017: "now lives in `fairdm/core/project/transforms.py` as `ProjectDataCiteTransform` and `ProjectSchemaOrgTransform`"; 049's research: "`ProjectDataCiteTransform`, `ProjectSchemaOrgTransform`, `to_datacite`, `to_json_ld`"). `fairdm/core/project/transforms.py` holds `ProjectDataCiteTransform` and `to_datacite`; a project's JSON-LD is `jsonld.project_data` in `fairdm/contrib/formats/writers/jsonld.py`, which sets `@context`, and the test that it parses as JSON-LD with a context reads it with `rdflib` (`tests/test_core/test_project/test_transforms.py`).
- **The export the old research found is built** (003's research "Export": two administrative actions emitting six and three scalar fields, a dataset-scoped XML template, no linked-data export for projects; D-012: "largely unbuilt", "the export tab in the portal is an empty page"). A project's DataCite JSON carries its descriptions, dates, identifiers, contributors and funding references, leaves absent parts out and gives its DOI as its identifier; tests in `tests/test_core/test_project/test_transforms.py` and `tests/test_contrib/test_formats/test_writers/test_datacite.py`. The project's page has no export tab; its formats are in the Metadata viewer.
- **A portal or an addon can supply a format** (D-017: "giving it a registry so a portal or an addon can supply a format, is filed as #176 and is not attempted here"). The format list is that registry for writing (ADR 0054). https://github.com/FAIR-DM/fairdm/issues/176, which also asks for reading other formats in and one adapter base for every model, is still open.

### Export leaves the dataset record

- **Export is part of FairDM, not an addon** (004's clarification "Does it own metadata export? → A: No. No export exists today, and it is expected to become an addon" and D-002: "export is not part of the core record and is expected to become an addon"). The formats are `fairdm.contrib.formats`, an app of FairDM itself, and a dataset's DataCite JSON and XML, JSON-LD and citation are among them. Why: "Download a record's citation as BibTeX or RIS" (#678) and "Read a record's metadata in other formats" (#856). What D-002 kept, that the record be complete enough for an addon to submit, is the format's job now: the DataCite formats are checked against DataCite's schemas.
- **`templates/publishing/datacite44.xml` and the commented-out import and export routes** (D-002) are gone or changed: the template is gone (above), and `fairdm/contrib/import_export/urls.py` routes the Table Schema view alone (FS-018).

### Contributor metadata and citations

- **Citations are built, and the documented interface is gone** (D11: "Nothing generates a citation", "The documented interface does not exist"). A record's citation is written as text, BibTeX and RIS (above); a person or organisation has no citation. `docs/portal-development/contributors.md` no longer exists, and the way to add a format is the format list (`docs/portal-developers/how-to/forms-filters-and-the-api/add-a-metadata-format.md`). APA and Chicago are not offered: the text stays in DataCite's form (036's boundary).
- **A person's and an organisation's formats come from the format list** (D11: "the Schema.org output sets no `@context`"). Their JSON-LD format and the head of their pages are `jsonld.contributor_data`, which sets `@context`; their DataCite JSON is `to_datacite()`. `SchemaOrgTransform.export` itself still sets no `@context`, `BaseTransform.validate` still returns `isinstance(data, dict)`, and `CSLJSONTransform` is not a format. https://github.com/FAIR-DM/fairdm/issues/245 is still open.
- **One of the transform tests D19 named was rewritten, the others were not** (D19's two "Carried to the export specification" items). `test_datacite_export_person_with_affiliation` (`tests/test_contrib/test_contributors/test_utils/test_transforms.py`) asserts the affiliation's name and ROR ID. The validation tests are one test, `test_a_mapping_is_valid_and_anything_else_is_not`, which tests the stub as it is.
