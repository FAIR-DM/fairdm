# FS-014 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/006-core-measurements/research.md (one-to-one; R3 and R5 bear on FS-015 too, R7 on FS-008)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/015-browsing-portal-samples/research.md (the opening, R1, R2, R3, R6, R7, R9, R10, R11 and R14: how the listings are built, for samples and measurements alike, so also FS-013's; R4, R5 and R8 are FS-015's, R13 is FS-016's, and R12 went with the story the consolidation retired)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/023-shared-record-list-tabs/research.md (one-to-one; the tabs list samples and measurements alike, so it is also FS-013's)

Each section below keeps its own numbers. A D-number refers to the decisions section of the same topic in [decisions.md](decisions.md). In the section from 006, FR numbers refer to the old 006 specification; in the section from 015, FR numbers refer to the old 015 specification, and `plan.md`, `tasks.md`, `data-model.md` and `quickstart.md` were its build files, which are not kept.

## The measurement record

From 006. Eight questions the plan depended on. Each was settled against the running code rather than by
reading, and the commands that settled them are named so anyone can repeat them.

### R1 — How a value with an uncertainty should be rendered

**Question.** FR-038 requires a measurement to render its value with its uncertainty and its units.
`print_value()` currently builds the string itself and reads an attribute that does not exist.

**Finding.** The framework already renders this correctly, and better than the model does. Pint's
`Quantity.plus_minus()` returns a `Measurement`, and `fairdm/templatetags/fairdm.py` installs a
formatter on the unit registry whose `format_uncertainty` and `format_measurement` produce exactly
the wanted shape. Measured:

```
(5.0 * ureg.meter).plus_minus(0.3)
  str(...)  -> '5.00 ± 0.30 m'
  .value    -> <Quantity(5.0, 'meter')>
  .error    -> <Quantity(0.3, 'meter')>
  hasattr('err') -> False
```

**Decision.** `print_value()` does not build a string. It returns `str(self.get_value())` and lets
the registry's formatter do the work, which also keeps one definition of how a quantity looks rather
than two that can drift. The `err` branch is removed rather than corrected — it was never a typo for
`error`, it was a second renderer nobody needed.

**Risk this raises.** The formatter is installed as an import side effect of a template tag module
(`ureg.formatter = MyFormatter(registry=ureg)` at module scope). Django imports template tag modules
lazily, when a template first loads them, so a value rendered outside a template — in an export, in
an API response, in a management command — can get pint's default `(5.00 +/- 0.30) meter` instead.
The registration belongs somewhere loaded at application startup. The plan carries this as its own
task; it is a real defect and it is what makes the requirement testable outside a template.

### R2 — How to narrow by a range of dates

**Question.** FR-034 requires narrowing by a range of measurement dates. The existing test for this
is skipped with the note "PartialDateField filtering requires investigation - field validation
complex".

**Finding.** It is not complex, and the field is not the problem. `MeasurementDate.value` is a
`PartialDateField` (dates may be a year, a year and month, or a full date). Range lookups work:

```
stored: ['2023-01', '2024-05-04', '2025']
value__gte='2024-01-01'          -> 2 rows
value__lte='2024-12-31'          -> 2 rows
value__gte=PartialDate('2024-01-01') -> 2 rows
value__gte=datetime.date(2024,1,1)   -> ValidationError
```

**Decision.** The filter passes a string or a `PartialDate`, never a `datetime.date`. That rules out
`django_filters.DateFilter`, whose form field cleans input to a `date` before it reaches the
queryset — which is what the skipped test actually hit. The date-range filters use a character
filter that hands the value through, validating the partial-date format on the way.

### R3 — Putting the mixins into what the registry generates

**Question.** FR-028 requires a measurement type supplying neither a form nor a filter set to
receive the mixins' behaviour anyway. Nothing does this today.

