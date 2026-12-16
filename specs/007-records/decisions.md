# FS-007 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/034-record-short-links/decisions.md (one-to-one)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/034-record-short-links/spec.md (Clarifications, every question)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/003-core-projects/decisions.md (the opening, D-003, D-004, D-010, D-011 and D-015; the rest is FS-011's, FS-008's and FS-019's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/003-core-projects/spec.md (Clarifications, the questions on identifiers, dates and the audit trail)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/004-core-datasets/decisions.md (the opening, D-003, D-005, D-008, D-009, D-011, D-012, D-015, D-019, D-020 and D-021; the rest is FS-012's, FS-008's and FS-016's; D-005 is also FS-011's and D-019 also FS-012's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/004-core-datasets/spec.md (Clarifications, the questions on identifiers, deleting a project and the second names)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/005-core-samples/decisions.md (the opening, D-003, D-006, D-014 and D-016; the rest is FS-013's, FS-015's and FS-008's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/005-core-samples/spec.md (Clarifications, the questions on identifiers, the validators and the IGSN format)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/006-core-measurements/decisions.md (the opening, D15 and D16; the rest is FS-014's, FS-015's and FS-008's; both sections are also FS-014's)

Each section below keeps its own R-numbers and D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 003 (projects), 004 (datasets), 005 (samples), 006 (measurements) and 034 (record short links). A section one of them cites that is not in this file is now in FS-011, FS-012, FS-013 or FS-014 respectively, or in FS-008 where it is about credit and access and in FS-015 where it is about registering a type.

## The portal ID and its permalink

From 034. Rationale too long for the specification, and every ambiguity resolved while it was written.

### Clarifications (034, session 2026-11-04)

Each question was answered from the maintainer's replies while the feature was agreed, without
putting it to him again. The longer reasoning follows below.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 034 files linked above.

- Q: Does the link live under its own prefix, such as `/id/<portal ID>/`, or at the portal's root?
  → A: At the root. Only an address shaped exactly like a portal ID is read as one: one of the five
  letters followed by 22 characters. No word a portal uses for its own pages has that shape, and a
  page the portal or an addon declares always wins over the link.
- Q: Should a browser remember where a link led? → A: No. A link is followed afresh every time, so
  when a portal moves its pages, everyone who opens an old link reaches the new page, including
  people who opened it before the move.
- Q: May the link tell a visitor that a private record exists? → A: It tells them nothing the
  record's page would not. A visitor who opens the link of a record they may not see gets the same
  answer as if they had opened its page directly.
- Q: Is the ID case-sensitive? → A: Yes, as it is everywhere else. An ID is copied, not typed, and
  two IDs may differ only in case.
- Q: Which page does a sample, a measurement or a contributor reach? → A: The page of the kind it
  really is: a sample's page for its own sample type, a measurement's for its own measurement type,
  a person's page for a person and an organization's for an organization.
- Q: Where does the link appear? → A: On the record's page, in its identifiers card, and wherever
  the portal cites a record that has no DOI or IGSN, including a dataset's DataCite export, and in
  the Share menu on the record's page.

### D1. The link sits at the portal's root, not under a prefix

A prefix such as `/id/` would keep the link out of every other page's way, at the cost of a
longer link and one more thing to explain. It buys nothing here. A portal ID has a fixed shape: one
of five letters followed by exactly 22 characters. None of the words a portal or an addon uses for
its pages has that shape, and the link is tried only after every page the portal declares, so a
declared page always wins. The maintainer asked for the root form.

**ADR:** docs/adr/0042-a-records-permalink-is-its-portal-id-at-the-root.md

### D2. A link is not remembered by the browser

The point of the link is that it survives a change to where pages live. A permanent redirect is
cached by browsers with no expiry, so a visitor who had followed a link once would keep going to
the old address after a move, which defeats the purpose. The link is answered as a temporary
redirect, and every visit asks the portal again.

**ADR:** docs/adr/0042-a-records-permalink-is-its-portal-id-at-the-root.md

### D3. Access is decided by the record's page

The link looks nothing up. It sends the visitor to the overview address for the ID's letter, and
the overview page decides: it answers not-found alike for a record the visitor may not open and for
one that does not exist. A lookup in the link would answer a private record with a redirect and an
unknown ID with not-found, which tells a visitor that the private record exists, something its page
deliberately never does. Checking access twice would also keep a second copy of the rules in step.

**ADR:** docs/adr/0042-a-records-permalink-is-its-portal-id-at-the-root.md

### D4. The API keeps its page addresses

The API's `url` field is documented as the address of the record's page, and clients follow it to
reach that page. Changing it would change a documented field for no client that has asked. A
machine that wants the permanent form can build it from the record's `uuid`, which the API already
returns.

**ADR:** none — the API is unchanged, so there is nothing for later work to inherit

### D5. Citations without an outside identifier use the link

A citation is the place a link is most likely to be kept for years, and today it carries the page
address whenever the record has no DOI or IGSN. A record with one goes on citing it, because an
identifier issued by an outside service outlives the portal itself, which the link cannot.

