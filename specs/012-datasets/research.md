# FS-012 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/004-core-datasets/research.md (the opening, R1 and R4; R2, R3 and R5 are FS-007's, and the opening is also FS-007's)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/014-dataset-crud-views/research.md (the opening, R3, R7, R10 and R11; R10 is also FS-010's and R11 also FS-009's; R1, R2, R4, R5, R6, R8, R9, R12 and the sources read are FS-009's)

Each section below keeps its own R-numbers and D-numbers. A D-number in research.md refers to the decisions section of the same topic in [decisions.md](decisions.md). The old specifications are named by their numbers: 004 (the dataset record), 014 (managing a dataset through the portal) and 018 (the record overview pages). A section of 004 that is not in this file is in FS-007 (what every record carries), FS-008 (credit and access) or FS-019 (metadata leaving the portal); a section of 014 that is not here is in FS-009 (a record's pages); 018's other sections are in FS-009 and FS-011 to FS-015. 003 and 013 are the project's specifications (now FS-007, FS-009 and FS-011), and 015, in 004's sections, is an image field specification that was later withdrawn (the image field is FS-007's).

## Reading datasets, and private ones

From 004. Five questions the plan could not answer from the specification alone. Each was settled by reading
the code or the framework, not by preference.

### R1 — What a privacy-first default manager changes, beyond `Dataset.objects`

**Question.** FR-019 requires the ordinary way of reading datasets to exclude private ones.
`DatasetManager` already implements that and is commented out. What else moves when it is switched
on?

**Finding.** Django resolves several things through `Model._default_manager`, which is the first
manager declared. Verified against this repository:

- `ModelAdmin.get_queryset()` calls `self.model._default_manager.get_queryset()`. A privacy-first
  default manager therefore **hides private datasets from the administrative interface**, which
  contradicts US-6 directly — the admin is where a portal is repaired, and an unfinished dataset is
  exactly what an administrator needs to reach.
- A reverse many-to-one manager is built from `related_model._default_manager.__class__`, so
  `project.datasets.all()` would stop returning private datasets. That is right for portal surfaces
  and wrong for the deletion guard, which counts what is attached.
- Forward relations and the deletion collector use `Model._base_manager`. Here that is
  `prefetch_manager`, a plain unfiltered manager `django-auto-prefetch` declares on every model, so
  cascades and `dataset.project` are unaffected.

**Decision.** Two parts:

1. `objects = DatasetManager()` — privacy-first, first declared, so it is the default.
2. `all_objects = DatasetQuerySet.as_manager()` — the explicit, unfiltered route FR-019 requires.

**And a third part that Django's guidance asks for and this package cannot give.** That guidance is
to name the unfiltered manager in `Meta.base_manager_name`, so related-object access and the deletion
collector keep seeing every row. **It cannot be declared here.** `fairdm.db.models.PrefetchBase`
assigns `_meta.base_manager_name = "prefetch_manager"` after the class is built
(`fairdm/db/models.py:30-55`), overwriting whatever `Meta` said, and `django-auto-prefetch` raises a
system check if the value is anything else. Verified by declaring `base_manager_name` on a probe
model and reading `_meta` back: it came out `prefetch_manager`.

The guarantee holds regardless, because `prefetch_manager` is itself unfiltered — following a
relation to a private dataset and cascading a deletion to one both still work. What changes is the
test: US-4 asserts the behaviour, never the attribute. A test reading
`Dataset._meta.base_manager_name == "all_objects"` would fail against working code.

This corrects the first draft of this note, which specified the declaration. Recorded as D-019.

`DatasetAdmin.get_queryset()` is overridden to use `all_objects`. The administrative interface
seeing private datasets is a requirement, not an oversight, and the override is where that is said
out loud.

**What `with_private()` becomes: nothing.** It is removed, and this is the part worth stating
plainly. Once the exclusion lives in the manager it is already in the SQL by the time a caller holds
a queryset, and no method can take it back out. The present implementation "solves" that by
rebuilding from the model — which is exactly why
`Dataset.objects.filter(project=p).with_private()` returns every dataset in the table.

There is no correct implementation of the method, only correct entry points. `Dataset.objects` is
the ordinary one and `Dataset.all_objects` the explicit one, and a caller chooses before narrowing
rather than after. FR-019 is written to forbid the shape rather than to require the method, because
a widening that silently discards the caller's conditions is worse than no widening at all.

`get_visible()` and `for_user()` go with it. With two visibility levels, `get_visible()` and the
manager's own exclusion select the same rows, so it is a second name for the default. `for_user()`
has no callers and gates on `dataset.view_private`, a permission no model declares, so it can never
return anything but the public set.

## Licences

From 004.

### R4 — Seeding the recommended licences

**Question.** FR-007a requires a portal to have the recommended licences without loading them by
hand. Through what mechanism?

**Finding.** `django-content-license` ships `fixtures/creativecommons.json.gz` — seven rows, the six
Creative Commons 4.0 variants plus CC0 1.0 — and no data migration. It declines to curate licences
on purpose. Nothing in FairDM loads it, so a migrated portal has an empty `License` table.

FairDM configures a deployment pipeline at `fairdm/conf/settings/apps.py:254-282` through
`django-setup-tools`: `on_initial` loads the `django-waffle` and `groups` fixtures, `always_run`
calls the vocabulary package's `preload`. Three precedents of the same shape.

`License.name` is `unique=True`, so it is a usable natural key. The fixture's rows carry integer
primary keys, so `loaddata` would collide with a portal that already created a licence at that key —
`get_or_create` on `name` would not.

**Decision.** A management command, `always_run` in the pipeline beside `preload`, creating CC0 1.0,
CC BY 4.0 and CC BY-SA 4.0 through `get_or_create` on `name`. The NC and ND variants are not seeded:
they fail the Open Definition, and a framework named for reusability should not present "no
derivatives" as a recommendation for research data.

Not a data migration. Which licences a portal offers is the portal's decision — the same reasoning
that keeps content-license out of curation — and a pipeline entry is a default a portal can drop,
where a migration is not. A licence row is also editable content with an administrative interface,
and content does not belong in schema history.

The pipeline is not currently invoked by anything (#193). That is the pipeline's defect and does not
change which mechanism is correct.

## Managing a dataset through the portal

From 014. Written before the plan, from the code as it stands on 2026-08-25. Every claim carries the file and
line it was read from. Where the project's pages already answered a question in 013, the answer is
cited rather than re-derived.

### R3 — Where a dataset's own address comes from

**Question**: what has to change so a dataset's pages sit below the dataset.

**Answer**: three things.

1. `Dataset.get_absolute_url()` is inherited from `BaseModel` (`fairdm/core/abstract.py:73-74`) and
   reverses `f"{model_name}-detail"`. `Project` overrides it to reverse `project:overview`
   (`fairdm/core/project/models.py:144-152`), and that override's own docstring names the dataset as
   the record still doing it the old way, citing #283.
2. `fairdm/core/dataset/urls.py` mounts the record's registered pages under the **singular**
   `dataset/<str:uuid>/` while the dataset itself sits under the plural `datasets/<str:uuid>/`. The
   project's file (`fairdm/core/project/urls.py`) shows the target shape.
3. Declaration order matters. The comment at `fairdm/core/project/urls.py:10-11` records why:
   Django matches in declaration order, so a creation route declared after the record include has
   `create` swallowed as a uuid.

**Blast radius**, from a full sweep of the repository: the four standalone route names are reversed
in `fairdm/core/dataset/views.py:88,219,239` and `fairdm/menus/menus.py:26`, in
`fairdm/templates/cotton/actions/create_new.html:16`, and across
`tests/test_core/test_dataset/test_views.py` and `tests/test_core/test_dataset/test_models.py:1963`.
The namespaced `dataset:descriptions` route is reversed in
`tests/test_contrib/test_plugins/test_pages.py:34,45`. `Dataset.get_absolute_url()` is called from
six templates and from `fairdm/core/plugins.py:121`, `fairdm/contrib/import_export/utils.py:40` and
`fairdm/contrib/plugins/base.py:313`.

The API's own `api:dataset-list` / `api:dataset-detail` names are a separate namespace and are
untouched. `tests/test_api/test_router.py:265-269` asserts that the portal's `dataset-list` still
answers under `/datasets/`, which stays true.

### R7 — Visibility as a visible choice

**Question**: FR-013 wants visibility presented as a choice between its options, pre-selecting
public, not a hidden default.

**Answer**: `ProjectForm` declares the field explicitly with `RadioSelect` and `initial =
Visibility.PUBLIC` (`fairdm/core/project/forms.py:45-52`) and wraps it in crispy's `InlineRadios` in
its layout. The model's own default is private (`fairdm/core/dataset/models.py:238-244`, the same
arrangement `Project` has), and both defaults are correct for their own reason — recorded as an
architecture decision in 013 and unchanged here.

**For a dataset**: declare `visibility` the same way and put it in the layout. Because R6 keeps the
automatically derived layout rather than hand-writing one, the inline-radio presentation needs
either a `fieldsets` declaration or a small layout override. Settled in the plan.

### R10 — What is wrong with the listing's filters

Three separate faults in `fairdm/core/dataset/filters.py`, all on the page this feature owns.

1. **`date_type` raises whenever it is applied.** It is declared
   `field_name="dates__date_type"` (`:160-166`). `date_type` is a Python property on `DatasetDate`,
   not a column; the column is `type`. The sibling `description_type` filter uses the correct path
   (`:152`) and works. The only test touching it asserts the field appears on the form
   (`tests/test_core/test_dataset/test_filters.py:463`), which never runs a query, and the
   behavioural test is skipped at `:298`. This is #186.
2. **`visibility` cannot change the result set.** It offers a choice between private and public
   (`:144-150`) on a listing that shows public datasets only, so one choice is a no-op and the other
   returns nothing.
3. **`project` offers every project in the portal**, private ones included, to anyone who opens the
   page. `__init__` (`:174-191`) branches on whether the user is authenticated and then sets
   `Project.objects.all()` in both arms, with a comment saying views should handle permission
   filtering. No view does.

The module and class docstrings also describe a visibility level called INTERNAL (`:9`, `:93`) that
`Visibility` has never had.

## Deleting a dataset

From 014.

### R11 — Counting what a deletion destroys

`Dataset.has_data` (`fairdm/core/dataset/models.py:326-332`) already answers whether any samples or
measurements exist, in a single query, via `self.samples` and `self.measurements`. FR-046 needs the
two counts separately rather than the boolean, which is two aggregate queries on the same relations.

`Dataset.project` is `on_delete=CASCADE` in the other direction
(`fairdm/core/dataset/models.py:272-280`), and samples and measurements hang beneath the dataset, so
a deletion genuinely takes them. Descriptions, dates and identifiers are `CASCADE` on their own
`related` foreign keys (`:350`, `:394`, `:469`).
