# FS-013 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/005-core-samples/decisions.md (the opening, D-001, D-002, D-004, D-005, D-007, D-011, D-012, the routed-out table and D-015; D-001 and the table are also FS-015's and D-015 also FS-008's; the rest is FS-007's, FS-008's and FS-015's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/005-core-samples/spec.md (Clarifications, the questions on scope, status, provenance, the IGSN schema and material)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/decisions.md (the opening, where the extra cards go, the type badge, D4, D6, D14, D16, D17 and D22; the first, D17 and D22 are also with FS-009, FS-008 or FS-014)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/spec.md (Clarifications, the questions on the sample's page)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/015-browsing-portal-samples/decisions.md (the opening and D1, D3, D5 to D9, D11, D13, D16 to D19 and D22 to D27, which bear on the sample listings here and the measurement listings in FS-014; D4, D10, D12, D20 and D21 are FS-015's, and D2, D14 and D15 FS-016's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/015-browsing-portal-samples/spec.md (Clarifications, the questions on the listings themselves)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/023-shared-record-list-tabs/decisions.md (one-to-one; it bears on the Samples tabs here and the Measurements tabs in FS-014)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/023-shared-record-list-tabs/spec.md (Clarifications, every question)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic. The old specifications are named by their numbers: 005 (the sample record), 015 (browsing a portal's samples and measurements by type), 018 (the overview pages) and 023 (the record list tabs). A section one of them cites that is not in this file is in FS-007 (what every record carries), FS-008 (credit and access), FS-009 (a record's pages), FS-014 (measurements), FS-015 (registering types) or FS-016 (publishing a dataset).

## The sample record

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

Questions taken from the old specification's clarifications: the ones about the sample record's own fields, its status, its provenance and its scope. The questions on identifiers, the validators and the IGSN format are with FS-007. D-numbers in them refer to the sections below.

- Q: Does this specification own the sample pages, the forms behind them and the filter set behind
  the list? → A: It owns the record, and it owns `SampleFormMixin` and `SampleFilterMixin` because
  those are what a portal developer inherits from rather than what a page constructs. The pages and
  the concrete `SampleForm` and `SampleFilter` belong to the CRUD specification (D-001).
- Q: A sample's status is drawn from a vocabulary of Complete, Ongoing, Planned and Unknown, fetched
  over plain HTTP from a third-party host. Those describe a data-collection activity, not a
  specimen. Is that intended? → A: No, it is a defect. A sample status vocabulary describes physical
  custody — available, in use, stored, destroyed, unknown — and the remote fetch goes (D-002).
- Q: Should the single `child_of` relationship type grow into a vocabulary carrying derived-from and
  split-from? → A: No. At most child-of, and expanding it is overreach for this specification
  (D-004).
- Q: Is following the IGSN schema a geoscience bias that should be demoted? → A: No — the opposite.
  IGSN is generic by design, and following it is what makes the record domain-neutral (D-005).
- Q: The queryset's ancestor and descendant traversals run in the opposite direction to the model's
  own. Which direction is right? → A: The model's, which is the direction the stored data uses. The
  duplicate traversal is removed rather than corrected in two places (D-007).
- Q: Should a sample carry a material field, as IGSN alignment would suggest? → A: No. A material
  vocabulary spanning every science is the same overreach as the relationship vocabulary (D-012).

### D-001 — Scope: the record and the reusable mixins, not the portal pages

**Settled by the maintainer, 2026-08-18.**

The original text owned the `Sample` model, its related records, its querysets, its forms, its
filters, its admin and its permissions. The portal pages that create, list and edit samples do not
exist yet — the roadmap's R16 covers them — so unlike projects and datasets there is no sibling
specification to hand the surface to.

The line drawn for projects and datasets was "the record here, the pages and the forms behind them
in the CRUD specification". Applied literally to samples that would push the form and filter
*mixins* out to a document nobody has written. The maintainer settled it on the principle rather
than the wording: **a CRUD specification owns what its pages construct.**

**In scope** — the `Sample` model and its fields, the polymorphic base and its integration with the
registry, the related description, date, identifier and relation records, their controlled
vocabularies, the querysets, the administrative interface, the permission backend that derives a
sample's access from its dataset, and `SampleFormMixin` and `SampleFilterMixin` together with their
wiring into what the registry generates.

**Out of scope, owned by the CRUD specification for samples (R16)** — the list, detail, create,
edit and delete pages, the concrete `SampleForm` and `SampleFilter` those pages would instantiate,
and the view-level permission checks.

The distinction is not arbitrary. `SampleFormMixin` and `SampleFilterMixin` have callers today —
`fairdm_demo`'s `RockSampleForm` and `RockSampleFilter` inherit from them
(`fairdm_demo/forms.py:478`, `fairdm_demo/filters.py:506`). `SampleForm` and `SampleFilter` have
none outside their own docstrings and their tests. The mixins are the live extension point a portal
developer touches; the concrete classes are what a page would build.

### D-002 — The sample status vocabulary describes data collection, not specimens

**Settled by the maintainer, 2026-08-18. This is a defect.**

`Sample.status` is a `ConceptField` over `SampleStatus` (`fairdm/core/sample/models.py:74`), which
is a `RemoteVocabulary` fetched over plain HTTP from `vocabulary.odm2.org/api/v1/status/`
(`fairdm/core/choices.py:305`). Fetched directly on 2026-08-18, that vocabulary contains four terms:
Complete, Ongoing, Planned and Unknown. Those describe the state of a data-collection activity. None
of them describes a physical specimen — calling a rock "ongoing" carries no meaning.

The old FR-004 named a `FairDMSampleStatus` containing available, in use, stored, destroyed and
unknown. No such class exists anywhere in the repository. It was named in the specification and
never written.

Three further faults follow from this one, which is why settling it unblocks several requirements:

- The form defaults status to `"available"` (`fairdm/core/sample/forms.py:90`), which is not a term
  the vocabulary contains, and a test asserts that string (`tests/…/test_forms.py:135`), so the
  invalid default is pinned in place.
- The status filter draws its choices from `Concept.objects.filter(vocabulary__name=…)` where the
  name resolves to the empty string (`fairdm/core/sample/filters.py:157`), so the filter is
  permanently empty and its test is skipped.
- Every existing row holds an ODM2 term with no equivalent in a custody vocabulary.

Settled in the specification's favour: a FairDM sample status vocabulary is introduced with the
specimen states, `unknown` remains the default, and existing values migrate to `unknown`. None of
Complete, Ongoing or Planned maps onto a custody state, and inventing a mapping would assert
something about the data that nobody knows. The remote fetch goes with it — a core model field
should not depend on a third-party host being reachable, over plain HTTP, at import time.

### D-004 — A sample has one relationship type, and it stays that way

**Settled by the maintainer, 2026-08-18.**

The old FR-008 required a controlled vocabulary of relationship types carrying parent-child,
derived-from and split-from. `SampleRelation.type` is a plain `CharField` with a single hardcoded
choice, `child_of` (`fairdm/core/sample/models.py:405`).

The maintainer declined to expand it: "at most child of and maybe derived from. Anything else is
overreaching for this spec." Taking the maybe as no, the shipped single type stays, with no
vocabulary and no migration.

The reasoning behind reading "maybe" as "no": nothing in the repository writes or reads a second
type, and adding one forces every traversal helper to rule on whether it counts as parentage —
`get_children`, `get_parents` and `get_descendants` all match `type="child_of"` exactly
(`models.py:204`, `:222`, `:257`). That ruling is the design work being declined.

A derived-from type is recorded here deliberately, so that adding it later is a decision rather
than a rediscovery.

### D-005 — IGSN stays the reference schema, and that is what keeps the record domain-neutral

**Settled by the maintainer, 2026-08-18. This corrects a reading of mine, not the code.**

The old text organises the record around the IGSN metadata schema, and its FR-017 makes alignment a
requirement in its own right. Reading that as a geoscience bias, this rewrite initially proposed
demoting IGSN to one identifier scheme among several and widening the sample identifier collection
to Handle, ARK and URL.

That was wrong. IGSN is the International **Generic** Sample Number, and has been deliberately
domain-independent since it stopped standing for "geo sample number". It is the reference guideline
for specimen metadata precisely because it is not tied to one science — which makes alignment with
it the domain-neutral choice rather than a departure from one.

The requirement stays, and the identifier collection is trimmed to IGSN and DOI rather than widened.

The DOI is there because IGSN's custody is reported to be moving to DataCite, which would mint DOIs
for samples. That is unconfirmed, and nothing here depends on it resolving one way or the other: a
sample can carry both types today, and if IGSN identifiers become DOIs the record already has
somewhere to put them.

### D-007 — The queryset traversal methods run backwards

**Self-resolved. This is a defect.**

The edge convention the model sets is `source = child`, `target = parent`: `get_children` filters
`target=self` and returns sources (`models.py:204`), `get_parents` filters `source=self` and returns
targets (`:222`).