**ADR:** none — recorded in ADR 0042's decision. On its own it follows from the citation rules the record pages already had

### D6. The address is called the record's permalink

The maintainer asked for the portal ID and the address on separate rows and for a name for the
address. "Permalink" is the word readers already know for a link that does not change. "Persistent
identifier" was not used: it would put the link beside DOIs and IGSNs, which outlive the portal, and
the permalink does not. "URI" belongs in metadata, not on a page people click.

**ADR:** none — a naming choice on screen, recorded in the glossary

## What every record carries

From 004. The original specification was written on 2026-01-15, before most of the dataset app existed. It
described five layers at once: the domain record, the querysets, the forms, the filters and the
admin, plus a set of testing requirements. Its `tasks.md` reports 162 of 163 tasks complete and the
directory carries a file announcing the same, which is what prompted this rewrite.

Two of those five layers have since been specified properly and separately — FS-012
owns the pages and the forms, FS-007 owns the image field — so most of the
disagreement below is about which document owns what, and the rest is about which of the code and the
text was right.

This file records what the old text said, what the code does, which way each disagreement was
settled, and why. It is the reason the specification now says what it says.

Every decision was taken on 2026-08-18. Where one was settled without the maintainer present it is
marked **self-resolved**, and it stands unless he says otherwise.

### D-011 — Dataset names are not unique

**Self-resolved.**

The old text raised duplicate names as an open question and the code allows them.

Settled in the code's favour. Two research groups can legitimately hold a dataset of the same name,
the generated identifier is what names a dataset unambiguously, and uniqueness within a project would
not help since a dataset need not have one. Recorded so it is a decision rather than an oversight.

From 006. The original specification was written on 2026-02-16 as a companion to the sample specification, and
its own task list stopped part-way through: twenty-seven items ticked, four left open, and five of
its eight user stories reached GitHub as issues. It described seventy-two requirements across five
layers, twelve of which described the tests rather than the feature.

Unlike the sample rewrite, the vocabularies here are already correct — the metadata models draw from
measurement-scoped collections and have done since the sample work passed through. What this
rewrite found instead is a feature whose extension points do not connect: the mixins a portal
developer is meant to inherit carry almost nothing, the registry does not wire them into what it
generates, and the administrative base class the framework configures is not the one the registry
enforces or builds on.

This file records what the old text said, what the code does, which way each disagreement was
settled, and why. It is the reason the specification now says what it says.

Every decision was taken on 2026-08-19. Where one was settled without the maintainer present it is
marked **self-resolved**, and it stands unless he says otherwise.

### D16 — Fields the record carries that the old text never mentioned

**Self-resolved, 2026-08-19.**

The measurement record carries a researcher's own label, an image, controlled-vocabulary terms and
free-form tags. None appears anywhere in the old seventy-two requirements, although the form offers
three of them and the configuration base lists the image among the fields every measurement type
gets.

They are real and they are carried, as FR-002 and FR-003. The label repeats the sample record's
treatment of the same field: it is the researcher's own, it is not a key, and two measurements in
different datasets may share one.

## The hierarchy

From 004.

### Clarifications (004, session 2026-08-18)

The original text was written on 2026-01-15, before most of the dataset app existed, and it
described five layers at once. Each disagreement with the code was settled and recorded in
`decisions.md`; the questions and answers below are the ones that shaped this document.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 004 files linked above.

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
at `tests/test_core/test_project/test_models.py:180`. That guard is now FS-011's (FR-023 of the old project pages specification)
and 003 settled it there.

So the behaviour is deliberate and complete: a project with public datasets cannot be deleted at all,
and a project whose datasets are all private deletes and takes them with it. A private dataset is its
author's unpublished work under a project they are removing; `PROTECT` would leave them unable to
delete either.

Settled in the code's favour. The requirement is restated to describe what happens, the guard stays
with FS-011, and the false docstring is corrected here.

## Descriptions and key dates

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

- Q: Should a project carry data-collection dates as well as start and end? → A: No. Data collection
  is something a dataset does, and repeating those dates on the parent would duplicate them across
  every dataset beneath it (D-004).

### D-004 — Project dates are Start and End, one of each

**Self-resolved.**

The old FR-004 asked for data-collection start and end dates alongside project start and end. The
code offers Start and End only (`fairdm/core/vocabularies.py:388`), and the shared abstract allows
one date per type (`fairdm/core/abstract.py:305`).

Settled in the code's favour. Data collection is something a dataset does, and the dataset record is
where those dates belong; putting them on the project would duplicate them across every dataset
beneath it. One date per type is consistent with how descriptions already behave and keeps the
timeline unambiguous.

The dropped date types are recorded here deliberately, so that reinstating them later is a decision
rather than a rediscovery.

### D-011 — Date range validation is repaired rather than restated

**Self-resolved. This is a defect.**

The old FR-020 required that a project could not be saved with an end date before its start date.
`ProjectDate.clean()` compares `self.date` and `self.end_date` (`fairdm/core/project/models.py:168`)
and neither field exists — the abstract carries `type` and `value` only
(`fairdm/core/abstract.py:295`). Any full validation of a project date raises an attribute error
rather than a validation error, and both tests covering it are skipped.

