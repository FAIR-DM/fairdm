# FS-012 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/004-core-datasets/decisions.md (the opening, D-001, D-004, D-006, D-007, D-013, D-014, D-016, D-017, D-018, D-019 and the routed-out findings; the opening and D-019 are also FS-007's and D-006 FS-008's; D-003, D-005, D-008, D-009, D-011, D-012, D-015, D-020 and D-021 are FS-007's, D-010 FS-008's and D-002 FS-019's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/004-core-datasets/spec.md (Clarifications, the questions on scope, a private default and the licence)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/014-dataset-crud-views/decisions.md (the opening, D1, D2, D3, D6, D9, D10, D11, D12 and D13; D2, D10 and D13 are also FS-009's, D3 FS-011's and D9 FS-010's; D4, D5, D7 and D8 are FS-009's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/014-dataset-crud-views/spec.md (Clarifications, every question)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/decisions.md (the opening, D11, D12 and D13; the opening is also FS-009's, and the other sections are FS-009's and FS-011 to FS-015's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/spec.md (Clarifications, the questions on the dataset's page; the two on the header's people and the schema.org description are also FS-009's)

Each section below keeps its own R-numbers and D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 004 (the dataset record), 014 (managing a dataset through the portal) and 018 (the record overview pages). A section of 004 that is not in this file is in FS-007 (what every record carries), FS-008 (credit and access) or FS-019 (metadata leaving the portal); a section of 014 that is not here is in FS-009 (a record's pages); 018's other sections are in FS-009 and FS-011 to FS-015. 003 and 013 are the project's specifications (now FS-007, FS-009 and FS-011), and 015, in 004's sections, is an image field specification that was later withdrawn (the image field is FS-007's).

## The dataset record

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

### Clarifications (004, session 2026-08-18)

The original text was written on 2026-01-15, before most of the dataset app existed, and it
described five layers at once. Each disagreement with the code was settled and recorded in
`decisions.md`; the questions and answers below are the ones that shaped this document.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 004 files linked above.

- Q: Does this specification own the dataset list, create, edit and delete pages, their forms and the
  filter set behind the list? → A: No. It owns the domain record, its related records, its
  vocabularies, the administrative interface and the creation record. The portal pages belong to
  014, whose sections are below (D-001).

### D-001 — Scope: this specification covers the dataset record, not the portal views

**Settled by the maintainer, 2026-08-18.**

The original text owned the `Dataset` model, its related records, its querysets, its forms, its
filters, its admin, its permissions and a list of testing requirements. The portal surface was later
specified properly by 014 (below), which is narrower and describes what shipped.

The line is the same one drawn for projects in 003 (now FS-007 and FS-011):

**In scope** — the `Dataset` model and its fields, the related description, date, identifier,
literature-relation and contribution records, their controlled vocabularies, the visibility default,
the administrative interface, and the record of who created and last changed a dataset.

**Out of scope, owned by 014** — the list, create, update and delete pages, the forms behind them,
the list search box, the filter set attached to the list, and the view-level permission checks.

**Out of scope, owned by 015** — the image field's aspect ratio, dimensions and thumbnails. The old
FR-014 and an entire research note in this directory were written before that specification existed.
(015 was later removed as a formal spec; the field itself remains implemented and unchanged — see
`fairdm/core/abstract.py` and `fairdm/core/image_utils.py`.)

**Out of scope, owned by neither** — the detail page, and `DatasetFilter` itself. 014 attaches the
filter and explicitly disclaims its internals. Both are routed out rather than absorbed here.

### D-013 — Datasets are ordered most-recently-modified first

**Self-resolved.**

`Meta.ordering = ["modified"]` (`models.py:615`) is ascending, so an unordered listing puts the
least-recently-touched dataset first. No test asserts the ordering at all.

Settled against the code. Nothing wants the stalest record first, `Project` was corrected to
`-modified` in 003, and two core models disagreeing on the direction of their default ordering is the
kind of difference that gets discovered from a list page that looks wrong.

### D-014 — The testing requirements leave the specification

**Self-resolved.**

The old FR-046 to FR-052 required unit tests per component, factory-boy factories, and a
`tests/unit/` and `tests/integration/` layout that the repository does not use.

Dropped as requirements. Test-first is the constitution's Article and applies to every feature
without being restated; the directory layout it names was superseded by the repository's own
mirror-the-source-tree standard, so keeping it would specify a violation. What the old requirements
were reaching for survives as SC-009, which is about the tests being real rather than about there
being some.

That distinction is the whole finding of this rewrite. There are 196 tests over the dataset app, 28
skipped and roughly 25 more that pass for a reason other than the behaviour they name — a `bbox`
test whose assertion is true of every possible return value, a `visibility` default test that accepts
either value, a contributor test whose body is `if dataset:` on a form submission that fails. A
requirement to have unit tests was met in full and proved nothing.

### D-016 — The literature relations stay, and acquire their first real test

**Self-resolved.**

`DatasetLiteratureRelation` is built, with the external schema's relationship types, a uniqueness
constraint and an index (`models.py:61-98`). All eleven of its tests are skipped behind four
class-level marks reading "Literature app not yet complete", and they reference a
`LiteratureItemFactory` that does not exist anywhere in the repository — so removing the skips would
raise `NameError` rather than run them.

The literature package is a live dependency and its `LiteratureItem` model exists, so the stated
reason for the skips no longer holds. The requirement is kept and the missing factory is part of the
work.

### D-017 — The directory is rewritten, not just its specification

**Self-resolved, following the finding that closed 003.**

The directory carries thirteen artefacts from January besides `spec.md`: `data-model.md`, `plan.md`,
`tasks.md`, `quickstart.md`, six contract documents, two demo-preparation notes, five research notes,
a requirements checklist, an `IMPLEMENTATION_COMPLETE.md` and a `PR_DESCRIPTION.md`.

Rewriting `spec.md` and leaving those in place was the highest-severity finding when the projects
specification was rewritten, and this directory is a worse case: the two process files announce the work finished and both
call this feature "Spec 006", the contract documents describe the forms and filters this
specification no longer owns, and `research/image-aspect-ratios.md` predates the specification that
now owns the image field.

`IMPLEMENTATION_COMPLETE.md`, `PR_DESCRIPTION.md`, the demo-preparation notes and the six contract
documents are deleted — process residue and design for surfaces owned elsewhere. `data-model.md`,
`plan.md`, `tasks.md`, `quickstart.md` and the research notes are regenerated by this rewrite against the
narrowed scope, and the research notes that belong to 015 go with the requirement.

### Routed out

Findings that are real but are not this feature's work:

| Finding | Where it goes |
|---|---|
| `DatasetFilter.date_type` raises `FieldError` whenever applied (`filters.py:161`) | #186 |
| `DatasetFilter.__init__` has two branches that do the same thing, and its docstrings describe a visibility level that does not exist (`filters.py:181-191`) | #186 |
| A dataset's creator is granted no permissions over it — the assignment is commented out (`views.py:84-94`), against 014's FR-012 | #187 |
| `DatasetCreateForm` omits `project`, and the create view uses `fields` rather than the form and never passes `request`, against 014's FR-011 and its assumptions (`forms.py:277`, `views.py:46`, `:57`) | #187 |
| Dataset views bind translations at import time (`views.py:7`), as do `fairdm/contrib/import_export/views.py:6` and `fairdm/core/utils.py:1` | #188 |
| Every route in `fairdm/contrib/import_export/urls.py` is commented out, so metadata download, data import and package download are unreachable; `import_export/views.py:224` checks a `can_publish` permission no model declares | #189 |
| The dataset detail template counts `project.samples` and `project.measurements` while its context object is the dataset (`templates/dataset/dataset_detail.html:21`, `:25`); `templates/dataset/plugins/overview.html` is registered by no plugin; `templates/dataset/dataset_create.html` is empty and referenced by nothing | #190 |
| Five of the eight dataset user-guide pages are "Coming soon" stubs, three of them linked from the plugin headings that tell a user to read them (`plugins.py:29`, `:48`, `:65`) | #191 |
| The REST API exposes dataset create, update and delete and five scalar fields, describing none of the related records | noted against the API specification (FS-020) |
| Funding recorded against a dataset | #175, which covers projects and datasets together |
| An organisation-scoped visibility level between private and public | #168 |
| Which contribution roles confer which rights (D-010) | #169 |
| Full revision history for core records (D-015) | #170 |
| The deployment pipeline in `apps.py:254` is never invoked, so the `groups` and `django-waffle` fixtures and the vocabulary preload do not reach a deployed portal (D-018) | #193 |

## Reading datasets, and private ones

From 004.

### Clarifications (004, session 2026-08-18)

The original text was written on 2026-01-15, before most of the dataset app existed, and it
described five layers at once. Each disagreement with the code was settled and recorded in
`decisions.md`; the questions and answers below are the ones that shaped this document.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 004 files linked above.

- Q: Should a dataset be private unless someone says otherwise, including in code that forgets to
  ask? → A: Yes. The default way of reading datasets excludes private ones, and reaching them is an
  explicit act (D-004).

### D-004 — Datasets are private by default, and the guard is switched on

**Settled by the maintainer, 2026-08-18.**

The old FR-015 required the default manager to exclude private datasets. `DatasetManager` exists and
implements exactly that (`models.py:331-371`) and is **commented out** at `:548-550`, with
`objects = DatasetQuerySet.as_manager()` in its place. So `Dataset.objects.all()` returns private
datasets, every default query in the framework included.

Two further faults sit on top of it:

- `with_private()` returns `DatasetQuerySet(self.model, using=self.db).all()` (`:239-241`), which
  discards `self`. Any condition applied before the call is silently dropped, so
  `Dataset.objects.filter(project=p).with_private()` returns every dataset in the table. The class
  docstring at `:127` states that the methods "can be chained in any order", which is not true. The
  one test that would have caught it is skipped (`tests/test_core/test_dataset/test_models.py:895`).
- `for_user()` (`:195`) calls `with_private()` and gates it on `user.has_perm("dataset.view_private")`
  — a permission no model declares, so the check can never be true. It has no callers.

Settled in the specification's favour, and the maintainer put the work in this rewrite rather than
deferring it to the roadmap item that governs visibility across every surface. The record's own
default is the narrowest place the guarantee can be made and the one nothing else can substitute for;
what stays with that roadmap item is enforcement in the views, the API and the collection tables.

### D-006 — Visibility stays private or public

**Self-resolved.**

The old FR-004 named three levels, and the queryset and filter docstrings describe an `INTERNAL` tier
throughout (`models.py:123`, `:156`, `:224`, `filters.py:9`). `Visibility` has two members
(`fairdm/utils/choices.py:14`).

Settled in the code's favour, for the same reason 003 settled it that way (D-006 there): a third tier
is a genuine feature that reaches into dataset visibility, the API serialisers and every queryset
that filters on public, and it is already routed out as issue #168. The documentation describing a
level that does not exist is corrected here.

This also collapses a distinction the old design leaned on. With two levels, "exclude private" and
"only public" are the same set, so `get_visible()` and the default manager cannot differ, whatever
their docstrings claim.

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

## Licences

From 004.

### Clarifications (004, session 2026-08-18)

The original text was written on 2026-01-15, before most of the dataset app existed, and it
described five layers at once. Each disagreement with the code was settled and recorded in
`decisions.md`; the questions and answers below are the ones that shaped this document.

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 004 files linked above.

- Q: Is a licence part of the record or part of the form? → A: Both. The record may carry no
  licence, and wherever a dataset is created the configured default is applied, so a dataset does
  not reach a reader unlicensed by accident (D-007).
- Q: A portal that has migrated has no licence rows at all, so the default licence silently does not
  apply and the portal's create form is a required field over an empty list. Whose problem is that? →
  A: This specification's. The recommended licences are seeded when a portal is stood up, as a step a
  portal can decline, because which licences it offers is its own decision (D-018).

### D-007 — The licence default is applied at creation, not declared on the column

**Self-resolved.**

The old FR-006 and FR-023 both required a CC BY 4.0 default. `Dataset.license` is
`LicenseField(null=True, blank=True)` with no default (`models.py:603`); the default lives in the
form (`forms.py:180`), which reads `FAIRDM_DEFAULT_LICENSE` and falls back to CC BY 4.0. A dataset
created through the admin, a management command or a fixture gets no licence at all.

Settled in both directions. The default is real and stays, because a dataset that reaches a reader
unlicensed is not reusable, which is the R of the four letters the package is named for. But it is
not a column default: the field points at a `License` row, so a default would resolve a database
lookup at import time and fail wherever the licence fixture has not been loaded.

The requirement is therefore stated as a guarantee about creation rather than about the column, and
this specification owns making it hold in the surfaces it owns. The form's copy of it is 014's.

### D-018 — Licences are seeded by the setup pipeline, not by a data migration

**Self-resolved, after the maintainer asked which mechanism was right.**

`Dataset.license` is the only licence field in the package (`models.py:603`). `django-content-license`
ships `fixtures/creativecommons.json.gz` and no data migration, deliberately — curating licences is
not that package's job. Nothing in FairDM loads it. So a portal that has migrated and never run
`loaddata` by hand has no `License` rows at all, and two things follow: the configured default
resolves to `None` and is silently not applied, and the portal's dataset form declares `license` as a
required field over an empty queryset (`forms.py:116`), so a dataset cannot be created through the
portal at all.

Which licences to seed is FairDM's opinion to hold. The set is CC0 1.0, CC BY 4.0 and CC BY-SA 4.0.
The fixture also carries the NC and ND variants; they fail the Open Definition, and a framework named
for reusability should not present "no derivatives" as a recommended licence for research data. A
portal that needs one adds it, which is the pattern the licensing package is built for.

The seeding step is added to the deployment pipeline in `fairdm/conf/settings/apps.py:254-282`,
beside the `groups` and `django-waffle` fixtures and the vocabulary preload, which are three
precedents of exactly this shape. It is idempotent, keyed on the licence name, so it leaves alone a
portal that has curated its own rows.

The alternative considered and rejected was a data migration. It is the more reliable mechanism —
`migrate` runs everywhere and always — but reliability is not what decides this. Curating licences is
a downstream choice, which is precisely why the licensing package declines to make it. A data
migration takes that choice back: every portal receives FairDM's three whether or not it wants them,
and declining them means working against a migration that has already run. A pipeline entry offers
the same list as a default a portal can drop or replace, because it is a setting.

Underneath that, a licence row is content with an administrative interface, meant to be edited.
Seeding recommended content is a policy step rather than a schema step, and Django deprecated the
implicit loading of initial data at migrate time for the same reason.

A separate finding, and not a reason to choose differently: the pipeline is configured, registered in
`INSTALLED_APPS`, and appears never to be invoked. The one deployed portal boots straight into
`migrate`, this repository's compose file names an entrypoint script that does not exist here, and no
documentation mentions the command — so `groups`, `django-waffle` and the vocabulary preload are not
reaching a deployed portal either. That is the pipeline's problem to fix, filed as #193, and this
specification's guarantee holds once it is.

## Managing a dataset through the portal

From 014. The previous specification was written on 2026-05-12, before the project's equivalent pages were
rewritten, and describes four standalone views. This records what was found when it was checked
against the code on 2026-08-25, which way each disagreement was settled, and why.

The short version: the code does very nearly what the old specification said, and the old
specification asked for the wrong thing. The four views work and are tested. What they are not is
part of the portal — no page links to them, they sit under two different address prefixes, and the
record's own metadata pages each take a navigation entry of their own. The project's pages had all
the same faults and were repaired in 013. This feature applies that repair to datasets.

### Clarifications (014, session 2026-08-25)

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 014 files linked above.

- Q: The previous specification kept visibility off both dataset forms, deferring it to a
  publish-and-unpublish workflow that does not exist, leaving a dataset created through the portal
  private with no portal page able to change that. Is visibility part of this feature? → A: Yes,
  and what it means is now settled. A **public** dataset is one whose *metadata* anyone using the
  portal may read. It says what a researcher is working on, which is what makes a portal a
  community rather than a filing cabinet, so the switch belongs to the researcher. The *data* held
  beneath a dataset is a separate matter: reaching it and publishing it are gated behind a
  publication process run by portal administrators or by peer review, which is a later feature.
  Nothing in this feature publishes data.
- Q: Keywords are edited today on a page of their own, registered against the dataset. Projects
  have no such page, and 013 deferred keywords entirely. Do the dataset's keywords stay? → A: No.
  The page is removed. All keyword editing is rebuilt in a later specification, against the
  controlled vocabularies, and it is better to have no page than one that will be replaced whole.
- Q: A dataset's DOI is edited through a dedicated text box that writes an identifier record
  behind the scenes, where a project edits its identifiers as typed rows. Which arrangement does a
  dataset get? → A: The rows. The DOI box goes, and identifiers are edited the same way on every
  record, so the page grows by itself as the identifier vocabulary does.
- Q: A project is registered from its name, its lifecycle status and its visibility. A dataset has
  no status. What does its creation form ask for? → A: Its name, its visibility, its licence and
  its project. The project field is always present, defaults to empty, and offers the researcher
  their own projects. This is the plain creation page; a later feature adds a second route into it
  from a record that already implies the project, which fills the field in advance. That route is
  not built here.

### D1 — Visibility joins the feature, and what "public" means is settled

**Previous specification**: FR-018 and the assumptions excluded `visibility` from both forms
deliberately, deferring it to "a dedicated publish/unpublish workflow outside the scope of this
feature".

**Code**: agrees. Neither form carries the field, and the model defaults a dataset to private.

**Settled**: visibility is edited on the creation page and on the update page, and the
specification now states what it means. A **public** dataset is one whose *metadata* anyone using
the portal may read. The *data* beneath it is a separate matter, reached and published through a
process that portal administrators or peer review control, and that process is a later feature.

**Why**: the workflow the exclusion deferred to is R22 and does not exist, so the effect of the
exclusion was that a dataset created through the portal was private permanently, with no portal
page able to change it. That is not a deferral, it is a dead end. The deeper reason is that the two
things were conflated: saying what you are working on is a community act and belongs to the
researcher, while releasing data is a publication act and belongs to a reviewed process. One switch
cannot serve both, and the one this feature offers is the first.

**ADR**: to be decided during planning — the metadata/data distinction is a framework-wide idea and
outlives this feature.

### D6 — The creation form asks for four things

**Previous specification**: FR-011 required `name`, `project` and `license`, with the project
optional.

**Code**: disagrees with the specification and with itself. The view sets its own field list of
`name`, `project` and `license` while the form class the specification names is commented out above
it, so the declared form — with its labels, help text, widgets and project filtering — is not used
at all. The form class it names, meanwhile, lists `name` and `license` and omits the project.
`get_form_kwargs` has its one meaningful line commented out, so the project field is never narrowed
to the researcher's own projects.

**Settled**: the specification wins on every point, and gains visibility. The creation page asks
for name, visibility, licence and project, uses the declared form narrowed to those four fields,
and passes the request so the project field offers the researcher's own projects and nothing else.

**Why**: the direction of this drift is that the code is wrong, and it is wrong in a way that
matters — an unfiltered project field on a form is a list of every project's name, private ones
included, handed to anyone who opens the creation page. Beyond that, a view that declares a field
list bypasses every label, help text and widget the form declares, which is why the creation page
looks unlike the update page today. FR-022 states the rule that prevents it recurring: one declared
form, narrowed, never a second field list.

**Also settled**: a second route into creation, from a record that already implies the project and
fills the field in advance, is a later feature. The old specification's FR-009a removed a
query-parameter version of exactly that, and removing it was right — it is worth building properly
or not at all.

### D9 — The listing's filters are this feature's business after all

**Previous specification**: the assumptions disclaimed the filter set entirely — "requires no new
filtering fields", "its internal implementation is outside this feature's scope".

**Code**: one of the filters the listing offers raises an error every time it is applied, because it
filters on a Python property rather than a column. Another offers a choice between visibilities on a
listing that shows public datasets only, so neither choice can change anything. A third offers every
project in the portal by name, private ones included, to anyone who opens the page. The only test
touching the broken one asserts that it appears on the form, which never runs a query.

**Settled**: the listing owes working filters. The broken one is repaired, the meaningless one is
removed, and the project filter is narrowed to projects the visitor may see. FR-006 and FR-007 state
the requirement in a form that does not depend on today's filter set.

**Why**: the old disclaimer drew the line in the wrong place. Whether a filter class is this
feature's to design is a different question from whether the page may offer a control that errors,
does nothing, or discloses the names of private records. Those are properties of the listing, and
the listing is this feature's page.

### D10 — Undocumented behaviour, now written down

Behaviour the code has and the old specification never mentioned. All of it is kept.

- **A dataset nobody may see answers "not found", not "refused"**, on every page, so that the portal
  does not confirm a private dataset exists to someone guessing addresses. The API does the same.
  Worth stating, because the obvious reading of a permission requirement is the other answer.
- **The listing shows public datasets because the default way of asking for datasets excludes
  private ones**, rather than because the listing filters them out. The old FR-003 named the filter
  the listing used to apply. The mechanism changed when the model was rewritten and the outcome is
  unchanged and better — a page that forgets to filter now shows nothing rather than everything.
- **The licence carries a portal-configured default**, applied when a dataset is created, and the
  form pre-selects the same value. Both are deliberate.
- **The publication reference field removes itself** when the portal is running without the
  literature app installed. The page works either way.

### D11 — Requirements state behaviour, not the code that produces it

**Previous specification**: nineteen of its twenty-seven requirements named a class, an attribute or
a module — which base class a view inherits from, which attribute it sets, which file a form lives
in. One required an override to be removed.

**Settled**: rewritten to state what a person can do and what the portal guarantees. Where the
requirement really is to use an existing facility rather than build a second one, it says so in
those terms, per Article XIII.

**Why**: 013's D8, unchanged. A requirement naming a class is satisfied by a view that inherits it
and does nothing, and is broken by a rename that changes no behaviour. It also pre-empts the design
— several of the old requirements are now false not because the behaviour regressed but because the
right structure turned out to be different.

### D12 — Two pre-existing test files were edited while building the update page, and both edits are approved

**Flagged**: the check on changes to tests that already existed raised two flags for the update
page's work, one per file.

**Settled**: both are legitimate, and neither weakens an assertion.

- `tests/test_core/test_dataset/test_forms.py` — six tests covering the DOI text box and the form's
  save override were deleted, both of which the plan retires: a dataset's external identifiers,
  DOI included, are now edited as rows on the update page, the same way every other record edits
  them. Four tests covering the visibility field that replaced it were added. Three unrelated tests
  had `visibility` added to their submitted data, since it is now a required field — their
  assertions are untouched.
- `tests/test_core/test_dataset/test_views.py` — the update page's tests were repointed from the
  retired standalone address to the new one, which is the same repair 013 made on the project side.
  One case changed subject: a signed-out visitor is now sent to sign-in from a *public* dataset's
  update page, because on a private one the page answers "not found" instead, which is a new
  assertion of its own rather than a replacement.

**Why it matters**: a deleted test is the cheapest way to make a red suite green, so deleting one
has to be justified against something written down beforehand. Here it is: the requirement the
deleted tests covered was withdrawn when the specification was approved.

## Deleting a dataset

From 014.

### Clarifications (014, session 2026-08-25)

Questions taken from the old specification's clarifications. FR, US and D numbers in them refer to the old 014 files linked above.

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

### D2 — No deletion refusal for datasets, a warning instead

**Previous specification**: assumptions said "no model-level deletion guard is required for
datasets", protected only by name confirmation and the permission check.

**Code**: agrees.

**Settled**: the old specification's outcome stands and its reasoning is replaced. A **published**
dataset may not be deleted, because others may cite it and reuse its data. Publication is the later
feature above, and no such state exists yet, so nothing in this feature refuses a deletion — not
even for a public dataset, and not for one holding samples and measurements. What the deletion page
gains is a prominent warning naming what will go with the record: how many samples, how many
measurements, and that descriptions, dates and identifiers go too.

**Why**: the right question is not whether a record is visible but whether anything outside the
portal has come to depend on it, and today nothing can. Refusing to delete a public dataset would
punish the researcher for having advertised their work, and would make the visibility switch a trap
— flip it once and the record can never be removed. The real protection arrives with publication.
Meanwhile the honest defence against an accidental deletion is telling someone what they are about
to destroy, which is exactly what the page never did.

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

### D13 — A measurement's link to its sample became a restriction rather than a protection

**Flagged**: FR-049 requires that deleting a dataset takes the samples and measurements beneath it.
It could not, and this was not a defect in the deletion page. `Measurement.sample` was
`on_delete=PROTECT`, and Django's collector raises against a protected row even when that row is
itself scheduled for deletion in the same operation. Samples with measurements recorded on them is
the ordinary shape of a dataset carrying data, so in practice no dataset holding data could be
deleted at all — through this page, through the project's page, or through the shell.

**Settled**: `on_delete=RESTRICT`, with a migration. It refuses the same thing at the level the
protection was placed to defend — a sample cannot be deleted out from under a measurement that
needs it, whether the measurement belongs to the same dataset or another one — and permits the
cascade when the measurement is going too. The existing assertions that a sample cannot be deleted
while measured are unchanged in substance; only the exception they expect differs.

**Why it matters**: the requirement said data attached to a dataset is deleted with it and warned
about beforehand, not that its presence blocks the deletion. Refusing was not a stricter reading of
the requirement, it was a different one, and it would have shipped as a page that works on empty
datasets and fails on real ones.

**Consequence**: `RestrictedError` is a sibling of `ProtectedError` under `IntegrityError`, not a
subclass, and the shell catches only the latter. A dataset whose samples are measured by another
dataset therefore raised out of the deletion page rather than drawing the refusal the template
already has. Handled in `FairDMDeleteView`, so the project's deletion page is covered by the same
path rather than by a copy, and raised upstream as django-mvp#308 to be removed when that lands.

## The dataset's page

From 018. Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The maintainer's own rulings are recorded under *Clarifications* below.

### Clarifications (018)

Questions put to the maintainer and their answers, as recorded in the old specification: the ones about the dataset's page. The questions about what all four record pages share are in FS-009, which also holds the two below on the header's people and the schema.org description. FR numbers in them refer to the old 018 specification linked above.

#### Session 2026-09-25

- Q: A visitor opens a dataset that is public but not yet published. Should they see how many
  samples and measurements it holds? → A: Yes. The counts describe the dataset without revealing
  any of its data, and they tell a reuser that something is coming.
- Q: The schema.org description in the page head is read by machines, not people. Does it follow
  the same visibility rules as the page? → A: Yes. It carries nothing the viewer could not read on
  the page. On a public, unpublished dataset it names the variables measured but gives no values.

#### Session 2026-09-29: review of the working prototype

- Q: What does the header say beneath the record's name? → A: The people behind the record, each
  with their avatar and name, linking to their page: a project's leaders and a dataset's creators.
  Samples and measurements have no such row. The parent records, dates and identifiers that sat
  there before now live in the side column only, so no fact is shown twice.
- Q: What replaces the dataset's per-type data tabs? → A: What the project page shows: its records
  by type as bars in each type's colour, and a chart of how the number of samples and measurements
  grew over time. The row previews, field summaries and value ranges are gone from the page. An
  empty dataset shows its first-run state in their place.
- Q: Where do a dataset's key dates go? → A: A timeline across the page, under the descriptions:
  collected, added to the portal, submitted, published, available from and withdrawn, in the order
  they happened. Until a Published date is recorded, publication is still a step, shown as not
  yet happened, or as done with no date once the data is public. The fact sheet keeps only when the
  record was last updated.
- Q: Does the dataset keep a versions card? → A: No. Versioning is not planned soon, so the page
  does not announce it.

#### Session 2026-11-13: the redesign agreed in https://github.com/FAIR-DM/fairdm/issues/668

- Q: Where does Publish sit on a dataset? → A: In its "Ready to publish?" panel.

### D11 — The old "identical whether published or not" dataset page test now states the new rule

`TestNonCollectionPagesIgnorePublished` held a test that the dataset's page rendered byte for byte
the same whether the dataset was published or not. That was the rule of the page that listed
records. The page now carries a notice while a public dataset is unpublished, and the team also
sees the readiness checklist, so the two states differ on purpose. The test now checks the rule
that replaced it: a visitor sees the sample count and no record's name, published or not, and the
notice appears only while the dataset is unpublished. It is renamed to say so.

**Revisit if:** the page lists records again, in which case the visitor's view of an unpublished
dataset needs its own test.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D12 — `get_record_types()` returns each type's kind, label and field labels, and nothing else

The figures, the readiness checklist and the schema.org `variableMeasured` list are the only
readers left, and they need the kind of each type, whether there is any, and its field labels. The
description, authority, citation, slug, count, field kinds, units and the preview table went with
the data tabs. The wording of each publication relation is now looked up when the page is built,
not when the module loads, so it follows the active language like every other string on the page.

**Revisit if:** a page needs a type's description or count again, in which case add the key and its
reader together.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D13 — "The dataset is public" is a recommended item on the readiness checklist

FR-033 says the checklist has seven required items and three recommended ones. The prototype had
eight and two, with "The dataset is public" required. The other seven required items are the ones
the spec's count leaves, so the public item is the third recommended one. It is also the only
item publishing itself resolves: publishing a dataset makes it public, so a private dataset that
is otherwise complete is ready to publish. The item keeps its link to the update page and its place
in the list.

**Revisit if:** publishing stops making a dataset public, in which case the item is required again
and the spec's count changes with it.

**ADR:** none — local to this feature, nothing downstream inherits it.

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### The dataset record

- **The deployment pipeline and the findings routed to it are gone** (D-017's "regenerated by this rewrite"; "Routed out": the last row, #193). `fairdm/conf/settings/apps.py` configures no deployment pipeline, and `django-setup-tools` is no longer a dependency. Why: "Remove runtime dependencies FairDM no longer uses" (60fe05f55). #193 is still open, though the pipeline it describes no longer exists.
- **The other routed-out findings are closed** ("Routed out"). The datasets list's filter set offers the licence and the project and no date-type or description-type filter (`DatasetFilter`, #186); a dataset's creator is credited at the manage level when the create page saves it (`Crediting.make_creator` in `DatasetCreateView.form_valid`, #187, FS-008); the create page uses `DatasetCreateForm`, which asks for the project, and passes the request (#187); the dataset views use `gettext_lazy` (#188); import is reachable from a dataset's page (#189, FS-018); `dataset/dataset_detail.html` is the dataset's overview, and `dataset/plugins/overview.html` and `dataset/dataset_create.html` no longer exist (#190). The issues named for funding (#175), an organisation-scoped visibility (#168) and revision history (#170) are still open.
- **The literature relations still have no test of their own** (D-016: "acquire their first real test"; "the missing factory is part of the work"). `LiteratureItemFactory` and `DatasetLiteratureRelationFactory` exist (`fairdm/factories/`), and the dataset page's test of how related publications are worded uses them. No test relates one item to a dataset under two types, or refuses the same relation twice, or deletes a dataset's data publication and checks that the dataset survives. The `unique_together` on `DatasetLiteratureRelation` and the `SET_NULL` on `Dataset.reference` are as D-016 and the old specification describe.

### Reading datasets, and private ones

- **`get_visible()` exists again, and means something narrower than the default manager** (R1: "`get_visible()` and `for_user()` go with it"; D-006: "`get_visible()` and the default manager cannot differ"). `DatasetQuerySet.get_visible()` returns the public datasets that no private project hides, and `visible_to(user)` adds those the user holds a level on (FS-008). `Dataset.objects` leaves out private datasets only, so a public dataset in a private project is in `Dataset.objects` and not in `get_visible()`. `with_private()` and `for_user()` are gone, as R1 decided. Why: the access rules that came later (FS-008), under which a private project hides the public datasets in it.
- **The manager and the base manager are as R1 and D-019 describe**: `objects = DatasetManager()` is declared first, `all_objects = DatasetQuerySet.as_manager()` beside it, `Meta.base_manager_name` is not declared, and `PrefetchBase` (`fairdm/db/models.py`) sets `prefetch_manager` as the base manager. `DatasetAdmin.get_queryset()` reads `Dataset.all_objects`.
- **The files D-019 regenerated are gone** (D-019: "`data-model.md` and `quickstart.md` are regenerated, not patched"). The old folder's build files, those two included, were removed when the specifications were consolidated. `demo/models.py` and `demo/factories.py` still point a reader at the old `specs/004-core-datasets/spec.md`.
- **A dataset created through the portal's form is public unless the person changes the choice, while one created any other way is private** (D-004's private default, read beside 014's D1 and FR-013). `Dataset.visibility` defaults to private; `DatasetForm.visibility` pre-selects public. Tests pin both values. ADR 0009 allows a form's default and a model's default to differ and names project visibility as its first case; https://github.com/FAIR-DM/fairdm/issues/764 records the difference for datasets.
- **Privacy by default, with openness encouraged at every reasonable step, creation included** (the maintainer's ruling of 2026-12-16 on https://github.com/FAIR-DM/fairdm/issues/764, which is closed). A dataset created in code, through the administration interface, a fixture or the API is private, because `Dataset.visibility` defaults to private; the create page pre-selects Public, because a person registering a dataset is the one to invite to share it. Both are intended, and they are what the code does.

### Licences

- **The licence default is declared on the column, as a callable** (D-007: "it is not a column default"). `Dataset.license` has `default=get_default_license_pk`, which reads `FAIRDM_DEFAULT_LICENSE` (falling back to "CC BY 4.0") each time a dataset is saved without one, so a dataset created in code, through the administration interface, a fixture or the API gets the default too, and nothing is looked up at import time. Where the named licence does not exist the default is `None`. `DatasetForm` pre-selects the same licence for itself. Why: the change that built the old specification's dataset record ("feat(004): the dataset record, and a privacy-first default manager", 79d622577: "a licence default that fires when none is chosen"); no decision records the change from D-007.
- **Licences are seeded by a management command a portal runs, not by a pipeline** (D-018: "The seeding step is added to the deployment pipeline"; R4: "`always_run` in the pipeline beside `preload`"; and the old FR-007a and SC-008a: "without a portal author loading them by hand"). `seed_licenses` (`fairdm/management/commands/seed_licenses.py`) creates CC0 1.0, CC BY 4.0 and CC BY-SA 4.0 with `get_or_create` on the name, reading their text from `django-content-license`'s fixture, and leaves a licence already recorded under one of those names alone. Neither `migrate` nor the base image's start sequence runs it. The portal tutorial runs it after `migrate` and `sync_vocabularies`, and the test suite's setup runs it. Until it has run, the default licence names no licence and the create page's licence field, which is required, offers nothing to choose. Why: "Remove runtime dependencies FairDM no longer uses" (60fe05f55) removed the pipeline.
- **Running `seed_licenses` is a required step of setting up a portal, as `sync_vocabularies` is** (the maintainer's ruling of 2026-12-16; the old FR-007a and SC-008a said the licences arrive "without a portal author loading them by hand"). `migrate` does not load the licences, and neither does the base image's start sequence, so getting a portal running takes several commands. Tooling that automates setting up and redeploying a portal is future work for deploying and developing a portal (FS-023, FS-024).

### Managing a dataset through the portal

- **The update page is the shared details page, and it offers visibility and the project to someone who may manage the dataset only** (D1: "visibility is edited on the creation page and on the update page"). The dataset is edited through FS-009's `EditDetails` page with `DatasetForm`. `DatasetForm.manager_only_fields` are `visibility` and `project`; `ManagerOnlyFieldsMixin` leaves them out of the form for someone who may change the dataset and not manage it, and offers every field on the create page. Why: the access rules that came later (FS-008), under which visibility and the record above decide who holds rights over a record.
- **A dataset has a keywords page, and its identifiers and dates have pages of their own** (the clarification on keywords: "The page is removed"; the clarification on the DOI box, and D1's "update page", which carried identifier and date rows). A dataset is edited through the six pages every record shares (FS-009): `EditKeywords` edits its free keywords, and `EditIdentifiers` and `EditKeyDates` edit its identifiers and key dates as rows, apart from its details. Choosing keywords from a vocabulary is still #298. Why: #410 (One set of editing pages for projects, datasets, samples and measurements), recorded in `docs/adr/0026-a-records-editing-pages-are-six-shared-pages.md`.
- **The project field offers projects the person holds the edit level on** (D6: "the project field offers the researcher's own projects and nothing else"). `DatasetForm` swaps the field for a `ProjectChoiceField` at `edit` scope over `Project.objects.accessible_to(user, ContributionLevel.EDIT)`; a project held at the view level is not offered and a submission naming one is refused. A visitor who is not signed in is offered none, and a form built with no request offers every project.
- **The repaired date-type filter was later removed, with the description-type filter** (D9: "The broken one is repaired, the meaningless one is removed, and the project filter is narrowed to projects the visitor may see"; R10; the old FR-005: "filters by licence, by project, and by the types of description and date a dataset carries"). The visibility filter was withdrawn and the date-type filter repaired as D9 decided. `DatasetFilter` now offers the licence and the project and no description-type or date-type filter, and a test asserts their absence (`test_it_offers_no_description_type_or_date_type_filter`). The project filter is a `RecordMultipleFilter` at public scope, so every visitor, a member of a private project included, is offered the same public projects (FS-010). Why: "Give the dataset and project lists one toolbar row, a side filter panel and an introduction" (d12b37ca5, 2026-12-03), which did not amend the old specification.
- **The publication field no longer removes itself** (D10: "The publication reference field removes itself when the portal is running without the literature app installed"). `literature` is always in `INSTALLED_APPS`, `Dataset.reference` is a foreign key to `literature.Item`, and `DatasetForm.reference` is a `PublicationChoiceField` on every portal.
- **A dataset's address and visibility choice are as R3 and R7 describe**: `Dataset.get_absolute_url()` reverses `dataset:overview`, the record's pages sit below `datasets/<uuid>/`, `datasets/create/` is declared before them, and `DatasetForm.visibility` is a `TypedChoiceField` drawn as `RadioSelect` with `initial=Visibility.PUBLIC`.

### Deleting a dataset

- **A published dataset cannot be deleted** (the clarification "A project refuses deletion while any of its datasets is public. What is the dataset's equivalent?" and D2: "nothing in this feature refuses a deletion — not even for a public dataset"). The `published` flag now exists (`Dataset.published`, set in the administration interface), and D2 already said a published dataset may not be deleted once publication exists. **Ruled by the maintainer on 2026-12-16: a published dataset cannot be deleted.** Its delete page says why and offers no way to confirm. If a published dataset ever has to be removed, a takedown request reviewed by the portal's data assessors would let the portal unpublish it, so that it can then be deleted; that is future work for publishing a dataset (FS-016). On `main`, `DeleteRecord` in `fairdm/core/editing.py` does not read the flag, so a published dataset is deleted like any other. Refusing it is https://github.com/FAIR-DM/fairdm/issues/884. A public dataset that is not published may still be deleted. The rule was first written into the shared delete page's story (FS-009 US-8) and moved here on 2026-12-16, because it is a dataset's own delete rule; FS-009 points here.
- **A dataset whose samples another dataset measures cannot be deleted** (D2: "not for one holding samples and measurements"). `Measurement.sample` is `on_delete=RESTRICT` (D13), so deleting a dataset is refused while a measurement in another dataset names one of its samples, and the delete page says that measurements stop it. A dataset whose own measurements name a sample of another dataset is deleted and leaves that sample alone.
- **The warning counts by type, on the shared delete page** (D2: "how many samples, how many measurements, and that descriptions, dates and identifiers go too"; R11: "the two counts separately"). `DeleteRecord.related_objects_summary` lists what goes with a dataset as counts by record type, each sample and measurement type on a line of its own, and nothing when it holds none (FS-009).
- **The project's refusal is unchanged** (D3). `PublicDatasetsProtect` still refuses deleting a project while any of its datasets is public. The issue D3 recorded is https://github.com/FAIR-DM/fairdm/issues/297, still open (FS-011).
- **A project's datasets are to be kept when it is deleted** (the maintainer's ruling of 2026-12-16 on https://github.com/FAIR-DM/fairdm/issues/297, which settles D3's question). By default each dataset is detached and stays; deleting the datasets as well is a choice on the project's delete page, refused if any of them is published. FS-011 US-11 holds it; the code still cascades.

### The dataset's page

- **A visitor who may not see a dataset's records sees no counts, charts or variables** (the clarification "A visitor opens a dataset that is public but not yet published. Should they see how many samples and measurements it holds? → A: Yes"; the clarification on the schema.org description: "On a public, unpublished dataset it names the variables measured but gives no values"; D11: "a visitor sees the sample count and no record's name, published or not"). The page counts samples and measurements through `visible_to`, so its figures equal the Samples and Measurements tabs; a visitor to a public, unpublished dataset gets no sample or measurement figures, no records-by-type bars, no growth chart, no map, and a schema.org description that names no variables. The team sees all of them. Why: the record list tabs (old 023, now FS-013 and FS-014), which replaced the rule: a visitor who may not see the records is shown no counts or charts. The old 018 was not amended.
- **The test D11 renamed has been replaced** (D11: `TestNonCollectionPagesIgnorePublished`). The rule is tested by `TestOverviewWhatAVisitorSeesBeforePublication` and `TestOverviewEmptyCardFollowsWhatTheViewerMaySee` in `tests/test_core/test_dataset/test_plugins.py`.
- **Publish is beneath the checklist, shown as not available yet** (the clarification "Where does Publish sit on a dataset? → A: In its "Ready to publish?" panel"). The Publish control is drawn with `<c-actions.pending>`, disabled, saying it checks the list and releases the data. Publishing a dataset is FS-016's.
- **The checklist is shown until the dataset's data is public, not until it is published** (the old 018 FR-024: "on a dataset only until it is published"). `Overview.get_context_data` adds the checklist for someone who may change the dataset while `data_is_public` is false, which needs both `published` and public visibility, so a published dataset that is private still shows it to its team.