`SampleQuerySet.get_descendants` walks `source → target` (`managers.py:153`), which is child to
parent, so it returns ancestors. `SampleQuerySet.get_ancestors` walks `target → source`
(`managers.py:203`) and returns descendants. The two are swapped.

Neither has a caller or a test, which is why it has never surfaced. Settled in the model's favour —
the model's direction is the one the data uses. The duplication is the real fault: two
implementations of one traversal, in two files, disagreeing. The queryset keeps one traversal and
the model's helpers delegate to it.

### D-011 — A query-count target that nothing can measure

**Self-resolved.**

The old FR-021 required querysets to "reduce database queries by at least 80% compared to naive ORM
usage". There is no naive baseline to compare against, so the number is unfalsifiable; the test that
claims to cover it asserts that one count is lower than another and at most five
(`tests/…/test_models.py:220`).

Restated as the guarantee that actually matters and can be checked: loading samples with their
related records takes a number of queries that does not grow with the number of samples or the
number of related records. That is the same wording 004 settled on (its FR-030).

The success criteria asserting developer minutes, percentage boilerplate reduction and "95% of
custom sample types" go the same way, for the same reason.

### D-012 — The material field is dropped rather than deferred

**Self-resolved, on the maintainer's instruction not to overreach.**

The old FR-004 said the record SHOULD carry a material field using a controlled vocabulary where
available, and FR-017 listed material among the fields IGSN alignment needs. No such field exists.

Adding it means a new field and a controlled vocabulary spanning every science the framework serves
— rock, water, soil, sediment, tissue, air and whatever a discipline not yet using FairDM records.
That is the same class of work as the relationship vocabulary the maintainer declined in D-004, and
it is declined here for the same reason.

Recorded rather than silently dropped: a sample's material is not represented, and a portal that
needs it today adds a field to its own sample type.

### Routed out

Findings that are real but are not this feature's work:

| Finding | Where it goes |
|---|---|
| The permission gate on every sample management plugin returns `True` unconditionally (`fairdm/core/sample/plugins.py:19`), so Edit, Descriptions, Keywords and Key Dates are ungated | ~~Filed — a view-level check, and D-001 puts those in the CRUD specification~~ **Reversed, see D-015.** Repaired here, as FR-033a |
| `SampleForm`'s `Meta.help_text` should be `help_texts`; all seven help strings are inert (`forms.py:155`) | Leaves with `SampleForm` under D-001 |
| The dataset "add another" widget reverses `admin:core_dataset_add`, which does not exist — `NoReverseMatch` whenever the form renders (`forms.py:60`) | ~~Leaves with `SampleForm` under D-001~~ **Wrong attribution.** Line 60 is inside `SampleFormMixin`, which D-001 keeps in scope. Repaired here |
| `SampleFilter`'s description and date filters name fields that do not exist and raise `FieldError` (`filters.py:121`, `:128`) | Leaves with `SampleFilter` under D-001 (D-008) |
| The polymorphic type filter's choices are hardcoded to `app_label__in=["fairdm_core", "fairdm_demo"]` — `fairdm_core` is not a real app label, and a portal's own app is excluded (`filters.py:150`) | Leaves with `SampleFilter` under D-001 |
| `tests/…/test_admin.py:48` has unreachable code after a `return`, referencing two undefined names | Repaired here — it is a test for a surface in scope |
| Sample list, detail, create, edit and delete pages | R16, the CRUD specification for samples |
| A sample's material (D-012) | Filed as a request in its own right |
| A second relationship type (D-004) | Filed as a request in its own right |

### D-015 — The ungated editing surfaces are repaired here, not routed out

**Self-resolved at review, reversing an earlier decision of my own.**

The routed-out table above sent the unconditional plugin predicate to the CRUD specification, on the
grounds that a view-level check belongs with the views. That was defensible when it was written and
is wrong now, for a reason found afterwards.

The four editing surfaces on a sample declare no required right, and the framework's own
documentation says plainly that a surface declaring none is opened for every request, anonymous
included. Adding the declaration is one line each. But it does not work: the right it would name
cannot be resolved for a specimen type at all, which is D-010's defect and this specification's
US-6. **The two are one fault seen from two sides** — the derivation is broken, and the only place
that would have noticed is unguarded.

Routing one half out would ship a record whose access rules are correct and unenforced, and would
leave the other half looking fixed. So FR-033a and FR-033b are added and the surfaces are closed
here.

The general point, and why this is recorded rather than quietly amended: **a scope line drawn by
layer stops being right when one defect spans the layers.** The line held for projects and datasets
because their view layers were separately specified and separately correct.

## A sample's page

From 018. Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The maintainer's own rulings are recorded under *Clarifications* below.

### Clarifications (018)

Questions put to the maintainer and their answers, as recorded in the old specification: the ones about the sample's page. The questions about what all four record pages share are with FS-009, the type badge and a type's own template with FS-015, and those about the other records' pages and the development data with FS-011, FS-012, FS-014 and FS-024. FR numbers in them refer to the old 018 specification linked above.

#### Session 2026-09-29: review of the working prototype

- Q: What is a sample's "custody" status? → A: It is the sample's status field (available, in use,
  stored, destroyed), and the page calls it by that field's name.
- Q: How does a sample show its measurements and related samples? → A: Measurements as one list,
  most recent first, each naming its type and marked when recorded in another dataset. When they
  are of more than one type, a row of filter buttons above the list shows one type at a time.
  Related samples go in the side column as one list, each entry saying how that sample relates to
  this one (parent sample or subsample).
- Q: Does a sample's location get a map? → A: Yes, an interactive map in the side column, at its
  head, with the point marked and the coordinates listed with it. The tile credits
  start closed behind their (i) button. A measurement shows its own location on the
  same kind of map, or its sample's when it has none of its own, the sample has one and the viewer
  may see the sample.

#### Session 2026-09-30: walkthrough of the built pages

- Q: How does a sample's team reach its editing pages (edit, descriptions, keywords, key dates)? →
  A: From the panel that shows what each changes, as on every overview page (FS-009).
  They are not tabs beside the overview.

### Where the extra cards go in the side column