**Finding.** The pattern exists for samples and is documented in place. `FormFactory` has
`get_base_form_class()` (`fairdm/registry/factories.py:172`), which returns
`type("SampleFormBase", (SampleFormMixin, ModelForm), {})` for a sample type, because the form mixin
is a plain mixin and needs `ModelForm` mixed in. `FilterFactory` has `get_base_filterset_class()`
(`:479`), which returns `SampleFilterMixin` directly, because that mixin is already a `FilterSet`
subclass and needs no wrapping.

**Decision.** Add the measurement branch to both, matching each shape: the form mixin is wrapped
with `ModelForm`, the filter mixin is returned as it stands once R4 has made it a `FilterSet`.

### R4 — Why the filter mixin currently carries nothing

**Question.** FR-026 requires every filter the mixin declares to reach a filter set that inherits
it. The mixin declares none, and the concrete filter set that declares them all is out of scope.

**Finding.** The sample side hit the same wall from the other direction and solved it. Its docstring
records the reason: django-filter's metaclass collects declared filters from the class body and from
bases carrying `declared_filters`, which a plain Python class never has. So `SampleFilterMixin` is a
`django_filters.FilterSet` subclass whose `Meta` deliberately carries **no** `model` — setting one
would make the metaclass generate a full, unused filter set every time the class or any subclass is
defined.

Measured on the measurement side: a filter set built from `MeasurementFilterMixin` alone carries
`['dataset', 'sample', 'polymorphic_ctype']` and nothing else.

**Decision.** `MeasurementFilterMixin` becomes a `FilterSet` subclass with a model-less `Meta`, and
the filters move onto it from the concrete class. `Meta.fields` stays as a convenience list a
subclass's own `Meta` extends, which is how the demo's filter sets already use the sample one.

### R5 — Collapsing the two administrative base classes

**Question.** FR-045 requires one administrative class for the record and one base beneath it.
There are two of each.

**Finding.** `fairdm/core/measurement/admin.py` holds the configured pair: `MeasurementChildAdmin`
(inlines, fieldsets, autocomplete, read-only fields) and `MeasurementParentAdmin`, which is the one
actually registered and which discovers child models from the registry. `fairdm/core/admin.py` holds
a two-attribute `MeasurementAdmin` and a second `MeasurementParentAdmin` whose registration is
commented out and which discovers child models by walking subclasses instead.

The registry refers to the wrong pair twice: `config.py:377` validates a supplied admin against the
stub, and `factories.py:803` generates from it. Supplying the configured class to a configuration is
refused, with a message naming the stub. Nothing else imports either.

The demo's own admin classes inherit the configured base directly, which is why the defect is
invisible in the demo portal and why the registry tests pass — those tests import the stub under the
name `MeasurementChildAdmin` (`tests/test_registry/test_config.py:641`), so they assert against the
wrong class by construction.

**Decision.** Delete both classes in `fairdm/core/admin.py`, repoint the two registry references at
`fairdm.core.measurement.admin.MeasurementChildAdmin`, and correct the refusal message to name it.
The registry tests are rewritten to import the real class, which is what makes them fail if this
regresses.

### R6 — Which measurement types the type filter should offer

**Question.** FR-032 requires the type choices to be the registered measurement types.

**Finding.** The filter draws content types from a fixed list of two application labels
(`filters.py:151`). The measurement record's own label is `measurement`, so the base is absent; every
unrelated record in those two applications is present; and a portal's own types never can be. The
registry already answers this question for the administrative interface, which calls
`registry.measurements` and gets the registered model classes back.

**Decision.** The filter derives its choices from `registry.measurements` through
`ContentType.objects.get_for_models`, so a portal's own types appear and nothing else does.

### R7 — Whether the disabled permission tests describe a real problem

**Question.** Thirteen tests are switched off, with three distinct reasons, all deferring to a
specification that does not exist.

**Finding.** Two of the three reasons are false today. Granting view, change and delete on a dataset
gives all four corresponding rights over its measurements; a user holding nothing holds nothing;
creating a measurement whose sample belongs to another dataset succeeds.

