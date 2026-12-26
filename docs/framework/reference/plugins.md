# Plugins

A plugin is a Django view that FairDM hangs from a record, with an address under the record, a tab in its navigation and the record itself as `base_object`.

The entries below give the attribute, helper or error a plugin needs. They use the names of the Loans tab of the loans addon that the [plugins guide](../guides/plugins.md) builds.

## Record types

FairDM serves the plugins of every model they are registered against, beneath the model's plural name, and lists where each attached when the portal starts.

| Record type | Address prefix | URL namespace |
|---|---|---|
| `Project` | `/projects/<uuid>/` | `project` |
| `Dataset` | `/datasets/<uuid>/` | `dataset` |
| `Sample` | `/samples/<uuid>/` | `sample` |
| `Measurement` | `/measurements/<uuid>/` | `measurement` |
| `Contributor` | `/contributor/<uuid>/` | `contributor` |

A sample or measurement type of a portal shares the namespace of its base type, so `SedimentSample` is served under `sample`. Register a plugin against `Sample` and narrow it to one type with {py:func}`~fairdm.contrib.plugins.access.is_instance_of`.

{py:class}`~fairdm.core.measurement.views.FormerAddressRedirect` answers the addresses a measurement's pages had under `/measurement/<uuid>/` with a permanent redirect to the same page under `/measurements/<uuid>/`, keeping the query string.

## `register`

`register(*models, label=None, icon="circle", order=0, menu=True)`

A decorator factory, `registry.register` under another name. It registers the decorated class against each model given and returns the class unchanged. FairDM imports the `plugins` module of every installed app at start-up, so a registration in `plugins.py` needs no other step. {py:meth}`~fairdm.contrib.plugins.registration.PluginRegistry.register` is the generated entry.

| Keyword | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `label` | `str` or lazy string | The plugin name, hyphens as spaces, in title case | The text of the tab | Any string |
| `icon` | `str` | `"circle"` | The icon of the tab | One of the portal's icon names |
| `order` | `int` | `0` | The tab's place among the record's tabs, lowest first | Any integer |
| `menu` | `bool` | `True` | Whether the plugin has a tab | `False` leaves the tab out and keeps the address |

Any other keyword is kept with the registration and has no effect.

```python
from django.utils.translation import gettext_lazy as _

from fairdm import plugins
from fairdm.core.sample.models import Sample
from fairdm.plugins import Plugin
from fairdm.views import FairDMListView


@plugins.register(Sample, label=_("Loans"), icon="share", order=500)
class Loans(Plugin, FairDMListView): ...
```

## `Plugin`

