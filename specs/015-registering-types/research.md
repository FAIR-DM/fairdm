# FS-015 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/002-fairdm-registry/research.md (one-to-one)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/005-core-samples/research.md (the opening and R4; R4 is also FS-013's; R1 and R3 are FS-007's and R2 FS-008's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/006-core-measurements/research.md (the opening, R3, R4, R5 and R6; R4 and R6 are also FS-014's; the rest is FS-014's and FS-008's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/015-browsing-portal-samples/research.md (the opening, R4, R5, R8, R9 and R10; R5 and R9 are also FS-013's and FS-014's; the rest is FS-013's, FS-014's and FS-016's)

Each section below keeps its own R-numbers and D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 002 (the registry), 005 (samples), 006 (measurements), 015 (browsing samples and measurements by type) and 018 (overview pages). A section one of them cites that is not in this file is in FS-013 for 005, FS-014 for 006, FS-013, FS-014 or FS-016 for 015, and FS-009 for 018; one about credit and access is in FS-008, and one about what every record carries in FS-007.

## Registering a type and generating its components

From 002.

Dated 2026-08-17, for the rewritten specification. Everything here was verified in this repository
or in the installed dependency source, and each finding names where.

### Django's own precedent for the accessor shape

`ModelFormMixin.get_form_class()` (`django/views/generic/edit.py:88-108`) returns `self.form_class`
when one is set, and otherwise calls `model_forms.modelform_factory(model, fields=self.fields)`. It
does this on every request, with no caching anywhere in the path.

Two things follow. The method-with-fallback shape this feature needs is Django's own, not a variation
on it, so a portal developer meets it already knowing how it behaves. And per-request regeneration is
normal in Django rather than something to design around.

The same method carries the precedent for refusing ambiguous configuration:

```python
if self.fields is not None and self.form_class:
    raise ImproperlyConfigured(
        "Specifying both 'fields' and 'form_class' is not permitted."
    )
```

### Measured cost of generating components

Measured in this repository against the demo models, 200 repetitions per figure, medians.

| What | Cost |
|---|---|
| table + filter set, six-field model | 0.18 ms |
| table + form + filter set, six fields | 0.61 ms |
| table + form + filter set, ten fields | 1.08 ms |
| all six components, widest demo model | 0.68 ms |
| rendering a twenty-cell table fragment, same process | 0.12 ms |

Cost is roughly linear in field count, about 0.1 ms per field per component. A real list page renders
far more than twenty cells, so generation is low single-digit percent of a page at worst. This is
what settled the no-caching decision, recorded as D1 in `decisions.md`.

### Measured cost of registration-time validation

| What | Per configuration | 100 models |
|---|---|---|
| existence check on the first path segment only | 0.0046 ms | 0.46 ms |
| existence plus every segment of every related path | 0.0069 ms | 0.69 ms |

A single `Model._meta.get_field()` call costs 0.14 microseconds, which is why walking whole paths is
close to free. Strict validation for 250 registered models costs 1.7 ms. Startup cost is not a reason
to weaken validation, which settled D4.

### Path resolution

Django exposes the separator as `django.db.models.constants.LOOKUP_SEP` rather than a literal `"__"`.
Walking a path means calling `_meta.get_field(segment)` and stepping to `field.related_model` for
every segment but the last. A segment whose field has no related model, followed by further segments,
is an invalid path rather than an error to swallow.

### What each component library needs

- **Forms**: `django.forms.models.modelform_factory(model, form=..., fields=...)`.
- **Tables**: `django_tables2.table_factory(model, table=..., fields=...)`.
- **Filter sets**: `django_filters.filterset.filterset_factory(model, fields=...)`. Filter type per
  field is the library's decision unless overridden.
- **Serializers**: DRF has no factory. A serializer class is built with a `Meta` naming the model and
  fields.
- **Import and export**: `import_export.resources.modelresource_factory(model, resource_class=...)`.
- **Admin**: a `ModelAdmin` subclass built with `list_display` and related options. For a polymorphic
  child model the base class must be the framework's child admin for that hierarchy, because
  django-polymorphic's parent and child admins are not interchangeable.

All six libraries are hard dependencies (`pyproject.toml`), including `djangorestframework` at line
80 with nothing marking it optional. No generation path needs to handle one being absent, which
settled D11.

### Fields that must stay out of the default list

Django's admin rejects a many-to-many field with an explicit `through` model in `list_display` and
related options, check `admin.E013`. A generated admin including such a field fails to load, so the
default field list has to exclude it. The remaining exclusions are the framework's own plumbing:
`id`, polymorphic type columns, multi-table inheritance pointers, `auto_now` and `auto_now_add`
fields, anything with `editable=False`, and reverse relations.

### When Django system checks actually run

`BaseCommand.execute()` calls `self.check()` (`django/core/management/base.py:461`). `django.setup()`
does not. A check therefore runs for `manage.py` commands and never on a plain WSGI or ASGI boot,
which is why validation belongs at registration and not in a check. This settled D4.

### Presentation is not this feature's concern