The side column's order is readiness, Details, timeline, People, Identifiers, Funding, citation. Two
kinds of card fall outside it. The readiness checklist goes first. It is shown only to the team, and
it is the one card that asks them to act, so it belongs where they look first. Cards particular to
one kind of record (a dataset's related publications, a sample's location and related samples, a
measurement's sample location) go last. The shared cards then sit in the same position on every
page, whatever a record adds.

### A sample's type badge opens the registry's description too

The review moved the measurement type's description into a dialog on its badge. Samples read the
same registry description through the same helper, so the sample page does the same rather than
keeping a card the measurement page no longer has.

### D4 — Existing tests that describe the old rules are updated, not kept

Several existing tests open a sample or measurement in an unpublished dataset as a visitor and
expect the page. The specification now answers that with "not found". Where a test is about
something other than visibility, its fixture gets a published, public dataset. Where it is about
visibility, it is rewritten to the new rule. A test that fails because the prototype dropped
something the specification still requires, such as the Delete link, is left as it is and the code
is fixed.

**ADR:** none — follows from the specification.

### D6 — Six existing sample-page tests open the page from a published, public dataset

The tests were about something other than who may see a sample: that the record reaches the
template context, that the breadcrumb trail links to it and carries no placeholder link, that the
page declares its media, that it serves at all, and that its navigation points somewhere. Each
built its sample with `RockSampleFactory()`, which puts it in a private, unpublished dataset. The
sample page now answers a visitor with "not found" for such a sample, as the specification asks,
so each test built a page nobody could open. Each one now builds its sample with
`RockSampleFactory(dataset=DatasetFactory(visibility=Visibility.PUBLIC, published=True))` and
asserts what it asserted before.

Changed, by file (`tests/test_contrib/test_plugins/`):

- `test_base.py`: `TestReachingTheRecord.test_the_record_is_in_the_context`,
  `TestTheNavigationTrail.test_the_record_entry_links_to_the_record`,
  `TestTheNavigationTrail.test_no_entry_carries_a_placeholder_link` and
  `TestDeclaredAssets.test_declared_stylesheets_and_scripts_reach_the_response`
- `test_registration.py`: `TestRecordPagesServe.test_sample_overview`
- `test_menus.py`: `TestNavigationRenders.test_every_visible_entry_points_somewhere`

The sample's visibility rules have their own tests in the sample story.

**Revisit if:** the sample page's visibility rule changes again.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D14 — Two sample gate tests now open a sample in a published, public dataset

`test_the_reading_surface_stays_open_for_a_user_with_no_rights` and
`test_the_reading_surface_stays_open_for_an_anonymous_request` in
`tests/test_core/test_sample/test_plugins.py` used a sample in the default private, unpublished
dataset and expected the overview to open for anyone. A sample now follows its dataset (FR-019),
so that sample is correctly hidden from both. The tests take a new `published_rock_sample`
fixture instead; their assertions are unchanged.

**Revisit if:** the reading surface is meant to open for samples whose dataset is not released, in
which case FR-019 changes first.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D16 — The sample page's tables are attributes of its `Overview` plugin

The history's steps, the status colours and meanings, and the number of measurements listed were
module constants in `sample/overview.py`. They are now `lifecycle`, `status_variants`,
`status_meanings` and `measurements_shown` on the sample `Overview` plugin, so a portal changes
one by subclassing the plugin, like `lead_roles` on the dataset's. The measurement page still
needs the status colours for the sample it names, and reads `Overview.status_variants` from the
sample plugin, imported inside the function to avoid a circular import.

**Revisit if:** a third page needs the colours, in which case they move to `RecordOverviewPlugin`.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D17 — `published()` and `visible_to()` live in `RecordVisibilityMixin` in `fairdm/core/managers.py`

The two rules were identical in `SampleQuerySet` and `MeasurementQuerySet`. The mixin sits beside
the polymorphic manager both records already share, and `tests/test_core/test_managers.py`
mirrors it. Both querysets keep their own `with_related()` and the other helpers that differ.

**Revisit if:** a record type whose visibility follows something other than its own dataset needs
the same methods, in which case the dataset lookup becomes a class attribute.

**ADR:** none — applies ADR 0015 and ADR 0018; where the shared methods live is an implementation detail.

### D22 — The sample's editing pages leave the tab strip with `menu=False`, not as `extra_views`

The Edit, Descriptions, Keywords and Key Dates pages stay registered as plugins of their own and are
registered with `menu=False`, so they drop out of the tab strip while the Manage menu in the
sample's header links to them. Making them `extra_views` of the overview, as the dataset does, would
rename their URL names (`sample:key-dates` would become `sample:overview-key-dates`) and break the
two tests from `main` that reverse those names. This way the addresses and URL names are unchanged
and each page keeps its own permission. The menu is shown on `sample.change_sample`, the right the
pages themselves require.

**Revisit if:** the sample's editing pages are moved under the overview for another reason, at which
point the URL names change together with those two tests.

**ADR:** none — local to this feature, nothing downstream inherits it.

## Listing a sample type's records

From 015. The specification says what a reader gets. This records the judgements behind it: what was
ambiguous, which way it was settled, and why. Rationale short enough to sit in a requirement is in
the specification instead.

The short version: `fairdm/contrib/collections` already tries to be this feature and is not trusted
to be any part of it. It has no tests, no page template of its own, a redirect view resolving to
addresses that do not exist, a plugin no registration reaches, and a README describing a
configuration style the registry stopped using. More seriously, it serves records from private
datasets to anonymous visitors today. This feature owns the app and is judged on behaviour, not on
what it preserved.

### Clarifications (015, session 2026-09-01)

Questions put to the maintainer and their answers, as recorded in the old specification: the ones about the listings themselves. The question on a type's declared search fields is with FS-015, and the two on the published flag with FS-016. FR numbers in them refer to the old 015 specification linked above.

- Q: The collections app already generates a page per registered type, pulls its table and
  filter set from the registry, and fills the navigation. Does this feature only add what is
  missing? → A: No. It owns the app and is judged on the behaviour a reader gets, not on
  preserving what is there. The existing code is a starting point with no standing: it has no
  tests, no page template of its own, a redirect view that points at addresses which do not
  exist, a plugin registered nowhere, and a README describing a configuration style the registry
  no longer uses.
- Q: A collection could be portal-wide or scoped to a dataset. Which? → A: Portal-wide only, one
  per registered type. A dataset's own samples and measurements are a plugin on the dataset's
  page, which is R18's work. The plugin this app carries for that purpose is registered nowhere
  and is deleted rather than finished.
- Q: `DataTableView` overrides no queryset, and the polymorphic manager it reads through has its
  visibility filter commented out, so a collection page serves records from private datasets to
  anonymous visitors today. What should a collection show? → A: Public data exclusively. Not "what
  the viewer is entitled to see" — a signed-in researcher does not see their own unpublished
  records mixed into a collection. The rule is the same for every viewer, which makes the page
  cacheable in principle and removes a whole class of leak.
- Q: A measurement may belong to a different dataset than the sample it was made on, so a
  published measurement can reference an unpublished sample, and the measurement table links to
  its sample. Which dataset decides, and what happens to the link? → A: A record's own dataset
  decides whether the record appears. A row in a measurement collection whose sample belongs to an
  unpublished dataset shows no sample name and no link to it. Membership of a collection must
  never become a route to a record that is not itself published.
- Q: R17 also asks for sorting, which was not discussed. Is it in? → A: Yes, in the form a table
  gives for free. Each collection has a stable default order and sorts on the columns its
  registration produces. Ordering is declared on the table class, because the shell's table view
  sorts by column header and ignores a sort filter.
- Q: The current page offers eight export formats, in the request, untested. Do they stay? → A:
  No. They are removed. Downloading data belongs to R21, which describes export as dataset-scoped
  and names in-request execution as one of the faults it exists to fix.

### D1 — A collection shows public data only, for everyone

**Ambiguity**: a listing could show what the viewer is entitled to see, which is what most portals
do and what a naive reading of "collection view" suggests.

**Settled**: it shows published data, identically for every viewer. A signed-in researcher does not
see their own unpublished records mixed into a listing.

**Why**: the entitlement reading costs more than it gives. It makes every listing viewer-dependent,
so nothing about it can be cached, every filter's choice list has to be computed per viewer, and
every future addition to the page inherits the obligation to get the same rule right again. The
value it buys is small — a researcher browsing their own unpublished records is looking at their
dataset's page, not at a portal-wide listing of every ice core in the portal. The uniform rule also
turns a leak into a test: one assertion, made once, covers every viewer.

**What it does not settle**: whether a dataset-scoped listing showing a researcher their own
records should exist. It should, and it is R18's plugin work.

**ADR:** docs/adr/0013-a-listing-shows-published-records-only-for-everyone.md

### D3 — A record's own dataset decides, and a link is not a loophole

**Ambiguity**: a measurement may belong to a different dataset than the sample it was made on —
`CONTEXT.md` names provenance crossing dataset boundaries as a principle, not an accident. So a
published measurement can reference an unpublished sample, and a measurement listing links each row
to its sample.

**Settled**: a record appears if and only if its own dataset is published. Where a row would name or
link a record whose own dataset is not published, it shows neither the name nor the link.

**Why**: the two halves are separate decisions and both matter. Deciding by the record's own dataset
is the only rule that stays true as the graph grows, because any rule reaching through a relation
has to be re-derived for every new relation. Suppressing the name and the link is the part that is
easy to miss: without it, a listing that correctly excludes an unpublished sample from the sample
listing hands out that sample's name and address from the measurement listing instead. Membership of
a listing must never become a route to a record that is not itself published.

**Extended at review**: the rule is *no link to a record the visitor cannot read*, which is
one word wider than "not published". The case that forced the widening is the ordinary one. Dataset
visibility defaults to private and publication is independent of it (D1, FR-003), so the common
shape is a **published but private** dataset: its records belong in every listing, and the dataset
column on those rows would link to a page the same visitor is refused. The rows stay — publication
alone decides presence, and that is settled — but the dataset link is suppressed on the same test
the sample link uses. The rows themselves were never the defect, so nothing in the requirement
changes; only D3's existing link rule reaches one relation further.

**ADR:** docs/adr/0015-a-records-own-dataset-decides-and-a-row-never-links-past-it.md

### D5 — Ordering lives on the table, not the view

**Ambiguity**: sorting was not discussed while the feature was agreed, and R17 claims it.

**Settled**: a listing sorts on the columns its registration produces as sortable, and has a stable
default order. This is what a table gives, not a mechanism built here.

**Why it is not a choice**: the application shell's table view refuses a view that declares its own
ordering, and raises while importing the module that declares it. A table already has a whitelisted
ordering mechanism, and a second competing surface for the same thing is what that refusal exists to
prevent. So ordering is declared on the table class. This is recorded because it is the kind of
constraint an implementer discovers by hitting it.

**ADR:** none - records a constraint the application shell imposes rather than a choice made here; the shell refuses a view that declares its own ordering, and says so on import.

### D6 — The switching control does not carry terms across

**Ambiguity**: a reader who has narrowed a sample listing and jumps to a measurement listing might
reasonably expect their search to follow.

**Settled**: the destination opens unnarrowed.

**Why**: the terms are chosen against a different type's fields. A filter on an ice core's drill
depth means nothing on a heat-flow measurement, and a search term that matched a sample's name will
usually match no measurement at all. Carrying them across produces an empty listing that looks
broken. Carrying only the ones that happen to exist on both types produces a listing narrowed by a
rule the reader cannot see, which is worse.

**ADR:** none - the behaviour of one control, with nothing downstream inheriting it.

### D7 — Addresses and their names

**Ambiguity**: the existing listings sit under `collections/samples/<slug>/` and
`collections/measurements/<slug>/`, named `<slug>-collection`. ADR 0010 governs record addresses,
and the portal's other listings are named `project-list` and `dataset-list`.

**Settled**: listings keep an address prefix of their own, distinct from the record addresses ADR
0010 governs, and their URL names follow the `<name>-list` convention the portal's other listings
already use. A duplicate address is refused at import naming both types.

**Why**: a listing is not a record, so ADR 0010's record-address convention does not reach it, and
folding listings in beside `samples/<uuid>/` would put a slug and an identifier at the same position
in the path. The naming change is the part with an argument against it. It is churn with nothing
visible to show, and it is made anyway because a break with the repository's own convention is
treated here as a defect rather than a preference, and one reverse lookup is the whole cost.

**ADR:** docs/adr/0017-listings-are-addressed-and-named-apart-from-records.md

### D8 — What is deleted, and why it is specified rather than assumed

**Settled**: the redirect view, the unreached plugin, the orphaned template, the export machinery
and the README's account of a configuration style the registry no longer uses are all removed, as a
story of its own.

**Why a story**: "the feature owns the app" was the maintainer's answer when the feature was agreed, and an owner that leaves
its predecessor's unreachable code in place has not taken ownership, it has added a layer. Making it
a story rather than an implicit tidy means it has acceptance criteria and can be verified, and means
that if the work runs short the thing dropped is the one with no reader-visible cost.

**Export specifically**: the current page offers eight formats, generated in the request, untested.
R21 specifies export as dataset-scoped and run outside the request, and names in-request execution
as one of the faults it exists to fix. Keeping a faster wrong version alive until then would make
R21's job removing a feature people had started to rely on.

**ADR:** none - a scope decision about this feature's own deletions, spent once they landed.

### D9 — Publication is a queryset method, not a default manager

**Ambiguity**: `Dataset.objects` already excludes private rows by default. `Sample.objects` and
`Measurement.objects` could get the same treatment for `published`.

**Settled**: `published()` is a queryset method — `Sample.objects.published()`,
`Measurement.objects.published()` — not a default-manager filter.

**Why**: `Sample.objects` and `Measurement.objects` are read everywhere in the codebase today — the
API, the admin, the demo app — and FR-006 forbids this feature from changing behaviour outside the
listings it specifies. Narrowing the default manager would silently change every one of those call
sites without the audit that would take. A queryset method is opt-in at the one call site that
needs it and composes with the registry-generated filterset without a manager override fighting it.

**ADR:** docs/adr/0018-publication-is-a-queryset-method-not-a-default-manager.md

### D11 — What the review changed before any code was written

The plan was reviewed against the approved specification, the existing code and the constitution
before implementation began. Thirteen findings were raised and every one is settled below, with the
artefact that now carries it. Two were high severity, and both were verified against the resolved
package in this project's environment rather than taken on the review's word — which changed the
remedy twice.

**Applied to the design.**

- *Suppressing a sample's name did not suppress its link.* django-tables2 composes the `linkify`
  anchor around whatever a render method returns, so a placeholder string still shipped an address
  for an unpublished record. The column drops `linkify=True` and builds its own anchor only when the
  sample's dataset is published (research.md R2), and the test asserts the absence of
  the anchor, not just of the name.
- *The measurement listing kept a per-row query.* Three of its columns read through
  `sample.location`, which the planned `select_related` did not cover. The queryset now names
  `sample__location`, the redundant `prefetch_related("sample")` goes with it, and the flat-query
  proof covers the measurement listing as well as the sample listing (research.md R3).
- *A queryset method was called but never defined.* Scoping generated filter choice lists to
  published records touches three querysets, not two, because every registered type has a foreign
  key to `Dataset`. `DatasetQuerySet.published()` is now specified (data-model.md) and built before
  any story runs.
- *The switcher had no template to render into.* Deleting the app's unused table template left the
  view falling back to the shell's own, which has no seam for the control. The app keeps one page
  template of its own, `listing.html`, created before the switcher tasks (research.md R12).
- *The name index reaches four models, not two.* `name` is declared once on the shared abstract
  base, so indexing it there also indexes `Project` and `Dataset`. Both already search that column
  from their own listings, so the reach is recorded as intended under Article IX and all four
  migrations are named deliverables (data-model.md), rather than narrowed to leave two live
  listings searching an unindexed column.
- *The index check could never pass.* It introspected a multi-table-inheritance child's table, where
  an inherited column does not live. It now introspects the parent tables (quickstart.md §7).
- *The empty state set a hook the reader never sees.* The table attribute gates the block; the words
  come from two view attributes. Both are now overridden and the test asserts the rendered words
  (research.md R11).
- *Declaration validation was narrower than the requirement.* A misspelled path was refused, but a
  number or a date resolved cleanly and would have failed on the visitor's first search. Validation
  now also requires the resolved field to be a text field (research.md R4, quickstart.md §3).
  D12 records why it is a test of the field's type and not of the lookup it supports.
- *An empty navigation group would still render.* The menu library only evaluates suppression for a
  node that has children to process, so a portal with no registered types of a kind kept the
  heading. Each node gets its own check, and the test uses a registry with no such types
  (research.md R8).
- *Four stories write the same two modules.* They land in sequence rather than concurrently, and the
  shared surfaces are listed where the dependency order is stated (tasks.md).
- *A deferral could be settled now, and removes work.* Nothing outside the app references the three
  overview routes, so the views, templates and routes are deleted outright rather than deferred
  (research.md R12, tasks.md).
- *The research described existing behaviour wrongly.* The sample render method already exists and
  returns the type's verbose name; it is quoted verbatim now, so its body is replaced rather than
  duplicated (research.md R2).

**Settled inside the existing requirement.** The one remaining finding held that publishing a
dataset that is still marked private exposes its records. The requirement is explicit that
publication is independent of visibility and is the sole test for a record's presence in a listing,
and that was gated deliberately — so the rows are correct and no filter is added. The real defect
was the dataset column's link, which is now suppressed under D3's extension above.

**ADR:** none - a record of what the review changed, not a decision with a life beyond this piece of work. The four findings that were architectural are carried by ADRs 0015, 0016 and 0018.

### D13 — Where the listing's eager loading lives

`DataTableView.get_queryset()` adds `select_related("sample__dataset", "sample__location")` for a
measurement type. Not `MeasurementQuerySet.published()`, and not `with_related()`.

There were three candidates and each of the other two costs something. `with_related()` documents
itself as deliberately *not* prefetching nested relationships, and tells callers needing them to
chain their own — widening it would break that contract for every existing caller in order to serve
one page. `published()` is also called to scope the generated filter choice lists, which read none
of these columns, so putting the joins there pays for them on a query that cannot use them.

The view is the only layer that knows it is about to render three columns off the sample's location
and read the sample's dataset for the link suppression. Asking for the data where the need is known
is also what keeps the requirement testable: the flat-query assertion covers the measurement listing
specifically, and it is asserting a property of that page rather than of a queryset method used in
several places for different reasons.

**ADR:** none - folded into docs/adr/0018-publication-is-a-queryset-method-not-a-default-manager.md, under consequences.

### D16 — The empty-state message overrides the hook, not just the attribute

**Decision:** `DataTableView` overrides `get_empty_state_message()` itself, returning its
own string unconditionally, rather than only setting the `empty_state_message` class attribute the
task's own wording named.

**Why:** `MVPListViewMixin.get_empty_state_message()` — the base hook — only returns
`self.empty_state_message` when `self.show_action("create")` is true, since the shell's own copy is
written to point at a create button. `DataTableView` declares no `show_create_action` (this is a
read-only listing), so `show_action("create")` is always `False`, and setting the attribute alone
would leave the message permanently suppressed — `get_empty_state_heading()`/`message()` are also
built per-instance from `self.model_config`, which a class attribute cannot express either way.
The story's acceptance criterion requires both the heading and the message to actually render, which only
overriding the hook satisfies.

**Revisit if:** this view ever gains a create action of its own - re-check whether the show-gate
should apply once there is a button for the message to point at.

**ADR:** none - an override site inside one view, discoverable from the base hook it overrides.

### D17 — Two things a page-level query count has to control for

**Decision:** `TestQueryCount` (`tests/test_contrib/test_collections/test_views.py`) measures
`CaptureQueriesContext` around a real `client.get()` of the listing, and controls for two sources of
noise before it counts: `orbit` is disabled for the class through `settings.ORBIT`, and the page is
fetched once before either measurement. One row and a full page then both cost 9 queries.

**Why:** FR-020 and SC-006 are claims about the listing *page*, so the count has to be taken around
the request. Two things obscure it, and neither is the feature's.

The first is `orbit`. It writes a row per recorded request, and it reaches signals by monkey-patching
`Signal.send` globally and `repr()`ing every kwarg — which, under Django's
`instrumented_test_render`, reprs the render context and re-evaluates whatever queryset it still
carries. Its writes land in the same count as the page's own. Setting `RECORD_SIGNALS: False` is not
enough, because the request recorder is a separate switch; `ENABLED: False` covers both, and
`orbit.conf.get_config()` reads `settings.ORBIT` at call time, so the override takes effect without
touching the dependency.

The second is first-request warmup. The first request in a test process populates the site cache and
creates the identity records, with their savepoints — around fifteen queries that the second request
never repeats. Uncontrolled, that makes the *one-row* count the larger of the two, so the assertion
fails in the direction opposite to the defect it is looking for.

Both controlled, the test does its job: removing the `select_related` from
`DataTableView.get_queryset()` takes the sample listing from 16 queries to 92 and fails both cases.

**Revisit if:** `orbit` gains a documented test-mode switch — prefer it to disabling the app — or the
listing grows a genuinely per-page query whose count moves with something other than row volume.

**ADR:** none - measurement hygiene for one test, recorded in that test's own docstring.

### D18 — Testing a related-record filter for a relation the schema doesn't have

**Decision:** `TestPublishedChoiceLists` (`tests/test_registry/test_factories.py`) tests the
sample and dataset branches of `FilterFactory._get_smart_filters`'s new publication scoping against
a real model (`ExampleMeasurement`, with `fields=["name", "sample"]` / `["name", "dataset"]` passed
directly to `FilterFactory`), but declares a throwaway model for the measurement branch:

```python
class MeasurementReferrer(models.Model):
    measurement = models.ForeignKey(Measurement, on_delete=models.CASCADE)

    class Meta:
        app_label = "test_app"
```

**Why:** no registered type anywhere in the schema has a foreign key to `Measurement` — samples
reference datasets and locations, measurements reference samples and datasets, nothing points the
other way. The planned test's given/when/then names all three relation targets explicitly, so the branch needs
a real test rather than an inference from the other two. `tests/test_registry/conftest.py` already
carries an autouse fixture that clears every `test_app`-labelled model after each test, the same
mechanism `test_config.py`'s fuzzy-match tests use for their own throwaway models — this reuses it
rather than inventing a second convention.

The sample/dataset cases deliberately do **not** use `MeasurementFilterMixin`'s own `sample`/
`dataset` declared filters (visible on `ExampleMeasurement`'s generated filterset when those field
names are left out of the explicit `fields` list): those are set dynamically in the mixin's own
`__init__` and are unrelated to `_get_smart_filters`, which that test is scoped to. Passing `fields=
["name", "sample"]` / `["name", "dataset"]` explicitly is what makes `_get_smart_filters` generate
its own override for that name, shadowing the mixin's version — the same pattern
`TestFilterFactoryMeasurementBranch` (pre-existing, same file) already relies on for `"dataset"`.

**Revisit if:** a future feature gives some type a real foreign key to `Measurement` — the
throwaway model can then be replaced with that registration, the way `TestPublishedChoiceLists`'s
sample/dataset cases already use `ExampleMeasurement` directly.

**ADR:** none - test construction, local to the test that carries it.

### D19 — Pinning `table.order_by` directly, not just page disjointness

**Decision:** `TestOrdering.test_unsorted_order_is_stable_and_repeatable_across_pages`
forces every created row to one `added` timestamp (rather than staggering them, as `TestPaging`
does) and asserts both that two pages of the same listing never repeat or skip a row, *and* that
`response.context["table"].order_by` contains `id`.

**Why:** the page-disjointness half of this test passed before the table's tie-break existed. Postgres returns tied
rows from repeated, unmodified queries in the same session consistently in practice, so the forced
tie did not reproduce a visible repeat-or-skip in this environment even with no tie-break declared —
confirmed by running it against the tree before the tie-break. A test that already passes proves nothing was
just built, so `TestOrdering` also pins the actual mechanism directly: before the tie-break,
`table.order_by` was `None` (`self.data.ordering` inspects `queryset.query.order_by`, which stays
empty for a queryset that only ever inherits ordering from `Model.Meta.ordering` — the table library
never sees it, and applies no explicit order of its own at all). After it, `Meta.order_by =
("added", "id")` (`SampleTable`) means `id` reliably survives `order_by`'s column-membership check,
because `id` is declared on `BaseTable` and inherited by every generated table regardless of which
fields a type registers, while `"added"` itself is filtered out for any type that does not list it.

**Revisit if:** `django-tables2`'s `TableData.ordering` starts consulting `Model.Meta.ordering`
directly — the `order_by is None` case would then need re-checking, since a currently-`None`
`table.order_by` would report the model's own (still non-unique) order instead.

**ADR:** none - test construction, local to the test that carries it.

### D22 — The switcher's markup landed in the commit that created the listing template, not its own

**Decision:** the switcher's rendering, its count-gate (`{% if %}` only past one combined entry) and
its two translated group headings all went into `listing.html` in the commit that created it, not held back for a
separate commit of their own.

**Why:** that task creates one file, and its own acceptance criterion already names the switcher's
placement ("so the switcher renders under the heading") as part of what makes it done. A Django
`{% block %}` cannot be committed half-written across two commits when the second half is the body
of an `{% if %}` the first half opens — there is no intermediate state of that template that parses
without also deciding the gate and the headings. The task that gave the switcher its data (the same commit boundary as always) is what
made the block's data real; the template's structure was already complete before that landed, verified by
running the pre-existing (non-switcher) view tests against it while `sample_listings`/
`measurement_listings` were still absent from context (they render as an empty, ungated switcher via
`{% with sample_count=sample_listings|length ... %}`, never raising).

**Revisit if:** a future story needs to add a second gate to the same block independent of the template's
placement — at that point the file has enough independent history that a further change is its own
commit again, this one just could not be split at the seam the task list drew.

**ADR:** none - a commit-boundary note, spent on the commit it describes.

### D23 — The eight test files flagged across the feature diff were appended to, never edited

**Decision:** the check that flags changes to tests which existed before this branch reports
eight files at the end of the build — `tests/test_core/test_abstract.py`, four under
`tests/test_core/test_dataset/`, `tests/test_core/test_measurement/test_managers.py`,
`tests/test_registry/test_config.py` and `tests/test_registry/test_factories.py`. All eight are
approved.

**Why:** the flag is raised per file, and every one of these files gained lines and lost none. The
whole feature diff deletes zero lines anywhere under `tests/`, checked directly rather than read
off the report: `git diff 8c9290f..HEAD -- 'tests/**'` has no removed line at all. What the eight
have in common is that this feature adds a `Test*` class to an existing module, which is what the
testing structure standard asks for — a cross-cutting test belongs in the module of its subject,
not in a new file named after the concern.

**What would not be approvable:** a changed assertion, a narrowed parametrisation, a deleted case.
None of those appear, at the end of the build or after the review round. Re-run the check against the merge
base rather than trusting this entry if the branch is rebased.

**ADR:** none - a triage record for one build's check output, spent when the branch merges.

### D24 — The review found a publication leak in the filter dropdowns, and the fix belongs to the view

**Found:** every listing's related-record filters offered the names of unpublished records to
anonymous readers. `SampleFilterMixin.__init__` assigns its `dataset` choice list from
`Dataset.all_objects.all()`, and `MeasurementFilterMixin.__init__` assigns `dataset` from
`Dataset.objects.all()` and `sample` from `Sample.objects.all()` - none of which applies
publication. Those assignments run at instantiation, after the class-level scoping the factory added, so
they overwrote it. Four of the demo's eight registered types were affected. This is FR-030 and
SC-002 stated plainly, and the leak was live.

**A second hole, wider than the one reported:** `CustomSample` supplies its own `filterset_class`,
which is a documented tier of the configuration API, and a registration may also override
`get_filterset_class()` outright. In either case the factory never runs, so a fix inside the
factory reaches neither. Scoping the generated filters at build time is not enough on its own.

**Settled:** `PublishedChoicesMixin` (`fairdm/registry/factories.py`) narrows every filter whose
own queryset is over `Sample`, `Measurement` or `Dataset`, and `DataTableView.get_filterset_class`
applies it to whatever it is handed. That is the one place every listing's filter set passes
through, whichever tier produced it.

**Why it reads each filter's queryset rather than the model field:** the same pass then covers a
many-to-many field or a reverse relation that django-filter generated a choice list for itself,
which the review's second finding raised as a gap that would open the moment a portal registered
such a relation. Reading the queryset also leaves alone a relation publication says nothing about:
the measurement mixin's `polymorphic_ctype` filter is already scoped to the registered types and
comes through untouched, which is asserted.

**Why the view and not the two core mixins:** those mixins are inherited by pages outside this
feature, and FR-006 forbids changing behaviour outside the listings specified here.

**Proof:** five tests in `TestFilterChoicesOnTheRenderedPage` measure the filter set on the
rendered page, not the generated class - the existing class-level test never runs the `__init__`
that caused this, and passed throughout. Removing the fix turns four of the five red. The fifth is
the negative control.

**ADR:** none - the rule it enforces is already ADR 0015, which gained a paragraph saying the
choice lists are covered by it and that the scoping belongs where the listing resolves its filter
set.

### D25 — A test comment that excused the defect, and what it cost

**Decision:** `tests/test_contrib/test_collections/test_tables.py` carried a comment reading "a
filter widget elsewhere on the page legitimately lists every sample by name, published or not
(FR-030's scoping is a later story)". It is corrected, and it points at the tests that now cover
the filters.

**Why this is worth a decision rather than a silent edit:** the comment is a written statement that
FR-030 belonged to a later story. FR-030 is in this feature's own specification and says the
opposite. Between them, the comment and the test check's own report made the leak in D24 look
settled: the check reported no weakened test, the suite was green, and the one place the
behaviour was described in writing said it was out of scope. Nothing was going to fail. Only
reading the requirement against the code found it.

**Not a concern for that check.** Both of the test modules revised at the review round -
`test_tables.py` and `test_apps.py`, whose stand-in menu moved with the menu check - are files
this branch created. No test that existed before the branch was changed or removed by this feature,
which is what D23 records.

**ADR:** none - a note about one comment in this feature's own tests, spent when the branch merges.

### D26 — The feedback round before merging, and the two calls inside it that were not obvious

**Decision:** The maintainer opened the pages himself before merging and sent five pieces of
feedback on the listing tables. They landed as five commits, one each, and they are a feedback
round rather than a seventh user story: no issue, no spec change, and every one of them corrects
something this feature's own tasks already delivered.

- **Column classes** — a column's CSS class was the field's own name, unnamespaced. A model field called
  `status`, `badge` or `link` therefore emitted a class the DaisyUI stylesheet already owns, and the
  header rendered as that component. The class is now `col-<name>`; the field-type class is
  untouched.
- **Empty headers** — `verbose_name=False` on the three headerless columns printed the literal word "False".
  `BoundColumn.verbose_name` tests `is not None`, so `False` passes straight through.
  `verbose_name=""` is the idiom that renders empty.
- **Sample column order** — sample listings lead with the dataset and location icons, via `SampleTable.Meta.sequence`.
  `MeasurementTable` is deliberately not reordered.
- **The switcher's place** — the switcher sits inline with the page title as a small button labelled "Switch".
- **Header tooltips** — a column header carries its field's `help_text` as a `title` attribute.

**The location column was not the defect it looked like.** The report was that a sample without a
location still showed a linked icon. Reproducing it first showed django-tables2 never calls a
column's render method at all when the accessor resolves to `None` — it substitutes the column's
`default`, which was the table-wide `—`. So the cell was already unlinked, and the actual defect
was the placeholder. `default=""` fixes that. Two consequences follow rather than being separate
choices: `linkify=True` had to come off, because `render_location` now returns its own anchor and
would otherwise be double-wrapped; and `render_location` takes `value` instead of `record`, because
the two subclasses reach the location through different accessors (`location` and `sample.location`)
and `value` is the resolved object either way.

**`better_row_classes` is now `configure_column_attrs`.** The method sets the header tooltip as well
as the row classes once the header tooltips land, and the old name no longer described it.

**ADR:** none - five corrections to this feature's own surface, each with its own test, spent when
the branch merges. The one general rule among them - a falsey column header should be omitted rather
than printed - belongs to the shared template's own package and is filed there as django-mvp#319.

### D27 — Table views page at 100 rows, and the default belongs on the base class

**Decision:** `FairDMTableView` declares `paginate_by = 100`, and `DataTableView` no longer declares
a page size of its own.

**Why the base class and not the listing.** `FairDMTableView` declared no `paginate_by` at all, so
it resolved to `None` from Django's `MultipleObjectMixin` — and `MVPTableViewMixin` reads an unset
`paginate_by` as "do not paginate", not as "use a sensible default". Every table view in the
framework was therefore unpaginated unless it named a size itself, and the only reason a listing
paged today was `DataTableView.paginate_by = 20`. Raising that 20 to 100 would have satisfied the
request and left the hole open for the next table view. Setting the base default closes both.

**Why not `Table.Meta.per_page`.** It exists and would be the obvious place, but it is unreachable
in this stack. `MVPTableViewMixin.get_table_pagination` switches pagination off entirely when
`paginate_by` is unset, and passes `paginate_by` explicitly when it is set, which beats the `Meta`
fallback either way. That mixin documents `paginate_by` as the single control, for the same reason
it refuses a view-level `order_by`.

**Why this was implemented directly rather than as a separate story.** One attribute on one class, one
removal, and three tests. The overhead of a separate story exceeds the work.

**Two existing paging tests moved with it.** Both built a second page out of 25 rows, which only
produced one at a page size of 20. They now take their row count from the view's configured page
size, so the assertion they were written to make — every page is reachable, and no row repeats or is
skipped across a page boundary — still holds at whatever size is set. Neither assertion was
weakened; the gate was re-proved by removing `paginate_by` and watching the new test go red against
a table with no paginator at all.

**ADR:** none - a default value, not an architecture. The constraint behind it (that `paginate_by`
is the only page-size control a table view has, and that leaving it unset means no pagination) is
recorded in `FairDMTableView`'s own `Config` docstring, which is where a developer setting a page
size will meet it.

## A record's Samples tab

From 023. Questions settled while writing the specification, with the reasoning behind each. The
maintainer's own rulings are recorded under *Clarifications* below.

### Clarifications (023)

Questions put to the maintainer and their answers, as recorded in the old specification. They bear on the Samples tabs here and on the Measurements tabs in FS-014. FR numbers in them refer to the old 023 specification linked above.

#### Session 2026-10-01

Settled by the maintainer in conversation and recorded on #403.

- Q: How are samples and measurements shown? → A: With the tables generated for each registered
  type, the same ones the portal-wide listings use.
- Q: What does a list show to a viewer who may not see everything in it? → A: Only what that viewer
  may see.

#### Session 2026-11-03

Settled by the maintainer in conversation.

- Q: Which pages carry Samples and Measurements tabs? → A: A dataset, a project, a person and an
  organization.
- Q: Which records does each of them list? → A: The ones associated with that record: those that
  belong to a dataset, those in a project's datasets, and those a person or an organization is
  credited on.

- Q: What does a viewer who may not see a public, unpublished dataset's records find? → A: No
  access means no access. The dataset's Samples and Measurements tabs are not offered to them and
  their addresses answer "not found", and its overview shows them no sample or measurement counts
  and no chart drawn from its records. This replaces specification 018's rule that a visitor sees
  those counts and charts.

#### Session 2026-11-03, settled while writing

Settled while writing the specification. The reasoning for each is in `decisions.md`.

- Q: What counts as a person's samples and measurements? → A: The records they are credited on
  directly, and every record in a dataset or project they are credited on. Credit flows down from a
  project to its datasets and from a dataset to its records, as access already does.
- Q: What counts as an organization's? → A: The same as a person's, and also every record in the
  projects it owns.
- Q: Does credit flow anywhere else? → A: No. Being credited on a sample does not bring in the
  measurements others made of it. An organization does not get the records its members are
  credited on.
- Q: On a person's or an organization's page, which records are shown to whom? → A: A person
  viewing their own page sees every record of theirs they may see, unpublished and private ones
  included. Everyone else, and every viewer of an organization's page, sees released records only:
  those whose own dataset is public, published and not in a private project. This is the rule
  FS-010 (old 032) sets for lists of one person's records, and the filters follow it.
- Q: On a dataset's or a project's page? → A: What the viewer may see. The dataset's team sees its
  unpublished records, and a visitor sees published ones.
- Q: Which records count as a dataset's? → A: The ones that belong to it. A measurement that
  belongs to the dataset is listed even when its sample belongs to another dataset. That sample is
  not listed among this dataset's samples.
- Q: Which records count as a project's? → A: The ones that belong to the project's datasets, by the
  same rule.
- Q: A page holds several sample types. How does one tab show them? → A: One type's table at a
  time, with a way to move between the types present. Types with no records there are not offered.
- Q: On a page whose records come from several datasets, how does a reader tell them apart? → A:
  Each row names the dataset it belongs to.
- Q: Is a tab shown when its list is empty? → A: Yes. A page carries the same tabs whatever they
  hold, and an empty one says so.
- Q: Where a dataset's or a project's overview counts its samples and measurements, does the count
  lead anywhere? → A: Yes, to the matching tab.

#### Session 2026-11-04

Settled by the maintainer in conversation and recorded on #644.

- Q: Does a sample get a list of its measurements? → A: Yes, a Measurements tab on the sample. It
  is a separate plugin from the Measurements tab of a dataset, a project and a contributor, and
  shares that tab's code.
- Q: Which measurements does it list? → A: Every measurement made on the sample that the viewer may
  see, whichever dataset it belongs to. Each is listed or left out by its own dataset.
- Q: How are several measurement types shown? → A: Each type in its own table, all on one page, one
  after another, so that results from different methods are read together. Each table pages on its
  own. There is no search and no filter.
- Q: Is the project's Export tab kept? → A: No. A dataset is the unit of distribution, and the tab
  is removed with nothing in its place.

### The scope

The specification covers the Samples and Measurements tabs on a dataset, a project, a person and an
organization. An earlier draft also merged the duplicate Projects and Datasets tabs, removed the
project's Export tab, and added a sample's Measurements tab and an organization's Members tab. Those
are independent of these tabs and move to their own issue, so this feature is not held up by them.

An earlier draft also left these tabs off a project, a person and an organization. No reason was
recorded for leaving them off a person or an organization, and a project's records were said to be
reached through its datasets. The maintainer has since asked for all four pages, and nothing
technical stands in the way: a contributor's credits on samples and measurements can already be
looked up, and the Map tab already reaches a contributor's samples through their datasets.

### Credit flows down, and nowhere else

A credit on a project or a dataset counts for every record beneath it. This is how access already
works (`with_level` on every record's queryset), so a person's tab lists the same tree of records
that their credits give them rights over. Someone credited on a large dataset therefore lists all
of it, which is what being credited on the dataset means.

Credit does not flow sideways or upward:

- Credit on a sample does not bring in the measurements others made of it. Those measurements
  belong to their own datasets and teams.
- An organization does not collect the records its members are credited on. A member's work is
  credited to the member, and an organization is credited only where it is named.

An organization also lists the records in the projects it owns, because its Datasets tab already
lists the datasets in those projects (FS-005).

### Whose records a contributor's page shows, to whom

FS-010 (old 032) rules that a list of one person's records shows that person their private
records and their public ones, and everyone else the public ones only, and that its filters offer
the same. The tabs follow it. A person on their own page sees every record of theirs they may see,
unpublished and private included. Every other viewer sees released records: those whose own
dataset is public, published and not in a private project.

An organization has no one who views its page as itself, so its tabs show released records to
everyone, a member of a dataset's team included. That team member reaches the private records from
the dataset or the project.

### What the viewer may see on a dataset or a project

A dataset's and a project's pages are where private work is reached from, so their tabs list what
the viewer may see. A visitor sees records in public, published datasets. The team sees the rest.

A project with hidden records and a project with none give a visitor the same empty state, so the
page does not reveal that private datasets exist.

### What belongs to a dataset

A measurement may belong to a different dataset than its sample. A dataset's tabs list what belongs
to the dataset, because that is what the dataset distributes and what its team is responsible for.
A measurement that belongs to it is listed even when the sample is someone else's. The other team's
sample is not listed among this dataset's samples. Where the viewer may not open that sample, the
measurement's row does not name it, following FR-023 of specification 018. The same rule applies to
a project's records and a contributor's.

### One type at a time

Types have different columns, so they cannot share a table. One table at a time, with the chosen
type in the address, keeps each table able to page, sort and filter on its own, and lets a reader
link to it. Only types present on the page are offered. A portal may register dozens of types, and
a dataset usually holds one or two.

### Each row names its dataset where rows come from several

On a project or a contributor, a sample's name alone does not say whose it is. The dataset is what
a reader cites, so each row names and links it. A dataset's own tabs leave it out, as every row
there belongs to the same dataset.

### Overview counts lead to the tabs

A dataset's and a project's overviews count their samples and measurements. With the tabs in
place, each count leads to the matching tab and the two agree for the same viewer.

### Empty tabs stay

A tab is present whatever it holds. A dataset's team needs to see where its samples will appear
before any exist, addresses stay stable, and whether a tab is shown never depends on a count worked
out per viewer on every page load.

### Filter choices on a team member's table

The portal-wide listings only ever show published records, so their filters draw choices from
published records alone. A team member on a dataset or project tab sees unpublished records too,
and the filter choices must follow the records they may see rather than all records or published
ones only. FR-007 states the requirement and the plan decides the mechanism.

### Records of a type that is no longer registered

A page can hold records whose type a portal has since stopped registering. Leaving them out would
hide data the viewer is entitled to see, and failing would break the tab. They are listed with the
fields every sample or measurement has.

### Tab order

The two tabs follow any Projects or Datasets tab already on the page, in the order of the data
model. Sibling features add other tabs to the same pages (Contributors, Map, Statistics). This
specification assumes those come after and does not set their positions.

### A sketch comes first

The type tables already exist on the portal-wide listings. Two pieces of layout are new: the way of
moving between types inside a tab, and the dataset column on rows drawn from several datasets. Both
are judgements about how a page reads, so the tabs are sketched on the four pages and shown before
the build is planned.

### D1. The sketch's code is rebuilt, its screens kept

The approved sketch fixed the templates, the markup and the copy. Everything behind them is rebuilt
test-first, and every item the sketch listed as faked is a task in the task list.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D2. No access means no access

The maintainer's ruling, 2026-11-03: a viewer who may not see a public, unpublished dataset's
records is not offered its Samples and Measurements tabs, their addresses answer "not found", and
the dataset's overview shows them no sample or measurement counts and nothing drawn from its
records. Both overviews count only what the viewer may see, so the figures and the tabs always
agree. This replaces specification 018's rule that a visitor sees those counts and charts, and the
not-published state the sketch drew.

**ADR:** none — recorded in spec.md's clarifications and assumptions, which supersede 018 here.

### D3. A type's address carries its tab's URL name

The tab strip marks a tab when the page's URL name is the tab's. A type's address
(`…/samples/<slug>/`) is mounted under the tab's own name, reversed with a `type` argument, so the
existing menu marks the Samples tab there with no code of its own.

**ADR:** none — local to this feature.

### D4. A contributor's associated records live on the contributor model

The rule for which records a contributor's tabs list is `Contributor.get_associated_records`, with
`Organization` adding the projects it owns, beside the existing `get_public_*` methods, so a
portal's contributor subclass extends it in one place.

**ADR:** none — follows the existing pattern of `get_public_datasets`.

### D6. A contributor's page keeps the dataset filter at the public scope

On someone else's person page and on an organization page the dataset filter offers the portal's
public datasets, the scope D5 names, not only the datasets the page's rows point to. A public
dataset that is not yet published is among them, because its own page opens for anyone. Its records
are never offered: the sample filter at the same scope offers released samples only, and the rows,
totals and types follow the viewer rule.

**Why:** the record filters are autocomplete fields whose choices come from the record search, which
this feature does not change (D5).

**Revisit if:** the record search gains a way to restrict its choices to the datasets of a list.

**ADR:** none — follows decision D5, local to this feature.

### D5. A tab's filters are the listings' filters, with their record searches set by the page

The filter set is scoped as on the portal-wide listings. The tab removes the dataset filter on a
dataset's own page and sets the dataset and sample searches to what fits who the list is for: the
records the viewer may see on a dataset or a project, a person's own records on their own page, and
public records on any other contributor's page. Narrowing every filter to the page's own rows was
dropped: the dataset and sample filters are searches with no fixed list to narrow.

**ADR:** none — local to this feature.

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### The sample record

- **The status vocabulary is FairDM's own, published and loaded by a command** (D-002: "the remote fetch goes"; the research's R3, "The replacement is a `VocabularyBuilder` in `fairdm/core/vocabularies.py`" and "What a `ConceptField` stores"). `Sample.status` is a `ConceptField` from django-controlled-vocabularies over `https://w3id.org/fairdm/vocabularies/sample-status` (`SAMPLE_STATUS` in `fairdm/core/vocabularies.py`), defaulting to its `unknown` concept (`SAMPLE_STATUS_UNKNOWN`), and stores the concept's address. The vocabulary is fetched by `sync_vocabularies`, never while Django loads apps or when a sample is saved, and a sample cannot be saved until it is loaded (FS-007). The page reads the terms available, in use, stored, destroyed and unknown (`status_meanings` on the sample's `Overview` plugin). Why: #609, recorded in FS-007.
- **The sample's own editing pages are gone, and the shared ones decide who may use them** (D-015: "the surfaces are closed here", FR-033a and FR-033b; the routed-out table's first row, "The permission gate on every sample management plugin returns `True` unconditionally (`fairdm/core/sample/plugins.py:19`)"). `fairdm/core/sample/plugins.py` registers only the overview, the redirect from its old `overview/` address and the citation file. A sample is edited and deleted through the six pages every record shares (`fairdm/core/editing.py`, FS-009), which require `sample.change_sample` or `sample.delete_sample` read through record-level rules. Those rules come from contribution levels on the sample, its dataset or the dataset's project, not from object-permission grants, so "granting a right on a specimen" (FR-033b) describes a path the access model no longer has (FS-008). Why: #410 for the shared pages; the record contributors and access work (FS-008) for the levels.
- **The pages D-001 left to a later specification exist** (D-001: "The portal pages that create, list and edit samples do not exist yet"). A sample has its page (FS-013, from 018), its editing and delete pages (FS-009), a listing per type (from 015) and the Samples tabs of a dataset, a project and a contributor (from 023). A dataset's page and its Samples tab add a sample (US-10), and samples also reach a portal through the administration interface, an import (FS-018) or the API (FS-020). The demo application D-001 cites as `fairdm_demo` is now `demo/` (`demo/forms.py` `RockSampleForm`, `demo/filters.py` `RockSampleFilter`).
- **The sample type filter still offers only two applications' types** (routed-out table: "The polymorphic type filter's choices are hardcoded to `app_label__in=["fairdm_core", "fairdm_demo"]`"). `SampleFilter.__init__` (`fairdm/core/sample/filters.py`) limits `polymorphic_ctype` to the content types of `fairdm_core` and `demo`, so a portal's own sample types are not among its choices. No later decision records it.
- **A sample's location is three fields on the sample itself** (015 research R3: "`SampleQuerySet.with_related()` selects `dataset`, `dataset__project`, `location`", "a `ForeignKey` at `fairdm/core/sample/models.py:111`"; D11 and D13 on `sample__location`). `Sample.location` is a `PointField`, with `location_elevation` and `location_uncertainty` beside it, and `with_related()` selects `dataset` and `dataset__project` and prefetches the contributors and their roles. Descriptions, dates and identifiers are prefetched by `with_metadata()` and keywords by `with_keywords()`, so one call no longer loads everything FR-044 of the old 005 specification names. Why: #501 for the location (FS-017).

