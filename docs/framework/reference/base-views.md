# Base views

Every page of a portal or an addon starts from one of seven base views, each a django-mvp view with metadata added.

Each base view puts django-mvp's view under django-meta's `MetadataMixin`, which adds a `meta` object to the context, and django-mvp draws the page inside the application shell. Two mixins serve the views that sit behind a record. The home page view is not one of the seven and has its own entry in the [home page reference](../../portal-developers/reference/home-page.md).

| To build | Subclass | Based on |
|---|---|---|
| A page with a template and no object | {py:class}`~fairdm.views.base.FairDMTemplateView` | `MVPTemplateView` |
| A list of objects as cards | {py:class}`~fairdm.views.base.FairDMListView` | `MVPListView` |
| A list of objects as a table | {py:class}`~fairdm.views.base.FairDMTableView` | `MVPTableView` |
| A page for one object | {py:class}`~fairdm.views.base.FairDMDetailView` | `MVPDetailView` |
| A form that creates an object | {py:class}`~fairdm.views.base.FairDMCreateView` | `MVPCreateView` |
| A form that edits an object | {py:class}`~fairdm.views.base.FairDMUpdateView` | `MVPUpdateView` |
| A confirmation page that deletes an object | {py:class}`~fairdm.views.base.FairDMDeleteView` | `MVPDeleteView` |

## Shared by every view

Every base view takes these attributes and hooks as well as its own.

### Page attributes

These come from django-mvp's `PageMixin`. Each has a `get_*` method of the same name for a value that depends on the request.

| Attribute | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `page_title` | `str` | `""` | The page heading | Any string. On the form views a `%(verbose_name)s` placeholder |
| `page_lead` | `str` | `""` | The line under the heading | Any string |
| `page_class` | `str` | `""` | Classes added to the page container after `mvp-page` | Any classes |
| `page_width` | `PageWidth` | `PageWidth.WIDE` | How wide the content is | `NARROW`, `MEDIUM`, `WIDE` or `FULL` from `mvp.views` |
| `breadcrumbs` | list of dicts | `[]` | The trail | Dicts with `text` and, optionally, `href` |
| `page_info` | `dict` | `{}` | The page's info dialog, opened from an icon beside the heading | A dict with `text`, and optionally `size` |
| `page_info_actions` | list of dicts | `[]` | Buttons at the foot of that dialog | Button dicts |

The context holds a `page` dict with the keys `title`, `subtitle`, `class`, `breadcrumbs`, `info`, `info_actions` and `width`. Each view starts from these defaults:

| View | `page_class` | `page_width` | `page_title` |
|---|---|---|---|
| `FairDMTemplateView` | `""` | `WIDE` | `""` |
| `FairDMListView` | `""` | `WIDE` | `""` |
| `FairDMTableView` | `"mvp-table-page"` | `"full"` | `""` |
| `FairDMDetailView` | `"mvp-detail-page"` | `WIDE` | the object's string form |
| `FairDMCreateView` | `"mvp-form-page mvp-create-page"` | `NARROW` | `"Create %(verbose_name)s"` |
| `FairDMUpdateView` | `"mvp-form-page mvp-update-page"` | `NARROW` | `"Update %(verbose_name)s"` |
| `FairDMDeleteView` | `"mvp-delete-page"` | `NARROW` | `"Delete %(verbose_name)s"` |

### Metadata attributes

`MetadataMixin` builds `meta` from view attributes, each with a `get_meta_*` method. The attributes set most often are these:

| Attribute | What it sets |
|---|---|
| `title` | The page title in `<title>` and in the Open Graph and Twitter Card tags |
| `description` | The description in those tags |
| `image` | The share image, as an absolute URL |
| `keywords` | The keywords, an iterable of strings |