The previous specification required Bootstrap 5 and a `django_tables2/bootstrap5.html` template. The
framework depends on `crispy-tailwind` and the constitution's Article XIV requires the shared
application shell built on Tailwind and daisyUI. Rather than restate the requirement for Tailwind,
the rewritten specification says nothing about styling, because pinning a stylesheet here would make
a theme change a registry change. Recorded as D7.

### Open questions

None. Every question raised during the audit was settled and recorded in `decisions.md`.

## The sample and measurement bases, and the form and filter a type inherits

From 005. Four questions the specification deferred, settled against primary sources and against the code
rather than assumed. Dates are 2026-08-18/19.

### R4 — The filter mixin, and blocking the base record

**The filter mixin.** django-filter collects declared filters in its metaclass, from the class body
and from any base carrying `declared_filters`. A plain mixin has neither, so its declared filters
are inert class attributes. Its `__init__` still runs through the method resolution order, which is
why the dataset-queryset widening works and only the declared filter is lost.

The repository already has the right pattern: `BaseListFilter` (`fairdm/core/filters.py:7`) is a
`FilterSet` subclass with no `Meta` at all, declaring the same `image` filter character for
character. Projects and datasets inherit it and receive the filter; the sample mixin is a copy of it
into a plain class, where it stopped working. Omitting `Meta` is what makes it usable as an abstract
base — the metaclass short-circuits before it can complain about a missing `fields`.

For the registry, `TableFactory` already solves the identical problem with a
`get_base_table_class()` hook that returns a sample or measurement base by model. `FilterFactory`
hardcodes `FilterSet` instead. The change is the same hook, one class over. Its `except Exception`
fallback path takes no base class, so a model that trips it silently loses the mixin.

`MeasurementFilterMixin` is a plain class too. It declares nothing today, so nothing is lost — but
the first filter added to it disappears silently.

**Blocking the base record.** django-polymorphic constructs base instances on every read:
`_get_real_instances` fetches base-class rows first and then upcasts them by content type. So a
guard in `__init__` or `__new__` would fire on the framework's own read path and break every sample
query. On the write side polymorphic only wraps `save()` to set the content type, and never
constructs or saves a base instance, so a write-side guard is safe.

| Guard | Catches | Misses |
|---|---|---|
| `save()` override | direct save, `objects.create()`, forms, admin, factories | fixture loading, `bulk_create` |
| `pre_save` receiver with `sender=Sample` | all of the above **and** fixture loading | `bulk_create`, `update`, raw SQL |
| manager `create()` override | `objects.create()` only | everything else |
| `Meta.abstract` | everything | impossible — relations require the concrete table |
| database check constraint | everything | content type ids are not portable across installs |

A `pre_save` receiver is the only single mechanism covering fixture loading, because Django sends
`pre_save` even for raw saves, and it scopes itself correctly: a subclass instance sends its own
class as sender, so the receiver never fires for one. `Sample.clean()` stays alongside it, so that
forms and the administrative interface produce a validation error rather than a server error.

**The cost is in the factories, not the guard.** `SampleFactory` declares the base model, and two
other factories reach it without naming it — `MeasurementFactory.sample` and both ends of
`SampleRelationFactory`. Base-sample creation reaches 218 test functions. Two edits carry about 215
of them: retargeting the sample factory, and the plugin test fixture that calls
`Sample.objects.create` directly. The rest need a re-run, not an edit.

From 006. Eight questions the plan depended on. Each was settled against the running code rather than by
reading, and the commands that settled them are named so anyone can repeat them.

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

## A type's declared search fields

From 015. Each item resolves one technical unknown left open when the build was planned, or records the codebase fact the design decision rests on. Judgement calls with a "why"
long enough to matter belong in `decisions.md`, not here — this file is about what the code
already does and what the framework already offers.

### R4 — `search_fields` as a new `ModelConfiguration` attribute

**Question**: D4 requires a per-type declaration of searchable fields, defaulting to `["name"]`,
validated at import, backed by an index requirement.

**Finding**: `ModelConfiguration` has no such attribute (confirmed by reading `_OVERRIDABLE` at
`fairdm/registry/config.py:237-245` — it is not present, and passing it today raises `TypeError`).
The `COMPONENTS` table (`config.py:111-124`) generates six components (form/table/filterset/
serializer/resource/admin) each backed by a factory; search is not a generated *component* — it is
a plain list consumed directly by `mvp.views.list.SearchMixin.search_fields`, which the shell
already validates only at request time (an invalid ORM path raises `FieldError` from Django itself,
not a registration-time check).

