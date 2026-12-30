# Site search

Seven kinds of result let the header field, the dialog and the search page at `/search/` find any record a person may open.

FairDM registers seven kinds of result with django-mvp's search, so the header field, the dialog and the search page find projects, datasets, samples, measurements, people, organizations and literature. A kind finds records by running the list page's own `q` filter over the records the person may open.

django-mvp draws the screens. FairDM mounts them under `search/` with django-mvp's URL names, `mvp-search` for the page and `mvp-search-panel` for the dialog's panel, in views that [limit visitors](#limits). FairDM supplies what they find, in {py:mod}`fairdm.search`. The list's `q` filter is {py:class}`~fairdm.core.searching.RankedSearchFilter`, which finds a word cut short or with a letter wrong and orders the closest matches first, so the header, every list and the API's `q` parameter return the same records in the same order. A kind's list page and the pickers that choose a record of that kind search the same fields, from {py:class}`~fairdm.core.searching.SearchFields`.

## The base kind

{py:class}`~fairdm.search.RecordKind` is the base of all seven. It extends django-mvp's `Kind`, so a kind also sets `name`, `label`, `icon` and `description`.

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `filterset_class` | `FilterSet` class | `None` | The list's filter set. Only its `q` filter is used, and it is never instantiated. |
| `ordering` | tuple of field names | `("pk",)` | How the results are ordered. End it with `"pk"`, because the results page pages through them and one column is not a total order. |

Nothing is indexed, so the header and the list page agree on what matches. `records` and `describe` raise `NotImplementedError` until a subclass defines them.

### {py:meth}`~fairdm.search.RecordKind.records`

- **Signature**: `records(user)`
- **What it does**: Finds the records the person may open. A subclass must define it.
- **Returns**: A queryset.

### {py:meth}`~fairdm.search.RecordKind.describe`

- **Signature**: `describe(item)`
- **What it does**: Writes the line under a result's title. A subclass must define it.
- **Returns**: A `(where, passage)` pair of strings.

### {py:meth}`~fairdm.search.RecordKind.find`

- **Signature**: `find(query, request)`
- **What it does**: Filters `records(request.user)` by the filter set's `q` filter and orders the closest matches first, with `ordering` deciding ties. A subclass may override it.
- **Returns**: A queryset.

### {py:meth}`~fairdm.search.RecordKind.result`

- **Signature**: `result(item)`
- **What it does**: Builds a `Result` titled `str(item)` that links to `item.get_absolute_url()`, with the line from `describe`. A subclass rarely overrides it.
- **Returns**: A `Result`.

```{literalinclude} ../example/reference/site_search.py
:language: python
:caption: reference/site_search.py
:start-at: def a_kind_of_sediment_cores(
:end-before: def read_a_kind(
```

## The seven kinds

The page and the dialog list the kinds in this order. A record the person may not open is neither listed nor counted.

### {py:class}`~fairdm.search.ProjectKind`

- **Signature**: `ProjectKind` with `name = "projects"`.
- **Default**: `filterset_class` is `ProjectFilter` and `ordering` is `("name", "pk")`.
- **What it does**: Matches `uuid`, `name`, identifier values`. Public projects, and projects the person holds a level on.

### {py:class}`~fairdm.search.DatasetKind`

- **Signature**: `DatasetKind` with `name = "datasets"`.
- **Default**: `filterset_class` is `DatasetFilter` and `ordering` is `("name", "pk")`.
- **What it does**: Matches `name`, `uuid`, identifier values, description values, keywords`. Datasets `Dataset.all_objects.visible_to(user)` returns. A dataset's project name is shown only to someone who may see the project.

### {py:class}`~fairdm.search.SampleKind`

- **Signature**: `SampleKind` with `name = "samples"`.
- **Default**: `filterset_class` is `SampleFilter` and `ordering` is `("name", "pk")`.
- **What it does**: Matches `name`, `local_id`, `uuid`. Samples of every registered type that `Sample.all_objects.visible_to(user)` returns.

### {py:class}`~fairdm.search.MeasurementKind`

- **Signature**: `MeasurementKind` with `name = "measurements"`.
- **Default**: `filterset_class` is `MeasurementFilter` and `ordering` is `("name", "pk")`.
- **What it does**: Matches `name`, `local_id`, `uuid`. Measurements of every registered type that `Measurement.all_objects.visible_to(user)` returns.

### {py:class}`~fairdm.search.PeopleKind`

- **Signature**: `PeopleKind` with `name = "people"`.
- **Default**: `filterset_class` is `PersonFilter` and `ordering` is `("name", "pk")`.
- **What it does**: Matches `name`, `alternative_names`. Every person except superusers and the anonymous user.

### {py:class}`~fairdm.search.OrganizationKind`

- **Signature**: `OrganizationKind` with `name = "organizations"`.
- **Default**: `filterset_class` is `OrganizationFilter` and `ordering` is `("name", "pk")`.
- **What it does**: Matches `name`, `alternative_names`. Everyone sees every record.

### {py:class}`~fairdm.search.LiteratureKind`

- **Signature**: `LiteratureKind` with `name = "literature"`.
- **Default**: `filterset_class` is `ItemFilterSet` and `ordering` is `("title", "pk")`.
- **What it does**: Matches what the literature catalogue's `q` filter matches. Everyone sees every record.

The `search_fields` of a registered sample or measurement type match only in that type's own table. The site search uses the base filter, so a field named only there does not match.

{py:class}`~fairdm.search.LiteratureKind` overrides `find` so a query that is only a DOI prefix, such as `doi:`, finds no references. The list's filter would read the prefix as no words and return every reference.

```{literalinclude} ../example/reference/site_search.py
:language: python
:caption: reference/site_search.py
:start-at: def read_a_kind(
:end-before: def find_with_a_kind(
```

## What a result shows

Each result is titled with `str(record)` and links to the record's own page, which for a registered sample or measurement type is the page of its own type. `describe` gives the line under the title.

| Kind | `where` | `passage` |
|---|---|---|
| `projects` | `Project` | Empty. |
| `datasets` | The dataset's project name when the person may open that project, otherwise `Dataset`. | Empty. |
| `samples` | The sample type's verbose name, capitalised. | The local ID and the dataset's name, joined by ` · `, with either left out when empty. |
| `measurements` | The measurement type's verbose name, capitalised. | The sample's name when the person may open that sample, otherwise empty. |
| `people` | `Person` | Empty. |
| `organizations` | `Organization` | Empty. |
| `literature` | `Literature` | Empty. |

```{literalinclude} ../example/reference/site_search.py
:language: python
:caption: reference/site_search.py
:start-at: def find_with_a_kind(
:end-before: def set_the_search_limits(
```

## Limits

A visitor who is not signed in is limited, counted by network address, under three scopes of `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`. A signed-in person is not limited. Past a limit no search runs and the answer carries a `Retry-After` header. The results page answers `429 Too Many Requests`. The dialog answers with the message "Too many searches. Try again in a moment." in place of its results, with status 200, because the dialog's htmx does not swap a 4xx answer and would otherwise stop without a word. [How to change the API rate limits](../how-to/change-the-api-rate-limits.md) changes the rates.

### `search_anon_burst`

- **Type**: A rate string.
- **Default**: `30/minute`.
- **What it does**: Limits requests to the results page.

### `search_panel_anon_burst`

- **Type**: A rate string.
- **Default**: `120/minute`.
- **What it does**: Limits requests to the dialog's results, which the dialog makes as a person types.

### `search_anon_day`

- **Type**: A rate string.
- **Default**: `1000/day`.
- **What it does**: Limits both addresses together.

```{literalinclude} ../example/reference/site_search.py
:language: python
:caption: reference/site_search.py
:start-at: def set_the_search_limits(
:end-before: def wait_for_a_visitor(
```

### {py:class}`~fairdm.views.search.SearchView`

- **What it does**: Is the `mvp-search` view: django-mvp's `SearchView`, answering a visitor over a limit before it searches.

### {py:func}`~fairdm.views.search.search_panel`

- **What it does**: Is the `mvp-search-panel` view: django-mvp's `search_panel`, answering a visitor over a limit with the message.

### The three throttles

- **Signature**: `fairdm.throttling.SearchAnonBurstThrottle`, `SearchPanelAnonBurstThrottle` and `SearchAnonDailyThrottle`.
- **What it does**: Applies the limit of one scope each. Each falls back to its default rate when the portal's settings lack the scope.

### {py:func}`~fairdm.throttling.seconds_to_wait`

- **Signature**: `seconds_to_wait(request, view, throttle_classes)`
- **What it does**: Runs the throttles. The search views and the autocomplete views use it.
- **Returns**: The whole seconds a refused caller must wait, or `None` when the request is allowed.

```{literalinclude} ../example/reference/site_search.py
:language: python
:caption: reference/site_search.py
:start-at: def wait_for_a_visitor(
:end-before: def register_the_kinds(
```

## Registration

FairDM registers its kinds once, when the app is ready.

### {py:func}`~fairdm.search.register_kinds`

- **Signature**: `register_kinds()`
- **What it does**: Registers the seven kinds in the order of the list above. `FairDMConfig.ready()` calls it. A kind already registered under its name is left as it is, so calling it again is safe.
- **Returns**: `None`.

```{literalinclude} ../example/reference/site_search.py
:language: python
:caption: reference/site_search.py
:start-at: def register_the_kinds(
```

django-mvp's `register` adds a kind of a portal's own, and `MVP_CONFIG["search"]["kinds"]` names the kinds to search, in the order their groups appear. An empty list searches every registered kind.