The requirement is kept and restated to match the data actually stored: the check is across the
project's date records, not within one of them. The broken method goes.

### D-015 — A methods description belongs to a dataset, not a project

**Self-resolved, after implementation surfaced it.**

The rewritten specification's first user story described a researcher writing "a description of the
methods". The project description vocabulary deliberately omits that type — it is commented out of
the project collection at `fairdm/core/vocabularies.py` and present in the dataset collection.

Settled in the code's favour, and the specification is the thing corrected. Methods describe how data
was produced, and the dataset is the record that carries them; repeating them on the parent would
duplicate them across every dataset beneath it. This is the same reasoning as D-004 on
data-collection dates, and finding the two independently is evidence the line is in the right place.

A pre-existing test attached a methods description to a project and passed anyway, because the type
field is a plain character field and Django does not validate choices on save. That is the blind spot
the vocabulary-binding tests added on this branch exist to close. The test now uses a type the
project vocabulary contains.

From 004.

### Clarifications (004, session 2026-08-18)

The original text was written on 2026-01-15, before most of the dataset app existed, and it
described five layers at once. Each disagreement with the code was settled and recorded in
`decisions.md`; the questions and answers below are the ones that shaped this document.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 004 files linked above.

- Q: The related-record models carry a second name for each of their two fields — `description_type`
  for `type`, `date` for `value`, and so on. Are those wanted? → A: No. Nothing consumes them, only
  the dataset models have them, and one of them is the direct cause of a filter that raises an error
  whenever it is used (D-012).

### D-008 — Dataset date types keep the shipped set, and the factory is wrong

**Self-resolved. This is a defect in the tests, not in the code.**

The dataset date collection is Available, CollectionStart, CollectionEnd, Submitted, Published and
Withdrawn (`fairdm/core/vocabularies.py:431`). `DatasetDateFactory` defaults its type to `"Created"`
(`fairdm/factories/core.py:275`), which is not a member, and four tests use that value as their
example of a *valid* type (`test_models.py:324`, `:387`, `:399`, `:409`). A fifth uses `"ARK"` as a
valid identifier type (`:607`), which is not a member either.

They pass because `objects.create()` does not call `full_clean()` and Django does not validate
`choices` on save — the same blind spot 003 found, arriving here through a different door.

Settled in the vocabulary's favour. The shipped set is the deliberate one: it carries the collection
period, which 003 explicitly moved off projects and onto datasets (its D-004), and the moment a
dataset record was created is already the `added` timestamp. Adding a member to make a wrong test
pass would be the reverse of the argument.

The factory and the tests are corrected. Because nothing pins the vocabularies by name, this drift
was invisible: `test_all_valid_date_types_accepted` iterates whatever the collection holds and would
pass over an empty one. The replacement tests name the members.

### D-009 — Dataset description types keep the shipped set

**Self-resolved.**

The old FR-009 required validation against the vocabulary without saying what it contains. The
collection is Abstract, Methods, SeriesInformation, TechnicalInfo and Other
(`fairdm/core/vocabularies.py:267`).

Settled in the code's favour and made explicit. Methods is the member worth naming: 003's D-015
established that a methods description belongs to the dataset rather than the project, reached
independently from its D-004 on collection dates. This specification is the other side of that line
and states it positively.

### D-012 — The second names on the related records go

**Self-resolved.**

`DatasetDescription`, `DatasetDate` and `DatasetIdentifier` each carry two properties aliasing their
two real fields — `description_type` and `description` for `type` and `value`, and so on
(`models.py:652-670`, `:690-708`, `:725-743`). Their docstrings say "API compatibility".

Nothing consumes them. The REST API exposes five scalar fields on a dataset and none of these records
at all (`fairdm/api/viewsets.py:128`). No other core model has them — `ProjectDate`, `SampleDate` and
their siblings carry the field names alone. So the compatibility they are named for does not exist.

They are not merely unused, they are actively harmful: `DatasetFilter.date_type` was written as
`field_name="dates__date_type"` (`filters.py:161`), an ORM path through a Python property, and raises
`FieldError` every time the filter is applied. The alias made a column look like it was there.

Removed. The filter that depends on one of them is routed out with FS-012's filter set.

### D-019 — What a review of this directory changed

**Self-resolved, 2026-08-18**, after the rewritten directory was reviewed against the code before any
of it was built. Three things came out of it. The identifier ruling in D-003 is a fourth and is
recorded there.

**`data-model.md` and `quickstart.md` are regenerated, not patched.** D-017 committed to regenerating
them and that did not happen — both files came through the rewrite describing the January design.
Between them they documented a `PROTECT` project relation (D-005 settled `CASCADE`), a three- and a
four-level visibility (D-006 settled two), `Dataset.objects.with_private()` and `.get_all()` as the
recommended way to reach private datasets (R1 removes both outright), an identifier set containing
ARK, Handle, URL and URN (D-003 settled DOI alone), and links to six contract documents D-017 had
already deleted.