The third reason was true and is now handled elsewhere. Guardian's own `assign_perm` raises when
handed a polymorphic subclass instance, because the permission is defined on the base record in a
different application. The framework's `fairdm.core.utils.assign_perm` normalises the instance
first, and with it the grant reads back — work that landed with the sample record.

**Decision.** The tests are re-enabled against `fairdm.core.utils.assign_perm`. The three that were
written against guardian's shortcut are rewritten rather than un-skipped, since the entry point they
used is the wrong one for this framework.

### R8 — What a framework measurement type carrying a value should look like

**Question.** FR-039 requires at least one measurement type distributed with the framework to
nominate a value and record an uncertainty, so the path is exercised.

**Finding.** No type does today. The framework already wraps django-pint's quantity fields in
`fairdm/db/fields.py` and re-exports them from `fairdm.db.models`, which is the same module the
measurement models already import their fields from, so no new dependency is involved.

Of the three demo types, `ICP_MS_Measurement` is the natural home: it already carries a
`concentration_ppb` and an `uncertainty_percent`, so it is the one whose science asks for the
convention.

**Decision.** `ICP_MS_Measurement` gains a `value` and an `uncertainty` as quantity fields. The
existing `concentration_ppb` and `uncertainty_percent` stay — they are what a portal's own type
looks like before it adopts the convention, and keeping both makes the demo show the difference.
The migration is additive and both fields are optional, so no existing row needs a value.

### What was not researched, and why

- **The unit library's API beyond `plus_minus`.** The convention needs one call and it is already in
  use. Widening it is out of scope.
- **Whether the value convention should be enforced rather than optional.** Settled in the
  specification: a type nominating no value reports its name, and that is a normal state.
- **How a measurement page should look.** That belongs to R16.

## Listing samples and measurements by type

From 015. Phase 0 output. Each item resolves one technical unknown left open by `plan.md`'s Technical
Context, or records the codebase fact the design decision rests on. Judgement calls with a "why"
long enough to matter belong in `decisions.md`, not here — this file is about what the code
already does and what the framework already offers.

### R1 — Where the publication filter lives

**Question**: FR-011 needs "record if and only if its dataset is published" applied identically
everywhere a listing reads records. Where should that live so it cannot be bypassed by a future
caller?

**Finding**: `Dataset` already has this exact shape for `visibility` — `DatasetManager.get_queryset()`
excludes `PRIVATE` at `fairdm/core/dataset/models.py:182-183`, and `Dataset.objects` is the default
manager, while `Dataset.all_objects` is the explicit escape hatch used by admin and staff-facing
code (`fairdm/core/dataset/admin.py:227`). `Sample` and `Measurement` have no equivalent today —
their managers filter nothing (`fairdm/core/sample/managers.py`, `fairdm/core/measurement/managers.py`).