The other attributes, such as `url`, `object_type`, `site_name` and `schema`, are in the [django-meta documentation](https://django-meta.readthedocs.io/). To output the tags, include `{% include "meta/meta.html" with meta=meta %}` in the `<head>` of the base template.

:::{admonition} A share image from static files
:class: warning

Return `static(...)` from `get_meta_image()`. Setting `image = static(...)` in the class body runs as the module is imported, before `collectstatic` has written the [hashed names](../../portal-developers/reference/settings.md#storages), and stops `collectstatic` in production.
:::

## {py:class}`~fairdm.views.base.FairDMTemplateView`

- **Signature**: `FairDMTemplateView(MetadataMixin, MVPTemplateView)`
- **What it does**: Renders a template. The context holds `meta` and `page`.

| Attribute | Type | Default | What it does |
|---|---|---|---|
| `template_name` | `str` | `"mvp/placeholder_view.html"` | django-mvp's placeholder page, shown until a view names its own template |

```{literalinclude} ../example/reference/base_views.py
:language: python
:caption: reference/base_views.py
:start-at: def template_view
:end-before: def detail_view
```

## {py:class}`~fairdm.views.base.FairDMListView`

- **Signature**: `FairDMListView(MetadataMixin, MVPListView)`
- **What it does**: Draws a paginated list as cards or custom items. The search, the sort and the filters all come from one filterset. The context holds `meta`, `page`, `grid_config`, `list_item_template`, `empty_state`, `filter` and `object_list`. The trail is empty on a top-level list, and otherwise leads with the listed type's icon. The hooks are `get_queryset()`, `get_grid_config()`, `get_list_item_template()`, `get_empty_state_heading()` and `get_empty_state_message()`.
- **Raises**: `ImproperlyConfigured` at import for a declaration of `search_fields`, `max_search_words`, `get_search_fields`, `order_by` or `get_order_by_choices`, and for a view that also inherits django-filter's `FilterView`. The search and the sort belong on the filterset. A `filter_layout` or `toolbar_filters` that names a field the filterset lacks, or a layout that holds a field twice, raises the same when the page is drawn.

| Attribute | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `model` | model class | `None` | The model to list | A model |
| `paginate_by` | `int` | `25` | Objects to a page | An integer |
| `grid` | `dict` | `{"cols": 1, "gap": 2}` | The responsive grid, given to the template as `grid_config` | `cols`, `gap` and breakpoint keys such as `sm` and `lg` |
| `list_item_template` | `str` or `None` | `None` | The template drawn for each item | `None` takes `<app_label>/<model_name>_list_item.html` |
| `filterset_class` | `FilterSet` subclass or `None` | `None` | The filterset holding the search (`mvp.filters.SearchFilter`), the sort (`mvp.filters.SortFilter`) and the filters | A django-filter `FilterSet` |
| `filter_layout` | crispy-forms `Layout` or `None` | `None` | Where each filter goes. `ToolbarDropdown` and `ToolbarInline` items sit in the toolbar and every other field in the filter panel | A `Layout` that names each field once |
| `toolbar_filters` | list of `str` | `[]` | The filterset fields drawn in the toolbar | Names of filterset fields |
| `empty_state_heading` | `str` or `None` | `"There's nothing here yet"` | The heading of the empty list | `None` shows none |
| `empty_state_message` | `str` or `None` | A line pointing at the create button | The text under that heading, left out for a user who cannot create | `None` shows none |

```{literalinclude} ../example/loans/views.py
:language: python
:caption: loans/views.py
```

## {py:class}`~fairdm.views.base.FairDMTableView`

- **Signature**: `FairDMTableView(MetadataMixin, MVPTableView)`
- **What it does**: Draws a paginated list as a table by django-tables2, in a card with its title, row count, Add button, search, filters and pager. The context holds `meta`, `page`, `table` and `filter`. Filter fields are drawn with ids that start `id_filter_`, such as `id_filter_status`, so one never shares an id with the same field of a create form on the page. A page that extends `table_view.html` overrides `page.title_bar`, `page.toolbar`, `page.pager`, `page.table` and `page.table_container`, and emptying a block leaves its part out. Buttons beside Add go in the `actions` slot of `<c-mvp-tables.table.title-bar>` and buttons before Filters in the `actions` slot of `<c-mvp-tables.table.toolbar>`.
- **Raises**: `ImproperlyConfigured` for a view that declares `order_by`, so the ordering belongs on the table class.

| Attribute | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `model` | model class | `None` | The model to list | A model |
| `table_class` | `Table` subclass | `None` | The columns. Required | A django-tables2 `Table` |
| `template_name` | `str` | `None`, which draws `table_view.html` | The page | `"table_view_fill.html"` draws the table straight on the page with no card, filling the height under the app header |
| `table_fit` | `str` | `"screen"` | `"screen"` fits the card under the app header so only the rows scroll | `"content"` lets the card grow with its rows |
| `table_filters_as` | `str` | `"drawer"` | `"drawer"` opens the filters from the Filters button | `"beside"` puts them in a column next to the table |
| `filterset_class` | `FilterSet` subclass or `None` | `None` | The filterset holding the search and the filters. A `SortFilter` on it is ignored, because the column headers sort | A django-filter `FilterSet` |
| `filter_layout` | `Layout` or `None` | `None` | As on the list view | |
| `toolbar_filters` | list of `str` | `[]` | The filterset fields drawn in the toolbar | Names of filterset fields |
| `paginate_by` | `int` | `100` | Rows to a page. It is the only page-size control and wins over `Table.Meta.per_page` | An integer |

```{literalinclude} ../example/loans/all_loans.py
:language: python
:caption: loans/all_loans.py
```

### The filter form's scripts

`base.html` loads django-tomselect's script on every page, and an autocomplete filter's widget adds the same script to the filter form's media, which the list and table pages write into the page. Both views pass their filterset through `leave_out_page_scripts(filterset)`, which gives the filterset's form the `PageScriptsAlreadyLoaded` mixin: the form's `media` then holds its stylesheets and every script except those in `PAGE_SCRIPTS`, so the script loads once. A view that overrides `get_filterset()` keeps this as long as it calls `super()`.

## {py:class}`~fairdm.views.base.FairDMDetailView`

- **Signature**: `FairDMDetailView(MetadataMixin, MVPDetailView)`
- **What it does**: Shows one object, adding nothing to `MVPDetailView` apart from the metadata. The context holds `meta`, `page` and `object`. Its template candidates are `<app_label>/<model_name>_detail.html`, then `detail_view.html`. The pages of a project, dataset, sample or measurement are [plugins](plugins.md), not subclasses of this class.

| Attribute | Type | Default | What it does |
|---|---|---|---|
| `model` | model class | `None` | The model to show |
| `slug_field`, `pk_url_kwarg` | Django's | | How the object is found |

```{literalinclude} ../example/reference/base_views.py
:language: python
:caption: reference/base_views.py
:start-at: def detail_view
:end-before: def update_view
```

## {py:class}`~fairdm.views.base.FairDMCreateView` and {py:class}`~fairdm.views.base.FairDMUpdateView`

- **Signature**: `FairDMCreateView(MetadataMixin, MVPCreateView)` and `FairDMUpdateView(MetadataMixin, MVPUpdateView)`
- **What it does**: Shows a form that creates or edits an object. Neither adds attributes. The context holds `meta`, `page` and `form`, and for the update view `object` and `delete_url`, which is empty when no deletion page is registered. Template candidates are `<app_label>/<model_name>_form.html`, then `form_view.html`. A `?next=` address that stays on the site wins over `success_url`.
- **Raises**: `ImproperlyConfigured` when there is no `success_url` and the object has no `get_absolute_url()`.

| Attribute | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `model` | model class | `None` | The model | A model |
| `fields` or `form_class` | list of `str` or `ModelForm` | none | The form | One of the two |
| `success_url` | `str` | `None` | Where to go after saving. Without one the view redirects to the object's `get_absolute_url()` | A literal path, or a django-mvp shorthand for the model's other pages such as `"list"` and `"detail"` |

```{literalinclude} ../example/reference/base_views.py
:language: python
:caption: reference/base_views.py
:start-at: def update_view
:end-before: def delete_view
```

## {py:class}`~fairdm.views.base.FairDMDeleteView`

- **Signature**: `FairDMDeleteView(MetadataMixin, MVPDeleteView)`
- **What it does**: Shows a confirmation page that deletes an object. The context holds `meta`, `page`, `object`, and the deletion preview and protection state. Template candidates are `<app_label>/<model_name>_confirm_delete.html`, then `delete_view.html`. A record that something else relies on cannot be deleted: the page names what stands in the way and draws no submit control, for relations declared `on_delete=PROTECT` and `on_delete=RESTRICT`.
- **Raises**: `ImproperlyConfigured` when `success_url` is unset and the model has no list page.

| Attribute | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `model` | model class | `None` | The model to delete | A model |
| `success_url` | `str` | `None` | Where to go after deleting. When unset it is the model's list page | A literal path or a shorthand such as `"list"` |
| `show_related_objects` | `bool` | `False` | Lists the records the deletion also deletes | `True` |
| `require_confirmation` | `bool` | `False` | Makes the user type the object's name before **Delete** works | `True` |
| `confirmation_label` | `str` | `"Type the name to confirm"` | The label of that input | Any string |
| `related_objects_max_per_group` | `int` | `25` | Related objects listed in each group | An integer |
| `related_objects_attrs` | `dict` | `{"variant": "info"}` | Attributes of the alert that holds the related-objects summary | Alert attributes |

| Hook | Returns |
|---|---|
| `get_confirmation_value()` | The string the user types, `str(self.object)` by default |
| `get_back_url()` | The `?back` address when it stays on the site, else the model's list page, else the object's own page |
| `get_success_url()` | A `?next=` address, `success_url`, or the list page |

```{literalinclude} ../example/reference/base_views.py
:language: python
:caption: reference/base_views.py
:start-at: def delete_view
:end-before: def created_by_view
```

## `RelatedObjectMixin`

- **Signature**: `RelatedObjectMixin`
- **What it does**: Serves a view behind the page of a core record. It fetches the record from the address and puts it in the context, as `base_object`, `base_model`, `base_model_name`, `non_polymorphic_object` and the record again under its lowercase model name. List it before the view class. A page reached through a registered address is a [plugin](plugins.md) instead.
- **Raises**: A 404 when the record with that `uuid` does not exist.

| Name | Type | Default | What it does |
|---|---|---|---|
| `base_model` | model class | `None` | The model the record is fetched from |
| `base_object_url_kwarg` | `str` | `"uuid"` | The URL keyword that holds the record's `uuid` |
| `base_object` | property | | The record with that `uuid` |
| `get_related_model()` | method | | The model class the `uuid` belongs to |

```{literalinclude} ../example/loans/views.py
:language: python
:caption: loans/views.py
```

## `CreatedByUserMixin`

- **Signature**: `CreatedByUserMixin`
- **What it does**: Serves a view that creates a project or a dataset. On a valid form it sets `created_by` to the signed-in user, saves, and credits that user at the manage level with the roles of `fairdm.core.vocabularies.CREATOR_ROLES`. A superuser is recorded as the creator and not credited. List it before the view class. A portal that replaces the project or dataset create view keeps the credit by keeping the mixin.

```{literalinclude} ../example/reference/base_views.py
:language: python
:caption: reference/base_views.py
:start-at: def created_by_view
```

## `RecordCardListMixin`

- **Signature**: `RecordCardListMixin`
- **Default**: `grid = {"cols": 1, "gap": 4}`, `page_width = PageWidth.MEDIUM` and `page_class = "record-list"`.
- **What it does**: Lays out a list of record cards as the project and dataset lists are: one card per row, a page one step narrower than a list's default, and the filters in a panel that slides in from the end at every width. The list toolbar's styles select on `page_class`. List it before `FairDMListView`, and set any of the attributes on the view to change it.

```{literalinclude} ../example/reference/base_views.py
:language: python
:caption: reference/base_views.py
:start-at: def record_card_list_view
```