### A sample's page

- **The editing pages are the six shared ones, reached from the panels** (D22: "The Edit, Descriptions, Keywords and Key Dates pages stay registered as plugins of their own … while the Manage menu in the sample's header links to them"). As recorded in FS-009: there is no Manage menu, and each part is edited from the panel that shows it. Why: #410, then #685.
- **Who may see a sample is read through contribution levels** (D17: "`published()` and `visible_to()` live in `RecordVisibilityMixin`"). They do, in `fairdm/core/managers.py`, and `visible_to(user)` now also admits a level held on the sample, its dataset or the dataset's project, and leaves out records under a private project (`released_to_everyone()`). `outside_private_projects()` sits beside `published()`. Why: #629 ("Hide every dataset and record inside a private project") and the access work in FS-008.

### Listing a sample type's records

- **A listing also leaves out records under a private project** (D1, D9 and R1: a listing calls `published()`). `DataTableView.get_queryset()` chains `published().outside_private_projects().with_related()`, and its type counts read the same. It does not read the dataset's own visibility, so a published dataset marked private still has its samples listed (D3's extension and R14, as written), while the sample's own page answers a visitor "not found" for it, because the page asks for a public and published dataset. Why: #629.
- **The type switcher is a row of tabs, one for every registered type** (FR-042 to FR-047 of the old 015 specification, R9, D6, D22 and the switcher bullet of D26: "a small button labelled 'Switch'"). `get_listing_entries()` gives one entry per registered type of the kind, each with its number of published records, most first and then by name, and a type with none is offered with a count of 0. `<c-list.type-tabs>` draws them as tabs above the table and marks the current one, and choosing one swaps the page's `main` in place. There is no `sample_listings`/`measurement_listings` pair. Why: #843, recorded in the changelog ("A row of tabs, one for each type, replaces the type menu above a listing").
- **A listing offers an Export menu** (Clarification Q9: "They are removed"; D8, "Export specifically"; FR-052 of the old 015 specification). `DataTableView` mixes in `RecordExportMixin`, so every listing and every Samples tab offers CSV, Excel, OpenDocument, TSV and JSON of the records it shows, run in the request (FS-018). Why: #699 (records export).
- **The listing's page and eager loading moved with the table package and the location fields** (R12: "`templates/collections/listing.html` — the page template `DataTableView` renders, extending the shell's `table_view.html`"; R3 and D13: `select_related("sample__dataset", "sample__location")`). `listing.html` extends `table_view_fill.html` from django-mvp-tables and puts the type tabs in place of the title bar and the export menu in the toolbar. A measurement listing selects `sample__dataset__project` and adds `with_effective_location(user)`. Why: #843, and #501 for the location.
- **The dataset column is pinned, and the sample listing's location icon is gone** (D26: "sample listings lead with the dataset and location icons, via `SampleTable.Meta.sequence`", and its paragraph on `render_location`). `SampleTable.Meta.sequence` is `("dataset", "name", "...")` with `row_headers = "dataset"`; a sample's location is shown as latitude and longitude columns to five decimal places, not sortable, and there is no `render_location`. Why: #501 and #843.
- **A measurement's sample cell reads "Unpublished" where it may not be opened** (R2: "a `gettext_lazy` placeholder string when the sample's dataset is unpublished"). `MeasurementTable.render_sample` links the sample when its dataset is published and no private project hides it, and otherwise returns "Unpublished"; on a record's tab it decides by `sample_open` alone (FS-014).
- **A dataset filter is a picker** (D24: "`SampleFilterMixin.__init__` assigns its `dataset` choice list from `Dataset.all_objects.all()`"). The sample filter's dataset is a `RecordMultipleFilter` whose choices come from its picker at its scope (FS-010), and `PublishedChoicesMixin` narrows only filters that list their own choices. Why: #542.

