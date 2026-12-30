# FS-009 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/research.md (one-to-one; it bears on every record page, so also on FS-011 to FS-014, and its map library on FS-017)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/024-shared-editing-pages/research.md (one-to-one)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/013-project-crud-views/research.md (the sections on how a record's editing pages are linked, refused, built from row sets and registered; the project's own findings are FS-011)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/014-dataset-crud-views/research.md (R1, R2, R4, R5, R6, R8, R9, R11, R12 and the sources read; R3, R7 and R10 are the dataset's own (FS-012, FS-010))
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/038-recent-activity/research.md (one-to-one)

Each section below keeps its own numbers. In the sections from 013 and 014, a D-number refers to the decisions section of the same topic in [decisions.md](decisions.md). In the section from 024, the numbers in the Decision column and in brackets were the build plan's own, a separate series from the decisions, and the plan is not kept. In the section from 038, a D-number refers to the decisions section of the same topic.

## A record's overview page

From 018.

### The prototype is the design source

The four pages were reviewed with the maintainer over seven rounds on a working prototype, and the
specification was then rewritten to match it. Implementation starts from that code (decision D1).

### What the prototype lacks

Measured on the merged branch on 2026-09-29:

- 12 of 2,876 existing tests fail. They request samples or measurements in unpublished datasets,
  read context keys the new pages renamed, or look for the Delete link the new Manage menus lost.
- `deptry` reports `pyecharts` used without being declared and `django-mvp-charts` declared
  without a visible use.
- The docs check reports one stale passage and 37 undocumented public names, most of them module
  functions that move onto classes (plan D3).
- The pages have no tests of their own.

### Libraries

- **django-mvp-charts** draws the two charts. It writes no colours itself: `fairdm/static/js/chart-theme.js` paints them from the theme's tokens.
- **MapLibre GL 5.24.0**, the last release with a script build, loaded with SRI. Version 6 ships
  ES modules only. Tiles from OpenFreeMap, which need no key.

## The shared editing pages

From 024.

Investigated against `main` at `9abbd75a` on 2026-10-07. Each finding ends with what the plan does
about it. There are no planning notes and no prototype for this feature.

### What exists today

| Record | Details | Descriptions | Keywords | Key dates | Identifiers | Delete |
|---|---|---|---|---|---|---|
| Project | `Update`, an additional view of the overview (`fairdm/core/project/plugins.py:110`) | `Descriptions`, additional view (`:192`) | none | rows on the details page | rows on the details page | `Delete`, additional view (`:149`) |
| Dataset | `Update` (`fairdm/core/dataset/plugins.py:110`) | `Descriptions` (`:150`) | none | rows on the details page | rows on the details page | `Delete` (`:181`) |
| Sample | `Edit`, name and image only (`fairdm/core/sample/plugins.py:324`) | `Descriptions`, add and remove rows (`:339`) | `Keywords` (`:352`) | `KeyDates` (`:365`) | none | none |
| Measurement | none | none | none | none | none | none |

The generic bases behind the sample pages are `UpdatePlugin` and `DeletePlugin` in
`fairdm/core/plugins.py:570, 611` and `KeywordsPlugin`, `DescriptionsPlugin` and `KeyDatesPlugin` in
`fairdm/contrib/generic/plugins.py:18, 28, 58`. `DeletePlugin` is used by nothing and names a
template that is not in the repository.

### Findings, and what the plan does about each

