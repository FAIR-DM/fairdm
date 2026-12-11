# How FairDM views are layered

Every FairDM view adds page metadata to a django-mvp view, which adds the portal's page shell to a Django view. Your portal's views should extend the FairDM layer and never the ones beneath it.

A portal's pages need to look and behave alike, and Django's views know nothing about the portal. FairDM stacks its views on django-mvp's so that every page gets the same shell, and so that your own code has one place to extend.

## Three layers

Every one of [FairDM's base views](../reference/record-pages/base-views.md) is a three-layer stack:

| Django view | django-mvp view | FairDM view |
|---|---|---|
| `TemplateView` | `MVPTemplateView` | `FairDMTemplateView` |
| `ListView` | `MVPListView` | `FairDMListView` |
| `DetailView` | `MVPDetailView` | `FairDMDetailView` |
| `CreateView` | `MVPCreateView` | `FairDMCreateView` |
| `UpdateView` | `MVPUpdateView` | `FairDMUpdateView` |
| `DeleteView` | `MVPDeleteView` | `FairDMDeleteView` |
| `ListView` with django-tables2 | `MVPTableView` | `FairDMTableView` |

**Django** supplies the request lifecycle: forms, querysets, pagination and redirects.

**django-mvp** puts the result in the application shell. It adds the page title, subtitle and breadcrumbs, resolves the addresses of a model's other pages for `success_url` and the back link, builds the search, sort and filters of a list from one django-filter filterset, and renders forms and deletion pages in the shell's layout.

**FairDM** puts django-meta's `MetadataMixin` first, ahead of the django-mvp view. Every page then carries a `meta` object that describes it for search engines and for link previews.

## Why FairDM adds a layer

A portal has three needs that Django's views do not meet alone:

1. **Every page sits in the same shell.** A page that extends a plain Django view has no heading, no breadcrumbs and no navigation.
2. **Every page can describe itself.** Search engines and link previews read metadata, and portal content should be found.
3. **Your code has one stable place to extend.** When your views extend the FairDM class, a change that FairDM makes for every page lands in one place, and your views get it without edits.

The third need has a visible example. `FairDMListView` changes how the breadcrumb trail is drawn, and every portal list view that extends it receives the change. A list at the top of the navigation draws no trail, because its one step would only repeat the page's title. Any other list leads its trail with the icon of the record type it lists.

Because the FairDM layer is thin, a view that extends it behaves as the django-mvp view would, plus metadata. `FairDMCreateView`, `FairDMDetailView` and `FairDMUpdateView` add nothing else.

## Which layer to extend

Extend the FairDM class. Do not extend `MVPListView` or Django's `ListView` directly. A view that skips the FairDM layer has no `meta` object and misses any change FairDM makes there.

A project, dataset, sample or measurement page is not a standalone detail view. It is a plugin, which combines `Plugin` with a FairDM view such as `FairDMTemplateView`, so the page gets its address, its tab and its record from [the plugin machinery](../reference/plugins-and-addons/plugins.md) and its layout from the view. Extend `FairDMDetailView` directly when a record's page needs no extra pages and no tab of its own.

## List or table view

Both show a collection, but they answer different needs.

| | `FairDMListView` | `FairDMTableView` |
|---|---|---|
| Layout | Cards or custom items | Rows and columns |
| What you write | An item template | A `django_tables2.Table` class |
| Sorting | A `SortFilter` on the filterset | The column headers |
| Page size | 25 | 100 |
| Suits | Browsing, search results, galleries | Scanning and comparing many records |

Choose the list view when each record deserves a card of its own. Choose the table view when the reader needs to compare many records at once.

The two differ in where they put ordering because a table already has a natural control for it, the column header. A table view therefore ignores a `SortFilter` and refuses an `order_by` on the view, and sends you to the table class instead. A list view has no headers, so its sort is a filter.