{py:class}`~fairdm.contrib.plugins.base.Plugin` extends Django's `PermissionRequiredMixin` and `View`. List it before the view class it is combined with, as `Loans(Plugin, FairDMListView)` does. A plugin's access follows the rules in [Who may open it](../guides/plugins.md#who-may-open-it).

### Attributes to set

| Attribute | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `name` | `str` or `None` | `None` | The plugin's identifier, unique for each record type, and the base of its URL name | `None` takes the class name, slugified |
| `url_path` | `str` or `None` | `""` | The segment of the plugin's address | `""` takes the name. `None` mounts the plugin at the record's own address. Any other string is used as given and may hold a converter, such as `<int:pk>/decide` |
| `permission` | `str`, list of `str` or `None` | `None` | The permission or permissions needed to open the page | A permission with its app label, such as `"loans.change_loan"`. A list needs every one. `None` asks for none |
| `check` | `bool` or callable | `True` | Decides, after the record is visible, whether the page opens and the tab shows | A bool, or a function `check(request, obj)` returning a bool, written as a plain function, a lambda or a `staticmethod`. A `classmethod` is refused |
| `extra_views` | list of `Plugin` subclasses | `[]` | The further pages that belong to this plugin | Plugin classes with a non-empty `url_path` and no `extra_views` of their own |
| `page_title` | `str` | `""` | The page's last breadcrumb | Any string |
| `slug_field` | `str` | `"uuid"` | The model field Django's single-object views look the record up by | A field name |
| `slug_url_kwarg` | `str` | `"uuid"` | The URL keyword that carries that value | A URL keyword |

An inner `Media` class, written as on a Django form, adds stylesheets and scripts to the page.

```python
from fairdm.plugins import Plugin, is_instance_of
from fairdm.views import FairDMTemplateView


class Analysis(Plugin, FairDMTemplateView):
    name = "grain-size-analysis"
    url_path = "analysis"
    permission = "sediments.view_sedimentsample"
    check = staticmethod(is_instance_of(SedimentSample))
```

### Attributes FairDM sets

| Attribute | What it holds |
|---|---|
| `registered_model` | The model the mount serves. A plugin registered against two models is mounted once for each |
| `plugin_class` | `None` on every class. On the mount of a page in `extra_views`, the plugin that declares it. Access is never read from it |
| `menu` | The record type's navigation menu, bound to each mount |

### Methods and properties

| Name | Signature | Returns |
|---|---|---|
| {py:meth}`~fairdm.contrib.plugins.base.Plugin.get_name` | `get_name()` (class method) | `name`, or the slugified class name |
| {py:meth}`~fairdm.contrib.plugins.base.Plugin.get_url_path` | `get_url_path()` (class method) | The segment, or `None` when `url_path` is `None` |
| {py:meth}`~fairdm.contrib.plugins.base.Plugin.get_extra_views` | `get_extra_views()` (class method) | A new list copied from `extra_views` |
| {py:meth}`~fairdm.contrib.plugins.base.Plugin.get_urls` | `get_urls(menu_class=None, model=None)` (class method) | The URL patterns of the plugin and each page in `extra_views` |
| {py:attr}`~fairdm.contrib.plugins.base.Plugin.base_object` | cached property | The record, or `None` on a page mounted on no model. A missing record answers 404, and any other error in the lookup propagates |
| {py:meth}`~fairdm.contrib.plugins.base.Plugin.get_base_object` | `get_base_object()` | The record the address names, found through the model's `all_objects` manager when it has one. Raises `ValueError` when the mount has no model or the address has none of the model's lookup keywords |
| {py:meth}`~fairdm.contrib.plugins.base.Plugin.get_queryset` | `get_queryset()` | The view's own resolution when it sets `queryset` or names a `model` other than the one it is mounted on. Otherwise the served model's `all_objects`, so a plugin reads through the model it is registered against |
| {py:meth}`~fairdm.contrib.plugins.base.Plugin.has_permission` | `has_permission()` | The answer of {py:func}`~fairdm.contrib.plugins.access.can_open` for the class, the request and the record. A mount whose record is not found answers 404 |
| {py:meth}`~fairdm.contrib.plugins.base.Plugin.handle_no_permission` | `handle_no_permission()` | Raises 404 when the reader may not see the record, otherwise refuses as Django does: sign in for a visitor, 403 for a signed-in person |
| {py:meth}`~fairdm.contrib.plugins.base.Plugin.get_breadcrumbs` | `get_breadcrumbs()` | The trail: the plural name of the record's own type linked to its list, the record linked to its page, then `page_title`. A type with no list page falls back to the served model's list, and has no first step when neither exists |
| {py:meth}`~fairdm.contrib.plugins.base.Plugin.get_finished_breadcrumbs` | `get_finished_breadcrumbs()` | `get_breadcrumbs()` passed through `finish_trail`, the trail the page header and the `breadcrumbs` context key draw |

`base_object` is separate from `self.object`, which stays whatever the view class makes it. `finish_trail(trail, kind)` and `record_kind(model)` are in `fairdm.contrib.plugins.base`. `finish_trail` returns a copy of the trail with the record type's icon on the first step and no link on the last. `record_kind` returns `"project"`, `"dataset"`, `"sample"` or `"measurement"` for a model of that type and `""` for any other.

### Context

{py:meth}`~fairdm.contrib.plugins.base.Plugin.get_context_data` adds to the context of the view it is combined with:

| Key | What it holds |
|---|---|
| `base_object` | The record |
| `object` | The view's own object, or `base_object` when it has none |
| `breadcrumbs` | The trail from `get_finished_breadcrumbs()` |
| `plugin_menu` | The record type's navigation menu, which the base template draws as tabs |
| `record_kind` | `record_kind(registered_model)`. The active tab is underlined in that type's colour, or the primary colour when it is empty |
| `plugin_media` | The `Media` built from the inner class, or `None` |

## Addresses and URL names

A plugin is mounted at `<record prefix>/<url_path>/` and a page in `extra_views` at `<record prefix>/<plugin url_path>/<page url_path>/`. A plugin whose `url_path` is `None` has no segment. URL names are flat, with no nested namespace, and unique for each record type:

| Page | URL name | Example |
|---|---|---|
| The plugin | `<name>` | `sample:loans` |
| A page in `extra_views` | `<plugin name>-<page name>` | `sample:loans-loan-request` |

A page's name is its class name slugified unless it sets `name`: `LoanRequest` becomes `loan-request`. A plugin's tab is marked as the current page on every address the plugin mounts.

```pycon
>>> from fairdm.plugins import reverse
>>> reverse(sample, "loans-loan-request")
'/samples/0b8f1c2e-…/loans/request/'
```

### Mounting a record type

A record type accepts plugins as soon as one is registered against it. Its records are served beneath `<prefix>/<route>/`, with the prefix the model's plural name as a slug and the route `<str:uuid>` unless the model declares another, in a namespace named for the model lowercased. `Station` is served at `/stations/<uuid>/` in the `station` namespace, with no URL configuration written. FairDM's own five record types keep the addresses in the table above, with `Contributor` declaring the prefix `contributor`.

A model with no attachment point is not served: an abstract model, a model with a field missing that its address finds its record by, and a model that has a parent model, such as a sample type or a proxy, which is served beneath the parent's address. Register the plugin against the parent and narrow it with `is_instance_of`.

### The start-up report

`manage.py check`, and so `runserver`, prints two information messages. `fairdm.I400` lists each model a plugin is registered against, the address it is served beneath and the plugins attached to it. `fairdm.I401` names each registration that attached nowhere, with the reason, and is absent when every registration attached. Both come from {py:func}`~fairdm.contrib.plugins.report.report_messages`, which the system check {py:func}`~fairdm.contrib.plugins.report.check_plugin_report` runs under the tag `plugin_report`.

## `registry`

`registry` is the one {py:class}`~fairdm.contrib.plugins.registration.PluginRegistry` of the process. Import it with `from fairdm.plugins import registry`.

| Name | Signature | Returns |
|---|---|---|
| `register` | `register(*models, **kwargs)` | The decorator, also `plugins.register` |
| `declare_addressing` | `declare_addressing(model, route, lookup, prefix=None)` | `None`. Raises `ValueError` when a name in `lookup` is not captured by `route`. `prefix` is the segment the records are served beneath when it is not the model's plural name |
| `get_addressing` | `get_addressing(model)` | The declared `(route, lookup)` pair, or the defaults |
| `route_for` | `route_for(model)` | The route fragment the record's plugins are mounted beneath |
| `prefix_for` | `prefix_for(model)` | The segment before the route: the declared prefix, or the model's plural name as a slug |
| `attachment_problem` | `attachment_problem(model)` | Why the model cannot be served, or `None` |
| `attachments` | `attachments()` | One `Attachment` for each model a plugin is registered against: `model`, `plugins` (class names), `address` and `problem`. Exactly one of the last two is `None` |
| `mounted_urls` | `mounted_urls()` | The patterns of every model that can be served, which `fairdm.conf.urls` includes |
| `lookup_for` | `lookup_for(model)` | The map from URL keyword to model field |
| `get_plugins_for_model` | `get_plugins_for_model(model)` | The registered `(plugin class, options)` pairs, empty when there are none |
| `get_urls_for_model` | `get_urls_for_model(model)` | The URL patterns of every plugin registered for `model`. It rebuilds the model's menu, so calling it twice adds no tab twice |
| `get_plugin_menu_for_model` | `get_plugin_menu_for_model(model)` | The record type's menu, named `<Model>Menu` |

The default addressing is the route `<str:uuid>` with the lookup `{"uuid": "uuid"}`. A record identified some other way declares it before its patterns are built:

```python
from fairdm.plugins import registry

registry.declare_addressing(
    Station, route="<str:code>", lookup={"code": "code"}
)
```

## Helper functions

| Function | Signature | Returns |
|---|---|---|
| {py:func}`~fairdm.contrib.plugins.access.is_instance_of` | `is_instance_of(*model_classes)` | A `check(request, obj)` that passes when `obj` is an instance of one of the classes, and when `obj` is `None` |
| {py:func}`~fairdm.contrib.plugins.access.has_perm` | `has_perm(request, permission, obj=None)` | Whether the user holds `permission` on `obj`, or on the whole model when `obj` is `None`. On a record a model-wide grant counts only through one of FairDM's portal roles. The answer is kept for the rest of the request |
| {py:func}`~fairdm.contrib.plugins.access.holds_level` | `holds_level(request, level, obj)` | Whether the viewer holds `"view"`, `"edit"` or `"manage"` on a project, dataset, sample or measurement, as the `view_`, `change_` and `delete_` permission of its model. `False` for a visitor and for any other record. Raises `ValueError` for any other level |
| {py:func}`~fairdm.contrib.plugins.access.record_is_visible` | `record_is_visible(request, obj)` | Whether the user may see the record by its own page's rule. Every other record, and `None`, passes. Kept on the request |
| {py:func}`~fairdm.contrib.plugins.access.can_open` | `can_open(view_class, request, obj=None)` | Whether the record is visible, the class's `check` passes and every `permission` is held. It reads only the class it is given, so a page in `extra_views` takes nothing from its plugin |
| {py:func}`~fairdm.contrib.plugins.utils.reverse` | `reverse(instance, view_name, *args, **kwargs)` | The URL of a plugin for a record, in the record's `type_of` namespace when it has one, with the record's addressing keywords filled in |
| {py:func}`~fairdm.contrib.plugins.utils.slugify` | `slugify(text)` | The slug a class name becomes: `URLTestPlugin` becomes `url-test-plugin` |

```python
from fairdm.plugins import can_open, holds_level


def on_the_team(request, sample):
    return holds_level(request, "view", sample)


can_open(Loans, request, sample)
```

## Mixins

`fairdm.contrib.plugins.mixins.PrivateRecordNotFoundMixin` answers a refused request for a non-public record with a 404, so the address does not confirm the record exists. A refusal on a public record is the usual one. It reads `open_to_everyone` from the record, so it suits projects and datasets. List it before `Plugin`:

```python
from fairdm.contrib.plugins.mixins import PrivateRecordNotFoundMixin
from fairdm.plugins import Plugin
from fairdm.views import FairDMTemplateView


class DatasetNotes(PrivateRecordNotFoundMixin, Plugin, FairDMTemplateView): ...
```

## `PluginRegistrationError`

{py:class}`~fairdm.contrib.plugins.checks.PluginRegistrationError` subclasses Django's `ImproperlyConfigured` and is raised when the module registering the plugin is imported. Its message reads `<plugin> registered against <model>: <problem>`. The guide shows [what the portal does then](../guides/plugins.md#mistakes-stop-the-portal).

| Refused | Problem in the message |
|---|---|
| No model given | `no model was given to register against` |
| A value that is not a model class | `expected a Django model, got <type>` |
| A `check` that is neither bool nor callable | `check is a <type>, which cannot be called. …` |
| A `url_path` Django rejects | `url_path '<segment>' is not a valid route (…)` |
| Another plugin with the same name | `<Other> already uses the name '<name>'`, with the plugin's module in front of `<Other>` when both classes share a name |
| Another plugin with the same segment | `<Other> already serves the segment '<segment>'` |
| A URL name another plugin generates | `would generate the address name '<name>', which <Other> already generates` |
| An `extra_views` entry that is not a `Plugin` | `extra_views contains <value>, which is not a Plugin subclass` |
| The plugin among its own `extra_views` | `extra_views contains the plugin itself` |
| An `extra_views` entry with `extra_views` | `extra_views contains <Page>, which declares extra_views of its own; nesting is not supported` |
| An `extra_views` entry with `url_path = None` | `<Page> has no url_path, so it would collide with the plugin's own address` |
| Two `extra_views` on one segment | `<Page> and <Other> both claim the segment '<segment>'` |

Registering one plugin class twice against a record type is refused as a repeated name.

## Tabs FairDM registers

Each tab is a plugin, so these are the `order` values to choose a place among. `menu=False` plugins, such as the six editing pages in [record editing pages](record-editing-pages.md) and the full activity lists in [recent activity](recent-activity.md), have no tab.

| Record | Tab | `order` | Registered by |
|---|---|---|---|
| Project, dataset, sample, measurement, contributor | Overview | `0` | The record's `plugins` module, the [overview plugin](overview-plugins.md) |
| Contributor | Members, on organizations only | `50` | `fairdm.contrib.contributors.plugins.organisation` |
| Project | Datasets | `100` | `fairdm.core.project.plugins` |
| Contributor | Projects | `100` | `fairdm.contrib.contributors.plugins.person` |
| Contributor | Datasets | `200` | `fairdm.contrib.contributors.plugins.person` |
| Project, dataset, sample, measurement | Contributors | `150` | `fairdm.contrib.contributors.plugins.tab` |
| Dataset, project, contributor | Samples | `300` | `fairdm.contrib.collections.plugins` |
| Dataset, project, contributor | Measurements | `400` | `fairdm.contrib.collections.plugins` |
| Sample | Measurements | `400` | `fairdm.contrib.collections.plugins` |

### Samples and Measurements

`Samples` and `Measurements` in `fairdm.contrib.collections.plugins` subclass {py:class}`~fairdm.contrib.collections.plugins.RecordsTab`, a plugin that is also a table view, with the `url_path` values `samples` and `measurements`. Each lists the samples or the measurements of the record whose page it is on, one registered type at a time, with 50 rows to a page.

| Attribute | Default | What it sets |
|---|---|---|
| `base_model` | none, `Sample` or `Measurement` on the two tabs | The kind of record listed |
| `kind_label` | `""` | The kind's plural name, which heads the page and ends the breadcrumb trail |
| `paginate_by` | `50` | Rows to a page |
| `check` | `records_are_offered` | Whether the tab opens. For a dataset or project it applies the record's own visibility. A contributor's tabs are offered to everyone |
| `record_state` | `"listed"` | `"empty"` in the context when no type of the kind is registered |

| Method | Returns |
|---|---|
| `holder` (property) | `"dataset"`, `"project"` or `"contributor"`, from the model the mount serves |
| `scope()` | Every record of the kind that belongs to the page's record. A contributor's is `Contributor.get_associated_records(base_model)` |
| `viewer()` | The request's user, or `None` on a contributor's page unless it is the person's own (`is_own_page()`) |
| `visible_records()` | `scope()` narrowed with `visible_to(viewer())` |
| `scope_filters(filterset)` | Takes the `dataset` filter off a dataset's own tab and scopes the dataset and sample autocompletes to what the viewer may see |

The first type listed is the most numerous, and the address `…/samples/<slug>/` names another, answering 404 for a slug no registered type has. Records of a type that is no longer registered are listed under the slug `other`. The context holds `record_state`, `type_entries`, `current_type`, `kind`, `holder` and `own_page`. The page renders `record_lists/records.html`.

A sample's Measurements tab is `SampleMeasurements`, named and served at `measurements` (`sample:measurements`). It lists the measurements made on the sample that the viewer may see, one table for each type, each with the prefix `<type slug>-` such as `?xrf-page=2`, and has the sample overview's `check`. Its context holds `sections`, one dict per type with its `type` and its `table`. Its template is `record_lists/sample_measurements.html`.

### Members

`OrganizationMembers` in `fairdm.contrib.contributors.plugins.organisation` is registered on `Contributor` with the `url_path` `members` and the URL name `contributor:organization-members`. Its check is `is_instance_of(Organization)`, so it is offered on an organization's page only, and a person's `members/` address answers 404. It subclasses `PersonListView`, so it takes that page's cards, search and filters. It lists the organization's current, verified members, the owner first, then administrators, then members, each by name.
