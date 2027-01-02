# FS-014 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/006-core-measurements/decisions.md (one-to-one; D5, D8, D13 and D14 bear on registering a type (FS-015) too, D11 on access (FS-008), D15 and D16 on what every record carries (FS-007))
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/006-core-measurements/spec.md (Clarifications)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/decisions.md (the opening, "The measurement page maps its sample only when the sample may be seen", D4, D17 and D18; D4 and D17 bear on samples (FS-013) too, D17 on access (FS-008); the shared sections are FS-009's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/spec.md (Clarifications, the questions on the measurement page)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/015-browsing-portal-samples/decisions.md (the opening, D1, D3, D5, D6, D7, D9, D11, D13, D16 to D19 and D22 to D27: the listings, for samples and measurements alike, so also FS-013's; D2, D14 and D15 are FS-016's, D4, D10, D12, D20 and D21 FS-015's, and D8 went with the story the consolidation retired)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/015-browsing-portal-samples/spec.md (Clarifications, the questions on the listings and on a measurement's sample)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/023-shared-record-list-tabs/decisions.md (one-to-one; also FS-013's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/023-shared-record-list-tabs/spec.md (Clarifications; also FS-013's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/032-record-search-fields/decisions.md (D27, which FS-002 holds too)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic. Old FR, US and SC numbers refer to the old specification the section came from, linked above.

## The measurement record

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

### Clarifications (006, session 2026-08-19)

Questions answered while rewriting the old specification, as recorded there. FR and D numbers in them refer to the old 006 specification linked above and to the decisions below.

The original text was written on 2026-02-16 as a companion to the sample specification, and its own
task list stopped part-way through. Seventy-two requirements described five layers at once, twelve
of them describing the tests rather than the feature. Each disagreement with the code was settled
and recorded in the decisions below; the questions and answers below are the ones that shaped this
document.

- Q: Does this specification own the measurement pages, the form behind them and the filter set
  behind the list? → A: It owns the record, and it owns `MeasurementFormMixin` and
  `MeasurementFilterMixin` because those are what a portal developer inherits from rather than what
  a page constructs. The pages and the concrete `MeasurementForm` and `MeasurementFilter` belong to
  the CRUD specification (D1).
- Q: The original text requires a measurement's sample choices to be limited to samples "included in
  the measurement's dataset", while its own headline story exists so that a measurement can describe
  a sample from a different dataset. A sample belongs to exactly one dataset, so the two cannot both
  hold. Which is intended? → A: Neither restriction applies here. Sample selection stays open, and
  narrowing it is a later refinement that waits on a way to reuse another group's sample without
  taking ownership of it (D2).
- Q: One roadmap item records that a measurement is a component of its sample's page rather than a
  record with a page of its own; another promises every registered measurement type a detail page.
  Which is intended? → A: A measurement gets its own page. Every record in the database needs one
  for auditing, and it keeps the editing interface uniform across record types. The page itself is
  the CRUD specification's work; the address is this one's (D3).
- Q: A measurement's value and uncertainty are reported by two methods that have never run — no
  measurement type anywhere defines a value, and the renderer reads an attribute the underlying
  library does not have. Keep the convention or drop it? → A: Keep it, and prove it. A demo type
  defines a value with an uncertainty so the path is exercised rather than asserted (D4).
- Q: The registry validates a supplied measurement admin against a two-line class, while the class
  the framework actually configures is a different one entirely, and a component the registry
  generates inherits the two-line one. Which is the real base? → A: The configured one. The
  two-line class and the parent admin beside it are unreachable duplicates and go (D5).
- Q: Should the requirements naming query-count reductions, registration times and boilerplate
  savings be kept? → A: No. None of them can be measured as stated. What replaces them is a query
  count that does not grow with the number of rows (D6).
- Q: Should the twelve requirements describing the tests be kept? → A: No. How tests are organised
  is settled by the project's own standards, and what matters here is that no test covering this
  behaviour is skipped or passes vacuously — which is a success criterion (D7).

### D1 — Scope: the record and the reusable mixins, not the portal pages

**Settled by the maintainer, 2026-08-19.**

The original text owned the `Measurement` model, its metadata records, its queryset, its form, its
filter set, its admin and its permissions. The pages that create, list and edit a measurement do not
exist yet — roadmap item R16 covers them — so as with samples there is no sibling document to hand
the surface to.

The line is the one settled for samples: **a CRUD specification owns what its pages construct.**

**In scope** — the `Measurement` model and its fields, the polymorphic base and its integration with
the registry, the description, date and identifier records and their vocabularies, the queryset, the
administrative interface, the permission backend deriving a measurement's access from its dataset,
and `MeasurementFormMixin` and `MeasurementFilterMixin` together with their wiring into what the
registry generates.

**Out of scope, owned by the CRUD specification (R16)** — the list, detail, create, edit and delete
pages, the concrete `MeasurementForm` and `MeasurementFilter` those pages would instantiate, and the
view-level permission checks.

The evidence is the same shape as it was for samples. `MeasurementFormMixin` and
`MeasurementFilterMixin` are what a portal developer inherits. `MeasurementFilter` has no caller in
framework code at all — the one apparent reference, at `fairdm/views/base.py:262`, is a line inside
a docstring example.

**ADR:** none — a scope boundary for this specification alone, superseded when the pages land

### D2 — Which samples a measurement may name: open, for now

**Settled by the maintainer, 2026-08-19.**

The old FR-011 and FR-014 required sample selection to be limited to samples "included in the
measurement's dataset", and the clarification session behind them described a workflow in which a
user first adds a sample to their own dataset, "either by creating new samples or adding references
to existing samples from other datasets", by way of `dataset.samples.add()`.

That workflow has never existed. `Sample.dataset` is a plain foreign key
(`fairdm/core/sample/models.py:77`) and `dataset.samples` is its reverse accessor. A sample belongs
to exactly one dataset, ownership is the only relationship there is, and adding a sample to a second
dataset would move it out of the first — taking it from the group that collected it.

That makes the old text self-contradictory. Its own headline story, US-2, exists so that a
measurement can describe a sample from a different dataset; FR-011 forbids exactly that, because
with a single foreign key "included in" and "belongs to" are the same set.

Settled: **no restriction here.** A measurement may name any sample. The measurement's dataset
governs the measurement and the sample's governs the sample, which is the separation US-2 was
after. Narrowing the choice is a later refinement and waits on the capability underneath it.

The capability itself — reusing another group's sample without taking ownership of it — is a real
want and is now tracked as issue #212. It is ordinary research practice to build on parts of an
existing dataset, and the framework cannot express it.

**ADR:** none — an interim position, tracked as issue #212 rather than as a standing decision

### D3 — A measurement is a record with a page of its own

**Settled by the maintainer, 2026-08-19.**

The roadmap contradicted itself. R18 recorded a ruling taken when the plugin system was specified:
"a measurement is a component of the sample page rather than a record with a page of its own, so it
has no attachment point by design". Five plugins were removed on that basis, leaving
`fairdm/core/measurement/plugins.py` as a docstring explaining the removal. R16 says the opposite:
it names "a measurement has only a placeholder" as a deficiency and promises every registered
measurement type a detail page.

The code sides with R16. `get_absolute_url()` returns the measurement's own address
(`fairdm/core/measurement/models.py:164`), the URL is mounted, and there is a placeholder detail
view with a template behind it.

Settled in R16's favour, and for a reason neither roadmap entry gave: **every record in the database
needs a page of its own so that it can be audited, and having one keeps the editing interface
uniform across record types.** The earlier ruling was made when the question was where plugins
attach, and it generalised too far.

The consequences divide along the D1 line. This specification owns the requirement that a
measurement has an address of its own rather than deflecting to its sample's (FR-009). The page
behind that address is R16's work. R18's note needs rewriting, and plugins become attachable to
measurements once R16 gives them pages — both routed out below.

**ADR:** docs/adr/0007-every-record-has-a-page-of-its-own.md

### D4 — The value convention is kept, and proved

**Settled by the maintainer, 2026-08-19. This is a defect.**

The old FR-015 and FR-016 describe a value-with-uncertainty convention: a measurement type may
nominate a `value`, and where it also records an `uncertainty` the reported value carries it,
rendered for a person as value ± uncertainty.

Neither method has ever done this.

- **No measurement type anywhere defines a value.** Not the base, not `ExampleMeasurement`, not
  `XRFMeasurement` (which has `concentration_ppm`), not `ICP_MS_Measurement` (which has
  `concentration_ppb` and `uncertainty_percent`). `get_value()` tests `hasattr(self, "value")`
  (`fairdm/core/measurement/models.py:136`) and so returns the record's name every time. The
  uncertainty branch below it has never executed.
- **The renderer reads an attribute that does not exist.** `print_value()` tests
  `hasattr(value, "err")` (`models.py:151`), but `plus_minus()` returns a measurement object whose
  attributes are `.value` and `.error` — checked against the installed library, version 0.25.3. So
  even for a type that did nominate a value, the required format is unreachable and the method falls
  through to the library's own rendering.

The old document also undercut itself: its OS-004 says the unit library is "available but not
required or enforced", while `get_value()` depends on it outright the moment an uncertainty exists.

Settled: **keep the convention and prove it.** `get_value()` reports whatever the type nominates and
falls back to the name; where an uncertainty is recorded the value carries it; `print_value()`
renders both with units intact. The attribute name is corrected. And FR-039 requires a measurement
type distributed with the framework to nominate a value and record an uncertainty, so the path is
exercised rather than described — the fault here was not the missing branch but that nothing ever
ran it.

The methods are load-bearing for display: the measurement overview template calls `get_value`.

**ADR:** docs/adr/0005-a-measurement-type-nominates-its-value.md

### D5 — One administrative base, not two

**Settled by the maintainer, 2026-08-19. This is a defect.**

There are two administrative classes for measurement types and the framework uses the wrong one.

- `fairdm/core/measurement/admin.py:54` defines `MeasurementChildAdmin`: 176 lines carrying the
  inline editors, the fieldsets, the autocomplete configuration and the read-only fields.
- `fairdm/core/admin.py:33` defines `MeasurementAdmin`: two attributes, no configuration at all.
  Beside it sits a second `MeasurementParentAdmin` whose registration is commented out.

The registry points at the two-line class in both places it matters. Its validation of a supplied
administrative class requires inheritance from it (`fairdm/registry/config.py:377`), and the class
it generates for a type supplying none inherits from it (`fairdm/registry/factories.py:803`). I
supplied the configured class to a configuration and it was refused, with a message naming a class
that carries nothing.

The consequence is that a portal registering a measurement type and writing no administrative class
of its own gets none of the configuration this feature built. Samples take the same code path and
get their real base (`factories.py:799`).

The old text is not innocent here. Its FR-042 describes `MeasurementChildAdmin` as "the base class
defined in fairdm/core/admin.py, currently named MeasurementAdmin", so it intended one class and a
rename. What was built instead was a second class, and nothing was repointed.

Settled: **the configured class is the base.** The two-line class and the duplicate parent admin
beside it are removed, and the registry's validation and generation both point at the configured
one. FR-015 and FR-045 carry this.

The existing registry tests do not catch it, because they alias the two-line class under the other's
name to make their assertions (`tests/test_registry/test_config.py:641`) — a test passing for a
reason other than the behaviour it names.

**ADR:** none — a defect adjudication; the configured base was always the intended one

### D6 — Unmeasurable targets are dropped

**Settled by the maintainer, 2026-08-19.**

Five requirements and success criteria stated numbers nothing could measure as written: an 80%
reduction in queries against a "naive" baseline nobody defines (FR-024, SC-007, and a worked
example in the old M6), registering a type "in under 20 minutes" (SC-001), "60% less boilerplate"
reported by developers (SC-009), and page budgets of two seconds and one second (SC-002, SC-003).

This follows the same reasoning applied to the sample specification's query-reduction target. A
percentage against an undefined baseline is not a threshold, it is a number that will be asserted by
whatever the test happens to construct.

What replaces them is the property actually worth holding: **the number of queries does not grow
with the number of measurements** (FR-046, SC-010). That is checkable, it is what protects the page,
and it fails loudly when someone reintroduces a query per row.

**ADR:** none — a judgement about this document's own success criteria

### D7 — Requirements about the tests are dropped

**Settled by the maintainer, 2026-08-19.**

Twelve of the seventy-two requirements, FR-061 to FR-072, described the test suite: which classes
must have unit tests, that factories must be used, and how the test directory must mirror the source
tree. One of them specified a directory layout that does not match where the tests actually live.

How tests are organised is settled by the project's own standards, which govern every feature rather
than being restated per specification. What belongs in a specification is what the tests must
establish, and that is now SC-012: no test covering this behaviour is skipped, and none passes when
the behaviour it names is removed.

That criterion is not a formality here. Seventeen tests in the measurement suite are skipped, and
thirteen of them are the permission tests — see D11.

**ADR:** none — test structure is already governed by the constitution

### D8 — The registry does not wire the mixins into what it generates

**Self-resolved, 2026-08-19. This is a defect, and it is the largest omission this rewrite found.**

The maintainer's instruction for this rewrite was that the mixins stay in scope "plus any wiring
required to hook them into the registry system". That wiring exists for samples and does not exist
for measurements at all.

`fairdm/registry/factories.py:186` builds a generated form on `SampleFormMixin`, and `:492` builds a
generated filter set on `SampleFilterMixin`, so a specimen type supplying neither still receives the
mixins' widgets, dataset scoping and declared filters. There is no measurement equivalent anywhere
in the file. I generated the components for a registered measurement type and confirmed it: the form
carries neither mixin, and the generated filter set carries only the three filters the framework
derives from the model's own fields.

So the mixins reach only those portal developers who write their own form and filter classes, which
is precisely the group that needed them least.

Settled in the specification's favour by FR-028 and SC-006, which are the measurement wording of the
requirement the sample specification already carries.

**ADR:** docs/adr/0006-generated-components-carry-the-framework-mixins.md

### D9 — Guidance text on the measurement form does not reach the form

**Self-resolved, 2026-08-19. This is a defect, and the second instance of it.**

`MeasurementForm.Meta` declares `help_text` (`fairdm/core/measurement/forms.py:150`). The attribute
Django reads is `help_texts`. All four strings are inert: instantiating the form gives an empty
guidance string for `name`, and the other three fields fall back to what the model says.

The identical mistake was found in `SampleForm` during the sample rewrite and fixed there. Nobody
looked for it anywhere else. FR-029 carries the requirement.

**ADR:** none — a mistyped attribute name, fixed in place

### D10 — A control on the measurement form refers to an address that does not exist

**Self-resolved, 2026-08-19. This is a defect, and the second instance of it.**

The "add another dataset" control wraps its widget with `reverse_lazy("admin:core_dataset_add")`
(`fairdm/core/measurement/forms.py:64`). No such address exists; the dataset application's is
`admin:dataset_dataset_add`. I resolved both: the first raises, the second returns
`/admin/dataset/dataset/add/`.

Because the reversal is lazy it raises when the control renders rather than at import, and nothing
renders it — which is why a green suite has never noticed. The same defect was fixed in
`fairdm/core/sample/forms.py:64` during the sample rewrite, and again nobody carried the fix
across.

FR-030 generalises it: every address a form's controls refer to must resolve.

**ADR:** none — a broken address, fixed in place

### D11 — Thirteen permission tests are switched off against behaviour that works

**Self-resolved, 2026-08-19. This is a defect in the tests, not in the code.**

Of seventeen skipped tests in the measurement suite, thirteen are permission tests. Their stated
reasons are that inheritance of change and delete rights "needs debugging", that the factory fails
when a measurement names a sample from another dataset, and that rights cannot be granted directly
on a polymorphic subclass instance. All three defer to "Feature 007 (Permissions & Access Control)",
a specification that does not exist; the repository's `007` is the theme.

I ran each claim. A user holding view, change and delete over a dataset holds all four corresponding
rights over its measurements. A user holding nothing holds nothing. A right granted directly on a
registered measurement type reads back. A measurement in one dataset naming a sample from another is
created without complaint.

Only the third reason was ever true, and only of the permission library's own shortcut rather than
the framework's, which normalises a polymorphic instance to the record that owns the right — work
the sample rewrite landed. The tests were written against the wrong entry point and then disabled.

They are re-enabled against the framework's own function. SC-005 states what they must establish.

**ADR:** none — the tests were switched off against working behaviour and are back on

### D12 — The measurement type filter offers the wrong types

**Self-resolved, 2026-08-19. This is a defect.**

The filter that narrows by measurement type draws its choices from every content type in two named
applications, `fairdm_core` and `fairdm_demo` (`fairdm/core/measurement/filters.py:151`). The
measurement record's own application is labelled `measurement`, so the base is absent from that
list; every unrelated record in those two applications is present; and a portal's own measurement
types, which live in the portal's application, can never appear.

The registry already knows which types are registered and the administrative interface already asks
it. FR-032 requires the filter to ask it too.

**ADR:** none — follows from ADR 0006; the registry is the source for what is registered

### D13 — The filter mixin declares none of the filters it advertises

**Self-resolved, 2026-08-19. This is a defect.**

`MeasurementFilterMixin` documents itself as providing filtering by dataset, by sample, by
measurement type, a general search, description text and date ranges
(`fairdm/core/measurement/filters.py:20`). It declares none of them. Every one is declared on the
concrete `MeasurementFilter` below it, which D1 places out of scope.

A filter set built from the mixin alone carries three filters, all of them derived automatically
from the model's fields. There is no general search, no description filter and no date range.

This is the same shape as the sample rewrite's finding and its opposite in cause. There the mixin
declared its filters and the library's metaclass never collected them, because a plain mixin carries
no declared filters for the metaclass to find. Here the mixin declares nothing to lose. Both leave a
portal developer inheriting an extension point that does not extend anything.

The filters move onto the mixin, which is what FR-026 requires and what D1 makes necessary: the
substance has to live in the part that stays.

**ADR:** none — the mixin now declares what its own documentation claimed

### D14 — The framework's own fixtures create a record the specification forbids

**Self-resolved, 2026-08-19. This is a defect.**

FR-001 of the old text required direct creation of a bare measurement to be prevented. The model's
validation does refuse it (`fairdm/core/measurement/models.py:111`), but validation does not run on
a direct create, and `MeasurementFactory` is declared against the bare record
(`fairdm/factories/core.py:597`), so the framework's own fixtures produce exactly what the
specification forbids. The measurement test suite relies on this.

The sample specification settled the same question and closed it: creating a bare sample is refused
through validation, through a form, through the administrative interface and through the manager,
and the framework's fixtures do not create one. `SampleFactory` now refuses.

The measurement wording is FR-011 and SC-002, matching it.

**ADR:** none — a fixture defect, fixed in place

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

### D16 — Fields the record carries that the old text never mentioned

**Self-resolved, 2026-08-19.**

The measurement record carries a researcher's own label, an image, controlled-vocabulary terms and
free-form tags. None appears anywhere in the old seventy-two requirements, although the form offers
three of them and the configuration base lists the image among the fields every measurement type
gets.

They are real and they are carried, as FR-002 and FR-003. The label repeats the sample record's
treatment of the same field: it is the researcher's own, it is not a key, and two measurements in
different datasets may share one.

### Routed out

Findings this rewrite turned up that are not this specification's work.

| Finding | Where it goes |
|---|---|
| A sample cannot be reused by another dataset without its ownership moving, so provenance for shared material cannot be recorded | Issue #212, opened 2026-08-19 |
| R18 states that a measurement is a component of its sample's page rather than a record with a page of its own, which D3 reverses | The roadmap, when it is next revised |
| Plugins become attachable to measurements once R16 gives them pages; the five removed on R18's reasoning may be worth restoring | R18, once R16 lands |
| The concrete `MeasurementForm` and `MeasurementFilter`, and the placeholder detail page, view and template | The CRUD specification, R16 (D1, D3) |

**ADR:** none — a record of fields the old text omitted

### D17 — What the review changed

**Reviewed 2026-08-19, one reviewer, from four angles. Verdict: changes requested, all applied.**

The fourth angle exists to challenge the check of work already done, and it earned its place: **ten of the
thirty-four closed tasks did not survive it.** Every reversal is the same shape, and it is the shape
the rule for that check already names — a citation proves a test exists, not what the test checks.

- **The cascade test deletes the measurement before it deletes the dataset**
  (`tests/.../test_models.py:293`), so its assertion holds whatever `on_delete` says. Three tasks
  rested on it. A sound test for the same behaviour was sitting forty lines further down, and it
  covers the cross-dataset case as well.
- **The form's refusal of a bare record passes for an unrelated reason.** The form is built with a
  private dataset and no request, so the dataset choice alone invalidates it. Deleting the refusal
  leaves the test green. It also surfaced that the refusal is written twice — once on the form and
  once on the record — so the message renders twice.
- **The administrative narrowing by dataset, sample and type is not implemented at all.**
  `list_filter` carries only `added` on both classes, and all three tests that appear to cover it
  call the query set directly, never touching the administrative fixture they accept.
- **Two query-count ticks were tautological**, one asserting a bound the unoptimised path already
  meets on a single row, the other citing a row count its test does not create.

Two findings were not about the check of work already done and both are kept.

**The specification was wrong about inline row limits.** FR-041 capped every inline at the size of
its vocabulary, which for contributions would have limited how many people a measurement can credit
— contradicting FR-008 in the same document. The requirement is amended: the cap applies to the
three records whose type comes from a vocabulary, and never to contributions.

**The filter mixin offers every private dataset's name to anyone.** It assigns the unfiltered
manager to the dataset choices with no reference to the requesting reader, and the plan would have
carried that into every filter set the registry generates. The form mixin beside it already does
this correctly, and says why in a comment. A task was added to bring the filter mixin into line. The identical
line on the sample filter is released code and is routed out as issue #226 rather than repaired
here.

The reviewer also found that the only test of a measurement's own address wraps its request in a
bare `except` that reports a skip, so any breakage there has been invisible. A task was added to replace it.

**One thing the review could not record, which is worth noting.** The schema the review's findings were recorded in
sets `additionalProperties: false` on each finding and on the root, so a per-finding `lens` field and
the top-level `notes` array the review's instructions ask for are both invalid. The reviewer conformed to the
schema and carried the angle as a prefix in each claim. The instructions and the schema disagree, and the
instructions are the newer of the two.

**ADR:** none — a record of what the review changed

### D18 — US7's task order was rebuilt around the demonstration type, and two tasks were merged

**Self-resolved during implementation, 2026-08-19. Both are reorderings that were pre-authorised, recorded
here per its own instruction.**

**Decision.** The demonstration type's value and uncertainty fields were built first, then their migration, then
the tests and changes to `get_value()`, then the rendering test and the formatter's move together
(one commit), and the removal of `print_value()`'s dead branch last. The plan's own order ran from the
tests to the demonstration type in a straight line; two
departures from it are recorded.

**Why.** Three of the tests each need a measurement type that nominates a value and records an
uncertainty to be assertable at all - before the demonstration type gained its fields, no such type existed anywhere in the
framework, and `Measurement.get_value()` had only ever taken its fallback branch. The plan's own
instructions say as much and pre-authorise bringing the demonstration type forward. The migration follows it
immediately, because a model change and its migration cannot be split across a commit boundary
without leaving `makemigrations --check` dirty in between.

The rendering test and the formatter's move were merged into a single commit for a narrower reason: the move's own acceptance
criterion asks for "a test that renders a value without any template involved (this is the same
proof the rendering test needs)" - the plan states directly that the two tasks share one proof. Landing the rendering
test alone would commit a task with a test that stays red until a second, unrelated-looking commit
arrives to turn it green, which is the state incremental delivery asks not to leave between slices.
Confirmed instead: the test was run red against the code before the formatter's move (formatter absent,
wrong output - `(5.00 +/- 0.30) microgram / liter`, not a crash) and green after, within the same
commit.