| # | Finding | Decision |
|---|---|---|
| 1 | One plugin can be registered against several models: `PluginRegistry.register(*models)` (`fairdm/contrib/plugins/registration.py:45`), and `Plugin.get_urls` binds the model per mount (`base.py:99`). `ContributionList` is already registered on all four record types (`fairdm/contrib/contributors/plugins/shared.py:900`). `menu=False` mounts the address and leaves the page out of the tabs (`registration.py:182`) | Six plugins, each registered once on the four models with `menu=False` (D1) |
| 2 | A duplicate plugin name or address on one model is refused at start-up (`checks.py:161`) | The old pages are removed in the story that registers their replacement |
| 3 | Since FS-008, `user.has_perm(perm, record)` is answered from the person's level on the record, its dataset and its project (`fairdm/contrib/contributors/permissions.py:68`, `access.py:19`). Changing needs the edit level. Deleting needs the manage level, on all four record types | The pages ask the permissions that already exist, written out per record type (D2). Decision 6 of the specification's `decisions.md`, which described an uneven right to delete, no longer applies |
| 4 | `RecordAccess(record).model` gives the core model of any registered type (`access.py:79`), and `ContributionPage.dispatch` (`shared.py:350`) already answers 404 through the record's overview check and then refuses by level | The same two steps, in one base class for the six pages (D2) |
| 5 | The project and dataset pages answer 404 to anyone refused on a private record, including a person who may see it (`PrivateRecordNotFoundMixin`, `fairdm/contrib/plugins/mixins.py:10`). FS-008 recorded that as something to revisit when these pages were rebuilt. The sample pages have no visibility check at all | 404 only when the viewer may not see the record. A viewer who may see it and not use the page is refused, and a visitor is sent to sign in (FR-013, FR-014) |
| 6 | The Manage menu is written by hand in three templates inside `{% block overview.actions %}`, with links from a `urls` dictionary each overview builds. A measurement's page has none. The project's menu still carries "Manage contributors", which FS-008 (old 022's FR-007) says must not be a Manage menu entry | One function lists the entries a viewer may use, and one component draws them on all four pages (D3). The contributors entry is dropped, as FS-008 requires. Nothing else is in the menu today, so FR-009 has nothing further to keep |
| 7 | `ProjectForm` and `DatasetForm` withhold visibility and the parent record from anyone below the manage level (`fairdm/core/forms.py:8`) | Kept as they are |
| 8 | A sample's or a measurement's form comes from its registration: `registry.get_for_model(type(record)).get_form_class()` (`fairdm/registry/registry.py:100`, `config.py:537`). Without a custom form it is built on `SampleFormMixin` or `MeasurementFormMixin`, which keep the `dataset` field for a manager and never withhold `sample`. The built form carries a crispy helper with its own Save button. A portal's own form class may not accept `request`. The portal has no page that creates a sample or a measurement, so this form is "the fields offered on creation" | The details page uses that form class, removes `dataset` and `sample` from it, passes `request` only where the form takes it, and is tested to draw one Save control (D4) |
| 9 | `VocabularyDescriptionsForm(related_model=…, instance=…)` draws one area per description type and removes a row saved empty (`fairdm/core/descriptions.py:14`). All four records have a description model with a `VOCABULARY` | Used for all four (D5). The sample's row-based page goes |
| 10 | Dates and identifiers are edited as row sets declared in `fairdm/core/related_records.py`, one class per model, capped at one row per type. Only project and dataset classes exist. django-mvp draws a page of rows alone when a view's `fields` is empty (`mvp/views/inline.py:221` in the installed package). `date_ordering_formset` refuses an end before a start (`fairdm/core/formsets.py:10`) | Add the four missing row-set classes. Each page is rows alone (D6). The ordering rule stays on the two record types whose vocabulary has a start and an end: projects and datasets |
| 11 | A partial date is kept with its precision by `PartialDateField` (`fairdm/db/fields.py:60`) and its form field (`fairdm/forms/fields.py:69`) | Nothing to build for FR-027 beyond a test |
| 12 | The identifier the portal gives a record is its `uuid`, a non-editable field. It is never a row among the record's identifiers | FR-029 holds already. A test pins it |
| 13 | The sample keywords page cannot be opened today. `KeywordForm` (`fairdm/contrib/generic/forms.py:148`) reads a settings name that does not exist for any sample type and raises. It also rewrites its own `Meta.model` each time it is built. No test opens the page | The specification asks for the page "as it works today" (FR-024) and for it to work with no vocabulary configured (FR-023). The form is repaired to the smallest working state: it reads the configured vocabularies with a default of none, and stops rewriting its own class (D7). What the page offers is otherwise unchanged, and #298 still replaces it |
| 14 | Deleting a project that holds a published dataset raises `PublishedDatasetProtect` from the dataset's `pre_delete` receiver (`fairdm/core/dataset/models.py`). Deleting a sample with measurements raises `RestrictedError`, because `Measurement.sample` is `on_delete=RESTRICT` (`fairdm/core/measurement/models.py:75`). django-mvp's delete page shows protected objects on GET and refuses a restricted record on POST. It does not see the project's signal | The delete page catches `PublishedDatasetProtect` on POST and shows the page again (D8, FR-032) |
| 15 | `str(measurement)` is its value. Its overview names it by name, or by portal ID when it has none | The pages name a measurement as its overview does |
| 16 | Record architecture decision 0008 says a record has one page for its own attributes, that dates and identifiers are rows on that page, and that the page is an additional view of the overview | The specification reverses all three. A new decision record supersedes 0008 (D9) |
| 17 | Links to the old addresses: three overview templates, the readiness checklists of the project and dataset overviews, five documentation pages, and about 220 lines across nine test modules | Each is repointed in the story that removes the page it names |

### Dependencies

None added. The pages use django-mvp 0.26 form, inline and delete views, which the project already
depends on.

### Not investigated further

- Rebuilding keyword editing against the controlled vocabularies. That is #298.
- Moving a sample or a measurement between datasets. The specification rules it out (FR-017).
- A way for an addon to add a Manage menu entry. The specification rules it out.

## Editing a project's pages, as first built

From 013. Dated 2026-08-23. Everything below was read in the working tree or executed against it. Claims
carry a `file.py:LINE`. The few things that were run rather than read say so.

### Navigation is a switch, not a build

The shell's own detail template already draws Edit and Delete buttons. `detail_view.html:8-23`
consumes `directory.update_url` and `directory.delete_url` and renders them into the page title's
actions slot (`page_view.html:16-23`, `cotton/page/title.html:10`). `project_detail.html:1` extends
that template and overrides only the tray, the content and the scripts, so it inherits the buttons.

They do not appear because nothing switches them on. Two attributes govern it, both on
`CRUDDirectoryMixin` (django-mvp's `mvp/views/detail.py:14`):

- `directory` — the list of actions resolved into context. `get_directory()` loops over this and
  nothing else (`detail.py:151-163`). `MVPDetailView` defaults it to `["update", "delete"]`
  (`detail.py:212`).
- `show_<action>_action` — `False` by default (`detail.py:53-57`). It accepts a bool, or a method
  taking the user. It must be a method and not a lambda assigned in the class body: the flag is read
  with `getattr`, so a plain function binds as a method and is then called with one argument too
  many. Confirmed on this branch.

`ProjectDetailView` sets neither, so both resolve to `None` and the buttons are dropped. The FairDM
view layer is a thin `MetadataMixin` composition and sets none of this either (`fairdm/views/base.py`,
every class body empty or `pass`).

The deprecated names still in the project views (`views.py:44-45, 150-151`) are read first by
`show_action()` (`detail.py:111-121`), warn, and are honoured. Of the four, one is dead: the list
view's `has_list_permission` is never consulted, because `"list"` is not in a list view's
`directory`.

The empty Back button, exactly. `MVPDeleteView.get_back_url` ends
`return self.resolve_crud_url("list") or ""` (`edit.py:558-574`). `delete_view.html:64-68` draws
the button unconditionally, and `cotton/button.html:15` picks the element with
`href|yesno:"a,button"`. Rendered both ways:

- `back_url=""` → `<button class="btn btn-outline …" href="">Back</button>`
- `back_url="/projects/"` → `<a class="btn btn-outline …" href="/projects/">Back</a>`

A visible button that is not a link and does nothing. `ProjectDeleteView` never sets
`show_list_action`, so it takes the first path.

### The deletion refusal

The shell has a contract for exactly this and the project code invented a parallel one beside it.

The shell populates `is_protected` (a bool) and `protected_objects` (a list of instances) in
`MVPDeleteView.get_context_data` (`edit.py:614-642`), from Django's own `Collector`.
`delete_view.html:4-15` renders a red alert listing each blocker by `str()`, and the `{% else %}`
branch (the warning, the related-object summary, the type-to-confirm field and both submit buttons)
is skipped entirely (`:16-62`, `:68`). A protected page is breadcrumbs, title, alert, Back.

`ProjectDeleteView.form_valid` instead passes `protected_datasets=e.datasets` (`views.py:211-219`).
Two independent reasons it shows nothing:

1. No template reads that name. It appears twice in the repository: where it is written, and in the
   test asserting it was written.
2. Even under the right names it would not survive. Keyword arguments enter context inside
   `super().get_context_data(**kwargs)` and are then overwritten by `edit.py:619-620`.

Django's `Collector` cannot see the guard, which is a `pre_delete` signal
(`fairdm/core/project/models.py:280-298`), so the shell's own pre-flight check at `edit.py:644-656`
passes and the exception only surfaces from `self.object.delete()`. That also means a user opening
the deletion page for a blocked project today gets a fully armed confirmation form and only learns
it is refused after typing the name.

Populating the shell's two keys is a six-line change with no template surface. Overriding
`delete_view.html` in the project would copy about eighty-five lines of shell template to rename one
variable, and would drift at every release. No fairdm template overrides it today, and the loader
order would let one shadow it (`fairdm/conf/settings/apps.py:154-178` plus django-cotton's loader
injection), which is the argument for not starting.

### Editing related records — three mechanisms, one of them ours

The repository depends on two inline-formset systems and uses a third.

| Mechanism | Where it is used |
|---|---|
| `django-extra-views` `InlineFormSetView` | `fairdm/contrib/generic/plugins.py:27, 55` — the only live use in the codebase |
| The shell's own `InlineFormSet` / `MVPInlineUpdateView` (`mvp/views/inline.py:25, 420, 429`) | **nowhere** |
| Plain Django `BaseInlineFormSet` | the Django admin inlines (`project/admin.py:24`, `dataset/admin.py:74`) and `CoreInlineFormset` |

There is no recorded decision between them. `docs/adr/` (0001–0007) says nothing about formsets, and
the constitution names the shell as the default UI without reaching this far
(`memory/constitution.md:213, 313`).

The shell's system is complete and unused. `InlineFormSet` declares a related model and a field
list, and a view lists them on `inlines`. The formsets arrive in context as `inlines`
(`mvp/views/inline.py:319`) and `form_view.html:23` renders each through
`cotton/form/formset/index.html`, which ships the management form, an inert `<template>` empty-form,
an Add-row button and `static/js/formset.js` for cloning. Saving is one atomic transaction, parent
first, and nothing is written unless every formset validates (`inline.py:322-358`).

Two defaults matter: `extra` is Django's 3 and `can_delete` is True, because the shell omits
anything left unset (`inline.py:114-116`). Three blank rows per set unless told otherwise.

The date validation will not work by default, and the fix already exists. `ProjectDate.clean()`
(`models.py:196-231`) compares against its sibling row by querying the database
(`_sibling_value`, `:233-239`). In a formset the sibling is usually unsaved, so:

- on a creation page the parent has no primary key, `related_id` is `None`, and `clean()` returns at
  `models.py:209-210` without checking anything;
- when both rows are submitted together, each compares against the *stored* value, giving both false
  positives and false negatives.

The correct place is a formset-level `clean()` reading across sibling forms, and that class is
already written: `DateInlineFormSet` (`fairdm/core/project/admin.py:24-66`), whose docstring states
this problem verbatim. The shell passes a `formset` attribute straight to
`inlineformset_factory` (`inline.py:60, 111`), so reusing it is one line.

Identifier collisions surface correctly, on the field. `AbstractIdentifier.clean()`
(`fairdm/core/abstract.py:354-371`) raises `ValidationError({"value": …})`, which `_update_errors`
attaches to the `value` field. Two conditions apply. `value` must be in the inline's `fields`, or
`add_error` raises `ValueError` and the page 500s. And the `(related, type)` uniqueness is *not*
checked per form, because `_post_clean` excludes the foreign key, so only same-submission duplicates
are caught.

### The descriptions machinery exists, is unregistered here, and is broken where it is registered

`fairdm/core/project/plugins.py:52-70` defines `Descriptions`, `Keywords` and `KeyDates` with their
`model` and `inline_model` set correctly and **no `@plugins.register` decorator**. Nothing else
registers them. They are unreachable.

The same base classes *are* registered on Dataset (`dataset/plugins.py:20-42, 62-79`) and Sample
(`sample/plugins.py:44-56, 70-79`), with a permission and a label. There they resolve to the wrong
template. Neither base declares `template_name` and `Plugin` supplies none, so resolution falls
through to the detail suffix. Confirmed by instantiation:

```
dataset.Descriptions.get_template_names() -> ['dataset/dataset_detail.html']
```

That file exists, so the page returns 200 rendering the record's detail page and the formset is
never drawn. The one test covering it asserts only `status_code == 200`
(`tests/test_contrib/test_plugins/test_pages.py:28-35`), so it passes over the defect. The intended
templates `fairdm/contrib/theme/templates/plugins/descriptions.html` and `plugins/key-dates.html`
exist and are referenced by nothing.

A formset is the wrong shape for what this feature specifies anyway. The project description
vocabulary is a closed set of seven types (`core/vocabularies.py:346-361`) with one row allowed per
type (`abstract.py:294-303`). FR-030 asks for one labelled area per type. That is a form with seven
fields, not a list you add rows to.

### What a plugin provides

Registering gives a URL, a menu entry, a permission gate, the parent record and breadcrumbs
(`fairdm/contrib/plugins/registration.py:177-218`, `base.py:104-322`). It does **not** give a
template. The co-mixed view class must supply one, which is the defect above.

The permission gate and the menu filter are the same function, which is the property worth having:
`menu_check` (`access.py:130-150`) and `Plugin.has_permission` (`base.py:243`) both call `can_open`,
so a plugin a user may not open is a tab they are not shown. That satisfies FR-042 for free.

The trap is the default. A plugin with no `permission` is open to everyone including anonymous
users (`access.py:99-127`), and `base.py:195-205` says so explicitly.

### Risks carried into planning

1. The shell's inline system has no user in this repository. It ships templates, JavaScript and
   an atomic save, and none of it is exercised here. Committing to it means being its first caller.
2. `PartialDateField` inside a cloned formset row is unverified. The Add-row button clones by
   string substitution on the empty form (`static/js/formset.js:39-41`), which breaks any widget
   needing initialisation beyond Alpine's own tree walk. Must be checked on a real page.
3. Retiring `ProjectConfigure` removes a tab that exists today. It is untested and narrower than
   its replacement, but it is the surface a user currently sees.
4. `AbstractIdentifier.clean()` queries once per concrete subclass per row (`abstract.py:361-365`).
   With several rows this multiplies.

## Editing a dataset's pages, as first built

From 014. Written before the plan, from the code as it stands on 2026-08-25. Every claim carries the file and
line it was read from. Where the project's pages already answered a question in 013, the answer is
cited rather than re-derived.

### R1 — A record's pages become one registered collection

**Question**: what makes a page belong to a record rather than standing alone, and what makes the
whole set take one navigation entry?

**Answer**: a registration against the model, with the other pages declared as its `extra_views`.
`fairdm/core/project/plugins.py:263-293` is the worked example: `Overview` is registered with
`@plugins.register(Project, …)`, declares `url_path = None` so it is the root of the record's
include, and lists `extra_views = [Update, Delete, Descriptions]`. Those three carry a `url_path`
but no registration of their own, so they get addresses without getting navigation entries.

The links are drawn by `mvp.views.detail.CRUDDirectoryMixin`, mixed into `Overview`. `directory`
names the actions the page offers and `crud_views` reverses each to a real route name — the
mixin's own defaults resolve to `{model_name}-update`/`-delete`, which are exactly the standalone
routes this feature retires, so both must be stated.

**For a dataset**: the same shape. `Dataset` currently has no `Overview` registration at all
(`fairdm/core/dataset/plugins.py` registers only descriptions, keywords and key dates), and its own
page is a standalone `DatasetDetailView` (`fairdm/core/dataset/views.py:24`). A template written for
a dataset overview plugin already sits unused at
`fairdm/core/dataset/templates/dataset/plugins/overview.html` (noted in #190).

### R2 — An additional view inherits its owner's visibility rule, and that inheritance does not work

**Question**: does stating a permission and a visibility rule on the overview cover the pages
beneath it?

**Answer**: no, and the reason is recorded in full at `fairdm/core/project/plugins.py:28-53`. An
additional view inherits its owner's `check` but never its `permission`
(`fairdm/contrib/plugins/access.py`, `can_open`), so a page that states no permission is open to
everyone including anonymous visitors (#279). The `check` inheritance is itself broken — the owner
is read from an attribute that exists only on the view instance, while the permission machinery
passes the class — so a page relying on inheriting a visibility rule is not guarded at all. That is
#284, unrepaired, and 013 worked around it by having every page state both for itself.

**For a dataset**: every page states its own permission and its own visibility rule. FR-060 and
FR-061 say so, and this is why.

One difference from projects: a private dataset is already excluded by the model's own default
manager (`fairdm/core/dataset/models.py:159-182`), where `Project` has no privacy-filtered manager.
That does not remove the need for a per-page rule, because the plugin machinery deliberately reads
past filtered managers (`fairdm/contrib/plugins/base.py`, `get_base_object`) on the assumption the
page gates itself.

### R4 — The shared deletion page has no slot for a warning

**Question**: FR-046 needs a prominent warning that names what a deletion would destroy, while
leaving the deletion available. What does the shared page support?

**Answer**: refusal, yes. Warning, no.

`mvp/templates/delete_view.html` reads `is_protected`/`protected_objects` and, when set, renders an
error alert **and suppresses the submit button** (`{% if not is_protected %}` guards the actions
block). That is a refusal, which FR-048 says a dataset must not have.

The one `variant="warning"` alert in the template is hardcoded generic copy with no variable in it.
There is a `related_objects` channel, but it is a fixed `(label, objects, overflow)` shape rendered
as an informational list of object names — not counts — and `MVPDeleteView.get_context_data`
force-empties it whenever the record is protected. There is no `warnings` variable and no
`{% block warning %}`.

**Route taken**: `mvp.views.base.BaseTemplateNameMixin.get_template_names()` puts Django's own
`<app>/<model>_confirm_delete.html` **ahead** of the shared `delete_view.html`. So a template at
`fairdm/core/dataset/templates/dataset/dataset_confirm_delete.html` that extends the shared page and
overrides `{% block before_form %}` with `{{ block.super }}` plus the dataset's own warning gets a
real, prominent, non-blocking warning without touching the shared package or restating any of its
markup. That is the supported extension point, and it is what the plan uses.

**Raised upstream rather than worked around**: the shared page should offer a `warnings` list and a
block around it, so this is configuration rather than a template per model. Filed against django-mvp
rather than solved here.

### R5 — The confirmation input is drawn twice, and the one that posts is empty

**Question**: does `require_confirmation = True` work in a browser?

**Answer**: no, on the version this project runs. Verified by reading the installed package rather
than the source checkout, which has diverged.

`pyproject.toml:88` pins `django-mvp >=0.19.1,<0.20.0` and the environment resolves 0.19.2.

- `delete_view.html:54` draws a confirmation field inside `{% block before_form %}`.
- `form_view.html:11-12` places that block **outside** the `<form>` element, which
  `cotton/form/index.html:3` does not open until afterwards.
- `cotton/form/index.html:9` then renders the bound form, which is `DeleteConfirmForm`
  (`mvp/forms.py:5`), drawing a **second** field with the same name and the same automatic id.
- The enabling script at `delete_view.html:92` reads `getElementById('id_confirmation')`, which
  returns the first in document order — the one outside the form.

So a person types into the field the script is watching, the Delete button enables, and the browser
posts the other, empty field. `clean_confirmation` then reports that the value does not match.

The project's deletion page, merged in #274, has this today. It is invisible to the test suite
because a test posts `confirmation=<name>` directly and never renders the page as a browser does.

**Consequence for this feature**: FR-045 cannot be satisfied through a browser until the shared
package is fixed. The fix already exists in the django-mvp working tree, which deletes the duplicate
field with a comment describing this exact fault — it is unreleased. **Raised upstream and pinned
forward, not worked around here**: forking the shared markup to drop one of the two fields would
hide the defect on one page while it stays live everywhere else.

The behavioural test for FR-045 will be written against the posted form, as the existing ones are,
and a separate test asserts the rendered page carries exactly one field named `confirmation` — which
fails today, and is the check that tells us when the upstream fix has landed.

### R6 — The dataset form nests a form element inside another

**Question**: why does the dataset's update page render unlike the project's?

**Answer**: every FairDM form is given a crispy helper automatically —
`fairdm/forms/base.py:135` assigns `self.helper = self._helper()` for all of them — and
`cotton/form/render.html` takes the `{% crispy form %}` branch whenever a helper is present. That
branch emits its own `<form>` element unless the helper says otherwise, and the page has already
opened one.

`ProjectForm` (`fairdm/core/project/forms.py:72`), `SampleForm` (`fairdm/core/sample/forms.py:118`)
and `MeasurementForm` (`fairdm/core/measurement/forms.py:105`) all set `form_tag = False`.
`DatasetForm` sets nothing — it is the only core form that does not. A grep for `form_tag` across
`fairdm/` returns exactly those three plus one deliberate `True` in `import_export`.

**Route taken**: `helper_attrs = {"form_tag": False}` on `DatasetForm.Meta`, which
`FairDMFormMixin._helper` applies (`fairdm/forms/base.py:142-144`). This keeps the automatically
derived layout, the form id and the interaction attributes, where the project's approach of
replacing the helper wholesale in `__init__` discards all three.

### R8 — The dates row set already has a dataset variant

**Question**: how much of the related-record machinery has to be built?

**Answer**: none of it. `fairdm/core/related_records.py` already declares `DatasetDateInline` and
`DatasetIdentifierInline` alongside the project's, and its module docstring says outright that it is
declarations only, for later stories to register. `fairdm/core/formsets.py`'s `date_ordering_formset`
is parameterised on the start and end type rather than on literals, and the comment at
`fairdm/core/project/plugins.py:86-91` says why: a dataset's dates pair the same base with its own,
differently-typed pair.

`DatasetDate` carries `START_TYPE = "CollectionStart"` and `END_TYPE = "CollectionEnd"`
(`fairdm/core/dataset/models.py:396-397`) and already validates the ordering at the model level
(`clean()`, `:404-440`) through the shared precision-aware comparison in `fairdm.core.dates`.

So the dataset's dates row set is one subclass attaching one formset, exactly like
`ProjectDatesInline`.

### R9 — The descriptions form needs no change

**Question**: does the vocabulary-driven descriptions form serve a dataset?

**Answer**: yes, unmodified. `fairdm/core/descriptions.py`'s `VocabularyDescriptionsForm` takes
`related_model` and `instance` as keyword arguments and reads its whole field set from
`related_model.VOCABULARY`. `DatasetDescription.VOCABULARY` is
`FairDMDescriptions.from_collection("Dataset")` (`fairdm/core/dataset/models.py:349`).

The generic `DescriptionsPlugin` the dataset uses today
(`fairdm/contrib/generic/plugins.py:26`) is a different thing — an add-and-remove row editor built on
`django-extra-views` — and is neither used nor repaired here. FR-042 replaces it for datasets.

### R11 — Counting what a deletion destroys

`Dataset.has_data` (`fairdm/core/dataset/models.py:326-332`) already answers whether any samples or
measurements exist, in a single query, via `self.samples` and `self.measurements`. FR-046 needs the
two counts separately rather than the boolean, which is two aggregate queries on the same relations.

`Dataset.project` is `on_delete=CASCADE` in the other direction
(`fairdm/core/dataset/models.py:272-280`), and samples and measurements hang beneath the dataset, so
a deletion genuinely takes them. Descriptions, dates and identifiers are `CASCADE` on their own
`related` foreign keys (`:350`, `:394`, `:469`).

### R12 — What the keywords registration is holding up

`Keywords` (`fairdm/core/dataset/plugins.py:44-59`) is the only registration of
`KeywordsPlugin` anywhere in the framework — no other record type has one, and 013 deferred keywords
for projects rather than building them. Removing it leaves `KeywordsPlugin`
(`fairdm/contrib/generic/plugins.py:16`) and `KeywordForm`
(`fairdm/contrib/generic/forms.py:133`) registered by nothing.

Deleting unused framework surface is a different kind of change with a different risk, so it is
raised (#298) rather than folded in. This feature removes the registration and leaves the base
classes where they are.

### Sources read

Installed shared package (authoritative for what runs, and divergent from the working checkout):
`mvp/templates/delete_view.html`, `form_view.html`, `cotton/form/index.html`,
`cotton/form/render.html`, `cotton/form/formset/index.html`, `cotton/form/formset/row.html`,
`mvp/views/edit.py`, `mvp/views/inline.py`, `mvp/views/base.py`, `mvp/forms.py`.

This project: `fairdm/core/dataset/{models,views,forms,filters,plugins,urls}.py`,
`fairdm/core/project/{models,views,forms,plugins,urls}.py`, `fairdm/core/related_records.py`,
`fairdm/core/descriptions.py`, `fairdm/core/abstract.py`, `fairdm/forms/base.py`,
`fairdm/contrib/generic/plugins.py`, `fairdm/views/base.py`, `memory/constitution.md`,
`specs/013-project-crud-views/{spec,decisions,plan}.md`.

## Recent activity

From 038.

Investigated on 2026-11-16 against `main` at 89511577, with the redesigned project and dataset
pages (https://github.com/FAIR-DM/fairdm/issues/672) merged.

### Assumptions checked

- **django-activity-stream is installed in FairDM.** False. `fairdm/conf/settings/addons.py:12`
  defines `ACTSTREAM_SETTINGS`, but `actstream` is in neither `pyproject.toml` nor
  `INSTALLED_APPS` (`fairdm/conf/settings/apps.py:17`). Neither is `mvp_community`. The feature adds
  both, through `django-mvp-community[activity]` (0.1.4 on PyPI, requiring `django-mvp>=0.28.1`,
  which FairDM's `django-mvp>=0.33.2,<0.34` meets).
- **django-mvp-community's list of activity draws a list handed to it.** True:
  `cotton/mvp_community/activity/feed.html` takes `actions`, already in order, draws each through
  `cotton/mvp_community/activity/entry.html` and has its own empty state. Both templates are listed
  as override points in the package's `docs/developer/activity.md`. The list wraps its rows in a
  `c-mvp.card` and a `c-list` and does not group them. FairDM hands it one item per day and
  overrides the row to draw a day (decisions.md, D5, D17).
- **The recent-activity component can show a project's activity with its datasets', or keep
  activity from a viewer who may not open it.** False, and no longer needed: FairDM chooses the
  lines itself and hands them to the list (D5).
- **Installing `mvp_community` leaves FairDM's Account Center as it is.** True when it is listed
  after `mvp_accounts`. Both packages override `mvp/account/overview.html`, and the first app listed
  wins. `mvp_accounts`' version is the one FairDM shows today. The package's version only adds a
  Following card when its URLs are included, and FairDM includes none of them (FR-013).
- **Every record carries when it was added.** True. `fairdm/db/models.py:70` gives every
  `fairdm.db.models.Model` an `added` (`auto_now_add`) and a `modified`. Project, dataset, sample
  and measurement all inherit it. `Contribution` does not: it records no time at all
  (`contrib/contributors/models.py:1851`).
- **Every addition, edit and new contributor goes through `save()`.** True for every path that
  exists:
  - Data import runs django-import-export row by row with `use_bulk` unset, so each row is an
    `instance.save()` (`contrib/import_export/views.py:186`). No code bulk-creates samples or
    measurements.
  - Project and dataset details are edited through `core/editing.py:236` (`EditDetails`), the API
    (`api/viewsets.py:100`) and the administration interface, each a `save()`.
  - Contributors are added through `Crediting.add()` (`contrib/contributors/services/crediting.py:121`),
    `Contribution.add_to` (`models.py:1974`) and `Contributor.add_to` (`models.py:747`), each a
    create. `Crediting.move` uses `bulk_update`, which adds no one.
- **Publishing has one path.** `Dataset.published` is set only in the administration interface
  (`dataset/admin.py:118`), with a `save()`. It is read-only in
  the API and absent from `DatasetForm`.
- **Who may open a record.** The pages decide it per object: `project_is_visible`
  (`project/plugins.py:44`) and `dataset_is_visible` (`dataset/plugins.py:51`). As a queryset,
  `Dataset.all_objects.visible_to(user)` (`dataset/models.py:150`) returns the datasets a user may
  open. Projects have no `visible_to`, and the panel needs none: the project page is already open
  to its viewer.
- **A receiver can tell a change from a save that changes nothing.** Not as the code stands. The
  `FieldTracker` declared on the abstract `BaseModel` (`core/abstract.py:56`) is never set up:
  django-model-utils finalizes a tracker on `class_prepared` for the class it is declared on
  (`model_utils/tracker.py:364-382`), and Django sends that for concrete models only. In the
  running settings `hasattr(Project, "tracker")` and `hasattr(Dataset, "tracker")` are both false.
  Declared on the concrete model, a tracker wraps `save_base`, which sends `post_save`, and resets
  only when it returns (`tracker.py:410-425`), so a `post_save` receiver sees what changed. The
  feature declares it on `Project` and `Dataset` (decisions.md, D19).
- **Days in the portal's time zone.** `TIME_ZONE` is the portal's (`DJANGO_TIME_ZONE`, `apps.py:164`)
  with `USE_TZ = True`. No view activates another zone, so `TruncDate` gives the portal's day.

### Planning notes, answered

#### The prototype this feature comes from — adopted

Read: `PROTOTYPE.md` part F3, `cotton/ov/activity.html`, the `.ov-activity` rules in
`static/css/overview.css:555-562`, and `overview_proto.py:149` on `prototype-overview-pages`. The
prototype's panel is a list of days, each a date beside the day's lines, each line a coloured square
in its record's colour, then what happened and the record it happened to. On a dataset's own page a
line about the dataset leaves its name out. The empty state is one muted sentence. All of it is
ported (plan, "What is ported").

#### Build it on django-mvp-community's activity extra — adopted, as published

The extra is installed and its list of activity draws the lines. The package is not edited (D5).
django-activity-stream records the events that leave no other trace: a dataset published, details
edited, a contributor added. Each is recorded not public (D4).

#### The prototype's activity is replaced, not ported — adopted in part

The prototype worked everything out from `added`, which can only show additions. Publishing, edits
and contributors joining are now recorded as actions. **Additions stay worked out from `added`, as
the prototype did** (D16):

- Recording an action per sample would write one more row for each of an import's 10,000 samples
  (SC-003).
- It would keep counting samples since deleted, unless every deletion also removed its action
  (FR-015).
- It would leave an upgraded portal's history empty without a data migration writing an action for
  every record it holds (FR-016, SC-005).

Counting from `added` has none of those costs: the counts are of what exists now, the history is
there on upgrade, and an import writes nothing extra.

#### The panel is the one the redesigned pages build — adopted

`cotton/overview/panel.html` on `main` takes `title` and `more_url` ("See all"). The activity panel
uses it, with `more_url` leading to the record's full list (D11).

#### The look is ported — adopted

See the plan, "What is ported". The line's look comes through FairDM's overrides of the package's
`entry.html` and `feed.html` (D17).

#### Design rules from the prototype — adopted

No badge is drawn. The panel has no edit control, since activity is not edited.

#### What the panels show (2026-11-16) — adopted

Project-level and dataset-level events, 8 lines, a link to the full list (D14, D11).

### Unknowns settled

- **Where the work lives.** A new contrib app, `fairdm.contrib.activity`, installed with the other
  contrib apps. It owns the receivers that record actions, the code that gathers lines, the
  full-list pages and the templates. The core models do not import it.
- **What an action names.** django-activity-stream needs an actor. A receiver has no requesting
  user, and the line names the record, not who made the change (D8). So:
  - details edited: actor the project or dataset, verb `edited`;
  - published: actor the dataset, verb `published`;
  - contributor added: actor the contributor, verb `joined`, target the project or dataset.

  Project, Dataset and Contributor (with Person and Organization) are registered with
  django-activity-stream's `registry`.
- **What counts as details edited.** A save of a project or dataset in which a field other than
  `modified`, `visibility` and `published` changed (D1 leaves visibility out, and publishing is its
  own line), and a save or deletion of one of its descriptions, dates or identifiers. Keywords and
  tags are many-to-many and change without a save of the record: they are left out, and the
  documentation says so.
- **Recording never fails the change (FR-003).** Each action is sent inside a savepoint. An error
  is logged and swallowed.
- **Gathering.** Each source returns its newest lines already grouped in the database: samples and
  measurements by dataset and `TruncDate("added")`, edits by record and day. Each source is cut to
  the number of lines wanted, the sources are merged by latest time, and the merged list is cut
  again. A line among the newest 8 overall is among the newest 8 of its own source, so the result
  is exact. The number of queries is constant, while the rows each grouping reads grow with the
  scope's history, so the timing measured in the browser is the evidence for SC-004.
- **Who sees what (FR-012).** The project page is already open to its viewer. Its panel takes its
  datasets from `Dataset.all_objects.visible_to(user).filter(project=project)`, and every
  dataset-level line, sample and measurement counts and contributors joining a dataset included, is
  limited to those. Visibility is read when the page is drawn (D3). A deleted dataset's actions name
  no dataset in that set and fall out (FR-015).
- **The full list.** One plugin per record type, `url_path="activity"`, behind the same check as the
  overview page, drawing the same lines a page at a time through Django's `Paginator`. The merged
  sequence supports `len()` and slicing, which is all `Paginator` asks of an object list.
- **Indexes.** Grouping a project's samples by dataset and day reads `dataset_id` and `added`, and
  both tables are already indexed on `dataset_id`. SC-004 is measured in the browser on a
  seeded project of 50 datasets. An index on `(dataset_id, added)` is added only if that
  measurement asks for it.

### What already exists

- record an action as not public  · from a package ·  `actstream.action` (`actstream/actions.py`)
- registry of models that act  · from a package ·  `actstream.registry.register`
- list of activity rows and its empty state  · from a package ·  `cotton/mvp_community/activity/feed.html`
- one activity row  · from a package ·  `cotton/mvp_community/activity/entry.html`, overridden for the look
- panel with heading and See all  · in this repository ·  `cotton/overview/panel.html`
- datasets a viewer may open  · in this repository ·  `DatasetQuerySet.visible_to` (`dataset/models.py:150`)
- check for the full list page  · in this repository ·  `project_is_visible`, `dataset_is_visible`
- refusing a private record with a 404  · in this repository ·  `PrivateRecordNotFoundMixin`
- changed fields on save  · from a package ·  django-model-utils `FieldTracker`, `BaseModel.tracker`
- day in the portal's zone  · in Django ·  `django.db.models.functions.TruncDate`
- paging the full list  · in Django ·  `django.core.paginator.Paginator`
- day label "Today", "Yesterday"  · from a package ·  `django.contrib.humanize` `naturalday`
- singular and plural counts  · in Django ·  `ngettext`
- record colour square  · in this repository ·  `.record-*` classes (`static/css/fairdm.css:429-447`)
- the activity icon  · in this repository ·  `EASY_ICONS["activity"]` (`addons.py:112`)
- the panel component, `Line`, the two full-list pages and their template  · new ·  searched
  `cotton/overview/` and the record sub-page plugins: none draws activity
- gathering lines from several sources  · new ·  searched django-activity-stream's managers and
  streams (one object, or the public site), django-mvp-community's components (they draw a given
  list), this repo's overview helpers (`core/overview.py`): nothing merges grouped rows across models
- receivers recording edits, publishing and joining  · new ·  searched `project/receivers.py`
  (empty), `contributors/receivers.py` (roles only), django-lifecycle hooks (contributors only)
