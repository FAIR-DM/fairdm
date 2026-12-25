# Site search

FairDM registers seven kinds of result with django-mvp's search, so the header field, the dialog and the search page at `/search/` find projects, datasets, samples, measurements, people, organizations and literature. A kind finds records by running the list page's own `q` filter over the records the person may open.

django-mvp draws the screens and routes them: `mvp-search` is the page and `mvp-search-panel` is the dialog's panel, both under `search/`. FairDM supplies what they find, in {py:mod}`fairdm.search`.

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
| {py:meth}`~fairdm.search.RecordKind.find` `(query, request)` | `records(request.user)` filtered by the filter set's `q` filter and ordered by `ordering`. | May override it. |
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
| {py:class}`~fairdm.search.MeasurementKind` | `measurements` | `MeasurementFilter` | `name`, `pk` | `name`, `uuid` | Measurements of every registered type that `Measurement.objects.visible_to(user)` returns. |
| {py:class}`~fairdm.search.PeopleKind` | `people` | `PersonFilter` | `name`, `pk` | `name` | Every person except superusers and the anonymous user. |
| {py:class}`~fairdm.search.OrganizationKind` | `organizations` | `OrganizationFilter` | `name`, `pk` | `name` | Everyone. |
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

## Registration

{py:func}`~fairdm.search.register_kinds` registers the seven kinds in the order of the table above. `FairDMConfig.ready()` calls it. A kind already registered under its name is left as it is, so calling it again is safe.

```python
from fairdm.search import register_kinds

register_kinds()
```

django-mvp's `register` adds a kind of a portal's own, and `MVP_CONFIG["search"]["kinds"]` names the kinds to search, in the order their groups appear. An empty list searches every registered kind.