Removing `print_value()`'s dead `.err`-reading branch was kept as its own commit, last,
because it is a true refactor - it changes no test outcome. `hasattr(value, "err")` was already
always `False` against a real pint object, so the branch never executed on any live path; both
before and after that commit, `print_value()` was behaviourally `str(self.get_value())`. Confirmed by
running the full `test_value.py` file unchanged across that commit boundary.

**Revisit if.** A future story adds a `value` attribute type that legitimately needs different
rendering logic per type - at that point `print_value()`'s single `str()` delegation may need a
per-type hook, and this decision's premise (one formatter, one code path) is the thing to revisit.

**ADR:** none — a task ordering within one story

### D19 — Two smaller choices behind US7's tests

**Self-resolved during implementation, 2026-08-19.**

**Decision 1: `ICP_MS_Measurement.value` and `.uncertainty` use `microgram / liter` as their base
unit.** ICP-MS concentration results are conventionally reported in µg/L (roughly equivalent to the
demo type's existing `concentration_ppb`), so the unit is the domain-natural one for the type R8
names, and it exercises the framework's abbreviated-unit rendering (`µg/l`) rather than a unit whose
abbreviation is its full name. **Revisit if** a future story wants the demo type's quantity fields to
demonstrate `unit_choices` (multiple accepted input units) - none are declared here, because nothing
in this story's acceptance criteria calls for them.

**Decision 2: `TestGetValuePlainNumber` uses a `types.SimpleNamespace`, not a Django model or a
mock.** `get_value()`'s guard for a plain number needs a record whose `value` is a plain number and whose
`uncertainty` is set and non-`None` - a shape no registered measurement type has, and this story's
file scope does not extend to declaring a new one (`fairdm_demo/models.py` is in scope only for
`ICP_MS_Measurement`'s two new fields). `Measurement.get_value()` reads exactly three attributes
(`name`, `value`, `uncertainty`) and touches no ORM machinery, so a duck-typed stand-in exercises the
real method against real data, rather than mocking framework behaviour - the test-first preference
this satisfies is "real over fake over stub over mock." **Revisit if** a portal-contributed
measurement type nominating a plain number ever lands in the framework's own demo app; the test
should then move onto it instead.

**ADR:** none — two local test-construction choices

### D20 — The date-range filters validate through the model field's own parser, not a second regex

**Self-resolved, 2026-08-19. This is a defect the date-range filter's fix introduced.**

Decision: `date_after`/`date_before` swapped `django_filters.DateFilter` for a plain
`django_filters.CharFilter` (research.md R2) so the three partial-date shapes could pass through
to the ORM unconverted. That swap also removed all input validation: any string cleaned
successfully as a `CharField`, `is_valid()` reported `True` for junk input, and the request then
failed with an unhandled `ValidationError` — raised from `PartialDateField.to_python` — only when
the queryset was evaluated. A public filter form must never surface a query-time exception as its
error path. The fix is `PartialDateFilterField`, a `forms.CharField` subclass whose `to_python`
calls `partial_date.PartialDate.parseDate()` on the cleaned value — the exact static method
`fairdm.db.fields.PartialDateField` itself uses to parse a stored value — and lets its
`ValidationError` propagate as a form error. `date_after`/`date_before` are now declared with a new
`PartialDateFilter(django_filters.CharFilter)` carrying that field as `field_class`.

Why: the alternative was a hand-written regex or a second call to `datetime.strptime` guessing at
the three accepted shapes (`YYYY`, `YYYY-MM`, `YYYY-MM-DD`). `PartialDate.parseDate` already is that
logic, is what the model field calls on every read and write, and already produces the exact message
("... is not a valid date string (YYYY, YYYY-MM, YYYY-MM-DD)") a reader would need to correct their
input. A second implementation could accept or reject a string the model field disagrees with,
silently, the first time either one changes. Both classes are declared locally in
`fairdm/core/measurement/filters.py` rather than added to `fairdm/forms/fields.py` or
`fairdm/db/fields.py` — both outside the files this story changed, and the validation is specific to this
filter set's contract, not a general-purpose form field a portal would reach for elsewhere.

Revisit if: `fairdm.forms` grows a general-purpose partial-date form field of its own — at that
point `PartialDateFilterField` is redundant with it and should be replaced, not kept alongside it.

**ADR:** none — a filter validates through the field's own parser; local to this filter set

### D21 — What the review changed

**Reviewed 2026-08-19, over the whole branch, looking for claims to refute. Verdict: changes requested, all
applied.**

Both blocking findings were in the documentation, and both were the shape the review exists to
catch: an example a reader would follow that does not do what it claims.

- **The worked example for the value convention was wrong, and its own label said it had been
  executed.** It creates a measurement and reads the value straight back off the returned instance.
  The unit library converts a stored quantity on the way *out of the database*, not on the object a
  manager hands back, so what a reader following it actually gets is `5.0` and `'5.0'` — not the
  pint measurement and `'5.00 ± 0.30 µg/l'` printed on the page. Confirmed by running it: without a
  reload `get_value()` returns `5.0`; with one it returns `<Measurement(5.0, 0.3,
  microgram/liter)>`. The feature's own tests reload before every such assertion, which is how the
  page and the suite disagreed without anything failing. The example now reloads.
- **The guide's opening import does not resolve.** `fairdm.core.__init__` is empty, so
  `from fairdm.core import Measurement` raises. It appears twice, including in the complete example
  at the end. Both now import from `fairdm.core.models`, which is what the framework itself uses.

Two dead links in the same page were corrected, and the vocabulary guard — three identical copies of
one check, one per metadata record — was factored onto a shared base that carries the noun for its
message.

**One finding was not accepted as stated.** The review reported that indexing the researcher's label
had no recorded rationale. It does: the plan records it, along with the reason a published package
must decide indexing for a consumer who cannot add their own. What the review was right about is the
asymmetry — the sample record's equivalent field carries no index, and nothing explains why the two
differ. That is a real inconsistency and it belongs to the sample record rather than this one, so it
is noted here and left alone rather than resolved by quietly indexing another feature's field.

**ADR:** none — a record of what the review changed in this run, not a standing decision

## The measurement page

From 018. Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The maintainer's own rulings are recorded under *Clarifications* above.

### Clarifications (018)

Questions put to the maintainer and their answers, as recorded in the old specification: the ones about the measurement page. The questions about what all four record pages share are FS-009's, and those about the other records' pages are with those records (FS-011 to FS-013). FR numbers in them refer to the old 018 specification linked above.

#### Session 2026-09-25

- Q: Projects, datasets and samples open their overview inside a tabbed detail view that plugins
  add pages to. The measurement page stands alone with no tabs. Does it stay that way? → A: No. The
  measurement page gets the same tab strip, so all four records look and extend alike, and a
  measurement plugin added later has somewhere to go. Hiding the strip when a record has only one
  tab is a separate piece of work.

#### Session 2026-09-29: review of the working prototype

- Q: Does a sample's location get a map? → A: Yes, an interactive map in the side column, at its
  head, with the point marked and the coordinates listed with it. The tile credits
  start closed behind their (i) button. A measurement shows its own location on the
  same kind of map, or its sample's when it has none of its own, the sample has one and the viewer
  may see the sample.
- Q: Where does a measurement's "About this type" content go? → A: Into a dialog that opens from the
  type badge in the header, and the card is gone. A sample's type badge works the same way, since
  both read the same registry description. A type the registry does not describe has a plain badge.
- Q: How does a measurement show the sample it was made on? → A: As a smaller version of the
  sample's own header: its image or icon, type and status, name, local ID and dataset.
- Q: What do a measurement's breadcrumbs say? → A: The same as a sample's: the list of that kind of
  record, then this record. The trail no longer walks down through the project, dataset and sample,
  which the Details card already names.

#### Session 2026-09-30: walkthrough of the built pages

- Q: What do the breadcrumbs and heading say for a measurement with no name? → A: Its portal ID.

#### Session 2026-11-13: the redesign agreed in https://github.com/FAIR-DM/fairdm/issues/668

- Q: What does a measurement's header carry? → A: The result as its headline, the value large with
  its unit and notes such as a detection limit beside it. Its key facts are the sample it was
  measured on, its dataset and the identifier that resolves.
- Q: How are the other measurements on a sample shown on a measurement? → A: As a compact table of
  name, type, dataset and date added, up to twelve, which becomes a list on a phone.
- Q: Where does a measurement's map go? → A: At the head of the side column, as on a sample.

### The measurement page maps its sample only when the sample may be seen

A measurement can be published while its sample's dataset is not. The page already describes such a
sample without naming or linking it, and a map would give away where it was taken, so the map
follows the same rule as the sample's name.

### D4 — Existing tests that describe the old rules are updated, not kept

Several existing tests open a sample or measurement in an unpublished dataset as a visitor and
expect the page. The specification now answers that with "not found". Where a test is about
something other than visibility, its fixture gets a published, public dataset. Where it is about
visibility, it is rewritten to the new rule. A test that fails because the prototype dropped
something the specification still requires, such as the Delete link, is left as it is and the code
is fixed.

**ADR:** none — follows from the specification.

### D17 — `published()` and `visible_to()` live in `RecordVisibilityMixin` in `fairdm/core/managers.py`

The two rules were identical in `SampleQuerySet` and `MeasurementQuerySet`. The mixin sits beside
the polymorphic manager both records already share, and `tests/test_core/test_managers.py`
mirrors it. Both querysets keep their own `with_related()` and the other helpers that differ.

**Revisit if:** a record type whose visibility follows something other than its own dataset needs
the same methods, in which case the dataset lookup becomes a class attribute.

**ADR:** none — applies ADR 0015 and ADR 0018; where the shared methods live is an implementation detail.

### D18 — The measurement detail-page test is brought up to date with the measurement's own dataset

`TestMeasurementViews.test_detail_page_renders` built a measurement in the factory's default dataset,
which is private and unpublished, and expected a visitor to get a 200. A measurement follows its own
dataset (FR-020), so that page has answered "not found" to a visitor since the visibility rule was
added and the test was the one red test on the branch. The test now puts its measurement in a public,
published dataset, and a case beside it asserts the 404 for a public but unpublished dataset. No other
assertion changed.

**Revisit if:** the measurement page opens by another rule than its own dataset's.

**ADR:** none — local to this feature, nothing downstream inherits it.

## Listing samples and measurements by type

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

Questions put to the maintainer and their answers, as recorded in the old specification: the ones about the listings and about a measurement's sample. The questions about the published flag are FS-016's, and those about the app as a whole and about search are FS-015's and FS-010's. FR numbers in them refer to the old 015 specification linked above.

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

**Ambiguity**: sorting was not discussed while the specification was written, and R17 claims it.

**Settled**: a listing sorts on the columns its registration produces as sortable, and has a stable
default order. This is what a table gives, not a mechanism built here.

**Why it is not a choice**: the application shell's table view refuses a view that declares its own
ordering, and raises while importing the module that declares it. A table already has a whitelisted
ordering mechanism, and a second competing surface for the same thing is what that refusal exists to
prevent. So ordering is declared on the table class. This is recorded because it is the kind of
constraint someone building it discovers by hitting it.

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
  shared surfaces are listed where the dependency order is stated (the task list).
- *A deferral could be settled now, and removes work.* Nothing outside the app references the three
  overview routes, so the views, templates and routes are deleted outright rather than deferred
  (research.md R12, the task list).
- *The research described existing behaviour wrongly.* The sample render method already exists and
  returns the type's verbose name; it is quoted verbatim now, so its body is replaced rather than
  duplicated (research.md R2).

**Settled inside the existing requirement.** The one remaining finding held that publishing a
dataset that is still marked private exposes its records. The requirement is explicit that
publication is independent of visibility and is the sole test for a record's presence in a listing,
and that was gated deliberately — so the rows are correct and no filter is added. The real defect
was the dataset column's link, which is now suppressed under D3's extension above.

**ADR:** none - a record of what the review changed, not a decision with a life beyond this run. The four findings that were architectural are carried by ADRs 0015, 0016 and 0018.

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
The listing story's acceptance criterion requires both the heading and the message to actually render, which only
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
other way. The task's given/when/then names all three relation targets explicitly, so the branch needs
a real test rather than an inference from the other two. `tests/test_registry/conftest.py` already
carries an autouse fixture that clears every `test_app`-labelled model after each test, the same
mechanism `test_config.py`'s fuzzy-match tests use for their own throwaway models — this reuses it
rather than inventing a second convention.

The sample/dataset cases deliberately do **not** use `MeasurementFilterMixin`'s own `sample`/
`dataset` declared filters (visible on `ExampleMeasurement`'s generated filterset when those field
names are left out of the explicit `fields` list): those are set dynamically in the mixin's own
`__init__` and are unrelated to `_get_smart_filters`, which that task is scoped to. Passing `fields=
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
just built (test-first practice), so `TestOrdering` also pins the actual mechanism directly: before the tie-break,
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

### D22 — The switcher's markup landed in the commit that created the page template, not its own

**Decision:** the switcher's rendering, its count-gate (`{% if %}` only past one combined entry) and
its two translated group headings all went into `listing.html` when it was created, not held back for a
separate commit of their own.

**Why:** creating the page template is one file, and that task's own acceptance criterion already names the switcher's
placement ("so the switcher renders under the heading") as part of what makes it done. A Django
`{% block %}` cannot be committed half-written across two commits when the second half is the body
of an `{% if %}` the first half opens — there is no intermediate state of that template that parses
without also deciding the gate and the headings. The task that built the switcher's entries (the same commit boundary as always) is what
made the block's data real; the template's structure was already complete before it landed, verified by
running the pre-existing (non-switcher) view tests against it while `sample_listings`/
`measurement_listings` were still absent from context (they render as an empty, ungated switcher via
`{% with sample_count=sample_listings|length ... %}`, never raising).

**Revisit if:** a future story needs to add a second gate to the same block independent of this
placement — at that point the file has enough independent history that a further change is its own
commit again, this one just could not be split at the seam the task list drew.

**ADR:** none - a commit-boundary note, spent on the commit it describes.

### D23 — The eight test files flagged across the feature diff were appended to, never edited

**Decision:** the check that flags changes to tests which existed before this branch reports
eight files when the build was complete — `tests/test_core/test_abstract.py`, four under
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
None of those appear, when the build was complete or after the review round. Re-run the check against the merge
base rather than trusting this entry if the branch is rebased.

**ADR:** none - a triage record for one run's check output, spent when the branch merges.

### D24 — The review found a publication leak in the filter dropdowns, and the fix belongs to the view

**Found:** every listing's related-record filters offered the names of unpublished records to
anonymous readers. `SampleFilterMixin.__init__` assigns its `dataset` choice list from
`Dataset.all_objects.all()`, and `MeasurementFilterMixin.__init__` assigns `dataset` from
`Dataset.objects.all()` and `sample` from `Sample.objects.all()` - none of which applies
publication. Those assignments run at instantiation, after the class-level scoping added before them, so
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
opposite. Between them, the comment and the check's own report made the leak in D24 look
settled: the check reported no weakened test, the suite was green, and the one place the
behaviour was described in writing said it was out of scope. Nothing was going to fail. Only
reading the requirement against the code found it.

**Not a concern for that check.** Both of the test modules revised at the review round -
`test_tables.py` and `test_apps.py`, whose stand-in menu moved with the menu's check - are files
this branch created. No test that existed before the branch was changed or removed by this feature,
which is what D23 records.

**ADR:** none - a note about one comment in this feature's own tests, spent when the branch merges.

### D26 — The feedback round before merging, and the two calls inside it that were not obvious

**Decision:** The maintainer opened the pages himself before merging and sent five pieces of
feedback on the listing tables. They landed as five changes, one commit each, and they are a feedback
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
- **The switcher** — the switcher sits inline with the page title as a small button labelled "Switch".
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

**Why this was implemented directly rather than handed off as a separate piece of work.** One attribute on one class, one
removal, and three tests. The overhead of handing it off exceeds the work.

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

## The Samples and Measurements tabs

From 023. Questions settled while writing the specification, with the reasoning behind each. The
maintainer's own rulings are recorded under *Clarifications* above.

### Clarifications (023)

Questions answered while writing the old specification, as recorded there. FR and US numbers in them refer to the old 023 specification linked above. The tabs list samples and measurements alike, so these bear on samples too (FS-013).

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

Settled while writing the specification. The reasoning for each is in the sections below.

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
  specification 032 (now FS-010) set for lists of one person's records, and the filters follow it.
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

Specification 032 (now FS-010) ruled that a list of one person's records shows that person their private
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
test-first, and every item the sketch listed as faked is a task in `tasks.md`.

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

## Choosing a sample from another dataset

From 032, the decisions on the fields that choose a record (now FS-002's), where it meets this specification.

### D27. A measurement may name a visible sample from another dataset

The maintainer kept FR-006 of the measurements specification (006, now FS-014) on 2026-10-21: a measurement may name a sample from another
dataset. 032's FR-007 and FR-010 still hold: no field accepts a record its user may not see.
006 says nothing about whether the person linking may see the sample. The one existing test of
the cross-dataset case created the other dataset with the factory's private default and gave the
user no access to it. That fixture detail is incidental to what the test checks. The test now gives
the user view access to the other dataset, and still asserts that the cross-dataset sample is
accepted. Linking a private sample nobody has let you see would name it to you, so it stays refused.

**ADR:** none — the meeting point of two specs' rules, recorded here and in the test

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### The measurement record

- **The measurement's pages exist, and only the create page is missing** (D1: "The pages that create, list and edit a measurement do not exist yet"; D3: "there is a placeholder detail view with a template behind it"; the Routed out table; research, "What was not researched": "How a measurement page should look. That belongs to R16"). A measurement has its own page (the `Overview` plugin in `fairdm/core/measurement/plugins.py`, `measurement/measurement_overview.html`, from 018 and #687), the six shared editing pages and the delete page (FS-009, #410), a listing per type (015) and Measurements tabs on a dataset, a project, a contributor and a sample (023). Plugins attach to measurements like any record. A measurement is created from a dataset's Measurements tab and from a sample's page (US-5).
- **The researcher's own label is `local_id`, and it is not offered everywhere** (D16 and FR-002 of the old specification: "a label of the researcher's own devising", which "the form offers"). The field is `Measurement.local_id`, labelled "Local ID", at most 255 characters, indexed and not unique. `MeasurementForm` offers name, dataset, sample, image and tags and not `local_id`; `MeasurementChildAdmin.base_fieldsets` leaves it out too; and the list search (`SEARCH_FIELDS` in `fairdm/core/measurement/filters.py`) covers `name` and `uuid` only, while the record pickers search a measurement's local ID (FS-002). No decision records why.
- **The dataset filter offers the same public datasets to everyone** (FR-035 and US6 scenario 6 of the old specification: the dataset choices "MUST include those not publicly visible, so that a reader entitled to a private dataset can narrow by it"; D17's "the filter mixin offers every private dataset's name to anyone"). `MeasurementFilterMixin.dataset` and `.sample` are `RecordMultipleFilter` pickers at the public scope, so a visitor and a signed-in researcher are offered the same public records (`tests/test_core/test_measurement/test_filters.py`, `test_a_signed_in_editor_is_offered_the_same_datasets_as_a_visitor`). On a record's Measurements tab the scope is set for who the list is for (`RecordsTab.scope_filters`). Why: #542 (Autocomplete fields for records, people and organizations), whose rule is now FS-010's.
- **A right is a contribution level, not a permission object** (US4 scenarios 2 and 4 and FR-022, FR-024 of the old specification; R7 and D11 on `fairdm.core.utils.assign_perm`). Rights over a measurement come from a contribution level on the measurement, its dataset or the project above, read by the contributors' permission backend (FS-008). `fairdm.core.utils.assign_perm` still exists and a direct grant still reads back, but it grants nothing a level does not.
- **The quantity formatter is installed at startup** (R1's "Risk this raises": "The formatter is installed as an import side effect of a template tag module"). `fairdm/apps.py` sets `ureg.formatter = MyFormatter(registry=ureg)` when the app is ready, so a value renders the same outside a template. Why: the commit "install the quantity formatter at startup, not template import", D18 above.
- **`get_value()` tolerates an uncertainty it cannot apply** (R1 and D4: `get_value()` applies `plus_minus` wherever an uncertainty is recorded). It applies `plus_minus` only where the value supports it, and returns the plain value on a `ValueError` or `DimensionalityError`, so a negative uncertainty, or one in other units, still lets the measurement open. Why: #628 (Fix the sample address, generated forms, uncertainty display and edit form).
- **The demonstration types live in `demo/`** (D19: "`fairdm_demo/models.py` is in scope only for `ICP_MS_Measurement`'s two new fields"; R8). `ICP_MS_Measurement` is in `demo/models.py`, with `value` and `uncertainty` as `DecimalQuantityField`s in `microgram / liter`.
- **The form's dataset control is a picker** (D10: the "add another dataset" control wrapped with `reverse_lazy("admin:core_dataset_add")`). `MeasurementFormMixin` replaces the dataset field with `DatasetChoiceField(scope="edit")` and the sample field with `SampleChoiceField(prefer="dataset")` (FS-002); there is no "add another dataset" control and no reversed admin address. Why: #542.
- **A measurement carries a location and follows its dataset's publication** (none of the material above mentions either). `Measurement` has `location`, `location_elevation` and `location_uncertainty`, and an effective location that falls back to its sample's for a viewer who may open the sample (FS-017, from 030). Who may see a measurement reads its dataset's `published` flag as well as its visibility (`RecordVisibilityMixin.visible_to`, from 015 and 018; FS-008).
- **Moving a measurement is checked** (nothing above). `Measurement.clean()` refuses a change of dataset that leaves nobody to manage the measurement (`RecordAccess.refuse_move_without_manager`, FS-008).
- **The administration list can be narrowed by dataset, sample and type** (D17: "The administrative narrowing by dataset, sample and type is not implemented at all"). `MeasurementParentAdmin.list_filter` holds the type (`PolymorphicChildModelFilter`), the dataset (`DatasetListFilter`, every dataset through `all_objects`), the sample and `added`; `MeasurementChildAdmin` has the same less the type.

### The measurement page

- **The citation is in the Metadata viewer** (018 US4's "A citation is offered, and where the measurement has no DOI of its own the page suggests citing its dataset"). `get_citation_details()` still builds the citation and its "Cite the dataset" note, and `overview/page.html` hands both to the Metadata viewer (`<c-overview.formats>`); there is no citation panel (FS-009, FS-019).
- **The location panel is always drawn** (Clarification 2026-09-29: "A measurement shows its own location on the same kind of map, or its sample's when it has none of its own"; 018 US4 scenario 6: "**Given** no location of its own and a sample with none, **Then** no map is shown"). `overview.location` draws the panel in every case: a map of the measurement's own location or its sample's, or the panel without a map, saying that no location has been recorded for the sample or that the sample's dataset has not been published. Why: the rule that every panel a page has is shown (FS-009, Clarification 2026-09-30).
- **The notes panel is drawn only when there are notes** (Clarification 2026-09-30, FS-009's: "Every card a page has is shown, and says what is missing"; FR-044 of the old specification lists notes in the content column). `overview.notes` is wrapped in `{% if notes %}`. No decision records why.
- **The page's schema.org description calls a measurement a `Dataset`** (FR-056 of the old specification: "a sample and a measurement are each a schema.org `Thing` whose `additionalType` names its sample or measurement type"). `fairdm/contrib/formats/writers/jsonld.py` describes a measurement as a schema.org `Dataset` whose `measurementTechnique` is its type, and carries no result value. Why: #868 (Give DataCite JSON a landing page url, and align project and measurement JSON-LD), with #856 (Read a record's metadata in other formats).
- **The visibility test moved** (D18: `TestMeasurementViews.test_detail_page_renders`). The measurement's visibility tests are `TestOverviewFollowsItsOwnDataset` in `tests/test_core/test_measurement/test_plugins.py`; `test_views.py` now tests only `FormerAddressRedirect`.

### Listing samples and measurements by type

- **A listing also leaves out records in a private project** (Clarification Q4 and D1: "it shows published data, identically for every viewer"; research R1, R6). `DataTableView.get_queryset()` is `published().outside_private_projects().with_related()`, and the switcher's counts read the same. Why: #390 (Overview pages for people and organizations), which added `outside_private_projects()`.
- **A listing does not read its dataset's visibility, and a measurement's sample is linked by its dataset's publication alone** (D3 and its extension at review: "no link to a record the visitor cannot read"; research R2, R14). The rows of a dataset that is published and private are listed. The dataset column links its icon when the dataset is not private (`BaseTable.render_dataset`), as R14 decided; `MeasurementTable.render_sample` names and links the sample when the sample's dataset is published and no private project hides it, and otherwise writes "Unpublished", without reading the dataset's visibility. A record's own page opens to a visitor only when its dataset is public and published (`RecordVisibilityMixin.visible_to`, from 018), so a sample named on a listing may answer "not found". Which rule is the intended one is a question for the maintainer, to be settled with what "published" means for a dataset's records (FS-008, FS-016).
- **Export is offered on every listing** (Clarification Q9: "The current page offers eight export formats … They are removed"). `DataTableView` includes `RecordExportMixin`, and each listing's toolbar offers Export (FS-018). Why: #699 (Export the rows of any records table).
- **Listings scoped to a dataset, a project, a contributor and a sample exist in the same app** (Clarification Q3: "A dataset's own samples and measurements are a plugin on the dataset's page, which is R18's work"). They are 023's tabs, in `fairdm/contrib/collections/plugins.py`.
- **The switcher is a row of type tabs, one per registered type of the kind** (research R9: two lists, `sample_listings` and `measurement_listings`; D22's group headings; D26's "small button labelled 'Switch'"). `DataTableView.get_listing_entries()` returns one list, `type_entries`, of every registered type of the listed kind with its count of published records outside private projects, a type with none included, most numerous first, then by name, drawn as a row of tabs. Why: #656 (Head every sample and measurement table the same way, and underline the active tab) and #843.
- **The measurement listing's eager loading follows the location model** (research R3 and D13: `select_related("sample__dataset", "sample__location")`, three columns reading `sample.location`). Locations are fields on the record since 030 (FS-017). `get_queryset()` adds `select_related("sample__dataset__project")` and `with_effective_location(user)`, and `MeasurementTable`'s latitude and longitude read `effective_location`, the measurement's own point or its sample's where the viewer may open the sample.

### The Samples and Measurements tabs

- **Every registered type is offered on a tab, with a count of nought where the page holds none** (Clarification 2026-11-03: "Types with no records there are not offered"; "One type at a time"; FR-009 and scenarios 1.3 and 1.4 of the old specification). `all_types()` offers every registered type of the kind with its count, then the records of types no longer registered, and an address naming a registered type with no records answers 200. The page-specific empty texts in `record_lists/records.html` are drawn only when no type of the kind is registered at all; otherwise an empty table says "No <type> here yet". Why: #843 (Update django-mvp to 0.48.0 and django-mvp-tables to 0.2.0, and rework the record tables), a dependency update that changed this with the user documentation (`docs/users/datasets/browse-samples-and-measurements.md`) and no change to the specification.
- **On a project's and a contributor's tabs the rows do not name their dataset** ("Each row names its dataset where rows come from several"; FR-015 of the old specification; research R4). The dataset column there is the listings' icon column (`BaseTable.render_dataset`), unlabelled, and linked when the dataset is not private rather than when the viewer may open it. `type_rows()` annotates each row with `dataset_open`, which only a sample's Measurements tab reads, through `DatasetColumn`. A dataset's own tab, whose rows all belong to it, shows the same icon column, since `RecordsTab` hides only the bookkeeping columns. The maintainer decided on 2026-12-16 that the unlabelled icon link to the dataset on a project's or contributor's rows is the intended form, so the clarification "Each row names its dataset where rows come from several" and FR-015 no longer hold.
- **The Contributors tab comes before Samples** ("Tab order": "This specification assumes those come after"). The Contributors tab is registered with `order=150` (`fairdm/contrib/contributors/plugins/tab.py`), before Samples (300) and Measurements (400).
- **A person's Projects and Datasets tabs list public records only** (Clarification 2026-11-03 and "Whose records a contributor's page shows, to whom", which apply 032's rule, now FS-010's; the old specification's Assumptions said contributor pages "show the same public records to every viewer"). Ruled by the maintainer on 2026-12-16 (FS-010): a person's Projects and Datasets tabs list public records to every viewer, the person included, and FS-010's rule for a list of one person's records stands for the Samples and Measurements tabs, as `RecordsTab.viewer()` and `scope_filters()` do.