**Decision**: add `published()` **queryset methods**, not manager-level default filtering, on
`SampleQuerySet` and `MeasurementQuerySet` (`Sample.objects.published()`,
`Measurement.objects.published()`). Not a new default manager, for two reasons: (1) unlike
`Dataset.objects`, `Sample.objects`/`Measurement.objects` are read throughout the codebase — the
API viewsets, the admin, the demo — and are not safe to narrow by default without a wider audit
this feature does not own (FR-006: "nothing outside the listings specified below MUST read the
flag"); (2) a queryset method composes cleanly with the registry-generated filterset's `.qs`
without fighting a default-manager override, and is grep-discoverable as exactly what a collection
view calls. `Measurement.objects.published()` filters on `dataset__published`, its own dataset —
never `sample__dataset__published` (FR-012, D3).

### R2 — How to suppress a name and a link without hiding the row (FR-013, D3)

**Question**: a measurement's sample may belong to an unpublished dataset. The row stays; the
sample's name and the link to it must disappear.

**Finding**: the column already exists in both halves, and neither is what a first reading suggests.
`MeasurementTable.sample = tables.Column(linkify=True)` (`fairdm/contrib/collections/tables.py:128`),
and `render_sample` is **already defined** at `tables.py:145-147`:

```python
def render_sample(self, value):
    sample_type = value.get_real_instance_class()
    return sample_type._meta.verbose_name
```

So the cell today shows the sample *type's* verbose name rather than the sample's own name, wrapped
in an anchor. A render method cannot suppress that anchor: django-tables2 composes the link *around*
whatever the method returns — django-tables2's `django_tables2/rows.py:197`,
`return bound_column.link(content, **render_kwargs) if bound_column.link else content` — and
`django_tables2/columns/base.py`'s `LinkTransform.compose_url` builds the href from the record via
`get_absolute_url()`, never from the returned string. Returning a placeholder would remove the name
and leave `<a href="/samples/<uuid>/">` in the row.

**Decision**: drop `linkify=True` from the column declaration and **replace the body of the existing
`render_sample`** — not add a second method, and not preserve the verbose-name output. The new body
reads `value.dataset.published` (a cache hit, not a query — see R3) and returns either an anchor
built with `django.utils.html.format_html` around `value.get_absolute_url()`, or a `gettext_lazy`
placeholder string when the sample's dataset is unpublished. The FR-013 test asserts that the
response body carries no href to the unpublished sample's absolute URL, not merely that its name is
absent. No new field or annotation is needed. `BaseTable.dataset` is declared `linkify=True` in the
same way and needs the same treatment — see R14.

### R3 — Keeping the query count flat (FR-020, SC-006)

**Question**: the publication check and the FR-013 suppression must not add a per-row query.

**Finding**: `MeasurementQuerySet.with_related()` already does `select_related("sample", "dataset")`
(`fairdm/core/measurement/managers.py`, ~line 68). `SampleQuerySet.with_related()` selects
`dataset`, `dataset__project`, `location`. Neither currently selects the *sample's* dataset from a
measurement queryset. Nor the sample's *location*, and that matters more than it first appears:
`MeasurementTable` declares three columns reading through it — `latitude` (accessor
`sample.location.x`), `longitude` (`sample.location.y`) and `location` (`sample.location`,
`linkify=True`) — against a `ForeignKey` at `fairdm/core/sample/models.py:111`. Nothing in the
plan loads it, so a 20-row page issues 20 extra queries and SC-006's flat-query assertion fails on
the measurement listing.

**Decision**: the eager loading lives in `DataTableView.get_queryset()`, which chains
`.published().with_related()` onto `super().get_queryset()` — never off the bare default manager,
see R6 for why that difference is not cosmetic — and then adds
`.select_related("sample__dataset", "sample__location")` for a measurement type, so both
`value.dataset.published` in R2's `render_sample` and the three location-backed columns are cache
hits rather than queries.

**Not in `with_related()`, and not in `published()`.** `with_related()`'s docstring
(`fairdm/core/measurement/managers.py:40-53`) says it deliberately does not prefetch deep nested
relationships — "Views requiring deep nested data should chain additional select_related calls" —
so widening it would break a documented contract for every other caller to serve one listing.
`published()` stays a bare filter because it is also called to scope generated filter choice lists
(R7), where these joins fetch columns nothing reads. The view is the only place that knows it is
about to render those three columns, so it is the place that asks for them.
`MeasurementTable.__init__`'s `data.prefetch_related("sample")` becomes redundant
once the view selects the sample, and currently double-fetches it — remove it in the same task that
changes the queryset. This is verified by an explicit `django.test.utils.CaptureQueriesContext` test
per FR-020/SC-006, covering **the measurement listing as well as the sample listing** — not inferred
from code reading alone (Article I).

### R6 — Building the listing's queryset and filterset together (FR-029–031)

**Question**: FR-031 requires the publication filter applied "before the publication rule is
relaxed in any way" — search and filtering must never widen past it.

**Finding**: `DataTableView` today (`views.py:12`) sets no `get_queryset()` at all, so
`MultipleObjectMixin.get_queryset()` reads `self.model._default_manager.all()` — the unfiltered
default manager — and `BaseFilterView.get()` builds the filterset directly from
`self.get_queryset()`. `FilterFactory`-generated filtersets (`fairdm/registry/factories.py:348-426`)
build a `Meta.fields` list straight off local model fields; they never receive a pre-filtered
queryset argument other than the one `django_filters.views.BaseFilterView` passes them.

**Decision**: `DataTableView.get_queryset()` is added, and it narrows **what `super()` returns** —
`super().get_queryset().published().with_related()` (R3) — never a queryset built from scratch off
the manager. That distinction is load-bearing precisely because the view declares no `get_queryset`
today: `super()` is the shell's own chain, and that chain is where `SearchMixin` and
`BaseFilterView` do their work. Writing `self.model.objects.published()` instead reads as
equivalent, silently drops both, and disables search (US-3) and filtering (US-4) while every
publication test still passes. Because django-filter's `FilterSet(queryset=...)` filters
*on top of* whatever queryset it is given (`django_filters/filters.py` — a `ModelChoiceFilter`'s
own `queryset` for building choice lists is separate and must also be scoped, see R7), narrowing
this base queryset is sufficient for FR-031: nothing downstream can add rows back.

### R7 — Filter choice lists must not leak unpublished values (FR-030)

**Question**: `FilterFactory._get_smart_filters` (`factories.py:428-487`) gives a FK field a
`ModelChoiceFilter(queryset=related._default_manager.all())` — the related model's *unfiltered*
default manager, independent of the listing's own queryset.

**Finding**: confirmed by reading `factories.py:428-487` directly — the generated filter's choice
queryset is a fresh call to the related model's default manager, not derived from the table's rows.
For a Sample/Measurement FK field pointing at, e.g., another sample or a controlled vocabulary
concept, this could surface a value that exists only on an unpublished record.

**Decision**: this is in scope for FR-030 only where the related model is Sample, Measurement, or
Dataset (the models this feature governs) — a vocabulary `Concept` choice list is not scoped by
publication, because concepts are shared reference data, not owned by one dataset. Where
`FilterFactory` builds a `ModelChoiceFilter` against `Sample`, `Measurement`, or `Dataset`, its
`queryset=` argument must be the published-only queryset (R1), not the bare default manager. This
is a targeted change inside `_get_smart_filters`, gated on `issubclass(related_model, (Sample,
Measurement)) or related_model is Dataset`, not a blanket rewrite of the factory's behaviour for
every FK in the framework (Article II — narrowest change satisfying the requirement).

### R9 — The switcher control (FR-042–047)

**Question**: every listing needs a control offering every other registered type's listing,
grouped by kind, current one marked, opened unnarrowed (D6).

**Finding**: `DataTableView.get_context_data()` already builds an equivalent list by hand
(`views.py:44-62`) — `available_collections`, a list of dicts with `name`, `verbose_name`, `url`,
`slug`, `is_current`, reversing `f"{slug}-collection"` inside a `try/except NoReverseMatch`. This is
the right shape, built the wrong way (string concatenation of a URL name that is about to change,
FR-049) and not grouped by kind (FR-043).

**Decision**: keep the hand-built list approach — it is simpler than forcing this into flex_menu
(Article II; a per-request, non-global, two-group list has no need for a tree with checks,
`extra_context`, and process-global caching). Rebuild it as two lists (`sample_listings`,
`measurement_listings`), each entry `{name, url, is_current}`, built from `registry.samples`
/`registry.measurements` and `reverse(f"{config.get_slug()}-list")` (new name, R-equivalent to D7),
guarded by the same `NoReverseMatch` pattern already in place. FR-047 (no journey to nowhere) is
satisfied by only rendering the control's markup when the combined list has more than one entry —
a template-level check, not a view-level one, keeping the view logic identical regardless of
portal size.

### R10 — URL naming migration (D7, FR-049)

**Question**: move from `<slug>-collection` to `<name>-list`, matching `project-list`/`dataset-list`.

**Finding**: `DataTableView.get_urls()` (`views.py:110-148`) generates both the path and the name in
one place; nothing else in the codebase constructs a `-collection` URL name by string formatting
except the view's own `get_context_data` (R9) and `CollectionRedirectView` (deleted, US-6). Grep
confirms no template or test references the old name.

**Decision**: change the `name=f"{slug}-collection"` literals in `get_urls()` to
`name=f"{slug}-list"`. Because two different registered types could theoretically produce the same
slug only if they share a `model_name`, which Django's app registry already forbids across apps
sharing a label — FR-050's "refused at import" duplicate-address check is implemented as an explicit
check in `get_urls()` (or in registry validation) raising `ImproperlyConfigured` naming both models
if two slugs collide, since Django's own `path()` would otherwise silently let the second shadow the
first.

### R11 — Empty-state rendering actually works (FR-018, gap found in exploration)

**Question**: exploration found the table-view empty state never renders today —
`table.empty_text` defaults to `None` and nothing sets it, `table.context.create_url` and
`table.context.page.icon` are read by the shared partial but never published by
`MVPTableViewMixin`/`PageMixin`.

**Finding**: confirmed at `mvp/templates/django_tables2/bootstrap5-mvp.html:61-76` and
`PageMixin.get_page_context()` (`mvp/views/base.py:188-193`, which emits no `icon` key at all).

**Decision**: two hooks, not one, because in the resolved shell template `empty_text` only *gates*
the block — the words the reader actually sees come from somewhere else.
django-mvp's `mvp/templates/django_tables2/bootstrap5-mvp.html:61-76` guards
the block with `{% if table.empty_text %}` and then renders `table.context.empty_state.heading` and
`table.context.empty_state.message`, published by `MVPListViewMixin` as
`empty_state_heading = _("There's nothing here yet")` and
`empty_state_message = _("You haven't added any records yet. Click the button below to get started.")`.
Setting only `empty_text` therefore turns the block on and shows the shell's authoring copy, which
is wrong for a public read-only listing and does not satisfy FR-018.

So: set `Meta.empty_text` (or pass `empty_text=` at construction) to enable the block, **and**
override `empty_state_heading` / `empty_state_message` on `DataTableView` with strings written for a
public listing, built from `model_config.get_verbose_name_plural()`. Both are translatable per
FR-021, so `gettext_lazy` with `%(type)s` interpolation, not string formatting on a lazy proxy at
class-definition time. The FR-018 test asserts the rendered words, not the presence of the block —
an assertion on the block alone passes while the reader is told to click a button that does not
exist. `create_url` is not needed for a read-only listing with no create action, so that half of the
partial's gap is irrelevant here; `page.icon` absence just falls back to the partial's own
`"search"` default, which is acceptable and needs no `PageMixin` change (Article II — fix only what
this feature's acceptance criteria require).

### R14 — The dataset column when a published dataset's metadata is private (FR-013, D3)

**Question**: publication and visibility are independent by design (D2), and `visibility` defaults
to `PRIVATE`, so the ordinary state of a freshly published dataset is published-and-private. Every
listing row carries a dataset column. What does it render when the dataset's own page will refuse
the visitor?

**Finding**: the rows are correct and the column is not. `DatasetManager.get_queryset()`
(`fairdm/core/dataset/models.py:182-183`) excludes `Visibility.PRIVATE`, but a listing filters on
`dataset__published=True` through a JOIN, which never passes through that manager — which is exactly
what the spec asks for: publication is independent of visibility and is the sole test for a record's
presence in a listing (US-1 Acceptance Scenario 5, and Key Entities: "It is the sole test for a
record's presence in a listing"). The column, though, is
`dataset = tables.Column(linkify=True, orderable=False, verbose_name=False)` with an existing
`render_dataset` returning `icon("dataset")` (`fairdm/contrib/collections/tables.py`). It shows no
name, so nothing is leaked there — but per R2, `linkify` wraps the icon in an anchor regardless of
what the render method returns, so every row emits the address of a page the visitor is refused.

**Decision**: the same defect R2 fixes on the sample column, one relation over, and settled the same
way rather than by changing which rows appear. D3's rule already reads "where a row would name or
link a record whose own dataset is not published, it shows neither the name nor the link"; the
dataset column extends it by one word — no link to a dataset that is not **readable**, meaning
`visibility` is `PRIVATE`. So `BaseTable` drops `linkify=True` from the dataset column and
`render_dataset` builds the anchor itself with `format_html` around `get_absolute_url()` when the
dataset is readable, returning the bare icon when it is not. The rows are untouched, so the approved
rule in FR-011/FR-012 stands exactly as the maintainer settled it. Recorded in `decisions.md` as an extension
of D3.

`visibility` is already loaded by the `select_related("dataset")` R3 specifies, so this costs no
query. The test is a published-but-private dataset: its records appear in the listing, and the
response carries no href to that dataset's page.

## The Samples and Measurements tabs

From 023. Read against `main` at v0.5.0 and the approved sketch. There is no `planning-notes.md`.

### R1. Which records each page lists

Every rule is already a queryset in the repository, so the tab composes them and adds no
visibility logic of its own.

- **Visibility**: `RecordVisibilityMixin.visible_to(user)` (`fairdm/core/managers.py`) on samples
  and measurements decides per record by its own dataset, gives a level held on the record, its
  dataset or the project above, and reads portal-wide rights. `visible_to(None)` is
  `released_to_everyone()`: public, published, and no private project above. That is exactly
  FR-029's "released".
- **Dataset**: `filter(dataset=obj)`. **Project**: `filter(dataset__project=obj)`.
- **Contributor**: `Contributor.credited_object_ids(Sample|Measurement)` gives direct credits,
  stored under the concrete subclass's content type. Credits on datasets and projects are
  contributions on those records; `Dataset.all_objects` and `Project.objects` must be used, since
  `Dataset.objects` leaves private datasets out and a person's own page lists them. An organization
  adds `dataset__project__owner=obj`.
- **Viewer**: the request user on a dataset or project; on a contributor's page the request user
  only when it is that person, `None` otherwise (032's rule for a list of one person's records, now FS-010's).
  An organization never "views its own page", so it is always `None`.

**Decision**: a `scope()` per page kind returning the unfiltered association, and
`visible_records() = scope().visible_to(viewer)`. The sketch's code already has this shape and is
kept.

### R2. Empty, and no access

There is no not-published state (decisions D2). A dataset's tabs are offered only to a viewer who
may see its records; anyone else finds no tab and a 404. A project or a contributor whose records
the viewer may not see is simply empty, the same as one with none.

### R3. Filter choices scoped to the viewer and the page

`PublishedChoicesMixin` (`fairdm/registry/factories.py`) narrows every related-record filter of a
listing to published records, after the filter mixins' own `__init__` has assigned their choice
lists. It is the right mechanism and the wrong rule here: a team member and a person on their own
page see unpublished records, and every listing-wide choice would also offer records from outside
the page.

**Decision**: a sibling mixin built the same way, applied by the tab instead of
`PublishedChoicesMixin`. Each related-record filter's queryset is narrowed to the records that the
tab's visible rows point at through that filter's field: `queryset.filter(pk__in=rows.values(field))`.
A dataset filter therefore offers the datasets of rows the viewer can see, and a sample filter the
samples of those rows that the viewer may also see. A filter on a model visibility says nothing
about is left alone, as the existing mixin does. `applied_to` stays idempotent per class; the rows
are passed at instantiation, so no class is made per request.

### R4. A measurement's sample, and each row's dataset

The sketch decided openability per dataset with a set of all openable dataset ids, which grows with
the portal and misses a sample opened by a credit on itself.

**Decision**: annotate the table's queryset with `Exists` subqueries: `dataset_open` against
`Dataset.all_objects.visible_to(request.user)` and, for measurements, `sample_open` against
`Sample.objects.visible_to(request.user)`. The columns render a link, the plain name, or `—` from
the annotation. The request user, not the list's viewer, decides links: a person's page lists
released records, but a staff member reading it may still open a dataset. Query count stays flat.

### R5. The tab stays marked on a type's own address

`PluginRegistry.configure_tab` (`fairdm/contrib/plugins/registration.py`) builds each tab as a
flex_menu `MenuItem` with one `view_name`; flex_menu's `match_url` compares it to the resolved view
name exactly. A plugin's own additional addresses (`extra_views`, named `<plugin>-<child>`) are
therefore never marked either: the Contributors tab loses its mark on its add and edit pages today.

**Decision**: the tab item is marked for the plugin's own view name and every name the plugin's
`get_urls` mounts. A `MenuItem` subclass in `fairdm/contrib/plugins/menus.py` holds the set of
names and overrides `match_url`. The type address is mounted through `get_urls` as today, named
`<plugin>-type`, so it is in the set. The sketch's rewriting of the resolved view name goes.

### R6. The breadcrumb trail

`DataTableView.get_context_data` (`fairdm/contrib/collections/views.py`) replaces the whole `page`
dict that `MVPViewMixin.get_page_context` (django-mvp `mvp/views/base.py`) builds, to set a title.
That drops `breadcrumbs`, which `Plugin.get_breadcrumbs` supplies.

**Decision**: `DataTableView` sets its title through `get_page_title()` and leaves `page` alone.
The portal-wide listings keep their title and now carry whatever trail their view declares, which
is none. The tab overrides nothing for the trail.

### R7. Where the plugins live

The tab reuses `DataTableView` and the type tables, which belong to `fairdm.contrib.collections`.
That app is installed after the four core record apps, and its own `plugins.py` is discovered by
`autodiscover_modules("plugins")` (`fairdm/apps.py`).

**Decision**: the module becomes `fairdm/contrib/collections/plugins.py`. The import from the
contributors app's plugin package goes.

### R8. The type switcher

The approved sketch uses django-mvp's `c-mvp.dropdown` with a `button` slot holding the heading,
and daisy-cotton's `c-menu` items, inside a container boosted with `hx-target="main"
hx-select="main" hx-swap="outerHTML"`. htmx 2 is already on every page. Nothing on the server
changes for the boost. Kept as approved.

### R9. Overview counts and the tabs

Both overviews count through `visible_to(request.user)`, so their figures always equal the tabs'
totals (decisions D2). The dataset overview's charts and spatial coverage read the same querysets,
so on a dataset whose records the viewer may not see they draw nothing; the two figures are left
out of the strip.

### R10. Query counts

`django_assert_num_queries` is used for list pages already (`tests/test_contrib/test_collections`).
Per-page work in the tab: the type counts (one query), the not-published check (one, only when
empty), the table page, the annotations (subqueries, no extra queries), the paginator count, the
filter set's choice querysets (lazy, rendered once each).

### What already exists

| Piece | Where the search stopped |
|---|---|
| Which records a viewer may see | this repo: `RecordVisibilityMixin.visible_to`, `released_to_everyone` |
| A contributor's direct credits | this repo: `Contributor.credited_object_ids` |
| The type table, filter set and search | this repo: registry `get_table_class`, `get_filterset_class`, `DataTableView` |
| Counting records per type | this repo: `DatasetOverview.get_record_types` counts per type for the chart; the tab's `type_counts` also needs the registry entry and the order, so it stays, and the plan reuses one helper for both where the shapes match |
| Choice scoping after the mixins' `__init__` | this repo: `PublishedChoicesMixin` is the pattern; the new mixin is its sibling |
| Openable link per row | Django: `Exists` annotation |
| The tab staying marked | new code: flex_menu matches one view name only |
| The dropdown and menu | installed: django-mvp `cotton/mvp/dropdown/index.html`, daisy-cotton `cotton/menu/item.html` |
| Swapping the page in place | installed: htmx 2 `hx-boost` |
| Empty and not-published panels | installed: django-mvp `cotton/mvp/page/list/empty.html` |
| Development data | this repo: `demo/seed/` and its `seed_*` commands |