Patching the wrong sentences was rejected. A document that disagrees with the specification in five
places is not a document with five errors in it, and the parts nobody had checked were no more likely
to be right than the parts somebody had. Deleting them outright was also rejected: `models.py:528`,
`fairdm_demo/models.py:265` and `fairdm_demo/factories.py:53` all point a reader at one of these two
files, and the plan required those pointers to resolve.

The risk this closes is specific rather than tidy. `quickstart.md` presented `with_private()` under
the heading "Understanding Privacy-First QuerySets", as the recommended way to widen a query. That
method is the exact defect D-004 exists to remove — it discards the caller's conditions and returns
every dataset in the table. Whoever opened that file for a usage pattern would have built the
behaviour this specification was written to delete.

**`Meta.base_manager_name` cannot be declared, and the plan said to declare it.** R1's third part
named `all_objects` in `Meta.base_manager_name`, which is Django's own guidance for a filtered
default manager. `fairdm.db.models.PrefetchBase` assigns `_meta.base_manager_name =
"prefetch_manager"` after the class is built (`fairdm/db/models.py:30-55`), overwriting anything
`Meta` declares, and `django-auto-prefetch` raises a system check if the value is anything else.
Confirmed by declaring it on a probe model and reading `_meta` back rather than by reading the
metaclass.

The guarantee survives untouched: `prefetch_manager` is a plain unfiltered manager, so following a
relation to a private dataset and cascading a deletion to one both still work, which is all FR-019a
asks for. What changes is one line of plan and what the tests assert — behaviour, never the
attribute. Left alone, this would have cost whoever wrote that part a silent no-op or a system-check
failure, and the tempting repair is to change the metaclass, which would disable prefetching on every
model in the package.

**Three ticks claimed more than their tests proved.** Three tasks each said the one-row-per-
type limit holds "at the database as well as in validation". Each cites a test that writes a
duplicate through `objects.create()` and asserts `IntegrityError`, which never reaches `full_clean()`,
and a code line that is the `constraints` block on the abstract base. Both halves of the evidence are
the database half. The claims are cut back to it. A fourth was checked against the same charge and
already claimed only the refusal, so it stands as written.

No test was added to close the gap. The validation half is real — FR-009 requires it, SC-002 measures
it, and `validate_unique()` does check an unconditional `UniqueConstraint`, so the code probably
already satisfies it — but writing the test is implementation work, and a tick earned by reasoning
about the framework rather than by running something is the failure this reconciliation exists to
catch. It is left unclaimed and noted in the task list.

From 005. The original specification was written on 2026-01-16, before most of the sample app existed. It
described five layers at once — the polymorphic record, the querysets, the forms, the filters and
the admin — and its file is physically damaged: user stories 3, 4 and 5 each appear twice with
different content, and the `## Requirements` and `### Edge Cases` headings appear twice apiece.

What sets this rewrite apart from the two before it is that most of the disagreement is not about
which document owns what. It is that the code does not work. Nine of its requirements are
implemented by code that cannot run, or that runs backwards, or that validates against a vocabulary
it was never given.

This file records what the old text said, what the code does, which way each disagreement was
settled, and why. It is the reason the specification now says what it says.

Every decision was taken on 2026-08-18. Where one was settled without the maintainer present it is
marked **self-resolved**, and it stands unless he says otherwise.

### Clarifications (005, session 2026-08-18)

The original text was written on 2026-01-16, before most of the sample app existed. It described
five layers at once, and the file itself is damaged — three of its user stories and two of its
section headings appear twice, with different content. Each disagreement with the code was settled
and recorded in `decisions.md`; the questions and answers below are the ones that shaped this
document.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 005 files linked above.

- Q: The vocabulary validators on descriptions, dates and identifiers raise a type error rather than
  a validation error, and always have. Which is right, the specification or the code? → A: The
  specification. The validators are repaired (D-006).

### D-006 — The three vocabulary validators have never run

**Self-resolved. This is a defect.**

`SampleDescription.clean()`, `SampleDate.clean()` and `SampleIdentifier.clean()`
(`fairdm/core/sample/models.py:294`, `:325`, `:352`) each build their valid-type list with
`[item["id"] for item in self.VOCABULARY]`. Iterating a vocabulary yields `(name, label)` tuples,
not dictionaries, and the iteration itself raises `TypeError` before the subscript is reached.

So `full_clean()` on any typed sample metadata record raises an attribute error rather than a
validation error, and has always done so. The three requirements the validators exist to satisfy —
old FR-014, FR-015 and FR-016 — have never held. Nothing caught it because every test that creates
one of these records goes through `objects.create()`, which does not call `clean()`.

The requirements are kept and the code is treated as wrong. This is the same blind spot 003 D-015
identified: a type field is a plain character field, and Django does not validate choices on save,
so a create-a-row test proves nothing about the vocabulary binding.

## Identifiers

From 003.

### Clarifications (003, session 2026-08-18)

The original text was written before the app existed and disagreed with the code in nineteen places.
Each disagreement was settled and recorded in `decisions.md`; the questions and answers below are
the ones that shaped this document.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 003 files linked above.

