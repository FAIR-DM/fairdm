# FS-011 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/003-core-projects/decisions.md (the opening, D-001, D-002, D-005, D-007, D-013, D-014, D-016, D-018 and the routed-out table; D-003, D-004, D-010, D-011 and D-015 are FS-007's, D-006, D-008 and D-009 FS-008's, D-012 and D-017 FS-019's; the opening is also FS-007's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/003-core-projects/spec.md (Clarifications, the questions on scope, the owning organisation and funding)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/004-core-datasets/decisions.md (D-005, on what deleting a project takes with it, which FS-007 holds too; the rest is FS-007's, FS-008's, FS-012's and FS-016's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/004-core-datasets/spec.md (Clarifications, the question on deleting a project, which FS-007 holds too)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/013-project-crud-views/decisions.md (one-to-one; D2, D3, D5, D6, D9 to D11, D13 to D15, D19, D20, "Raised separately" and the decisions made while building the shared pieces and linking the pages are also FS-009's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/013-project-crud-views/spec.md (Clarifications, every question)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/014-dataset-crud-views/decisions.md (the opening and D3, on a project's deletion refusal; both are also FS-012's, and the rest is FS-012's and FS-009's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/014-dataset-crud-views/spec.md (Clarifications, the two questions on deleting a project, also FS-012's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/decisions.md (the opening, "Projects and datasets do not choose a template by type" and D7, which FS-009 holds too; the rest is FS-009's and the other records')
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/spec.md (Clarifications, the questions on who a project's header names and how its records by type are drawn)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 003 (the project record), 004 (the dataset record), 013 (managing a project through the portal), 014 (managing a dataset through the portal) and 018 (the four overview pages). A section one of them cites that is not in this file is in FS-007 where it is about what every record carries, in FS-008 where it is about credit and access, in FS-009 where it is about a record's pages in general, in FS-012 where it is about datasets, and in FS-019 where it is about exporting a project's metadata.

## The project record

From 003. The original specification was written on 2026-01-14, before most of the project app existed. It
described five layers at once: the domain model, the forms, the portal views, the admin, and a set
of cross-cutting concerns. Nineteen of its twenty-five requirements no longer match the code.

This file records what the old text said, what the code does, which way each disagreement was
settled, and why. It is the reason the specification now says what it says.

Every decision below was taken on 2026-08-18. Where a decision was settled without the maintainer
present it is marked **self-resolved**, and it stands unless he says otherwise.

### Clarifications (003, session 2026-08-18)

The original text was written before the app existed and disagreed with the code in nineteen places.
Each disagreement was settled and recorded in `decisions.md`; the questions and answers below are
the ones that shaped this document.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 003 files linked above.

- Q: Does this specification own the project list, create, edit and delete pages? → A: No. It owns
  the domain model, the related records, the administrative interface, funding, export and the
  creation record. The portal pages belong to 013, the project's pages, below (D-001).
- Q: Must a project name an owning organisation? → A: No. Creation is deliberately cheap, and many
  researchers have no single organisation to name. Ownership stays optional (D-007).

### D-001 — Scope: this specification covers the project domain, not the portal views

**Settled by the maintainer, 2026-08-17.**

The original text owned the Project model, its related records, its forms, its list and detail
pages, its filters, its search, its admin, its exports and its permissions. Most of that portal
surface was later specified properly and separately by 013 (the project's pages, below), which is narrower,
better adjudicated, and describes what actually shipped.

Keeping both meant two live documents claiming the same views, and in one case claiming opposite
things (see D-002). The specification is therefore narrowed to what only it can own:

**In scope** — the `Project` model and its fields, the related description, date, identifier and
contribution records, their controlled vocabularies, the administrative interface, metadata export,
funding, and the record of who created and last changed a project.

**Out of scope, owned by 013** — the list, create, update and delete pages, the forms behind them,
the search box and filter attachment on the list page, and the view-level permission checks.

**Out of scope, owned by neither** — the detail page. 013 excludes it explicitly (its FR-027) and
it is a portal surface rather than a domain concern, so it is routed out rather than absorbed here.

### D-002 — Deleting a project is blocked by public datasets only, not by any dataset

**Self-resolved.**

The old FR-021 blocked deletion whenever *any* dataset was attached, and allowed an administrator to
force it. 013's FR-023 blocks only when a *publicly visible* dataset is attached, with no override.
The code implements 013: `fairdm/core/project/models.py:196`.

Settled in 013's favour. A private dataset is the author's own unpublished work and should not lock
their project; a public one has been handed to other people and may already be cited. The
administrator override is dropped rather than built — nothing has asked for it, and a guard with a
bypass is a weaker guarantee than the one the code already makes.

The requirement leaves this specification entirely; 013 owns it.

### D-005 — Project status keeps the shipped set, and one label is corrected

**Self-resolved.**

The old FR-006 named six states including "On Hold" and "Cancelled". The code has four usable ones
plus a fifth that is broken: `SEARCHING_FOR_COLLABORATORS = 4` carries the label "Unknown"
(`fairdm/core/choices.py:12`).

Settled in the code's favour on the set — a shorter list of states that portals actually use beats a
longer one nobody selects, and neither missing state has been asked for. The mislabelled member is a
straightforward defect: the stored value stays 4 and the label is corrected to match the name it has
had all along.

### D-007 — A project may exist without an owning organisation

**Self-resolved.**

The old FR-008 required an owner and said it should default to the creator's primary organisation.
The field is nullable (`fairdm/core/project/models.py:98`), the create form omits it, and no
defaulting logic exists anywhere.

Settled in the code's favour. 013 deliberately made creation a three-field form so that starting a
project is cheap, and requiring an owner at that moment contradicts it. Many researchers also have
no single owning organisation to name. Ownership stays optional, and the defaulting rule is dropped
rather than deferred.

### D-014 — Internationalisation is split along the same scope line

**Self-resolved.**

The old FR-019 required every user-facing string to be translatable. Models, admin and filters use
the lazy translation function; forms and views use the eager one
(`fairdm/core/project/forms.py:5`, `fairdm/core/project/views.py:8`), so their labels and help text
are frozen at import. No translation catalogues exist in the repository at all.

The requirement is kept for the surfaces this specification owns — model fields, vocabularies, admin
labels and validation messages. The eager-translation defect in the form and view modules is a
013-layer defect and is routed out.

### Routed out

Findings that are real but are not this feature's work:

| Finding | Where it goes |
|---|---|
| Detail page shows four count tiles and no metadata (`views.py:219`) | #167 |
| Organisation-scoped visibility (D-006) | #168 |
| Which contribution roles confer which permissions (D-009) | #169 |
| Full revision history for core records (D-010) | #170 |
| Funding as a related model rather than a JSON field (D-016) | #175 |
| A model-agnostic adapter base with a format registry (D-017) | #176 |
| Descriptions, keywords and key dates have no portal page — the plugin classes exist but are never registered (`plugins.py:52`) | #171 |
| Administrative bulk actions set the wrong status: "Active" writes Planning, "Completed" writes In Progress (`admin.py:115`, `:123`) | Repaired here — it is an admin defect, and the admin is in scope |
| Keyword filtering combines terms with OR while the old text promised AND (`filters.py:85`) | #172 |
| Eager translation in the form and view modules (D-014) | #173 |
| Update, delete and detail views bypass their own querysets and their prefetching (`views.py:157`, `:199`, `:250`) | #174 |
| Detail view compares visibility against the literal `1` (`views.py:253`) | #174 |
| `ProjectQuerySet.with_list_data()` has no callers (`models.py:49`) | #174 |
| The project overview template extends a parent that does not exist and is registered nowhere (`templates/project/plugins/overview.html:1`) | #167 |
| The REST API exposes project create, update and delete, which no specification describes (`fairdm/api/viewsets.py:72`) | Noted against FS-020, the API specification |

### D-018 — Two migrations, and no migration that only prints

**Settled by the maintainer, 2026-08-18.**

The branch briefly carried three: the schema changes, the funding conversion, and a third that
reported `ProjectIdentifier` rows whose type fell outside the narrowed set without changing any of
them. The third was a fix for a low-severity review finding and it was the wrong shape — a migration
that only prints runs once, into a deploy log nobody reads, and cannot be acted on afterwards. It is
removed. A management command is the right home if the need proves real.

What remains is one schema file and the funding conversion standalone, which is what Article IX asks
for.

## Funding

From 003.

### Clarifications (003, session 2026-08-18)

The original text was written before the app existed and disagreed with the code in nineteen places.
Each disagreement was settled and recorded in `decisions.md`; the questions and answers below are
the ones that shaped this document.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 003 files linked above.

- Q: Funding is stored as free-form JSON. Should it stay that way? → A: No. Funding that is not
  validated cannot be exported, and export is the only reason to hold it in this shape (D-013).

### D-013 — Funding becomes structured

**Self-resolved.**

The old FR-024 called for funding in DataCite's shape. The field is a free-form JSON column with no
validation (`fairdm/core/project/models.py:86`), is deliberately excluded from the portal form
(`fairdm/core/project/forms.py:79`), and is rendered by dumping the raw object into a template that
is itself unreachable (`fairdm/core/project/templates/project/plugins/overview.html:27`).

Settled in the specification's favour on the data, and out of scope on the form. Funding that is not
validated cannot be exported to DataCite, which is the only reason to hold it in DataCite's shape,
so the structure is specified and enforced here. Whether the portal form exposes the field is 013's
call to make, and 013's FR-018 already says it should.

The retired flat shape carried an `amount`. DataCite's funding reference schema has no field for it —
funding a project's amount is not part of what DataCite records about a funder or an award — so the
conversion migration (`fairdm/core/project/migrations/0008_convert_funding_to_datacite_shape.py`)
drops it on the way in. There is nowhere for it to go, forwards or back, so that migration is
irreversible: a reverse built from `funderName` and `awardNumber` alone would also drop
`funderIdentifier`, `funderIdentifierType`, `awardTitle` and `awardURI` from any record that carries
them, and could not distinguish a record it produced from a project created directly in the new shape
afterwards. It declares no reverse, so a rollback fails loudly rather than destroying data.

### D-016 — Funding stays a JSON field here, and becomes a model in its own right

**Settled by the maintainer, 2026-08-18.**

D-013 gave funding a validated DataCite shape and left it in a `JSONField`. Reviewing the result, the
maintainer asked the better question: why is it not a model?

It should be. A funder is an `Organization`, which the package already models, and DataCite's
`funderIdentifier` and `funderIdentifierType` are that organisation's identifiers — ROR, ISNI and
Crossref Funder ID are all in the vocabulary already, with a transform that resolves them against the
registry. Held as strings they deduplicate nothing, so two projects funded by the same body share no
record and "which projects did this body fund" is not a query. Funding is also the only repeating
typed thing on a project that is not a related record, which is why it needed a hand-written
validator and a closed key list to reach a weaker version of what the ORM gives descriptions, dates
and identifiers for free.

Deferred rather than done here, because datasets need funding too and doing it for projects alone
means doing it twice. Filed as #175, covering both.

The shape landed in this work is a staging step rather than throwaway: its closed key set is the
model's field list, and the conversion from the older flat shape has to happen either way.

## A project's pages

From 013. This records the audit behind the rewritten `spec.md`, dated 2026-08-23. Each entry states what the
previous specification said, what the code does, which way it was settled and why. It exists so a
later reader can tell a deliberate narrowing from an oversight.

The previous specification was written on 2026-05-11 and described four views: a listing, a
creation form, an attributes form and a deletion page. All four were built and most of what it
asked for is present and correct. Three things changed underneath it. Later work added an image
field and a record of who created a project, neither of which it mentions. One requirement was
quietly abandoned in the code with a note explaining why. And one requirement was implemented
halfway, in a way that passes its test while doing nothing a user can see.

The larger change is to scope rather than to accuracy. The previous specification managed a
project's own fields and left its descriptions, dates and identifiers to the Django admin, which is
the thing the roadmap item exists to stop needing. Those records are now part of the feature.

### Clarifications (013, session 2026-08-23)

Questions taken from the old specification's clarifications, every one. FR, US and D numbers in them refer to the old 013 files linked above. Most of the answers about the editing pages were later replaced by the six shared editing pages (FS-009); "Where the code differs" below says what the code does now.

- Q: The previous specification required funding to be editable on the project's own attributes
  page. The form declares a funding field and the application shell then removes it before
  rendering, because the field is absent from the form's declared field list. A note in the code
  says a raw JSON text area is the wrong interface for it. Was the omission deliberate? → A:
  Deliberate, and it now stands. Funding leaves this feature entirely and the unreachable field
  declaration is removed. Issue #175 replaces the JSON field with a related model across projects
  and datasets, and funding becomes editable there.
- Q: The four pages set an attribute the application shell deprecated at 0.16 and removes at 0.18,
  which is why the deletion page's back link renders empty and the attributes page draws no link
  to deletion. Is repairing that part of this feature? → A: Yes. These are this feature's own
  pages and the navigation between them is part of it working.
- Q: Should this feature also cover the project's descriptions, dates and identifiers, which are
  related records rather than fields on the project? → A: Yes, wired up plainly. The application
  shell already provides the view classes for editing related records, so this is configuration
  rather than new machinery. Descriptions get a page of their own. Dates and identifiers are
  edited alongside the project's own attributes.
- Q: The creation form offers Public as its pre-selected visibility while the model's own default
  is Private. Which is intended? → A: Both. The model default protects records created outside the
  portal, where nobody is reading a form. The form default encourages openness where a person is
  making the choice deliberately.
- Q: Keywords are named alongside descriptions and dates in issue #171. Are they in scope? → A:
  No. Keywords are deferred until the controlled-vocabulary package is properly integrated, at
  which point they get an interface suited to selecting from a vocabulary. Issue #171 stays open
  for keywords alone.
- Q: The project's pages were addressed independently of the portal's own per-record navigation,
  which is why nothing links them. Should they be registered against the record instead? → A: Yes.
  The project's page is its overview registration, and the attributes and deletion pages belong to
  that registration rather than taking navigation entries of their own. A registration is a
  collection of related functionality carrying one entry; its own pages are linked from within it.
  This restores an arrangement the portal had until a registry change dropped it.
- Q: A project sits under the plural form of its record type while the pages registered against it
  sit under the singular form, and bringing them together means moving one of the two. Which moves?
  → A: The singular form goes. A project keeps the address it has and its pages become segments
  below it, so the pages already registered against a project change address.
- Q: The description vocabulary for projects is a closed set of seven types and a project may hold
  at most one description of each. Does the descriptions page present a list to add to, or a fixed
  set of slots? → A: A fixed set of slots, one editable area per type.

### D1 — Funding leaves the feature

**Previous specification**: FR-018 and FR-028 required funding among the editable attributes, as a
JSON text area.

**Code**: `forms.py:61-74` declares the field. `forms.py:80` omits it from the form's declared field
list, and the shell's form layer then removes any field absent from that list before rendering
(`fairdm/forms/base.py:110-114`). The field has therefore never been reachable. A note above the
declaration, at `forms.py:78-79`, records the reason: the field is complex enough to deserve an
interface of its own rather than a raw JSON box.

**Settled**: funding leaves this feature. The unreachable declaration is deleted rather than left
in place.

**Why**: issue #175 argues the field should stop being JSON altogether and become a related model
shared by projects and datasets, since a funder is an organisation the portal already models.
Building a JSON text area now means building a thing we have already decided to delete. Leaving the
declaration in place means leaving code that looks like a feature and is not one.

**Left open**: nothing here. Funding editing is issue #175's to design.

**ADR:** none — a scope boundary for this feature; funding editing arrives with its own design and nothing downstream inherits this.

### D2 — Descriptions, dates and identifiers join the feature

**Previous specification**: FR-018 excluded them, and the assumptions said related data was
"managed through separate, dedicated interfaces outside the scope of this feature". No such
interface was ever built, so in practice they were managed through the Django admin.

**Code**: `ProjectDescription`, `ProjectDate` and `ProjectIdentifier` exist as related models with
controlled type vocabularies (`models.py:155, 185, 257`) and are editable in the Django admin
(`admin.py:16, 70, 79`). There is no portal page for any of them. Issue #171 records the gap.

**Settled**: all three join the feature. Descriptions get a page of their own. Dates and
identifiers are edited alongside the project's own attributes. Issue #171 is closed by this feature
except for keywords.

**Why**: the roadmap item this feature serves is about managing records without the Django admin,
and a project whose descriptions can only be written by an administrator has not met it. The
application shell already provides view classes for editing related records alongside a parent, so
this is configuration rather than new machinery, which is what Article XIII asks for. Descriptions
are separated from the rest because they are long-form prose and the others are short values.

**Left open**: which of the shell's facilities fits each case, and how the descriptions page is
laid out. Both are settled during planning.

**ADR:** none — a scope boundary for this feature. What the pages do with related records is ADR 0008's subject.

### D3 — Keywords stay out

**Previous specification**: silent on keywords beyond excluding them from the attributes form.

**Code**: keywords are configured per portal through a setting, which the project filter reads to
build its filters (`filters.py:51-106`). There is no editing interface.

**Settled**: keywords remain uneditable through the portal and issue #171 stays open for them
alone.

**Why**: keywords are chosen from controlled vocabularies, and the package that will hold those
vocabularies is not yet integrated. Building a picker now means building it against a vocabulary
layer that is about to be replaced. This is a deferral with a named trigger, not an omission.

**ADR:** none — a deferral, recorded in the specification and in the issue that still holds keywords.

### D4 — Both visibility defaults are correct

**Previous specification**: silent on defaults.

**Code**: the creation form pre-selects Public (`forms.py:50`). The model's own default is Private
(`models.py:86`).

**Settled**: both stay, and the specification now says so and why.

**Why**: they answer different questions. A person filling in the creation form is looking at the
choice and making it deliberately, and the portal's purpose is served by encouraging openness
there. A record created outside the portal — by an import, a fixture, the API — has nobody looking
at a form, and the safe assumption for it is that nothing has been reviewed for release yet. A
single value cannot serve both.

**ADR:** docs/adr/0009-a-form-default-and-a-model-default-may-differ.md

### D5 — The deletion refusal never says what it is refusing

**Previous specification**: FR-023 required the page to be redrawn listing the blocking datasets by
name, and SC-003 measured it.

**Code**: the refusal itself is correct and well placed. A signal on the project raises when a
public dataset exists (`models.py:280-298`), the page catches it inside the ordinary form flow and
puts the datasets into the page's context (`views.py:211-219`), and there is no custom request
handling, exactly as the previous specification asked.

Nothing then reads that context. The name it is stored under appears twice in the repository: once
where it is written, and once in a test asserting it was written. The page that renders is the
shell's standard deletion page, which reads a different name populated by a different mechanism:
the database's own protection, which this signal never triggers. What a user sees is the ordinary
confirmation page, unchanged, still inviting them to delete, with no explanation and no dataset
named.

**Settled**: the specification keeps its requirement. This is a defect and closing it is work in
this feature.

**Why**: the requirement was right, and the direction of this drift is that the code is wrong. It
is worth recording how it survived: the test asserts the datasets reached the context rather than
that they reached the reader, so it passes on an implementation that shows the user nothing. The
replacement test asserts on what the page says.

**ADR:** none — page-level behaviour on one page, superseded in this same feature by showing the refusal on open.

### D6 — The pages use a mechanism the shell has deprecated, and their links are broken

**Previous specification**: silent on navigation entirely. It specified four pages and never said
how anyone reaches them.

**Code**: the listing and attributes pages set attributes named for permissions
(`views.py:44-45, 150-151`) that the shell renamed at 0.16 and removes at 0.18. They still work,
they emit a deprecation warning, and despite their names they decide only whether a link is drawn.
Two consequences are visible now. The deletion page sets none of them, so its back link resolves to
nothing and renders empty. The attributes page draws no link to deletion. Beyond that, no page in
the feature links to any other: neither the project's own page nor its listing entry mentions the
attributes, descriptions or deletion pages, so all three are reachable only by typing an address.

**Settled**: navigation joins the feature. The attributes are renamed to the shell's current ones,
the missing links are added, and each page's links are tested for resolving.

**Why**: these are this feature's own pages, and a page nobody can reach has not been delivered.
The rename is on a removal clock that would otherwise be hit blind, and the two names differ in a
way worth writing down: the old one reads as though it controls access and it never did. Access is
checked separately on every page, as it was before.

**ADR:** none — replacing a superseded attribute name with its current one. Mechanical, and the deprecation notice is the record.

### D7 — The listing entry was never a placeholder, and is not this feature's to design

**Previous specification**: FR-007 required "a minimal placeholder list-item template" whose visual
design was "deferred to a future spec".

**Code**: a full card with an image, a date, an abstract and a contributor list
(`templates/project/project_card.html`).

**Settled**: the specification stops calling it a placeholder. The card and the project's own page
keep their current design, and this feature changes them only to add links.

**Why**: the deferral happened and the design landed. The specification simply never caught up.
Redesigning either page is separate work, and the project page already has an issue of its own
(#167).

**ADR:** none — a scope boundary. The listing entry's design belongs to the issue already open on it.

### D8 — Requirements state behaviour, not the code that produces it

**Previous specification**: several requirements named the mechanism as well as the outcome — which
field list to override, which widget to redeclare on which subclass, which base class each view
inherits.

**Code**: two of those mechanisms differ from what was written while producing exactly the
specified result. The creation form's field set is narrowed by the shell rather than by Django's
own mechanism, and the creation form inherits its visibility choice rather than redeclaring it.

**Settled**: requirements describe what a person can do and what the portal guarantees.
Architectural constraints stay where they carry a real obligation — use the shell's facilities
rather than hand-written equivalents, use its current mechanism for declaring links — and the rest
is settled during planning.

**Why**: both of these read as drift and neither is. A specification written at that altitude
generates false findings on every later audit and forbids improvements that change nothing a user
sees. It also made the previous document hard to read: the single longest requirement in it was
about form class inheritance.

**ADR:** none — how this specification is written, not how the portal is built.

### D9 — Undocumented behaviour, now written down

Found during the audit, correct, and previously unrecorded. Each is now in the specification.

- A project records who created it (`views.py:94`, `models.py:113-125`). Added by later work.
- A project's image is validated for size and rendered through a thumbnailing widget
  (`forms.py:24-32`). Added by the image field specification, 015.
- Creation, change and deletion each report success to the user. The shell does this.
- A page's configured destination is overridden by a validated destination in the request when one
  is present. The shell does this, so the destinations in this specification are what happens
  absent that, not guarantees.

**ADR:** none — the specification itself is the record of what was undocumented.

### D10 — A record's pages are one registered collection, not one registration each

**Previous specification**: silent on how a page is addressed. The pages were given routes of their
own, outside the portal's per-record navigation, which is why none of them links to any other.

**Code**: a navigation entry's address is built from the record's name and the registration's own
name, so a page addressed independently can never appear in that navigation. Rendered as an
anonymous visitor, a project's navigation offers datasets, export, configure and contributors, with
no entry for the project itself and no entry marked as current.

**Settled**: the project's own page is its overview registration, and the attributes and deletion
pages belong to that registration rather than standing beside it. `ProjectConfigure` and the
independent editing and deletion routes are retired.

**Why**: a registration carries one navigation entry. One registration per page fills the record's
navigation with noise as soon as add-ons contribute their own, so a registration is a collection of
related functionality with a single entry, and the collection's own template links whatever else it
owns. The portal was built this way until three months ago: nine registrations existed against a
project, among them the overview, the editing page and the deletion page, and the record's address
method returned the overview. The registry rework of 2026-08-11 cut them to three while migrating to
decorator arguments, and six lost their registration in the move with no reason recorded in any
commit message, specification or plan. This restores an architecture that was dismantled in passing.

**Left open**: the layout of the overview template, which links the collection's other pages. Out of
scope here per FR-047.

**ADR:** docs/adr/0008-one-editing-page-per-record-with-its-rows-inline.md

### D11 — One address prefix, and it is the plural one

**Previous specification**: silent. The convention was never written down, and both forms are in use.

**Code**: a project is at `projects/<uuid>/` while the pages registered against it mount under
`project/<uuid>/`. Datasets carry the same split. Samples are plural already, and measurements are
singular throughout.

**Settled**: the singular form goes. A project keeps `projects/<uuid>/` and its pages become segments
below it.

**Why**: the plural address is the one a reader may have cited, and the inconsistency is worth
removing rather than entrenching. The cost is that the pages already registered against a project —
contributors, datasets, export — change address, which is accepted.

**Left open**: nothing for this feature. Datasets and measurements are raised separately so the
singular form leaves the repository in one pass rather than one record type at a time.

### Decisions made while building the shared pieces

Short decision records from building the shared pieces. Lighter-weight than the
entries above: these are choices made while building, not settled during
planning.

#### `fields` on `RelatedRecordInline` is a tuple, not a list

**Decision**: `RelatedRecordInline.fields = ("type", "value")`.

**Why**: it was first written as a list. `BaseInlineFormSet.__init__` appends the parent foreign
key's name to `form._meta.fields` in place when it is a list
(`django/forms/models.py:1115-1118`), and `get_factory_kwargs()` passes the class attribute through
by reference, so building one subclass's formset (`ProjectDateInline`) permanently mutated the
shared base class attribute for every other subclass, including `DatasetDateInline`'s. Reproduced
with a failing test (`test_each_subclass_names_only_its_model`) before fixing; kept as a permanent
regression test (`test_building_one_declarations_formset_does_not_mutate_the_shared_fields_tuple`).
A tuple is immutable, which routes Django through its own copy-on-write branch instead.

**Revisit if**: a future subclass needs to override `fields` with something other than a 2-tuple —
still fine as a tuple, but worth re-reading this note before changing it back to a list for any
reason.

#### The row sets and the descriptions form are separate modules

**Decision**: `fairdm/core/related_records.py` (row sets) and `fairdm/core/descriptions.py`
(the vocabulary form) are two files, not one.

**Why**: built together first, in one module, since both are "shared related-record pieces" per
the instructions. Split before committing so each task keeps its own clean commit, and because they serve
different consumers later: US-3's attributes page lists row sets, US-4's descriptions page uses the
form. Keeping them apart now means neither future story imports something the other doesn't need.

**Revisit if**: nothing currently anticipated - this is a module-boundary call, not a load-bearing
constraint.

#### The shared rule's message drops "collection" from the dataset wording

**Decision**: `date_ordering_formset`'s message reads "The %(noun)s's end date (...) cannot be
before its start date (...)" for both project and dataset, rather than keeping the dataset-specific
"collection end date"/"collection start date" phrasing the duplicate carried.

**Why**: the rule is parameterised on the noun alone (as the instructions specify), not on a
per-record-type phrase fragment. No test in this repository asserts the literal error string - the
existing admin tests for both `ProjectAdmin` and `DatasetAdmin` assert refusal (`response.status_code
== 200`, no object created), not wording - so this was free to standardise. Recorded here because
it is still user-facing text that changed on purpose.

**Revisit if**: a future test starts asserting the literal message text, or a portal's translators
report the wording is now ambiguous for dataset collection dates specifically.

#### Permission fixtures each carry their own project as `.project`

**Decision**: `user_with_change_permission`, `user_with_delete_permission` and
`user_with_no_permission` each build a fresh `Project` internally and set it as an in-memory
`.project` attribute on the returned `User`, rather than depending on the module's `private_project`
fixture or returning a tuple.

**Why**: the instructions named five fixtures, one per bullet, each yielding one thing. A tuple return
breaks the plain `def test_x(self, user_with_change_permission):` shape every other fixture in this
package uses, and coupling the permission fixtures to `private_project` would make a test that asks
for `user_with_change_permission` alone unable to assert the grant without also requesting a second,
unrelated-looking fixture.

**Revisit if**: a later story's test needs the permission-holding user and one of the public/private
project fixtures to refer to the *same* project - at that point pass the project in explicitly at
the call site rather than fixture-parametrizing.

### Decisions made while building the pages

#### `Attributes(Plugin, InlinesMixin, FairDMUpdateView)`, `InlinesMixin` in the middle

**Decision**: `InlinesMixin` sits between `Plugin` and `FairDMUpdateView` in the base list, not
first and not last.

**Why**: `InlinesMixin.form_valid`/`form_invalid`/`get_context_data` are the terminal handlers for
the update flow and must reach `FairDMUpdateView`'s (→ `MVPUpdateView`'s) `get_form`,
`get_success_message` etc. through `super()`, the same relative order the shell's own
`MVPInlineUpdateView(InlinesMixin, MVPUpdateView)` uses. `Plugin` goes first because its
`get_context_data` (adding `base_object`, breadcrumbs, `plugin_menu`) and its `dispatch`
(`PermissionRequiredMixin`) must run outermost, matching every other page in this file.

**Revisit if**: a future additional view needs the row-set mixin and this ordering does not
linearise (C3 conflict) — unlikely, since `Plugin` and `FairDMUpdateView` do not share a
non-`View`/`object` ancestor.

#### `ProjectDatesInline` (identifier row set + ordering rule combined) lives in `plugins.py`, not `related_records.py`

**Decision**: the subclass that pairs `ProjectDateInline` (from `related_records.py`) with
`date_ordering_formset(ProjectDate.START_TYPE, ProjectDate.END_TYPE, ...)` is declared in
`fairdm/core/project/plugins.py`, next to `Attributes`, rather than added to
`related_records.py` alongside the base declarations.

**Why**: the story's instructions scope it to `forms.py`, `plugins.py`, templates and
tests — `related_records.py` is a shared module built and tested in an earlier phase and is not
to be rebuilt or extended here. More fundamentally, *which* shared rule pairs with *which* shared
declaration is a choice this page makes for itself (plan P6: a dataset's dates page will pair the
same `DatasetDateInline` base with its own `CollectionStart`/`CollectionEnd` parameterisation) —
it is page-specific configuration, not a third shared declaration.

**Revisit if**: three or more record types end up writing the identical
`<Type>DatesInline(<Type>DateInline)` combining pattern — at that point a small factory in
`related_records.py` (`with_ordering(base, start, end, message)`) might be worth it, but plan P6
already rejected a resolver-based version of this same idea for hiding the real difference
between record types that have an ordered pair and those that do not.

#### One composed test rather than treating scattered pre-existing coverage as sufficient

**Decision**: added `TestAttributesPageOverHTTP` with a dedicated test asserting the address
shape and the anonymous redirect together, rather than leaving the task satisfied by the combination
of `test_the_attributes_page_resolves_as_an_extra_view_of_the_overview`
(`test_plugins.py`) and `test_project_update_anonymous_redirects_to_login`
(`test_views.py`, pre-existing, numbered for an older task list) — both of which already proved every
piece of the task's acceptance criterion before this task ran.

**Why**: the instructions named this as its own task with its own acceptance criterion; leaving it
"satisfied by inference" across two unrelated files, neither authored for this task, would leave
no single test whose failure specifically means "this broke." The new test is small and composes
claims already proven elsewhere rather than re-testing the same code path a third way.

**Revisit if**: this reads as duplicate coverage at review — the counter-evidence is in this
entry and in the build's progress log.

#### "No second registered page" checked by field-set overlap, not by name

**Decision**: `TestExactlyOnePageOffersTheProjectsOwnAttributes` walks every top-level
registration against `Project` plus each one's `get_extra_views()`, and flags any page whose
`form_class.Meta.fields` intersects `{"image", "name", "status", "visibility", "owner"}` — not a
check for a class named `ProjectConfigure` or similar.

**Why**: the acceptance criterion is "no second registered page offers an overlapping field
set," which is a claim about behaviour (what a page edits), not about a name. A name-based check
would pass the moment `ProjectConfigure` is renamed and miss a brand-new page that reintroduces
the same surface under a different name.

**Revisit if**: a future page legitimately needs to expose a subset of these fields for a
different purpose (e.g. a bulk-edit page touching only `status`) — the overlap check would flag
it and the test's own field set may need to shrink to the fields that must stay page-unique.

#### Two pre-existing tests removed, and why that is not a weakening

**Decision**: `test_date_form_validates_range` and `test_identifier_form_accepts_valid_data`
were deleted from `tests/test_core/test_project/test_forms.py` along with the two form classes
they exercised. Approved rather than escalated.

**Why**: both tested classes that no longer exist. `ProjectDateForm` and `ProjectIdentifierForm`
were the single-record forms the row sets replace, and this build removed them. The
behaviour each test asserted is now covered in more places than before, not fewer:

- The date range rule has three tests over the shared, parameterised version
  (`tests/test_core/test_formsets.py`), including one asserting that record types outside the
  configured pair are left alone — a case the deleted test could not express.
- The same rule is additionally asserted through a real submission, twice
  (`test_a_backwards_pair_both_newly_added_is_refused_and_saves_nothing`,
  `test_a_backwards_pair_with_the_start_already_stored_is_refused_and_saves_nothing`).
- Identifier validity is asserted through the page rather than the form
  (`test_adding_an_identifier_of_a_chosen_type_records_it_against_the_project` and the four
  tests around it), including the two collision cases the deleted test did not reach.

**Revisit if**: a later change removes the row sets — the shared rule's tests would go with them
and the coverage this entry relies on would need re-establishing at the form level.

---

#### `ProjectDescriptionForm` and `TestProjectDescriptionForm` deleted

**Decision**: `ProjectDescriptionForm` (`fairdm/core/project/forms.py`) and its test class
`TestProjectDescriptionForm` (`tests/test_core/test_project/test_forms.py`) were deleted, along
with the now-unused `ValidationError` import the form's `clean()` needed. Named explicitly in the
acceptance criteria of the descriptions story, not an escalation.

**Why**: the form was used by no running code — the old, unregistered `Descriptions` plugin class
it backed was itself replaced by the registered page built on `VocabularyDescriptionsForm`
earlier in the same story. The per-type uniqueness the deleted test asserted (`test_description_form_enforces_uniqueness`)
is covered more broadly now, through the page rather than the form directly:
`TestSavingTextIntoOneAreaRecordsOnlyThatType`, `TestEditingAnExistingDescriptionPersists`
and `TestRepeatSubmissionNeverDuplicatesAType` — the last one asserting the count
per type after a repeat submission, which the deleted test never reached since it only checked
that a second `is_valid()` call failed.

**Revisit if**: a later change reintroduces a form keyed on a single `(type, value)` pair rather
than the vocabulary-driven slot form — the uniqueness behaviour would need a form-level test again.

---

#### `test_project_delete_blocks_public_datasets` rewritten to assert rendered content

**Decision**: `test_project_delete_blocks_public_datasets`
(`tests/test_core/test_project/test_views.py`) was rewritten in place — same test, same name —
to assert the blocking dataset's name appears in the rendered response instead of asserting the
invented `protected_datasets` context key. Named explicitly as the one allowed exception in the
deletion story's instructions, per the plan.

**Why**: `protected_datasets` was a key `Delete.form_valid()` set on the context but the shared
delete template never reads — the refusal rendered as an ordinary confirmation page in production
regardless of what the test asserted. `Delete.get_context_data()` now populates the shell's own
`is_protected`/`protected_objects` contract from the project's public datasets, evaluated fresh on
each call, which is what the template actually branches on.

**Revisit if**: the shared delete template's protected-object contract changes name or shape again
— the same rewrite discipline applies rather than reintroducing a page-specific context key.

---

#### `Overview` mixes in `mvp.views.detail.CRUDDirectoryMixin` directly

**Decision**: `Overview` (a `TemplateView`-based registration, not a `DetailView`) gained
`mvp.views.detail.CRUDDirectoryMixin` in its own bases, plus `model = Project`, `directory =
["update", "delete"]` and a `crud_views` override reversing those two actions to `Attributes`'
and `Delete`'s registered names (`project:overview-attributes`/`-delete`) rather than the
default `{model_name}-update`/`-delete` shape, which resolves to the standalone routes this
feature retires.

**Why**: the instruction was to switch the shell's existing action-link mechanism on
rather than write a parallel one, and `detail_view.html` (which `project_detail.html` extends
without overriding `page.actions`) already checks `directory.update_url`/`directory.delete_url`
and draws "Edit"/"Delete" buttons — it was simply never wired up for `Overview`, because
`OverviewPlugin`/`FairDMTemplateView` builds on `MVPTemplateView`, which carries no
`CRUDDirectoryMixin` at all (only `MVPDetailView` does, and `Overview` is not one — it has no
`SingleObjectMixin` of its own; the record comes through `Plugin.base_object`). No existing code
in this repository mixes `CRUDDirectoryMixin` into a plain `TemplateView` this way; it is the
first instance.

**Revisit if**: a later record type's own page (dataset, sample, measurement, per plan P6) needs
the same treatment — the shape here (mixin + `model` + `directory` + `crud_views` override +
one `show_<action>_action` per extra view, reusing that view's own `permission` string rather
than restating it) generalises directly.

---

#### `Delete.get_back_url()` falls back to the project, not the list

**Decision**: overridden rather than left to `MVPDeleteView`'s own `get_back_url()`, which falls
back to `resolve_crud_url("list")`.

**Why**: `Delete`'s own `directory` (inherited default, unset) carries no `"list"` entry, so
`resolve_crud_url("list")` always returns `None` regardless of `show_list_action` — the shell
rendered the "Go Back" control as a destination-less `<button>` (`cotton/button.html` picks the
element by `href|yesno:"a,button"`). Even set to a working list URL, "list" is the wrong
destination: from a project's own deletion page, "back" means back to the project being
considered for deletion, not the collection everyone reaches it through (FR-044). The `?back`
query-string override is preserved unchanged — only the two-step fallback chain's *final* step
changes, from `resolve_crud_url("list")` to `self.base_object.get_absolute_url()`.

**Revisit if**: `Delete` ever gains a genuine `"list"` action of its own — the override would then
need to choose explicitly between the two rather than only ever preferring the project.

### Raised separately

Found while checking the specification against the code, real, and not this feature's work.

- **Issue #174** — the attributes page fetches its project without using the queryset the view
  declares, so no prefetching applies and the fetch runs twice on a submission. Already open.
- **Issue #173** — the project's forms and views resolve their translations when the module is
  imported rather than when a page is rendered, so a portal serving more than one language gets
  whichever was active at startup. Already open.
- **The project's own page decides visibility by comparing against a bare number** rather than the
  named value (`views.py:256`). Inside a method this feature does not otherwise touch, and the page
  itself is out of scope. Raised separately.
- **Issue #283** — datasets and measurements keep the singular address prefix that D11 removes from
  projects. A dataset's pages mount under the singular form while the dataset itself is plural, and
  measurements are included under the singular form throughout. Samples are already plural. Raised
  separately so the convention lands across the repository rather than one record type at a time.
- **An extra view's owner `check` is not actually consulted through a real HTTP request** —
  verified while linking the project's pages, not this feature's to fix (touches shared
  `fairdm/contrib/plugins/base.py`/`access.py`, and the instructions forbade changing `check`).
  `Plugin.has_permission()` calls `can_open(self.__class__, ...)`, and `can_open` reads
  `owner = getattr(view_class, "plugin_class", None) or view_class` — but `plugin_class` is only
  ever set as an *instance* attribute, by `View.as_view()`'s `cls(**initkwargs)` call inside
  `Plugin.get_urls()`'s `mount()` closure. Reading it off the *class* (`self.__class__`, not
  `self`) therefore always finds the un-set `ClassVar` default (`None`), so `owner` resolves to
  the extra view itself, never its declared owner. Concretely: `Attributes.check` (unset, default
  `True`) is what actually gates a real request to the attributes page — `Overview.check`
  (`project_is_visible`) is never reached — so a private project is reachable through `Attributes`
  or `Delete` by anyone holding the model-level permission alone, with no `view_project` grant at
  all. Reproduced directly: `can_open(Attributes, request, private_project)` returns `True` for a
  user holding only global `change_project`, no per-object grant, on a `Visibility.PRIVATE`
  project. The existing test believed to cover this
  (`TestTheOverviewGuardsAPrivateProjectsVisibility.test_the_attributes_page_inherits_the_visibility_check_from_its_owner`,
  `tests/test_core/test_project/test_plugins.py`) passes for an unrelated reason — its fixture's
  user is refused by the `permission` check alone, so it never exercises whether `check` itself
  was inherited. `tests/test_core/test_project/test_plugins.py::TestAttributesPageOverHTTP::test_a_user_holding_change_permission_at_the_model_level_is_admitted`
  independently demonstrates the same gap is already relied upon as intended behaviour (its
  docstring: "the retiring standalone page's behaviour and must survive"), which is what makes
  this a design question for the registry's own maintainer rather than a one-line fix here.
- **FR-045 — "the attributes page MUST offer the deletion page to a user who may delete the
  project" — has no task among the plan's US-5 tasks and so was not built here.**
  `form_view.html` (the attributes page's own template, via `MVPUpdateView`) already has a slot
  for exactly this: `{% if delete_url %}` in its `actions` block, fed by
  `MVPUpdateView.get_delete_url()` → `resolve_crud_url("delete")`, gated by
  `show_delete_action`/`crud_views["delete"]` on `Attributes` itself (not `Overview` — a
  different instance of the same mechanism the project's own page switched on). Left alone rather than added
  speculatively: the story's acceptance criteria are what was authorised, and
  its instructions called for keeping to scope. Flagged here so it is not read as
  forgotten.

**ADR:** docs/adr/0010-record-addresses-name-the-record-type-in-the-plural.md

### D12 — The page is titled "Update project", not "Attributes"

**Previous specification**: silent on what any page is called.

**Code**: the page carried the title "Attributes" and sat at `projects/<uuid>/attributes/`.

**Settled**: it is titled "Update project" and sits at `projects/<uuid>/update/`.

**Why**: "attributes" is the word for how the record is built, not for what a researcher is doing
on the page. It also has no counterpart anywhere else in the portal, while the deletion page is
already "Delete project" — an action and a record type. The alternative considered was "Metadata",
which was rejected because a project's descriptions and keywords are metadata too and are edited
elsewhere, so the name would claim more of the record than the page holds.

**Left open**: nothing. The requirement group in this specification still describes the page as
covering the project's own attributes, which remains an accurate statement of what it edits.

**ADR:** none — the name of one page. Local, and the specification carries it.

### D13 — The descriptions page belongs to the project's page, and takes no navigation entry

**Previous specification**: FR-050 required every page to be registered against the record, and this
plan read that as one registration each for the project's page, its descriptions page, and its
update and deletion pages as belongings of the first.

**Code**: the descriptions page was a registration of its own, so the navigation strip carried a
"Descriptions" entry beside Datasets and Export.

**Settled**: it belongs to the project's page, exactly as the update and deletion pages do. The
strip carries one entry for the whole collection, and the project's own page draws the link.

**Why**: a navigation entry per page does not scale. Every add-on that registers a page against a
record competes for the same strip, and a strip carrying one entry per action stops being
navigation and becomes a list of everything. One entry per collection, with the collection's own
page linking the rest, is the design the registry's additional-view mechanism exists to support.

The earlier reasoning — that the descriptions page should match Dataset and Sample — was matching
the wrong thing. Those two are registrations because nothing has restructured them yet, not because
that is where they should end up.

**Left open**: datasets and samples still register their descriptions and key-date pages
separately. That is their own restructuring and is not this feature's work.

**ADR:** docs/adr/0011-one-navigation-entry-per-collection.md

### D14 — Every page states its own visibility rule, because inheriting one does not work

**Previous specification**: silent. FR-051 required each page to state its own permission and said
nothing about visibility.

**Code**: the project's page declared the visibility rule and its belongings were expected to
inherit it. They do not. The decision is made from the view class, and the link back to the owning
page is only ever set on the view instance, so the owner resolves to the page itself and its own
permissive default is what applies.

**Reproduced through a real request**, not by reading: for a user holding the model-level right to
change projects and no grant at all on one particular private project, the project's own page
returns 403 and its update page returns 200.

**Settled**: every page states its own visibility rule. Nothing relies on inheriting one.

**Why**: a rule that silently does not apply is worse than no rule, because the page carrying it
reads as guarded. Stating it per page costs one line and is checkable by reading the page. The
underlying resolution defect belongs to the registry rather than to this feature, and is raised
separately.

**Left open**: the registry's owner resolution is still wrong for every additional view in the
repository, including the contributor pages. Raised as issue #284.

**ADR:** docs/adr/0012-every-page-states-its-own-access-rules.md

### D15 — The stated visibility rule admits a record-level holder of the page's own permission, not bare `project_is_visible`

**Previous specification**: D14 settled that `Update` and `Delete` each state a visibility rule
directly. It did not specify the rule's exact predicate, on the assumption that reusing
`project_is_visible` verbatim — the same one `Overview` and `Descriptions` already use — was the
obvious, and only, implementation.

**Code (probed by running the suite, not by reading)**: reusing bare `project_is_visible` on
`Update` and `Delete` regressed 29 previously-accepted tests in `test_views.py` (identifier and
date row sets, atomic submission, the whole `TestProjectDeleteView` class) and one more in
`test_plugins.py` — every one a real request granting `change_project` or `delete_project` at
record level on a private project (the default), expecting 200. `project_is_visible` requires
`project.view_project` specifically; a record-level grant of `change_project` alone does not carry
it, because Django-guardian treats permissions as independent grants with no implied relationship.

**Settled**: `Update` and `Delete` use `visible_to_holder_of(permission)`
(`fairdm/core/project/plugins.py`), not bare `project_is_visible`. It is `project_is_visible`,
plus: a private object also stays visible to a user holding `permission` — the page's own,
`change_project` or `delete_project` — on it specifically, checked at record level only
(`request.user.has_perm(permission, obj)`, which per `fairdm.contrib.plugins.access.has_perm`'s
own docstring consults only the object-level backend once an object is passed, never the
model-level one). `Overview` and `Descriptions` are unchanged — bare `project_is_visible` was
already correct for them and nothing regressed there.

**Why**: `conftest.py`'s `user_with_change_permission` fixture already documents the reasoning
this decision needed: "a project is private by default and its pages check visibility, so a
holder of editing rights who cannot view the record is a state no grant path produces —
registering a project gives its creator all five rights at once. Granting change alone here would
model a user who cannot exist." `ProjectCreateView.form_valid` confirms it: creation grants
`view_project`, `change_project`, `delete_project` and both metadata permissions on the record in
one pass. So a record-level grant of `change_project` is itself evidence of legitimate access —
refusing it as if it were the D14 defect would refuse every ordinary editor of a private project,
not just the scenario D14 names. The record-level restriction (object-only, not model-level) is
what keeps D14's actual fix intact: a user holding `change_project` **only** at the model level —
D14's reproduction case — still finds no grant on `request.user.has_perm(permission, obj)` and is
refused exactly as before.

**Left open**: nothing for `Update`/`Delete`. Whether `Descriptions` should get the same
`visible_to_holder_of` treatment (rather than bare `project_is_visible`) is not raised here
because nothing in this story's tests exercises a record-level-`change_project`-without-`view`
holder against it — `TestDescriptionsPageStatesItsOwnPermission` and its siblings all use
`user_with_change_permission`, which the fixture's own docstring says always carries view rights
too. If a future story adds that test, the same asymmetry would surface there.

**ADR:** none — a detail of how ADR 0012's rule is written for these pages, recorded there.

### D16 — A third pre-existing test, not named in the instructions, is rewritten for the same reason as the two that were

**Previous specification**: the story's acceptance criteria name exactly two pre-existing tests to
rewrite — the links test and one inherited-visibility test in
`TestTheOverviewGuardsAPrivateProjectsVisibility` — and treat everything else as a blocked
task with the reason recorded, never a test the builder rewrites on its own judgment.

**Code**: `TestUpdatePageOverHTTP::test_a_user_holding_change_permission_at_the_model_level_is_admitted`
(its docstring cites a task number) asserted the literal opposite of D14's settled fix, for the identical
scenario D14 names: a user holding `project.change_project` at the model level, no grant at all on
one particular private project, requesting its update page — asserting `200`. Running the suite
after D14's fix (not reading it) turned this red, for the same reason as the two named tests: it
had been passing only because the defect existed.

**Settled**: rewritten rather than left failing or blocked. Split into two tests — one asserting
the corrected refusal (`403`), replacing the wrong assertion; one preserving what the original
test's docstring actually claimed to prove (`has_perm`'s model-level-then-record "ask twice"
behaviour survives for the permission check), with a project the user can also see, so the two
concerns — permission resolution and visibility — are no longer conflated in one fixture the way
the original test conflated them.

**Why**: the two-named-tests boundary exists to stop whoever builds the story from unilaterally
deciding a test is wrong. This one is not a judgment call about whether the test's *behaviour* is
correct — it asserts the exact numeric defect D14's own reproduction case describes, word for
word, on the same page. Leaving it red would report a correct, deliberate, spec'd fix as a
regression; leaving it un-rewritten and marking the visibility task blocked over a test whose fix is one line
misrepresents a completed task as an incomplete one. Recorded here rather than left as a silent
judgment call, so the maintainer can verify the reasoning independently rather than trust it.

**Left open**: whether any other pre-existing test conflates permission and visibility the way
this one did is not swept for here — this one was found by running the full suite once, not by an
audit of every test's fixture.

**ADR:** none — why one test was rewritten during the build. Local to this feature.

### D17 — Moving the descriptions page and rewriting its links test land in one commit, not two

**Previous specification**: the build's "one task, one commit" rule, and the story's task
list treating the two as separate tasks.

**Code**: moving `Descriptions` out of its own registration removes the navigation tab that
drew its link. Committing that move alone leaves `TestProjectsOwnPageOffersAttributesAndDescriptionsLinks`
(the test the second task explicitly rewrites) red — proven by building the move alone and running the suite,
not assumed.

**Settled**: the two are one commit. The build's rule for slices sizes a slice as "one vertical path
that leaves the package working," not one layer of it — this is exactly that: descriptions moving
address and descriptions regaining a way to be linked to are the same change once the tab it used
to rely on is gone.

**Why**: the alternative — committing the move with the links test intentionally left red, or
weakened, or skipped — is a worse outcome than a slightly larger slice under either of those two
prohibited paths.

**Left open**: nothing. The tasks either side remain their own commits; only these two are inseparable.

**ADR:** none — how two tasks were committed. Local to this feature.

### D18 — `filtering-by-vocabulary.md` is rewritten past the one name the documentation check flagged

**Previous specification**: the task's acceptance text names this page as documenting "a Keywords
plugin this feature removed" — the same framing as `create_a_plugin.md`.

**Code**: the page's central mechanism, a `KEYWORD_VOCABULARIES` class attribute a portal sets on
a `ProjectFilter` subclass, is read nowhere in `fairdm/core/project/filters.py`. The filter this
feature did not touch reads `FAIRDM_PROJECT["keywords"]` from settings instead (`filters.py:69`,
`filters.py:112`), and names each generated field after the vocabulary class's own `__name__`, not
the slug the page describes. This staleness predates 013 — `filters.py` carries no diff on this
branch — and the page's `Keywords` token that triggered the stale-page check sits inside a string
literal in a code fence, not naming the plugin the instructions describe.

**Settled**: rewritten against the real settings-driven mechanism (D3 above already
describes it: "keywords are configured per portal through a setting, which the project filter
reads to build its filters"), not merely touched to clear the gate finding.

**Why**: the hard rule binding this whole story is that every example on a page touched has to run
against this branch as it stands. A page left with a `KEYWORD_VOCABULARIES` example that has never
worked would satisfy the mechanical gate — the page is "touched" — while remaining exactly as
wrong as it was found. Filtering by keyword is also a materially different thing from the
keyword-*editing* surface D3 defers: reading and searching by concepts already on a project is
live code today, so describing it accurately is not "documenting Keywords as present" in the sense
the instructions' prohibition means.

**Left open**: nothing about the reading/filtering path. Nothing here documents an editing
interface — none exists.

**ADR:** none — how one documentation page was rewritten. Local to this feature.

### D19 — Eleven names split across two pages, not one

**Previous specification**: the task's acceptance text: "Put each name where a reader would look for
it, not in one dumping-ground page."

**Code**: `RelatedRecordInline`, `ProjectDateInline`, `ProjectIdentifierInline`,
`DatasetDateInline`, `DatasetIdentifierInline` (`related_records.py`), `date_ordering_formset`
(`formsets.py`) and `VocabularyDescriptionsForm` (`descriptions.py`) share one purpose stated in
their own module docstrings almost verbatim: "This module is not itself a page, view or URL —
later stories register those and list the pieces declared here." `project_is_visible` and
`visible_to_holder_of` (`project/plugins.py`) are a different kind of thing — visibility-check
functions a reader meets while reading `create_a_plugin.md`'s existing "Who can see it, and who
can open it" section, which already explains `check` in the abstract.

**Settled**: the seven building-block names get one new page,
`docs/contributing/record-page-building-blocks.md`, grouped by the shared purpose the source
itself already states rather than split one-name-per-page. The two visibility functions become a
worked-example addition to `create_a_plugin.md`'s existing section on `check`, rather than a page
of their own.

**Why**: "not in one dumping-ground page" reads as a prohibition on grouping by *convenience*
(alphabetical, by-file, whatever is fastest to write), not a prohibition on grouping by *topic*. A
reader who wants to know how a record's page gets its dates and identifiers finds all of that in
one place; a reader learning `check` finds a real example where the abstract explanation already
lives, instead of a cross-reference to an unrelated page.

**Left open**: `Overview` (`project/plugins.py`) needed no separate placement — the rewrite of
`base-views.md` already names and links it while explaining what replaced the removed
`ProjectDetailView`.

**ADR:** none — where eleven names were documented. Local to this feature.

### D20 — One precision-aware date comparison, three consumers

**Previous specification**: none. The review of the final diff found the fault.

**Code**: `formsets.py`'s `date_ordering_formset` carried its own copy of the precision-aware
comparison two `PartialDate` values need. `ProjectDate` and `DatasetDate` already carried one
each, identical to it and to each other, both predating this branch. Lifting the admin's two
hand-rolled date rules into one shared formset had therefore reduced the duplication it was
extracted to remove while adding a third copy of the comparison underneath it.

**Settled**: the comparison moves to `fairdm/core/dates.py` as `precedes()`. The formset and both
models call it. Three copies become one.

**Why**: this is the algorithm every date rule in the platform turns on, and getting it wrong is
silent — a wrong precision branch accepts a backwards pair rather than raising. Three copies is
three places to fix it. The shape of each record type's rule stays duplicated per record type,
which is a deliberate earlier decision (FS-012, Article III) about the *rule*, not about the
comparison it calls.

**Left open**: `_sibling_value` is still a copy on each of the two models. It is a queryset over
the model's own table, so a shared version would take the model as an argument and save nothing.

**ADR:** none — where one function lives. Local to this feature.

## What deleting a project takes with it

From 004.

### Clarifications (004, session 2026-08-18)

The original text was written on 2026-01-15, before most of the dataset app existed, and it
described five layers at once. Each disagreement with the code was settled and recorded in
`decisions.md`; the questions and answers below are the ones that shaped this document.

Questions taken from the old dataset record specification's clarifications: the one on deleting a project. The rest are FS-007's and FS-012's. D numbers in it refer to the old 004 files linked above.

- Q: Should deleting a project delete its datasets? → A: Yes for private ones, and a separate guard
  already blocks deletion when any dataset is public. The record's own documentation claiming
  otherwise is what is wrong (D-005).

### D-005 — Deleting a project deletes its private datasets, and the code is right

**Settled by the maintainer, 2026-08-18. The first reading of this was wrong.**

The old FR-005 required `PROTECT` on the project foreign key so that a project with datasets could
not be deleted. The field is `CASCADE` (`models.py:583`), and the model's own docstring at `:431`
states the opposite of the field a dozen lines below it: "The project field uses PROTECT to prevent
accidental deletion of projects that have associated datasets."

The docstring is the only thing wrong. `fairdm/core/project/models.py:280` registers a `pre_delete`
receiver raising `PublicDatasetsProtect` whenever a project has any publicly visible dataset, tested
at `tests/test_core/test_project/test_models.py:180`. That guard is 013's FR-023
and 003 settled it there.

So the behaviour is deliberate and complete: a project with public datasets cannot be deleted at all,
and a project whose datasets are all private deletes and takes them with it. A private dataset is its
author's unpublished work under a project they are removing; `PROTECT` would leave them unable to
delete either.

Settled in the code's favour. The requirement is restated to describe what happens, the guard stays
with 013, and the false docstring is corrected here.

## Deleting a project

From 014. The previous specification was written on 2026-05-12, before the project's equivalent pages were
rewritten, and describes four standalone views. This records what was found when it was checked
against the code on 2026-08-25, which way each disagreement was settled, and why.

The short version: the code does very nearly what the old specification said, and the old
specification asked for the wrong thing. The four views work and are tested. What they are not is
part of the portal — no page links to them, they sit under two different address prefixes, and the
record's own metadata pages each take a navigation entry of their own. The project's pages had all
the same faults and were repaired in 013. This feature applies that repair to datasets.

### Clarifications (014, session 2026-08-25)

Questions taken from the old dataset pages specification's clarifications: the two on deleting a project. The rest are FS-012's. FR and D numbers in them refer to the old 014 files linked above.

- Q: A project refuses deletion while any of its datasets is public. What is the dataset's
  equivalent? → A: None, in this feature. A **published** dataset may not be deleted, because
  others may cite it and reuse its data, but publication is the later feature above and no such
  state exists yet. A dataset that is public but not published may be deleted, and so may one with
  samples and measurements attached. What the deletion page owes the researcher instead is a plain
  and prominent warning naming exactly what will go with it.
- Q: The refusal on the project side is therefore keyed on the wrong state — it stops a project
  being deleted because a dataset's *metadata* is public. Does this feature correct it? → A: No.
  This feature is about datasets. The inconsistency is recorded as an issue, with the two
  candidate answers: refuse a project's deletion while any dataset is attached at all, or detach
  the datasets before deleting.

### D3 — The project's deletion refusal is left standing, and left wrong

**Previous specification**: silent; this is the project's page.

**Code**: `Delete.get_context_data` and the signal behind it refuse to delete a project while any
of its datasets is public, and name them.

**Settled**: unchanged by this feature, and FR-067 says so explicitly. The inconsistency is
recorded as its own issue.

**Why**: under D1 that refusal is keyed on the wrong state. It stops a project being deleted
because a dataset's *metadata* is public, which by the definition just settled is no reason at all,
and it contradicts D2 one level up: a dataset that may itself be deleted freely can still make its
project undeletable. Correcting it is a change to the project's behaviour, decided in 013 and
merged, and reopening it inside a dataset feature would put a second specification's requirements
in play with no gate of their own. The two candidate answers are recorded on the issue: refuse
while any dataset is attached at all, or detach the datasets before deleting.

## A project's overview page

From 018. Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The maintainer's own rulings are recorded under *Clarifications* below.

### Clarifications (018)

Questions put to the maintainer and their answers, as recorded in the old specification: the ones that settle what a project's page shows. The questions on what all four record pages share are in FS-009. FR numbers in them refer to the old 018 specification linked above.

#### Session 2026-09-29: review of the working prototype

- Q: What does the header say beneath the record's name? → A: The people behind the record, each
  with their avatar and name, linking to their page: a project's leaders and a dataset's creators.
  Samples and measurements have no such row. The parent records, dates and identifiers that sat
  there before now live in the side column only, so no fact is shown twice.

#### Session 2026-11-13: the redesign agreed in https://github.com/FAIR-DM/fairdm/issues/668

- Q: How are a project's records by type drawn? → A: As bars in each type's colour, samples and
  measurements apart. The growth chart stays.

### Projects and datasets do not choose a template by type

Samples and measurements are polymorphic, and portals subclass them, so a type needs somewhere to
put its own fields. Projects and datasets have fixed schemas that portals do not extend. A portal
that wants a different project page overrides the template the usual way, and the shared
`overview.` blocks give it the same points to change as a sample type has.

### D7 — The shared page logic moved onto the plugin classes in one step, and the other pages call it there

`RecordOverviewPlugin` now holds what every overview page works out the same way: `get_credits`,
`get_people`, `get_identifiers`, `get_citation`, `get_timeline`, `get_license_entry`,
`get_composition_chart` and `get_growth_chart`. `TypedOverviewPlugin` subclasses it and adds
`get_type_info`. The project's own logic moved from `fairdm/core/project/overview.py` onto its
`Overview` plugin, and that module is gone. The four `Overview` plugins all subclass
`RecordOverviewPlugin`.

The dataset, sample and measurement modules stay until their stories, but their `build()`
functions now take the plugin as their first argument and call these methods in place of the
module functions they replace. Keeping both would have left the same chart, credit and identifier
code in two places for three more stories, and every fix this story makes (translatable strings,
locale-aware dates, skipping types the registry does not hold) would have had to be made twice.
What stays in `fairdm/core/overview.py` is what no class owns: `format_authors`, `author_name`,
`json_ld`, `as_date`, `sentence_case`, `safe_reverse`, and the small readers of a credit
(`contributions_of`, `roles_of`, `is_person`, `with_role`) that the dataset module's own logic
still calls.

The project page's own steps have their own names on the plugin: `get_progress` for how far
through its dates the project is (the shared `get_timeline` joins dated steps of a sample or
measurement), `get_citation_details` for the project's citation with its DOI facts (the shared
`get_citation` only writes the text), and `get_readiness(page)` and `get_details(licenses)`, which
take what the page has gathered so far, so nothing is queried twice.

Checked by rendering every project, dataset, sample and measurement in the development data as a
visitor, as `staff.user` and as `regular.user` before and after the move: 297 responses, byte for
byte the same.

**Revisit if:** a story finds a method that belongs on one page's plugin alone.

**ADR:** docs/adr/0023-an-overview-page-is-extended-through-blocks-plugin-methods-and-type-templates.md

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### The project record

- **The project's pages are part of the project's specification again** (D-001: "Out of scope, owned by 013 — the list, create, update and delete pages" and "Out of scope, owned by neither — the detail page"; the clarification "Does this specification own the project list, create, edit and delete pages? → A: No."). FS-011 describes the project record together with its list, its create page, its page, its delete rules and its administration. The editing pages are the six every record shares (FS-009), and exporting a project's metadata is FS-019's. Why: the specifications were regrouped by feature in https://github.com/FAIR-DM/fairdm/issues/874.
- **The deletion guard is caught by the page and the API** (D-002, citing `fairdm/core/project/models.py:196`, and D5 under "A project's pages"). The guard is the `pre_delete` receiver `prevent_project_deletion_with_datasets` in `fairdm/core/project/models.py`, which raises `PublicDatasetsProtect`. The shared delete page (`DeleteRecord` in `fairdm/core/editing.py`) draws a project holding a public dataset in its protected state before anyone confirms, naming the public datasets, and draws it again in that state if the guard fires on confirmation. The API's delete answers "This project has public datasets. Make them private or delete them first." (`fairdm/api/viewsets.py`). Why: #410 (One set of editing pages for projects, datasets, samples and measurements).
- **The forms and views bind their translations at request time** (D-014: "forms and views use the eager one … routed out", and the routed-out row for #173). `fairdm/core/project/forms.py` and `views.py` use `gettext_lazy`. Why: #173, closed.
- **Most routed-out findings are closed** (the "Routed out" table). #167: the project's page was redesigned and shows the project's metadata (`project/project_detail.html` extends `overview/page.html`; #685). #171: descriptions, keywords and key dates have pages, the shared ones (#410). #172: the keyword filters keep a project only when it carries every keyword chosen (`conjoined=True` in `ProjectFilter`; FS-010). #174: the project's own update, delete and detail views are gone, replaced by the shared editing pages and the `Overview` plugin, and `ProjectQuerySet.with_list_data()` is used by the projects list, a person's Projects tab and the home page's project listing (`fairdm/views/generic.py`). The REST API's project create, update and delete are described by FS-020. Still open: #168 (organisation-scoped visibility), #170 (revision history), #175 (funding as a related model) and #176 (a general adapter base).

### Funding

- **Funding is validated, and shown on the project's page; the portal's forms have no funding field** (D-013: "is deliberately excluded from the portal form", "rendered by dumping the raw object into a template that is itself unreachable", "Whether the portal form exposes the field is 013's call to make, and 013's FR-018 already says it should"; research, "Funding": "The field is an unvalidated `JSONField`", "The factory writes a flat dict", "The form's help text and placeholder describe a list of DataCite funding references"). `Project.funding` is a `JSONField` validated by `validate_funding` (`fairdm/core/project/validators.py`): a list of objects with the keys in `FUNDING_REFERENCE_KEYS` (DataCite's five and `awardURI`), `funderName` required, every value a string, and `funderIdentifierType` one of `FUNDER_IDENTIFIER_TYPES`. The factory writes a list of funding references. `ProjectForm` declares no funding field: 013 settled the form the other way from its own FR-018 (D1 under "A project's pages"). Each award is listed in the funding section of the project's fact sheet (`c-overview.sheet`, FS-009), and the administration interface edits the value as JSON. The template the decision names is gone. Funding as a related model is still #175.

### Research: querysets and conventions

- **`with_list_data()` has callers, and counts public datasets** (research, "Querysets": "`with_list_data()` (`:49`) has no callers anywhere in the package or the tests"). It loads the owner, keywords and descriptions and annotates `dataset_count`, the number of the project's datasets that are not private, for the project cards; `with_contributors()` loads the credits behind them. `with_metadata()` is called by its tests only; the administration interface's export actions load what they need themselves.
- **The tooling has moved** (research, "Tooling and conventions": "Python 3.13, Django 5.1–5.2, Poetry"; "There is no identifier factory for projects, and `ProjectDateFactory` defaults to `type = "Created"`"). The package builds with uv (#366) and requires Django 6.0, as FS-007 records. `ProjectIdentifierFactory` exists and defaults to a DOI, and `ProjectDateFactory` defaults to the project start date. `tests/conftest.py` loads the vocabularies with `sync_vocabularies` once per session.

### A project's pages

- **The project's update, descriptions and delete pages are gone, replaced by the six shared pages** (the clarifications on the deprecated attribute, on dates and identifiers "edited alongside the project's own attributes", on keywords and on registering the pages against the record; D2, D3, D10, D12, D13, D14, D15; the decisions on `Attributes`, `ProjectDatesInline`, `Overview` and `CRUDDirectoryMixin`, and `Delete.get_back_url()`; the research's "The finding that changes the plan", "Navigation is a switch" and "The descriptions machinery"). Each of the six is its own plugin registered with `menu=False` on all four record types (`fairdm/core/editing.py`), reached from the Edit control of the panel that shows what it changes (`edit_links()`). The page D12 titles "Update project" at `projects/<uuid>/update/` is the shared "Edit details" page at `projects/<uuid>/edit/`, using `ProjectForm`. Dates and identifiers have pages of their own, and keywords are edited on the free-keywords page. `ProjectConfigure`, `Attributes`, `Descriptions`, `Keywords` and `KeyDates` no longer exist, nor does `fairdm.contrib.generic`. Who may open each page is decided by `RecordEditingPage.verdict`; `visible_to_holder_of` no longer exists. Why: #410, recorded in `docs/adr/0026-a-records-editing-pages-are-six-shared-pages.md`, which supersedes ADR 0008, then #685 and `docs/adr/0044-each-part-of-a-record-is-edited-from-the-panel-that-shows-it.md`.
- **Visibility and owner are offered only to someone who may manage the project** (FR-019 of the old specification, in D2 and D12: "image, name, lifecycle status, visibility and owning organisation"). `ProjectForm` leaves out `visibility` and `owner` for a person who may change a project and may not manage it (`ManagerOnlyFieldsMixin` in `fairdm/core/forms.py`), because they decide who holds rights over it (FS-008). The create form, for a project that does not exist yet, leaves nothing out.
- **The creator is credited at the manage level, not granted permissions** (the clarification that a creator "may view, change and delete it and may change its metadata and its settings"; research, "Found here"). `ProjectCreateView.form_valid` credits the creator as Creator, ProjectMember and ContactPerson through `Crediting(...).make_creator`, which lists them at the manage level; what that level allows is FS-008's. The contributor pages the research found ungated are rebuilt (`ContributionPage` in `fairdm/contrib/contributors/plugins/shared.py`, FS-008).
- **The tests these decisions name were replaced with the pages** (the decisions on the composed test, the field-set overlap, the rewritten delete test, D16 and D17; the research's "Test material"). `TestAttributesPageOverHTTP`, `TestExactlyOnePageOffersTheProjectsOwnAttributes`, `test_project_delete_blocks_public_datasets`, `TestProjectsOwnPageOffersAttributesAndDescriptionsLinks`, `test_a_user_holding_change_permission_at_the_model_level_is_admitted` and the description-page test classes no longer exist; the shared pages are tested in `tests/test_core/test_editing.py`, including a project with a public dataset (`test_a_project_with_a_public_dataset_lists_it_and_offers_no_confirmation`) and one that became protected after its delete page was opened. The permission fixtures of the decision on `.project` are still in `tests/test_core/test_project/conftest.py`. `ProjectDateFactory` is exported from `fairdm.factories`, and Django's `assertContains` is used in the suite. Why: #410.
- **The project's dates row set lives in `related_records.py`, and the comparison comes from a library** (the decision placing `ProjectDatesInline` in `plugins.py`; D20: "the comparison moves to `fairdm/core/dates.py` as `precedes()`"). `ProjectDatesInline` is declared in `fairdm/core/related_records.py`, passing `ProjectDate.END_BEFORE_START_MESSAGE` to `date_ordering_formset`, which compares with the `partial_dates` package; `fairdm/core/dates.py` no longer exists. The row pages draw their row sets with django-mvp's formset component (`editing/rows.html`). Why: #410, and "Replace django-partial-date with django-partial-dates".
- **The listing entry is a component** (D7: "a full card … (`templates/project/project_card.html`)"). `project/project_card.html` draws `<c-project.card>` (`fairdm/core/project/templates/cotton/project/card.html`), so other pages draw the same card. It shows the project's image or icon, its status, how many public datasets it has, up to four contributors, its owner, its abstract, its keywords, when it was last updated and its portal ID with a way to copy it, and the whole card is one link to the project. Why: #685.
- **The keyword filtering page was renamed** (D18: `filtering-by-vocabulary.md`). It is now `docs/framework/how-to/forms-and-lists-in-code/filter-projects-by-vocabulary-keywords.md`, and describes the `FAIRDM_PROJECT["keywords"]` setting; `KEYWORD_VOCABULARIES` appears nowhere. The building-blocks page D19 names was folded into `docs/framework/reference/record-pages/record-editing-pages.md`. Why: "Rewrite the developers' guide as tutorial, how-to guides, reference and explanation".
- **The update page offers no Delete** ("Raised separately", FR-045 of the old specification). Delete is the last line of the fact sheet on the project's page. Why: #410 and #685.

### Deleting a project

- **The refusal is drawn by the shared delete page** (D3: "`Delete.get_context_data` and the signal behind it refuse to delete a project while any of its datasets is public, and name them"). The project's own `Delete` page is gone. The signal is unchanged (`prevent_project_deletion_with_datasets`), and `DeleteRecord` in `fairdm/core/editing.py` lists the project's public datasets as what stops it. The refusal is still keyed on a dataset being public; the issue D3 names, https://github.com/FAIR-DM/fairdm/issues/297, is open. Why: #410.
- **A project's datasets are kept when it is deleted, unless the person chooses to delete them too** (the maintainer's ruling of 2026-12-16 on https://github.com/FAIR-DM/fairdm/issues/297, settling the question between 003's D-002, 004's D-005 and 013's FR-038 on one side and 014's clarifications and D3 on the other). By default each dataset's `project` is set to none and the dataset stays. Deleting the datasets as well is a choice the project's delete page offers; it deletes only the datasets the person may delete, and it is refused as a whole if any of them is published, because a published dataset cannot be deleted (FS-012, https://github.com/FAIR-DM/fairdm/issues/884). The code today does neither: `Dataset.project` is `on_delete=CASCADE`, so a project's datasets are deleted with it, and `prevent_project_deletion_with_datasets` refuses the deletion only while the project holds a public dataset, so a published dataset that is private is deleted with its project. That is FS-011 US-11, not built.
- **The guard and the cascade D-005 describes are where they were, at other lines** (D-005 under "What deleting a project takes with it": "`fairdm/core/project/models.py:280`", "tested at `tests/test_core/test_project/test_models.py:180`", "`CASCADE` (`models.py:583`)"). `Dataset.project` is still `on_delete=models.CASCADE` in `fairdm/core/dataset/models.py`, and the dataset model's docstring no longer claims `PROTECT`. The receiver is `prevent_project_deletion_with_datasets` in `fairdm/core/project/models.py`, tested in `TestProjectPreDeleteSignal`.

### A project's overview page

- **The composition chart became bars of records by type** (D7: `get_composition_chart`). `RecordOverviewPlugin` has `get_type_mix` (records by type as bars in each type's colour, samples and measurements apart, as the clarification of 2026-11-13 asks) and `get_growth_chart`, and no `get_composition_chart`. The project's own steps are on its `Overview` plugin as D7 names them: `get_progress`, `get_citation_details`, `get_readiness(page)` and `get_details(licenses)`, beside `get_team`, `get_counts`, `get_datasets_preview` and `get_licenses`. `fairdm/core/project/overview.py` is gone. Why: #685 (Redesign the shared overview page and the project page).
- **The citation is read in the Metadata viewer** (D7's `get_citation_details`, "the project's citation with its DOI facts"). The project's citation is still worked out on its page, and points at its DOI or else its permalink, but it is shown in the Metadata viewer rather than in a panel (FS-009, FS-019).
