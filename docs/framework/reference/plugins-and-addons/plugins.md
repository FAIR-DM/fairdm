# Plugins

This page lists everything the plugin framework gives you: the registration decorator, the `Plugin` base class, the registry, the helper functions and the errors a refused registration raises. It does not show how to build a plugin, which is in [How to create a plugin](../../how-to/extending-pages/create-a-plugin.md), or how access to a record is decided, which is in [Record access](../../../users/explanation/record-access.md).

A plugin is a Django view attached to a core record type. Registering it gives the view an address under the record, an entry in the record's tab navigation, and the record itself as `base_object`.

Import from `fairdm.plugins`, which re-exports `fairdm.contrib.plugins`:

```python
from fairdm import plugins
from fairdm.plugins import Plugin
```

## Record types that accept plugins

FairDM mounts the plugin addresses of five record types. A plugin registered against any other model is never reachable.

| Record type | Import | Address prefix | URL namespace |
|---|---|---|---|
| Project | `fairdm.core.project.models.Project` | `/projects/<uuid>/` | `project` |
| Dataset | `fairdm.core.dataset.models.Dataset` | `/datasets/<uuid>/` | `dataset` |
| Sample | `fairdm.core.sample.models.Sample` | `/samples/<uuid>/` | `sample` |
| Measurement | `fairdm.core.measurement.models.Measurement` | `/measurements/<uuid>/` | `measurement` |
| Contributor | `fairdm.contrib.contributors.models.Contributor` | `/contributor/<uuid>/` | `contributor` |

A measurement's pages used to sit under `/measurement/<uuid>/`. `fairdm.core.measurement.views.FormerAddressRedirect` answers those addresses with a permanent redirect to the same page under `/measurements/<uuid>/`, keeping the query string.

