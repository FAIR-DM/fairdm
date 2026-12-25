# Views

Every page FairDM draws is one of seven base views, configured rather than rewritten. A list, a table, a form and a deletion page are each a subclass with a few attributes set.

A portal's pages have to look and behave alike, and Django's own views know nothing of the portal's layout, breadcrumbs or search. FairDM stacks its views on django-mvp's so that a change to the shell or to a page's metadata reaches every page at once. This guide builds on the [plugins guide](plugins.md), whose **Loans** tab is a configured list view, and gives that tab a search, a filter and a sort. It then covers the other views a plugin or an addon's own page is built from, and the pages that edit a record.

## Seven views

Each base view puts django-meta's `MetadataMixin` ahead of django-mvp's view, which sits on Django's:

| To build | Subclass | django-mvp view |
|---|---|---|
| A page with a template and no object | `FairDMTemplateView` | `MVPTemplateView` |
| A list of objects as cards | `FairDMListView` | `MVPListView` |
| A list of objects as a table | `FairDMTableView` | `MVPTableView` |
| A page for one object | `FairDMDetailView` | `MVPDetailView` |
| A form that creates an object | `FairDMCreateView` | `MVPCreateView` |
| A form that edits an object | `FairDMUpdateView` | `MVPUpdateView` |
| A confirmation page that deletes an object | `FairDMDeleteView` | `MVPDeleteView` |

django-mvp draws the page's title, breadcrumbs and layout, and builds a list's search, sort and filters from one django-filter filter set. FairDM's layer adds a `meta` object to the context, which describes the page to search engines and link previews. It is thin on purpose. `FairDMCreateView`, `FairDMDetailView` and `FairDMUpdateView` add nothing else, and the [base views reference](../reference/base-views.md) lists the attributes each one takes.

Extend the FairDM class, never django-mvp's or Django's. A view that skips the layer has no `meta`, and misses any change FairDM later makes there.

## A configured list

The Loans tab asks for no more than a model, a title and a message for an empty list. To let the team find a request, give it a filter set that holds the search, the sort and the filters in one place:

```{literalinclude} ../example/loans/filters.py
:language: python
:caption: loans/filters.py
:start-at: import django_filters
```

`q` and `o` are django-mvp's names for the search and the sort, and each filter's name is its query parameter, as in `?q=ada&o=oldest`. `SearchFilter` keeps the loans in which some word of the term appears in some of the named fields, ignoring case. `SortFilter` takes options of a key, a label and the columns to order by, and each option ends in a unique column so the order holds across pages. A key that is not an option leaves the default order. The tab names the filter set, and says which of its fields the toolbar draws:

```{literalinclude} ../example/loans/plugins.py
:language: python
:caption: loans/plugins.py
```

A `ToolbarDropdown` or `ToolbarInline` item in `filter_layout` puts its field in the toolbar, and every other field goes in the filter panel. Name a field the filter set lacks and the view raises `ImproperlyConfigured`. The tab now answers `/samples/<uuid>/loans/?q=ada` with the loans whose borrower or purpose contains "ada", and `?status=approved` with the approved ones. `?o=status` lists them by status, then newest first.

Because the tab is a plugin, its `get_queryset` reads the model the plugin is registered against, as the plugins guide says. django-mvp then narrows whatever `get_queryset()` returns through the filter set, so the sample's own loans are what the search and the filters work on.

:::{admonition} The filter set owns search and sort
:class: warning

A list view that declares `search_fields`, `order_by` or the other attributes it used to read for these is refused when its module is imported. `FairDMListView` raises `ImproperlyConfigured` with "Declare a SearchFilter from mvp.filters on the view's filterset and set filterset_class", and a table view tells you to order on the table class. A view that also composes django-filter's `FilterView` is refused too, because a list view builds its own filter set.
:::

### What the page says

A page that has no loans says so with `empty_state_heading`, and `empty_state_message` adds a line under it. The tab sets the message to `None`, so only the heading shows. When a filter or a search is applied and nothing matches, the page draws "No results" with a **Clear all** link instead, and the link keeps the chosen sort. The heading is for a list that is empty to begin with.

Two more attributes shape a list. `paginate_by` is 25 and `grid` is one column, such as `{"cols": 1, "sm": 2, "lg": 3}` for a wider layout. Each item is drawn by `list_item_template`, which defaults to `<app_label>/<model_name>_list_item.html` and so finds the loan template from the plugins guide with no setting.

## Rows instead of cards

Choose `FairDMTableView` when a reader needs to compare many records at once, and `FairDMListView` when each deserves a card. The table view pages by 100, takes its columns from a `django_tables2` table class and sorts by the column headers, so it ignores a `SortFilter` and refuses an `order_by` on the view. A table of every loan in the portal reuses the tab's search and adds a filter by sample:

```{literalinclude} ../example/loans/tables.py
:language: python
:caption: loans/tables.py
```

The view takes the columns from `table_class`, and `toolbar_filters` names the filter set's fields that sit in the toolbar. `table_filters_as` chooses whether the rest open from a **Filters** button or stand beside the table:

```{literalinclude} ../example/loans/all_loans.py
:language: python
:caption: loans/all_loans.py
```

`RecordMultipleFilter` draws a searchable control for the chosen kind of record and offers the samples the viewer may see at its `scope`. The values come back as repeated parameters, `?sample=3&sample=5`.

## Behind a record

Most pages under a record are plugins, and a plugin finds its record itself. A view that isn't a plugin, such as a list of one sample's loans at an address of the addon's own, uses `RelatedObjectMixin`:

```{literalinclude} ../example/loans/views.py
:language: python
:caption: loans/views.py
```

List the mixin before the view class and set `base_model`. It reads the record's `uuid` from the address, answers 404 when no such record exists, and adds it to the context as `base_object` and again under its lowercase model name, here `sample`. It also adds `base_model`, `base_model_name` and `non_polymorphic_object`. `base_object_url_kwarg` names the URL keyword when it isn't `uuid`.

On a sediment sample `base_object` is a `SedimentSample`, and `non_polymorphic_object` is the same record read as a plain `Sample`.

## Forms and deletion

`FairDMCreateView` and `FairDMUpdateView` draw the form, so a plugin that creates or edits a record has no template. `fields` or `form_class` says what the form holds. After a save the view goes to `success_url`, which is a literal path. With none set, the view goes to the object's `get_absolute_url()` and raises `ImproperlyConfigured` when the object has none. `LoanRequest` and `LoanDecision` in the plugins guide set `get_success_url` instead, because their destination is a page of the sample.

A form built on `SampleFormMixin` takes the request and uses it to decide which datasets the person may choose, and it withholds `dataset` from someone who can't manage a saved sample. A view that uses one passes the request on:

```python
from sediments.forms import SedimentSampleForm

from fairdm.views import FairDMUpdateView


class SampleEdit(FairDMUpdateView):
    form_class = SedimentSampleForm

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["request"] = self.request
        return kwargs
```

`FairDMDeleteView` shows a confirmation page. A record that something else relies on can't be deleted, and the page lists what is in the way and offers no way to confirm. `require_confirmation` makes the person type the record's name, and `show_related_objects` lists what goes with it.

`CreatedByUserMixin` is for a view that creates a project or a dataset. On a valid form it sets `created_by` to the signed-in user, saves, and credits that user at the manage level through the [`Crediting` service](contributors-and-credit.md). The project and dataset create views use it, so a portal that replaces one keeps the step by keeping the mixin:

```python
from django.contrib.auth.mixins import LoginRequiredMixin

from fairdm.views import FairDMCreateView
from fairdm.views.mixins import CreatedByUserMixin


class FieldProjectCreateView(LoginRequiredMixin, CreatedByUserMixin, FairDMCreateView):
    pass
```

## Editing pages

A project, a dataset, a sample and a measurement are edited through the same six pages, written once in `fairdm/core/editing.py` and registered on all four models. A sample type a portal registers has them with no work, and [ADR 0026](../../adr/0026-a-records-editing-pages-are-six-shared-pages.md) records why they are shared. Each is a plugin with no tab, named in the record's namespace:

| Page | Name | Address of a sample's page | Needs |
|---|---|---|---|
| Edit details | `edit` | `/samples/<uuid>/edit/` | change |
| Descriptions | `descriptions` | `/samples/<uuid>/descriptions/` | change |
| Keywords | `keywords` | `/samples/<uuid>/keywords/` | change |
| Key dates | `key-dates` | `/samples/<uuid>/key-dates/` | change |
| Identifiers | `identifiers` | `/samples/<uuid>/identifiers/` | change |
| Delete | `delete` | `/samples/<uuid>/delete/` | delete |

Every page asks one question, in one order, on a view and again on a save. Someone who may neither see the record nor hold the permission is told it doesn't exist, with a 404. A visitor who may see the record is sent to sign in. A signed-in person who may see it and may not use the page is refused with a 403. The permission is the one the portal already checks, held on the record, on a record above it or through a portal role, so the pages grant nobody anything new. A person on a sample with the edit level opens the first five, and only the manage level opens **Delete**.

There is no editing menu. Each page is reached from the Edit control on the panel that shows what it changes, and the overview page draws a control only for a page its viewer may open. `edit_links` returns those addresses, keyed by the part of the record each page changes: `details`, `descriptions`, `keywords`, `dates`, `identifiers` and `delete`. The [overview pages guide](overview-pages.md) shows where each one is drawn.

The details page edits the record with the form its type's configuration returns. The sediment sample's configuration sets `form_class`, so the page offers `SedimentSampleForm`'s fields, less `dataset`, because no editing page can move a record. A type that sets `form_fields` instead offers those fields alone. The deletion page asks for the record's name before it deletes anything, and shows what goes with it.

:::{admonition} A page of FairDM's can't be replaced
:class: note

An addon can add pages to a record but can't remove or replace one of the six, and the plugin names `edit`, `descriptions`, `keywords`, `key-dates`, `identifiers` and `delete` are taken on every record type. The [record editing pages reference](../reference/record-editing-pages.md) lists the row sets behind dates and identifiers.
:::