- Q: A project cannot currently be given a DOI, because its identifier vocabulary lists identifiers
  for people and organisations. Is that intended? → A: No, it is a defect. A project needs its own
  identifier types, and a DOI is the one that matters (D-003).

### D-003 — Project identifiers use the wrong vocabulary, and the code is wrong

**Self-resolved. This is a defect, not drift.**

The old FR-005 called for identifier types a project would actually carry: DOI, grant number,
proposal ID. `ProjectIdentifier` instead points at `FairDMIdentifiers`
(`fairdm/core/project/models.py:167`), whose terms are ORCID, ResearcherID, ROR, Wikidata, ISNI and
Crossref Funder ID (`fairdm/core/vocabularies.py:6`). Those identify people and organisations. None
of them identifies a project.

The consequence is that a project cannot be given a DOI today. Since a citable, findable project
record is the point of the package's first goal, the specification keeps its original requirement
and the code is treated as wrong. A project identifier vocabulary is introduced.

The pre-existing global uniqueness of an identifier value (`fairdm/core/abstract.py:316`) is kept.
Two projects sharing one DOI is a data error, not a use case.

From 004.

### Clarifications (004, session 2026-08-18)

The original text was written on 2026-01-15, before most of the dataset app existed, and it
described five layers at once. Each disagreement with the code was settled and recorded in
`decisions.md`; the questions and answers below are the ones that shaped this document.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 004 files linked above.

- Q: A dataset cannot be given a type of identifier that means anything for a dataset, because its
  identifier vocabulary lists identifiers for people and organisations. Is that intended? → A: No,
  it is a defect. A dataset needs its own identifier types, and a DOI is the one that matters
  (D-003).

### D-003 — Dataset identifiers use the wrong vocabulary, and the code is wrong

**Self-resolved. This is a defect, not drift.**

`DatasetIdentifier.VOCABULARY` is `FairDMIdentifiers()` unscoped
(`fairdm/core/dataset/models.py:722`), and `Dataset.IDENTIFIER_TYPES` is the same unscoped set
(`:534`). That set contains ORCID, ResearcherID, ROR, Wikidata, ISNI and the Crossref Funder ID,
which identify people and organisations, alongside the DOI, grant number and proposal identifier that
the project record (003, above) added for projects.