A sample or measurement type that your portal defines shares the namespace of its base type. Register a plugin against `Sample` or `Measurement` and narrow it to your type with [`is_instance_of`](#is_instance_of).

## Registration

### `plugins.register`

```python
plugins.register(*models, label=None, icon="circle", order=0, menu=True)
```

A decorator factory. It registers the decorated class against each model in `models` and returns the class unchanged. A registration that cannot work raises [`PluginRegistrationError`](#pluginregistrationerror) when the module is imported.

| Keyword | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `label` | `str` or lazy string | The plugin name with hyphens replaced by spaces, in title case | The text of the navigation entry | Any string |
| `icon` | `str` | `"circle"` | The icon of the navigation entry | An icon name |
| `order` | `int` | `0` | The position of the entry among the record's entries. Lower comes first | Any integer |
| `menu` | `bool` | `True` | Whether the plugin gets a navigation entry | `False` leaves the entry out. The page stays reachable at its address |

Any other keyword is stored with the registration and has no effect.

FairDM imports the `plugins` module of every installed app at start-up, so a registration placed in `plugins.py` is found without any other step.

## The `Plugin` class

```python
from fairdm.contrib.plugins import Plugin
```

`Plugin` extends Django's `PermissionRequiredMixin` and `View`. List it before the view class you combine it with:

```python
class Analysis(Plugin, FairDMTemplateView): ...
```

### Attributes you set

| Attribute | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `name` | `str` or `None` | `None` | The plugin's identifier, unique for each record type. It forms the URL name | `None` uses the class name, slugified |
| `url_path` | `str` or `None` | `""` | The path segment of the plugin's address | `""` uses the name. `None` mounts the plugin at the record's own address with no segment. Any other string is used as given and may hold a route converter, such as `<int:pk>/edit` |
| `permission` | `str`, list of `str`, or `None` | `None` | The permission or permissions needed to open the page | A permission with its app label, such as `"sample.change_sample"`. With a list, every permission is needed. `None` asks for none |
| `check` | `bool` or callable | `True` | Decides, after [`record_is_visible`](#record_is_visible), whether the page opens and the entry appears | A bool, or a function `check(request, obj)` returning a bool. Write it as a plain function, a lambda or a `staticmethod`. A `classmethod` is refused |
| `extra_views` | list of `Plugin` subclasses | `[]` | Further views that belong to this plugin | Plugin classes with a non-empty `url_path` that declare no `extra_views` of their own |
| `page_title` | `str` | `""` | The page heading and the last entry of the breadcrumb trail | Any string |
| `slug_field` | `str` | `"uuid"` | The model field Django's single-object views look the record up by | A field name |
| `slug_url_kwarg` | `str` | `"uuid"` | The URL keyword that carries that value | A URL keyword |

An inner `Media` class, written as on a Django form, adds stylesheets and scripts to the page.

### Attributes set for you

| Attribute | What it holds |
|---|---|
| `registered_model` | The model the mount serves. A plugin registered against two models is mounted once for each, and each mount holds its own model |
| `plugin_class` | On an additional view's mount, the plugin that declares it. `None` on every class |
| `menu` | The navigation menu of the record type, bound to each mount |

### Methods and properties

| Name | Signature | Returns |
|---|---|---|
| `get_name` | `get_name()` (class method) | `name`, or the slugified class name |
| `get_url_path` | `get_url_path()` (class method) | The segment, or `None` when `url_path` is `None` |
| `get_extra_views` | `get_extra_views()` (class method) | A new list copied from `extra_views` |
| `get_urls` | `get_urls(menu_class=None, model=None)` (class method) | The URL patterns of the plugin and its additional views |
| `base_object` | Cached property | The core record the plugin hangs from, or `None` for a page mounted on no model. A record that does not exist raises a 404, and any other error raised while looking the record up propagates |
| `get_base_object` | `get_base_object()` | The record named by the address. Reads through the model's `all_objects` manager when it has one, so a private record is found for a reader with a level on it. [`can_open`](#can_open) applies the record's visibility first |
| `has_permission` | `has_permission()` | The result of [`can_open`](#can_open) for this class, the request and the record. A page mounted on a model whose `get_base_object()` returns `None` answers 404 |
| `get_breadcrumbs` | `get_breadcrumbs()` | The trail: the plural name of the record's own type linked to its list page, the record linked to its page, then `page_title`. A type with no list page falls back to the served model's list, and is left out when neither has one. A project, dataset, sample or measurement entry carries the `class` from `record_crumb_class()`, which marks it with its record type's colour |
| `get_finished_breadcrumbs` | `get_finished_breadcrumbs()` | `get_breadcrumbs()` passed through [`finish_trail`](#finish_trail). This is the trail the page header and the `breadcrumbs` context key both draw |

`base_object` is separate from `self.object`, which stays whatever your view class makes it.

### Context

`Plugin.get_context_data` adds to the context of the view it is combined with:

| Key | What it holds |
|---|---|
| `base_object` | The core record |
| `object` | The view's own object, or `base_object` when the view has none |
| `breadcrumbs` | The trail from `get_finished_breadcrumbs` |
| `plugin_menu` | The record type's navigation menu. FairDM's base template draws it as tabs |
| `record_kind` | `"project"`, `"dataset"`, `"sample"` or `"measurement"` from `record_kind(model)` for the record the plugin serves, or `""` for a contributor. The active tab is underlined in that type's colour, or the primary colour when it is empty |
| `plugin_media` | The `Media` built from the inner `Media` class, or `None` |

## Addresses and URL names

A plugin is mounted at `<record prefix>/<url_path>/`. An additional view is mounted at `<record prefix>/<plugin url_path>/<view url_path>/`.

URL names are flat, with no nested namespace:

| View | URL name |
|---|---|
| The plugin | `<name>` |
| An additional view | `<plugin name>-<view name>` |

The name of a view is its class name, slugified, unless it sets `name`. `Notes` becomes `notes` and `NoteEdit` becomes `note-edit`, so the additional view in `Notes.extra_views` is named `notes-note-edit`.

Names are unique for each record type, not across record types.

### Mounting a record type

A record type accepts plugins when a URL configuration mounts its patterns. FairDM does this for the five record types above. For another record type, include the patterns under the route the registry gives:

```python
from django.urls import include, path

from fairdm.plugins import registry

urlpatterns = [
    path(
        f"stations/{registry.route_for(Station)}/",
        include((registry.get_urls_for_model(Station), "station")),
    ),
]
```

The namespace is the lowercase model name. `get_urls_for_model` also builds the record type's navigation menu, so register the plugins before the URL configuration is imported.

A plugin's tab is marked as the current page on every address the plugin mounts: its own, each additional view's, and any extra pattern its `get_urls` adds.

## The registry

```python
from fairdm.plugins import registry
```

`registry` is an instance of `PluginRegistry`.

| Name | Signature | Returns |
|---|---|---|
| `register` | `register(*models, **kwargs)` | The decorator. This is `plugins.register` |
| `declare_addressing` | `declare_addressing(model, route, lookup)` | `None`. Declares how a record of `model` appears in an address. Raises `ValueError` when a name in `lookup` is not captured by `route` |
| `get_addressing` | `get_addressing(model)` | The `(route, lookup)` pair, or the defaults |
| `route_for` | `route_for(model)` | The route fragment a URL configuration mounts the record's plugins beneath |
| `lookup_for` | `lookup_for(model)` | The map from URL keyword to model field |
| `get_plugins_for_model` | `get_plugins_for_model(model)` | The registered `(plugin class, options)` pairs, empty when there are none |
| `get_urls_for_model` | `get_urls_for_model(model)` | The URL patterns of every plugin registered for `model`. Rebuilds the model's menu, so calling it twice adds no duplicate entries |
| `get_plugin_menu_for_model` | `get_plugin_menu_for_model(model)` | The record type's menu, named `<Model>Menu` |

The default addressing is the route `<str:uuid>` with the lookup `{"uuid": "uuid"}`. A record identified some other way declares it before its patterns are built:

```python
registry.declare_addressing(
    Station,
    route="<str:code>",
    lookup={"code": "code"},
)
```

A plugin then finds its record by `code`, and [`reverse`](#reverse) fills `code` in from the record.

## Helper functions

All are importable from `fairdm.plugins`.

### `is_instance_of`

```python
is_instance_of(*model_classes)
```

Returns a `check(request, obj)` predicate. It passes when `obj` is an instance of one of `model_classes`, and when `obj` is `None`.

### `has_perm`

```python
has_perm(request, permission, obj=None)
```

Returns `True` when the request's user holds `permission` on `obj`, or for the whole model when `obj` is `None`. On a record, a model-wide permission counts only when it is held through a shipped portal role. The answer is remembered for the rest of the request.

### `holds_level`

```python
holds_level(request, level, obj)
```

Returns `True` when the viewer holds `level` on a project, dataset, sample or measurement. `level` is `"view"`, `"edit"` or `"manage"`, standing for the `view_<model>`, `change_<model>` and `delete_<model>` permissions. Returns `False` when `obj` is `None` or is not one of those four, and for a visitor who is not signed in. Raises `ValueError` for any other level. The template tag of the same name is in [Template tags](../site-pages-and-appearance/template-tags.md). The levels are described in [Contribution levels and record access](../roles-and-permissions/contribution-levels-and-record-access.md).

### `record_is_visible`

```python
record_is_visible(request, obj)
```

Returns whether the request's user may see `obj`, by the rule of the record's own page. A project or dataset is visible when it is public, or to someone who holds `view_project` or `view_dataset` on it. A sample or measurement is visible when its `visible_to(user)` includes it. Any other record, and `None`, passes. Every plugin page applies it before its own `check` and `permission`, and the answer is kept on the request, so a page with many tabs asks once. Import it from `fairdm.plugins`.

### `can_open`

```python
can_open(view_class, request, obj=None)
```

Returns `True` when the reader may see the record ([`record_is_visible`](#record_is_visible)), the view's `check` passes and every permission in its `permission` is held. A plugin that refuses because the reader may not see the record answers 404, so the address confirms nothing. Both the navigation entry and the page itself ask this one function. It reads only the `check` and `permission` of the class it is given. An additional view takes nothing from its plugin.

### `reverse`

```python
reverse(instance, view_name, *args, **kwargs)
```

Returns the URL of a plugin view for a record. The namespace is the record's `type_of` model when it has one, otherwise its own model, lowercased. Keywords named in the record type's addressing are filled in from the record.

```python
from fairdm.plugins import reverse

reverse(sample, "analysis")
```

### `slugify`

```python
slugify(text)
```

Returns the slug a class name becomes. `URLTestPlugin` becomes `url-test-plugin`.

### `finish_trail`

```python
from fairdm.contrib.plugins.base import finish_trail

finish_trail(trail, kind)
```

Returns a copy of `trail` ready to draw. When `kind` is a core record type (`"project"`, `"dataset"`, `"sample"` or `"measurement"`) the first step carries that type's icon, which is all the step shows on a narrow screen. The last step loses its link, so it is drawn as the current page.

## Mixins

Both are in `fairdm.contrib.plugins.mixins`. List them before `Plugin`.

| Mixin | What it does |
|---|---|
| `PrivateRecordNotFoundMixin` | Answers a refused request for a non-public record with a 404, so the address does not confirm the record exists. A refusal on a public record is the usual one. It reads `visibility` from the record, so it suits projects and datasets |

## `PluginRegistrationError`

`fairdm.contrib.plugins.checks.PluginRegistrationError` subclasses Django's `ImproperlyConfigured`. Its message reads `<plugin> registered against <model>: <problem>`.

A registration is refused when:

- no model is given, or a value is not a model class
- `check` is neither a bool nor a callable
- `url_path` is not a valid route
- another plugin on the record type has the same name
- another plugin on the record type has the same `url_path`
- the URL names the plugin generates collide with another plugin's
- an `extra_views` entry is not a `Plugin` subclass
- an `extra_views` entry is the plugin itself
- an `extra_views` entry declares `extra_views` of its own
- an `extra_views` entry has `url_path = None`
- two `extra_views` entries claim the same segment

## Samples and Measurements tabs

`fairdm.contrib.collections.plugins` registers three plugins. `Samples` and `Measurements`
subclass `RecordsTab`, a `Plugin` that is also a table view, and have the `url_path` values
`samples` and `measurements` at orders 300 and 400. Each lists the samples or the measurements
of the record whose page it is on, one registered type at a time. `SampleMeasurements` is a
sample's Measurements tab, described [below](#a-samples-measurements-tab).

### Pages and records

| Page | Registered | Records the tab lists |
|---|---|---|
| Dataset | Yes | The samples or measurements of the dataset that the viewer may see |
| Project | Yes | The samples or measurements of any of the project's datasets that the viewer may see |
| Contributor | Yes | The samples or measurements credited to the contributor, or beneath a dataset or project credited to them: the released ones, unless it is the person's own page, where the viewer sees what they hold a level on as well. One registration covers `Person` and `Organization` |

`RecordsTab.scope()` returns every record of the kind that belongs to the page's record, and
`visible_records()` narrows it with `visible_to(viewer)`, where `viewer()` is the request's user. `holder` names the kind of page,
`"dataset"`, `"project"` or `"contributor"`, from the model the mount was registered for, and
`scope()` follows it. A contributor's scope is `Contributor.get_associated_records(base_model)`,
described in [Contributor](../people-and-accounts/contributor.md). A page that gains the tabs registers the plugins for its model and extends `scope()`. A
measurement belongs to its own dataset, which can differ from its sample's dataset: a project's
Measurements tab lists a measurement made on a sample of another project, and that sample is not on
the project's Samples tab.

The check is `records_are_offered`, which hands a dataset to `dataset_records_visible`, beside
`dataset_is_visible` in `fairdm.core.dataset.plugins`, and a project to `project_is_visible`. A
dataset's check holds when the dataset's overview opens for the viewer and so do its records: the
dataset is published and no private project hides it, or the viewer holds a level on the dataset or
its project, or the portal-wide right to view datasets (`dataset.view_dataset`). For anyone else the tab is not offered and its address answers 404.

A contributor's tabs are offered to everyone, as the contributor's overview is. `viewer()` returns
`None` on a contributor's page, so only records released to everyone are listed, unless a person
looks at their own page (`is_own_page()`). Then it returns that person, who also sees the records
they hold a level on. An organization's page always lists released records only, even for a member
of a dataset's team. An organization is never "the viewer", so what it is credited on in a private
dataset is not listed.

A project's tabs are offered to anyone who may open the project, and a private project answers 404
to everyone else. What a project's datasets hold is decided row by row, so a viewer who may see none
of them gets the same page as a project with no records: every type with a count of nought.

### Types and the address

`type_counts(queryset)` counts a queryset's records per registered type, most numerous first, and
returns a list of `RecordType` entries. Each carries the model, its registry configuration, the
count the viewer may see and the slug that names it in the address. `all_types(base_model, counts)`
adds an entry with a count of nought for every registered type that holds none, so the tab offers
every registered type of the kind, most numerous first and then by name. The tab lists the first
type unless the address names another:

| Address | Lists |
|---|---|
| `…/samples/` | The most numerous sample type, or the first by name when none holds a record |
| `…/samples/<slug>/` | The type with that slug. It has the tab's own URL name, reversed with a `type` argument, so the tab strip marks the tab there too. A registered type that holds no record answers 200 with an empty table. 404 when no registered type has the slug |

Records of a type that is no longer registered are listed under one more entry, `FallbackType`,
with the slug `other`. It carries `SampleTable` or `MeasurementTable`, `SampleFilter` or
`MeasurementFilter` and the plural name of the base model, and is offered only when such records
exist.

A tab builds no table and no filter set only when no type of the kind is registered. Its table is
`NoRecords`, which has no columns, and `KindName` stands in for the registry configuration so the
page can still name the kind. The page answers 200 and `record_state` is `"empty"` in its context.
Otherwise `record_state` is `"listed"`, even when the shown type holds no record, and the table's
empty state reads "No <type> here yet". The context holds `type_entries`, one dict per type with its
name, address, count and `is_current`, `current_type`, `kind` and `holder`.

### The page

`RecordsTab` renders `record_lists/records.html`, which extends the template of the portal's own
listings, `collections/listing.html`. Both draw `<c-list.type-tabs>`, a row of link tabs with the
count of each type in a badge, above a table that fills the space under the app header. The current
type's tab is marked with `aria-current="page"`, and choosing one swaps the page's `main` in place
through `hx-boost`. There is no title bar. The export menu, and on a dataset's tab for a person who
may import, the Import button, sit in the actions slot of the toolbar. The Import button links
straight to the import page of the type shown. Only where no type is registered does it open the
dialog that lists the kind's types (`import_chooser`).

### Columns, filters and search

The table is the one generated for the type's registration, so the tab and the portal-wide listing
of that type show the same table: the pinned dataset icon, the name and the type's own columns. The
filter set and the search come from the registration in the same way:
`ModelConfiguration.get_table_class()` and `get_filterset_class()`, and the `q` filter that the
registration's `search_fields` add to the search by name, local ID and UUID. The tab then changes two things:

- `StableOrderData` ends every ordering with the primary key, so a page never repeats a row.
- Fifty rows are shown to a page.

Each row carries `dataset_open` and, on measurements, `sample_open`. A measurement's sample is
named and linked in the table only where the viewer may open it, and the cell reads "Unpublished"
otherwise. The toolbar draws the filters the type's filter set names on `toolbar_filters`
(`SampleFilterMixin` and `MeasurementFilterMixin` set them, and take the dataset filter from `DatasetRecordFilterSet` in `fairdm.core.filters`), and leaves the dataset filter out on a dataset's own tab. The panel holds the others.

The filter set's choices are scoped as on the portal-wide listings, through
`PublishedChoicesMixin`. `RecordsTab.scope_filters()` then changes two things on each filter set as
it is built, before its form is drawn:

- On a dataset's own tab the `dataset` filter is removed, since every row is in that dataset.
- The dataset and sample filters of a registered type search records through the autocomplete. On a
  dataset's and a project's tabs they search at scope `"view"`, the records the viewer may see. On
  a person's own page they search that person's records, and on every other contributor's page the
  public ones.

### The overviews

The dataset's and the project's overviews count their records with `visible_to`, so their Samples
and Measurements figures, which link to the tabs, always equal the tabs' totals. A project's
Datasets figure counts the datasets the viewer may see, so a member of a private dataset counts it
and a visitor does not. On a dataset whose records the viewer may not see, the figures, the
records by type and the growth chart are left out of the page.

### A sample's Measurements tab

`SampleMeasurements` is registered on `Sample` with the name and `url_path` `measurements`, at
order 400, so its URL name is `sample:measurements`. It is a `Plugin` with django-tables2's
`MultiTableMixin`, and lists every measurement made on the sample that the viewer may see:
`Measurement.objects.filter(sample=...).visible_to(user)`. A measurement is listed or left out by
its own dataset, whichever dataset that is.

`get_tables()` builds one table per type that `type_counts()` finds, most numerous first, with the
fallback table last for types no longer registered. Each table is the type's registered table, fed
by `type_rows()`, the function `RecordsTab` uses for its rows, and wrapped in `StableOrderData`.
Each leads with the name and `DatasetColumn`, and drops the `sample` and `dataset` columns and the
columns in `BOOKKEEPING_COLUMNS`. Each table has the prefix `<type slug>-`, so it sorts and pages by
its own query parameters, such as `?xrf-page=2`, and its pager is drawn with
`c-mvp.page.list.footer` and that table's `prefixed_page_field`. Fifty rows are shown to a page. The
tab has no filter set and no search.

Its check is the sample overview's, so it opens for exactly the viewers the overview opens for, and
anyone else gets 404. The context holds `sections`, one dict per listed type with its `type` (a
`RecordType`) and its `table`. With no measurement the viewer may see it is empty and the tab says
so. Its template is `record_lists/sample_measurements.html`.

The sample's overview links its Measurements figure and the Measurements card's **See all** to the
tab. A measurement's overview links its list of other measurements on the same sample to it, where
the viewer may open the sample.

### Development data

`RecordListSeed` creates the data behind every state of the tabs. Run `seed_record_lists`, which
[Management commands](../../../portal-developers/reference/management-commands.md) describes.

## Members tab

`fairdm.contrib.contributors.plugins.organisation` registers `OrganizationMembers` against
`Contributor` at order 50, right after the overview, with the `url_path` `members` and the URL name
`contributor:organization-members`. Its check is `is_instance_of(Organization)`, so the tab is
offered on an organization's page only, to everyone the overview opens for, and a person's page has
none. `get_base_object()` raises `Http404` for a person, so a person's `members/` address answers
404 for every viewer, signed in or not.

It subclasses `PersonListView` from `fairdm.contrib.contributors.views.person`, so it draws the
People page's cards, search and filters, with the active and staff switches in the toolbar. `get_queryset()` narrows the people to the organization's
current, verified members, the same people `Organization.get_current_memberships()` returns:

| Membership | Listed |
|---|---|
| Owner, administrator, member, with no end date | Yes. The owner first, then administrators, then members, each group by name |
| Pending | No |
| Ended | No |

The order comes from an annotation, `membership`, holding the person's membership type. The cards'
relations are prefetched, so the number of queries does not grow with the members listed. With no
members the page answers 200 and its empty state says that nobody is affiliated.

## Subclassing

A plugin is an ordinary class. A package can ship a plugin without registering it, and a portal registers a subclass:

```python
@plugins.register(Sample, label=_("Citations"), icon="quote", order=520)
class Citations(CitationsPlugin):
    pass
```

## Related pages

- [How to create a plugin](../../how-to/extending-pages/create-a-plugin.md)
- [How to restrict a plugin to some users](../../how-to/extending-pages/restrict-a-plugin-to-some-users.md)
- [How to add pages to a plugin](../../how-to/extending-pages/add-pages-to-a-plugin.md)
- [Overview plugins](overview-plugins.md) for the plugins that draw the record pages
- [Browse samples and measurements](../../../users/datasets/browse-samples-and-measurements.md) for the pages as a visitor sees them
- [Record editing pages](../record-pages/record-editing-pages.md) for the shared pages that edit and delete a record