**Decision**: add `search_fields: list[str] | None = None` as a **plain declarable attribute**
(not a `COMPONENTS` entry — it produces no generated class, so it does not fit that table's shape).
Add it to `_OVERRIDABLE`. Validate it in `__init__` alongside the existing `_validate_fields` pass,
reusing `FieldInspector.resolve_path` (already used for `fields`/`exclude`) so a bad path — including
a relation path — is refused at import with a message naming the type and the field (FR-026),
consistent with how a bad `fields` entry is already refused today (`config.py:319-344`).

`resolve_path` alone is not enough for FR-026. It checks that each segment names a field and that
intermediate segments expose a `related_model` (`fairdm/utils/inspection.py:166-190`), with no type
check — so a numeric, boolean, date or geometry field resolves cleanly and then raises at
request time, because `SearchMixin._apply_search` builds `Q(**{f"{field}__icontains": word})` for
every declared field. A field the framework cannot search must be refused at import, not at the
first search.

The second pass is a **positive test that the resolved final field is a text field** —
`isinstance(field, (models.CharField, models.TextField))` — raising `FieldValidationError` naming
the type and the field. The obvious alternative, asking whether the field supports the lookup, does
not work: Django registers `IContains` on `Field` itself, so `get_lookup("icontains")` returns a
lookup class for a `FloatField`, `DecimalField`, `BooleanField` and `DateField` alike (verified in
this project's environment against all four). A check written that way would reject nothing and
FR-026's second failure mode would be unenforceable. `FilterFactory._get_search_fields`
(`fairdm/registry/factories.py:648-656`) already decides which fields are searchable by exactly
this isinstance test, so reusing it keeps one answer to that question in the codebase rather than
two. Add
`get_search_fields()` returning `self.search_fields or ["name"]` (FR-024). `DataTableView` sets
`self.search_fields = self.model_config.get_search_fields()` in `get_queryset()`/`setup()` before
calling `super()`, which is how `SearchMixin` (`mvp/views/list.py:57,65`) already expects to receive
per-view configuration — no shell change needed, per Article XIII.

### R5 — The index requirement (FR-027, SC-007)

**Question**: every field the framework searches *by default* needs a database index. How is that
enforced without indexing fields the framework does not touch?

**Finding**: `Sample.name` and `Measurement.name` are inherited from `BaseModel.name`
(`fairdm/core/abstract.py:31`), currently `CharField(max_length=300)` with no `db_index=True` and
no explicit index in either model's `Meta`. Django does not index `CharField` by default.

**Decision**: add `db_index=True` to `BaseModel.name` directly (it is the field every default
`search_fields` falls back to, per R4). **`name` is declared once on the abstract base, so this
indexes every concrete model that inherits it — `Sample` and `Measurement`, and also `Project` and
`Dataset`.** That reach is intended and recorded here rather than discovered at
`makemigrations --check`: `Project` and `Dataset` already have their own name-searched listings
(`ProjectListView.search_fields`, `DatasetListView.search_fields`), so indexing their name column
serves the same query the index exists for, and the alternative — moving `db_index=True` off the
base onto two concrete declarations — would duplicate the same decision in two places and leave the
other two listings searching an unindexed column. Article IX is satisfied by naming the four
migrations this forces (sample, measurement, project, dataset) as deliverables of the index task,
not by narrowing the change. Where a
`ModelConfiguration` declares `search_fields` explicitly, indexing those fields is the model
author's responsibility (FR-027's boundary, D4) — this feature does not walk declared
`search_fields` and force indexes onto arbitrary columns, only onto the one field it defaults to.
This is stated in the new docs page (FR-060).

## A type's place in navigation, and its listing's address

From 015.

### R8 — Navigation entries with no per-type wiring, and no boot failure on a missing node (D-equivalent to the collections app's own bug)

**Question**: FR-039/FR-041 require every registered type to appear, and the navigation to render
even if collections is not installed. Section D3 of the exploration found `CollectionsConfig.
populate_data_collection_menu()` dereferences `AppMenu.get("Samples")` unguarded — a hard
`AttributeError` in `ready()` if that node is ever absent or renamed.

**Finding**: `fairdm/contrib/plugins/registration.py:148-157` already solves the identical problem
for per-model plugin menus with a get-or-create:
```python
menu = root.get(menu_name)
if menu is None:
    menu = Menu(menu_name)
    root.append(menu)
```

**Decision**: apply the same get-or-create pattern in the rebuilt `populate_data_collection_menu()`
(or its `menus.py` replacement) — `AppMenu.get("Samples") or MenuCollapse(name=_("Samples"), parent=AppMenu)`
— rather than assuming the node declared in `fairdm/menus/menus.py` always exists. This does not
change `fairdm/menus/menus.py` itself; it makes the *consumer* defensive, consistent with how the
plugin system already treats the same class of failure.

**FR-040 needs more than conditional population.** The `Samples` and `Measurements` collapses are
declared unconditionally in `fairdm/menus/menus.py`'s `AppMenu.extend([...])`, at import, whether or
not `fairdm.contrib.collections` is installed, so get-or-create finds them already present and
"never create one" is not available as a remedy. And the menu library does not hide a childless
container: flex_menu's `menu.py` `process()` evaluates
suppression only inside its `if children_to_process:` branch, so a node with zero children is never
considered for it and renders as a visible heading with nothing beneath it. A portal with no
registered sample types would show exactly the empty heading FR-040 forbids.

So each of the two nodes gets a **check** that returns false when its registry list is empty, set
from the collections app alongside the population. That is the menu library's own mechanism for a
conditionally-visible node, it needs no change to `fairdm/menus/menus.py`, and it holds whether the
node was found or created. The FR-040 test asserts against a registry with no types of that kind
rather than against the populated demo, where it would pass without exercising anything.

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
