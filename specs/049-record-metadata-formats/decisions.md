# Decisions: Read a record's metadata in other formats

Decisions taken while specifying, where the request and the prototype left a gap. Each says what
was open, what was chosen and why it holds. The prototype's own decisions (#847 and `PROTOTYPE.md`
on the `prototype-record-formats` branch) are agreed and not repeated here.

## Three stories, not five

The prototype lists five: a reader opens a format, a reader shares a link, a program asks the API,
a program asks the page, a portal developer adds a format. Sharing a link is a way of opening a
format, so it is scenarios under the reader's story. Asking the API and asking the page are the
same thing a program sets out to do, from two starting addresses, so they are one story. The
portal developer's story stays apart from the readers' and programs'.

## The reader's story comes first, the program's second

The viewer is what a person sees, so it is P1. The viewer reads the API's format addresses, so the
build makes the program's story first, as the prototype's build order says.

## A link ending in `#cite` opens the viewer while the Cite panel is still there

The Cite panel stays until #855 removes it, and today `#cite` is its anchor. #854 gives `#cite` to
the viewer, and #855 says links to `#cite` keep working by opening the viewer. Having `#cite` open
the viewer from this feature on means the link means one thing throughout. The Cite button scrolls
to the panel by a script of its own, so it keeps working until it goes.

## The DataCite formats follow the record's citation

What year and publisher a DataCite record gives was open: dataset publishing today takes the year
it is rendered and leaves the publisher empty. The citation (specifications 018 and 036) already
settles creators, year and publisher for each kind of record, and a DataCite record that disagreed
with the citation on the same page would be wrong in one place or the other. So the DataCite
formats give the citation's creators, year and publisher. The prototype's decision that a sample or
measurement with no creators of its own is credited to its dataset's creators is kept, read as "a
sample or measurement whose citation names nobody". Contributors beyond the creators are given with
their roles, as the project conversion already does.

## A sample's sample type is its DataCite resource type

Sam decided a sample is `PhysicalObject` and a measurement is `Dataset` with its measurement type
as its resource type. The sample type is given as the sample's resource type the same way, so both
carry what kind of thing they are.

## DataCite's current kernel-4 schema, not 4.4

The publishing template names kernel 4.4, which has no resource type for a project. The output is
checked against DataCite's current kernel-4 schema, which has one. Dataset publishing's XML moves
to that version, because it becomes the same output. The plan names the exact version.

## A format the record's kind lacks: refused by the API, ignored by the page

The prototype's API answers "not acceptable" and its page shows the page as usual. Both are kept:
the API is where a program learns it asked for something that does not exist for that record,
and the page must never fail a reader whose address happens to carry `?format=`.

## A duplicate key or media type stops the portal at start-up

A format a portal developer adds with a key or media type already taken would make one of the two
unreachable without saying so. Stopping at start-up with both named is the safeguard. Replacing a
shipped format was not asked for, so it is not offered.

## The adder of a format is a portal developer

`CONTEXT.md` limits a portal developer to models, registration, forms, filters, admin classes,
settings, templates and a deployment. Adding a format is registration in the portal's own code,
so it is within that, and #854 names the portal developer. The documentation goes under
`docs/portal-developers/`.

## Sample and measurement pages gain a schema.org description

Specification 018 put schema.org metadata for samples out of scope. #854 makes the page head's
JSON-LD the format list's JSON-LD, which every kind of record has, so sample and measurement pages
carry it too. Specification 018 is amended to say so.

## Specifications amended in this pull request

Specification 011's FR-009, edge case and assumption on formats; 018's FR-025 and the out-of-scope
note on samples' schema.org metadata; 019's FR-015 and FR-025; 036's FR-009 and boundary. The Cite
panel's removal from 018 and 036 is #855's.

## D1 The DataCite JSON is checked against the 4.3 schema with its resource types widened

DataCite publishes its XML schema for every kernel-4 version, the current one being 4.7, but its
JSON schema only up to 4.3, whose list of general resource types stops before `Project`. The tests
check the DataCite JSON against the 4.3 schema with that one list widened to the values the 4.7 XML
schema gives, and check everything else as published. A person or organization's DataCite JSON is
checked as the creator of a minimal valid record. The spec's "valid against the published kernel-4
schema, XML and JSON respectively" is met for the XML as written and for the JSON as far as DataCite
publishes one.

**ADR:** none — a choice of how the tests validate, nothing downstream inherits it

## D2 A sample is a schema.org Thing with an additional type, a measurement a Dataset

schema.org has no type for a physical specimen. A sample's JSON-LD is a `Thing` whose
`additionalType` names its sample type, as the prototype has it. A domain vocabulary may serve
better and can replace it inside the one JSON-LD writer. A measurement is data, as DataCite
describes it, so its JSON-LD is a schema.org `Dataset` with its measurement type as
`measurementTechnique`.

**ADR:** none — local to the sample's JSON-LD writer

## D3 A portal registers a format in its app's `ready()`

The list is code, not settings and not a model. A portal calls `formats.register(...)` from its
app's `ready()`, the way Django registers signal handlers, so a mistake stops the portal at start-up.
Discovery of a module by name was weighed and not added: it is a convention a portal would need to
learn for one call.

**ADR:** none — follows the registration pattern the repository already has for sample and measurement types

## D4 Every closed list of the 4.3 JSON schema is widened

The 4.3 schema closes more lists than the resource types: relation types, related identifier types,
contributor types and date types as well. The tests widen each to the values of the 4.7 XML schema,
an independent source, and check everything else as published. This replaces D1's one list.

**ADR:** none — a choice of how the tests validate

## D5 A format's profile is carried beside its media type

JSON-LD's media type is `application/ld+json` with a schema.org profile. Matching an `Accept` header
compares the bare media type; the `Link` header and `<link>` elements give the profile.

**ADR:** none — local to the format list

## D6 A list answers JSON only

The format renderers apply to a record's retrieve action alone, as the specification's boundary says.

**ADR:** none — restates the specification

## D7 Dataset publishing's tests follow the dataset's DataCite XML format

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


## D8 The format list is the one definition of every metadata format

The API, the page's redirect and links, the page head's schema.org description, dataset publishing
and the viewer read one list, so a format added once is offered everywhere.

**ADR:** docs/adr/0054-every-metadata-format-is-defined-once-in-the-format-list.md