- **django-orbit is no longer installed** (D17: "`orbit` is disabled for the class through `settings.ORBIT`"). It was removed with FairDM's other unused runtime dependencies in 60fe05f55, so `TestQueryCount` controls for the first request's warm-up only.

### A record's Samples tab

- **Every registered type is offered, with its count, even when the page holds none** (Clarification 2026-11-03: "Types with no records there are not offered"; "One type at a time": "Only types present on the page are offered"). `all_types()` in `fairdm/contrib/collections/plugins.py` offers every registered type of the kind, the most numerous first, a type with no records here with a count of 0, and the records of types no longer registered last. An address naming a registered type the page holds none of answers 200 with "No <type> here yet"; one naming a type that is not registered answers 404. The empty texts that name the page's record (`record_lists/records.html`) are shown only when no type of the kind is registered. Why: #843, recorded in the changelog and the user documentation.
- **The switcher is the listings' row of type tabs** (R8, "The type switcher": `c-mvp.dropdown` with a `button` slot; D3). A tab draws `<c-list.type-tabs>` from `type_entries`, as the listings do. D3 holds: a type's address is mounted under the tab's own URL name, so the tab strip marks the tab there. R5's `MenuItem` subclass in `fairdm/contrib/plugins/menus.py` was not built; that module holds `PluginMenuRenderer`. Why: #843.
- **The filters are scoped by who the list is for, not narrowed to the page's rows** (R3: "a sibling mixin built the same way … narrowed to the records that the tab's visible rows point at"). As D5 and D6 record, `RecordsTab.scope_filters` sets each record filter's scope (`view` on a dataset or a project, `owner` on a person's own page, `public` otherwise) and removes the dataset filter on a dataset's own tab.
- **Rows on a project's or contributor's tab carry the listings' dataset icon** (FR-015 of the old 023 specification; "Each row names its dataset where rows come from several"; R4's `dataset_open`). The tab uses the type's own table, whose dataset column is an icon linked when the dataset is not private, so a team member of a private dataset sees it unlinked and the name is not shown. `DatasetColumn`, which names the dataset and links it by `dataset_open`, is used only by a sample's Measurements tab (FS-014); the tab still computes `dataset_open` on every row. Why: #843, recorded in the changelog ("A record's Samples and Measurements tabs show the same table as the portal's listing of that type"). The maintainer decided on 2026-12-16 that the unlabelled icon link to the dataset on these rows is the intended form, so the clarification "Each row names its dataset where rows come from several" and FR-015 no longer hold.
- **A Contributors tab comes before the Samples tab** ("Tab order": "This specification assumes those come after"). `ContributionList` is registered at `order=150`, before Samples (300) and Measurements (400). No decision records the order.
- **A dataset's Samples tab offers Import to a person who may import** (not in the old specification). `RecordsTab.import_context` adds the Import button for a person holding `dataset.import_data`, leading to the shown type's import page (FS-018). Why: the records import work, then #843.
- **A tab pages at 50 rows and a listing at 100** (D27: "`FairDMTableView` declares `paginate_by = 100`"). `RecordsTab` declares `paginate_by = 50`; the portal-wide listings keep 100.
