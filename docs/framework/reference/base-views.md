# Base views

FairDM's base views are the classes a page of a portal or an addon subclasses and configures: seven in `fairdm.views`, and two mixins for views that sit behind a record. Reach for this page to find the attribute that changes what a page draws.

Each base view puts django-mvp's view under django-meta's `MetadataMixin`, which adds a `meta` object to the context. django-mvp draws the page inside the application shell. The [views guide](../guides/views.md#seven-views) teaches how the layers fit, and the [home page reference](../../portal-developers/reference/home-page.md) covers the one view this page leaves out.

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

`MetadataMixin` builds `meta` from view attributes, each with a `get_meta_*` method. The ones set most often:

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

## `FairDMTemplateView`

A page that renders a template. Based on `MetadataMixin` and `MVPTemplateView`. Context: `meta`, `page`.

| Attribute | Type | Default | What it does |
|---|---|---|---|
| `template_name` | `str` | `"page_view.html"` | django-mvp's page template, which draws the page's heading and your content |

```python
from fairdm.views import FairDMTemplateView


class LoansHelp(FairDMTemplateView):
    template_name = "loans/help.html"
    page_title = "Borrowing a sample"
    title = "Borrowing a sample"
    description = "How a researcher asks to borrow a sample."
```

## `FairDMListView`

A paginated list drawn as cards or custom items. Based on `MetadataMixin` and `MVPListView`. The search, the sort and the filters all come from one filterset. Context: `meta`, `page`, `grid_config`, `list_item_template`, `empty_state`, `filter`, `object_list`. Its trail is empty on a top-level list, and otherwise leads with the listed type's icon.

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

Hooks: `get_queryset()`, `get_grid_config()`, `get_list_item_template()`, `get_empty_state_heading()` and `get_empty_state_message()`.

The class refuses at import a declaration of `search_fields`, `max_search_words`, `get_search_fields`, `order_by` or `get_order_by_choices`, and one that also inherits django-filter's `FilterView`, each with `ImproperlyConfigured`. The search and the sort belong on the filterset. A `filter_layout` or `toolbar_filters` that names a field the filterset lacks, or a layout that holds a field twice, raises the same when the page is drawn. {py:class}`~fairdm.views.base.FairDMListView` is the generated entry.

```{literalinclude} ../example/loans/views.py
:language: python
:caption: loans/views.py
```

## `FairDMTableView`

A paginated list drawn as a table by django-tables2, in a card with its title, row count, Add button, search, filters and pager. Based on `MetadataMixin` and `MVPTableView`. Context: `meta`, `page`, `table`, `filter`.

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

Filter fields are drawn with ids that start `id_filter_`, such as `id_filter_status`, so one never shares an id with the same field of a create form on the page. A page that extends `table_view.html` overrides `page.title_bar`, `page.toolbar`, `page.pager`, `page.table` and `page.table_container`, and emptying a block leaves its part out. Buttons beside Add go in the `actions` slot of `<c-mvp-tables.table.title-bar>` and buttons before Filters in the `actions` slot of `<c-mvp-tables.table.toolbar>`. A view that declares `order_by` raises `ImproperlyConfigured`, so the ordering belongs on the table class.

```{literalinclude} ../example/loans/all_loans.py
:language: python
:caption: loans/all_loans.py
```

## `FairDMDetailView`

A page for one object, adding nothing to `MVPDetailView` apart from the metadata. Context: `meta`, `page`, `object`. Its template candidates are `<app_label>/<model_name>_detail.html`, then `detail_view.html`.

| Attribute | Type | Default | What it does |
|---|---|---|---|
| `model` | model class | `None` | The model to show |
| `slug_field`, `pk_url_kwarg` | Django's | | How the object is found |

```python
from django.shortcuts import get_object_or_404

from fairdm.views import FairDMDetailView
from sediments.models import SedimentSample


class CoreDetail(FairDMDetailView):
    model = SedimentSample

    def get_object(self, queryset=None):
        return get_object_or_404(SedimentSample, core_number=self.kwargs["core"])
```

The pages of a project, dataset, sample or measurement are [plugins](plugins.md), not subclasses of this class.

## `FairDMCreateView` and `FairDMUpdateView`

A form that creates or edits an object. Based on `MVPCreateView` and `MVPUpdateView`. Neither adds attributes. Context: `meta`, `page`, `form`, and for the update view `object` and `delete_url`, which is empty when no deletion page is registered. Template candidates: `<app_label>/<model_name>_form.html`, then `form_view.html`.

| Attribute | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `model` | model class | `None` | The model | A model |
| `fields` or `form_class` | list of `str` or `ModelForm` | none | The form | One of the two |
| `success_url` | `str` | `None` | Where to go after saving | A literal path, or a django-mvp shorthand for the model's other pages such as `"list"` and `"detail"` |

A `?next=` address that stays on the site wins. Without a `success_url` the create and update views redirect to the object's `get_absolute_url()`, and raise `ImproperlyConfigured` when it has none.

```python
from fairdm.views import FairDMUpdateView
from loans.models import Loan


class LoanNote(FairDMUpdateView):
    model = Loan
    fields = ["purpose"]
    success_url = "detail"
```

## `FairDMDeleteView`

A confirmation page that deletes an object. Based on `MVPDeleteView`. Context: `meta`, `page`, `object`, and the deletion preview and protection state. Template candidates: `<app_label>/<model_name>_confirm_delete.html`, then `delete_view.html`.

| Attribute | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `model` | model class | `None` | The model to delete | A model |
| `success_url` | `str` | `None` | Where to go after deleting | A literal path or a shorthand such as `"list"`. When unset the model's list page, and `ImproperlyConfigured` when there is none |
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

A record that something else relies on cannot be deleted. The page names what stands in the way and draws no submit control, for relations declared `on_delete=PROTECT` and `on_delete=RESTRICT`.

```python
from fairdm.views import FairDMDeleteView
from loans.models import Loan


class LoanDelete(FairDMDeleteView):
    model = Loan
    success_url = "list"
    require_confirmation = True
```

## `RelatedObjectMixin`

For a view behind the page of a core record. It fetches the record from the address and puts it in the context. List it before the view class. The [views guide](../guides/views.md#behind-a-record) teaches when to use it, and a page reached through a registered address is a [plugin](plugins.md) instead.

| Name | Type | Default | What it does |
|---|---|---|---|
| `base_model` | model class | `None` | The model the record is fetched from |
| `base_object_url_kwarg` | `str` | `"uuid"` | The URL keyword that holds the record's `uuid` |
| `base_object` | property | | The record with that `uuid`. A record that does not exist answers 404 |
| `get_related_model()` | method | | The model class the `uuid` belongs to |

The mixin adds `base_object`, `base_model`, `base_model_name`, `non_polymorphic_object` and the record again under its lowercase model name to the context. `SampleLoans` above is an example.

## `CreatedByUserMixin`

For a view that creates a project or a dataset. On a valid form it sets `created_by` to the signed-in user, saves, and credits that user at the manage level with the roles of `fairdm.core.vocabularies.CREATOR_ROLES`. A superuser is recorded as the creator and not credited. List it before the view class. A portal that replaces the project or dataset create view keeps the credit by keeping the mixin.

```python
from django.contrib.auth.mixins import LoginRequiredMixin

from fairdm.core.project.forms import ProjectCreateForm
from fairdm.core.project.models import Project
from fairdm.views import FairDMCreateView
from fairdm.views.mixins import CreatedByUserMixin


class FieldProjectCreate(LoginRequiredMixin, CreatedByUserMixin, FairDMCreateView):
    model = Project
    form_class = ProjectCreateForm
    template_name = "projects/create.html"
```

## `RecordCardListMixin`

Lays out a list of record cards as the project and dataset lists are: one card per row (`grid = {"cols": 1, "gap": 4}`), `page_width = PageWidth.MEDIUM`, the filters in a panel that slides in from the end at every width, and `page_class = "record-list"`, which the list toolbar's styles select on. List it before `FairDMListView`, and set any of the four attributes on the view to change it.

```python
from fairdm.core.project.models import Project
from fairdm.views import FairDMListView
from fairdm.views.mixins import RecordCardListMixin


class FieldProjectList(RecordCardListMixin, FairDMListView):
    model = Project
    list_item_template = "projects/project_card.html"
```