So the type list a dataset offers is mostly identifiers for things a dataset is not, and the three
that are plausible were added for a different record. This is the same defect found on projects
(003's D-003) and left unfixed on datasets, because that work stopped at its own model.

The specification keeps its requirement and the code is treated as wrong: a dataset identifier
collection is introduced. It must contain the DOI, because the DOI is the identifier a dataset is
cited by, and it must contain no identifier that names a person or an organisation.

The old model docstring names "DOI, ARK, Handle, etc." Neither ARK nor Handle is added: nothing in
the repository or the roadmap has asked for either, and an unused member is a wrong choice offered to
every user. (**Review, 2026-08-18**: an earlier draft of this decision added Handle
alongside DOI, on the reasoning that DOIs are built on the handle system. `research.md` R3 reached the
opposite conclusion — DOI alone — and the first tasks of the plan were already built to that reading. FR-012
requires the collection include DOI and exclude person/organisation identifiers; it is silent on
Handle, so this is a plan-level contradiction, not a spec gap. Corrected to match the two artifacts
that already agree, rather than the one that didn't.)

The pre-existing global uniqueness of an identifier value (`fairdm/core/abstract.py:316`) is kept.

### D-021 — A scenario the settled vocabulary cannot satisfy is struck, not faked

**Self-resolved, during implementation.**

The rewritten specification's US-3 asked that two identifiers of different types on one dataset both
be retained. D-003 then narrowed the dataset identifier collection to `DOI` alone, and the two
decisions are incompatible: with one member there is no second type to attach.

The implementation surfaced this by keeping the pre-existing test and writing `"ARK"` — a type the
vocabulary does not contain — through `objects.create()`, which skips validation. The docstring
explained why. That is a confession rather than a fix, and it is precisely the shape this work exists
to remove: a test that stores a vocabulary-invalid row and passes.

The test is deleted and the scenario is struck. What FR-012 needs is covered without it: the members
are asserted by name, and a second identifier of a type already carried is refused.

The general rule, which is worth more than the instance: **when a requirement I wrote turns out to be
unsatisfiable against a decision that was settled later, the text is what changes.** Writing a test
that appears to satisfy it is how a specification starts claiming more than the code delivers, which
is the drift this whole exercise was run to remove.

From 005.

### Clarifications (005, session 2026-08-18)

The original text was written on 2026-01-16, before most of the sample app existed. It described
five layers at once, and the file itself is damaged — three of its user stories and two of its
section headings appear twice, with different content. Each disagreement with the code was settled
and recorded in `decisions.md`; the questions and answers below are the ones that shaped this
document.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 005 files linked above.

- Q: A sample cannot be given an IGSN, because its identifier vocabulary lists identifiers for
  people, organisations and projects and contains no IGSN member at all. Is that intended? → A: No,
  it is a defect. A sample needs its own identifier types, and they are IGSN and DOI (D-003).
- Q: What format should an IGSN be validated against, given that sample identifiers may be moving to
  DataCite? → A: Whatever the issuing authority defines, settled from its documentation during
  research rather than frozen into this document from an unverified report (D-014).

### D-003 — Sample identifiers use the wrong vocabulary, and a sample cannot carry an IGSN

**Self-resolved. This is a defect, not drift.**

`SampleIdentifier.VOCABULARY` is `FairDMIdentifiers()` unscoped (`fairdm/core/sample/models.py:349`).
That vocabulary contains ORCID, ResearcherID, ROR, Wikidata, ISNI, the Crossref Funder ID, DOI, a
grant number and a proposal identifier (`fairdm/core/vocabularies.py:6`). Six of the nine identify
people or organisations, and three were added for projects. **None identifies a sample.**

There is no IGSN member at all. `IGSN` exists only on `DataCiteIdentifiers`
(`fairdm/core/choices.py:292`), a `TextChoices` class this model does not use — the line that would
have wired it in is commented out at `fairdm/core/sample/models.py:49`.

So the IGSN format check at `models.py:376` is unreachable: the membership test above it rejects
`type="IGSN"` first. The specification requires a sample to carry an IGSN, and today it cannot.

This is the third instance of the same defect — projects (003 D-003) and datasets (004 D-003) each
found their record pointing at the person-and-organisation vocabulary. Settled the same way: a
sample identifier collection is introduced, containing **IGSN and DOI**. IGSN because it is what
portals mint for specimens today; DOI because of the direction described in D-005.

The uniqueness of an identifier value is kept and corrected. It is declared on the shared abstract
(`fairdm/core/abstract.py:316`), but an abstract model yields one index per concrete table, so today
the same value may name a sample and a dataset at once. The dataset record closes this in its own
validation; the sample record has no equivalent. The check moves onto the shared abstract so every
record type inherits it, rather than being written a third time.

### D-014 — What to validate in an IGSN is settled by research, not by this document

**Self-resolved.**

The old FR-016 hardcodes the IGSN Handle pattern `10273/[A-Z0-9]{9,}`. If sample identifiers are
moving to DataCite (D-005), that prefix stops describing every IGSN.

Freezing a regex into the specification on the strength of an unverified report would be the same
mistake as the ODM2 vocabulary: a plausible external reference, adopted without checking what it
contains. The specification requires that an IGSN be validated against the format its issuing
authority defines, and which format that is gets settled from the IGSN and DataCite documentation
during research.

### D-016 — What an IGSN looks like, settled from the registries rather than assumed

**Self-resolved. This closes D-014.**

IGSN allocation moved to DataCite. The migration was announced complete in September 2023 and legacy
handles now resolve by alias rather than by continued allocation. An IGSN today is an ordinary
DataCite identifier, spread across at least 38 registry prefixes with no shared prefix and no
enforced suffix grammar, and the count grows as registries are provisioned.

So the shipped pattern is wrong in all four of its clauses rather than merely stale, and no
replacement can be both correct and specific. The rule adopted normalises the common display forms
away and then accepts a DataCite identifier case-insensitively, or the legacy handle form. Nothing
resolves over the network.

Recorded because it is counter-intuitive: **the honest validation here is looser than what the code
already had.** A stricter check rejects real identifiers, and only resolving against the registry can
tell an IGSN from any other identifier of the same shape — which is a network call this record does
not make.

## Controlled vocabularies

From 004.

### D-020 — `research_vocabs.choices` crashes on a single-member collection; worked around, not patched

**Self-resolved during implementation, 2026-08-18.**

Binding `DatasetIdentifier.VOCABULARY = FairDMIdentifiers.from_collection("Dataset")` crashes
the whole app at import time: `TypeError: 'Concept' object is not iterable`, raised from
`VocabularyBuilder.choices` (`research_vocabs/core.py:205`,
`for member in collection.attrs["skos:member"]`).

Traced to the RDF layer, not to anything dataset-specific. `Concept.attrs` (`core.py:83-100`) builds
its dict from the graph's triples for a subject, and only promotes a repeated predicate to a list on
its *second* occurrence — a predicate with exactly one triple stays a bare `Concept`. D-003 narrows
the "Dataset" identifier collection to `DOI` alone, so it is exactly the one-triple case; every other
`from_collection` scope in the package (Project, Person, Organization identifiers; every date and
description collection) has two or more members and never hits this path. Confirmed by reproducing
directly against `FairDMIdentifiers.from_collection("Dataset").choices` before writing the fix, and
again against the multi-member collections to confirm they were unaffected either way.

The assumption in `spec.md` that vocabulary machinery is "already in place and not changed by this
work" holds for the library itself: `fairdm/core/vocabularies.py` is FairDM's own file, not
`research_vocabs`'s, and the two `Concept` classes involved are easy to conflate (`research_vocabs
.builder.skos.Concept`, used to declare members in this file, versus `research_vocabs.core.Concept`,
the RDF wrapper the crash is in) but are not the same class. `FairDMIdentifiers.choices` is overridden
to re-derive the exact same `from_collection` branch with the member list normalised to always be a
list first, rather than patching the dependency. For two-or-more-member collections the override's
result is provably identical to `super().choices` — same list comprehension, same input — so nothing
about `FairDMIdentifiers()` unscoped or its other three collections changes.

Not raised as an issue against `research_vocabs` here — that library isn't in this repository's
tracker. Worth an upstream report; noted in the completion report for the maintainer to decide whether to file
one.

From 006.

### D15 — What the old text called current issues, and what remains of them

**Self-resolved, 2026-08-19.**

The old document closed with six "current code issues to address". Three are already fixed and are
recorded here so that nobody re-opens them:

- **The vocabulary mismatch is gone.** Its headline complaint was that the description and date
  records drew from the sample collections. They draw from the measurement collections
  (`fairdm/core/measurement/models.py:184`, `:195`), and the identifier record draws from the
  measurement collection rather than the unscoped vocabulary (`:208`) — narrower than the old text
  asked for, and correct. I read the members of all four: descriptions, dates, identifiers and
  roles each return a measurement-specific set.
- **The plugin mismatch is gone.** `plugins.py` no longer configures anything; the plugin system
  specification emptied it. The old FR-059 and FR-060 have nothing left to correct.
- **The form's stale field exclusions are gone.** The form excludes nothing.

Two are real and are carried as requirements: the filter that was empty is now populated but on the
wrong class (D13), and the queryset that did not exist now does (FR-046).

The sixth, the address that deflected to the sample, is resolved and settled by D3.

**ADR:** none — a reading of the previous document, not a decision about the code

## The creation record

From 003.

### Clarifications (003, session 2026-08-18)

The original text was written before the app existed and disagreed with the code in nineteen places.
Each disagreement was settled and recorded in `decisions.md`; the questions and answers below are
the ones that shaped this document.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 003 files linked above.

- Q: What does "audit trail" mean here — timestamps, or full revision history? → A: The creator and
  the timestamps. History is a much larger commitment and is routed out (D-010).

### D-010 — The audit trail records who created a project

**Self-resolved.**

The old FR-022 asked for created, modified and by whom. The code has timestamps
(`fairdm/db/models.py:74`) and nothing else — no `created_by`, no history table.

Settled in the specification's favour, partially. A creator is recorded, because attribution is the
part that cannot be reconstructed after the fact and because the create view already writes a
Creator contribution that a database-level field should mirror. Full revision history is a much
larger commitment — a dependency, a table per model, and a retention policy — and it is routed out
rather than folded in.

From 004.

### D-015 — The creation record gains a creator

**Self-resolved.**

The old FR-012 asked for timestamps "primarily for audit trail purposes". The record has timestamps
and nothing else — no creator, no history.

Settled the same way as 003's D-010, and for the same reason: attribution is the part that cannot be
reconstructed after the fact, and the create view already writes a Creator contribution that a field
on the record should mirror, since a contribution can be removed and the fact of authorship cannot.
Full revision history stays routed out as issue #170.

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### The portal ID and its permalink

- **Metadata formats give the permalink, for every kind of record** (research, "What the screens need": "`get_permalink(dataset, request)` in `datacite_xml`"; the old FR-009 on "a dataset's DataCite export"). DataCite is written by `fairdm/contrib/formats/writers/datacite.py`, which gives a record's permalink as its identifier when it has no DOI and as a related identifier beside it. A record's page also answers with a `Link` header whose `rel="cite-as"` entry is the permalink (`fairdm/contrib/formats/negotiation.py`). The `datacite_xml` path in `fairdm/contrib/import_export/utils.py` was routed nowhere, so a reader could not download the export this decision was written for. Why: #856 ("Read a record's metadata in other formats"), then #866 and #868.
- **The core records show their permalink in the fact sheet, not the identifiers card** (research, "What the screens need": "A `permalink` attribute on `<c-card.identifiers>`"). Projects, datasets, samples and measurements render `<c-overview.sheet>` with `portal_id` and `permalink` (`fairdm/templates/overview/page.html`). Only the person and organisation pages still render `<c-card.identifiers>`. Why: #685 ("Redesign the shared overview page and the project page").

- **The API's page address is `html_url`; its `url` is the record's address in the API** (D4, "The API keeps its page addresses": "The API's `url` field is documented as the address of the record's page"; the decision record `docs/adr/0042-a-records-permalink-is-its-portal-id-at-the-root.md` says the same). `RecordSerializer` gives `url` from `RecordURLField`, the record's address in the API, and `html_url` from `PortalPageField`, the address of its page on the portal (`fairdm/api/serializers.py`). Neither is the permalink, so D4's conclusion holds: the API gives no permanent address, and a machine builds one from `uuid`. Why: the API's own design (FS-020).

### Descriptions, dates and identifiers, and their vocabularies

- **A type is a concept address held by django-controlled-vocabularies** (003 research, "Controlled vocabularies" and "The related-record abstracts"; 004 R3, D-003, D-008, D-009 and D-020; 005 R3, D-003 and D-006). `django-research-vocabs`, `VocabularyBuilder`, `FairDMIdentifiers`, `from_collection()`, the `VOCABULARY` attribute and `GenericModel.__init_subclass__` are gone. Each description, date and identifier row declares `type` as a `ConceptField` naming its vocabulary's address and the collection for its kind of record (for example `https://w3id.org/fairdm/vocabularies/identifier-types/dataset`), and stores the concept's address. `fairdm/core/vocabularies.py` now holds only those addresses and `collection_members()`. The vocabularies are SKOS documents published at https://github.com/FAIR-DM/fairdm-vocabularies and loaded into the database by `sync_vocabularies`. D-020's crash therefore cannot recur, the stored value is no longer a local name with a `max_length` derived from the members, and a second identifier scheme is a change to the published vocabulary rather than three lines in `vocabularies.py`. Why: #609 ("Store vocabulary terms by address with django-controlled-vocabularies").
- **A type outside its collection is refused by the field, and by a direct save only for measurements** (005 D-006 and R3, "Why the validators raise"). The three `clean()` bodies that built a list from `self.VOCABULARY` are gone. `ConceptField` checks the collection in `full_clean()`. Measurement descriptions, dates and identifiers also refuse it on a plain `save()` (`VocabularyGuardedSave` in `fairdm/core/measurement/models.py`); those of projects, datasets and samples do not. Why: the measurement record's review (#225).
- **The vocabularies are fetched once more, by a command and never at import or save** (005 R3, "The remote fetch is a startup cost, not a lazy one"). The sample status is a concept from `https://w3id.org/fairdm/vocabularies/sample-status`, loaded by `sync_vocabularies` from the source a portal declares in `CONTROLLED_VOCABULARIES` or from that address. Nothing is fetched while Django loads apps or when a record is saved, but a sample cannot be created until the vocabulary is loaded. Why: #609.
- **`migrate` does not load the vocabularies; `sync_vocabularies` is a required step of setting up a portal** (005 R3; the 005 specification's FR-024, "Loading the record and creating a sample MUST succeed with no network access", and its SC-005; the 001 specification's SC-001, now FS-001, "A portal whose settings module contains only the entry point call reaches a running development server with no other configuration written"). Those assumed a portal could create a sample once `migrate` had run. **Ruled by the maintainer on 2026-12-16: `migrate` does not load vocabularies.** Every portal has a required setup flow, and `sync_vocabularies` is one of its steps; for now, getting a portal running takes several commands. A portal can create records once its setup has run `sync_vocabularies`. The code and the developer tutorial already work this way: neither `migrate` nor the base image's start sequence (`docker/entrypoint.sh`) runs it, and the tutorial runs it after `migrate`. Command-line tooling to automate setting up and redeploying a portal is planned future work, and belongs to deploying and developing a portal (FS-023 and FS-024).
- **The date rule sits on the shared abstract** (004 R2, "The comparison helpers are duplicated rather than lifted to `AbstractDate`"; 003 D-011). `AbstractDate.clean()` refuses an end before the start for any subclass that names `START_TYPE`, `END_TYPE` and `END_BEFORE_START_MESSAGE`; `ProjectDate` and `DatasetDate` do, and the comparison is `PartialDate.relation_to()` rather than a `_precedes()` helper. Why: #759 ("Finish the test follow-ups and fix the small defects they found").
- **A description is bounded** (003 research, "The related-record abstracts": `value` text). `AbstractDescription.value` takes at most 20,000 characters (`DESCRIPTION_MAX_LENGTH`). Why: #359 ("Bound the length of description text").
- **A record holds one identifier of each type** (003 D-003, which gives a project "a DOI and a grant number" and is silent on two of one type). Every identifier model carries a unique `(related, type)` constraint, so a project holds at most one grant number. No later decision records it for projects; 004 and 005 asked for the same limit on datasets and samples.
- **`IdentifierLookup` resolves a DOI and an IGSN** (005 R3, "Loose end: `IdentifierLookup` … has no IGSN or DOI key"). It holds `https://doi.org/` and `https://igsn.org/`, and the record fact sheet links a DOI or an IGSN that begins with `10.` to `https://doi.org/` (`get_identifiers()` in `fairdm/core/plugins.py`); a legacy IGSN handle stays unlinked. Why: #609 for the lookup.
- **The factories use members of their collections** (004 D-008, "`DatasetDateFactory` defaults its type to `"Created"`"). `DatasetDateFactory` defaults to `available`, and the factories name concept addresses from `fairdm/core/vocabularies.py`.

### The creation record

- **The creator is written by the portal's create pages and the API, not the administration interface** (003 D-010 and research, "The user model and the creation record"; 004 D-015). `ProjectCreateView`, `DatasetCreateView` and the API's `perform_create` set `created_by` from the request user. A project or dataset added in the administration interface has no creator. Samples and measurements carry no `created_by` at all; they record only when they were added and changed.

### Conventions and open questions

- **The tooling has moved** (003 research, "Tooling and conventions": "Python 3.13, Django 5.1–5.2, Poetry"). The package builds with uv (#366, "Build and develop with uv instead of Poetry") and requires Django 6.0. pytest still runs with `--no-migrations`.
