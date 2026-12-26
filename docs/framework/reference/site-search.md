# Site search

FairDM registers seven kinds of result with django-mvp's search, so the header field, the dialog and the search page at `/search/` find projects, datasets, samples, measurements, people, organizations and literature. A kind finds records by running the list page's own `q` filter over the records the person may open.

django-mvp draws the screens. FairDM mounts them under `search/` with django-mvp's URL names, `mvp-search` for the page and `mvp-search-panel` for the dialog's panel, in views that [limit visitors](#limits). FairDM supplies what they find, in {py:mod}`fairdm.search`. The list's `q` filter is {py:class}`~fairdm.core.searching.RankedSearchFilter`, which finds a word cut short or with a letter wrong and orders the closest matches first, so the header, every list and the API's `q` parameter return the same records in the same order. A kind's list page and the pickers that choose a record of that kind search the same fields, from {py:class}`~fairdm.core.searching.SearchFields`.

## `RecordKind`

{py:class}`~fairdm.search.RecordKind` is the base of all seven. It extends django-mvp's `Kind`, so a kind also sets `name`, `label`, `icon` and `description`.

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `filterset_class` | `FilterSet` class | `None` | The list's filter set. Only its `q` filter is used, and it is never instantiated. |
| `ordering` | tuple of field names | `("pk",)` | How the results are ordered. End it with `"pk"`, because the results page pages through them and one column is not a total order. |

| Method | Returns | Subclasses |
|---|---|---|
| {py:meth}`~fairdm.search.RecordKind.records` `(user)` | The queryset of records the person may open. | Must define it. |
| {py:meth}`~fairdm.search.RecordKind.describe` `(item)` | A `(where, passage)` pair of strings, the line under a result's title. | Must define it. |
| {py:meth}`~fairdm.search.RecordKind.find` `(query, request)` | `records(request.user)` filtered by the filter set's `q` filter, closest first, with `ordering` deciding ties. | May override it. |
| {py:meth}`~fairdm.search.RecordKind.result` `(item)` | A `Result` titled `str(item)` that links to `item.get_absolute_url()`, with the line from `describe`. | Rarely. |

`records` and `describe` raise `NotImplementedError` until a subclass defines them. Nothing is indexed, so the header and the list page agree on what matches.

```python
from django.utils.translation import gettext_lazy as _

from fairdm.core.sample.filters import SampleFilter
from fairdm.core.sample.models import Sample
from fairdm.search import RecordKind


class SedimentKind(RecordKind):
    name = "sediments"
    label = _("Sediment cores")
    icon = "sample"
    description = _("Cores from the lake")
    filterset_class = SampleFilter
    ordering = ("name", "pk")

    def records(self, user):
        return Sample.objects.visible_to(user)

    def describe(self, item):
        return "Sediment core", item.local_id
```

## The seven kinds

The page and the dialog list the kinds in this order. A record the person may not open is neither listed nor counted.

| Class | `name` | Filter set | Ordered by | Matches | Who sees a record |
|---|---|---|---|---|---|
| {py:class}`~fairdm.search.ProjectKind` | `projects` | `ProjectFilter` | `name`, `pk` | `uuid`, `name`, identifier values | Public projects, and projects the person holds a level on. |
| {py:class}`~fairdm.search.DatasetKind` | `datasets` | `DatasetFilter` | `name`, `pk` | `name`, `uuid`, identifier values, description values, keywords | Datasets `Dataset.all_objects.visible_to(user)` returns. |
| {py:class}`~fairdm.search.SampleKind` | `samples` | `SampleFilter` | `name`, `pk` | `name`, `local_id`, `uuid` | Samples of every registered type that `Sample.objects.visible_to(user)` returns. |
| {py:class}`~fairdm.search.MeasurementKind` | `measurements` | `MeasurementFilter` | `name`, `pk` | `name`, `local_id`, `uuid` | Measurements of every registered type that `Measurement.objects.visible_to(user)` returns. |
| {py:class}`~fairdm.search.PeopleKind` | `people` | `PersonFilter` | `name`, `pk` | `name`, `alternative_names` | Every person except superusers and the anonymous user. |
| {py:class}`~fairdm.search.OrganizationKind` | `organizations` | `OrganizationFilter` | `name`, `pk` | `name`, `alternative_names` | Everyone. |
| {py:class}`~fairdm.search.LiteratureKind` | `literature` | `ItemFilterSet` | `title`, `pk` | What the literature catalogue's `q` filter matches. | Everyone. |

The `search_fields` of a registered sample or measurement type match only in that type's own table. The site search uses the base filter, so a field named only there does not match.

{py:class}`~fairdm.search.LiteratureKind` overrides `find` so a query that is only a DOI prefix, such as `doi:`, finds no references. The list's filter would read the prefix as no words and return every reference.

```python
from fairdm.search import DatasetKind

DatasetKind.name  # "datasets"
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

## Limits

A visitor who is not signed in is limited, counted by network address, under three scopes of `REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]`. A signed-in person is not limited.

| Scope | Counts | Default |
|---|---|---|
| `search_anon_burst` | Requests to the results page | `30/minute` |
| `search_panel_anon_burst` | Requests to the dialog's results, which the dialog makes as a person types | `120/minute` |
| `search_anon_day` | Both addresses together | `1000/day` |

Past a limit no search runs and the answer carries a `Retry-After` header. The results page answers `429 Too Many Requests`. The dialog answers with the message "Too many searches. Try again in a moment." in place of its results, with status 200, because the dialog's htmx does not swap a 4xx answer and would otherwise stop without a word. [How to change the API rate limits](../how-to/change-the-api-rate-limits.md) changes the rates.

| Name | What it is |
|---|---|
| {py:class}`~fairdm.views.search.SearchView` | The `mvp-search` view: django-mvp's `SearchView`, answering a visitor over a limit before it searches. |
| {py:func}`~fairdm.views.search.search_panel` | The `mvp-search-panel` view: django-mvp's `search_panel`, answering a visitor over a limit with the message. |
| `fairdm.throttling.SearchAnonBurstThrottle`, `SearchPanelAnonBurstThrottle`, `SearchAnonDailyThrottle` | The throttles for the three scopes. Each falls back to its default rate when the portal's settings lack the scope. |
| {py:func}`~fairdm.throttling.seconds_to_wait` | Runs the throttles and returns the whole seconds a refused caller must wait, or `None` when the request is allowed. The search views and the autocomplete views use it. |

## Registration

{py:func}`~fairdm.search.register_kinds` registers the seven kinds in the order of the table above. `FairDMConfig.ready()` calls it. A kind already registered under its name is left as it is, so calling it again is safe.

```python
from fairdm.search import register_kinds

register_kinds()
```

django-mvp's `register` adds a kind of a portal's own, and `MVP_CONFIG["search"]["kinds"]` names the kinds to search, in the order their groups appear. An empty list searches every registered kind.
