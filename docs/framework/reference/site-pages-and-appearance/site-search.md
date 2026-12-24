# Site search

The search field in the header, the search dialog and the search page at `/search/` are django-mvp's (`mvp.search`). FairDM supplies what they find: seven kinds in `fairdm.search`, registered by `register_kinds()` when the `fairdm` app is ready. The landing page has its own header and carries no search.

## The record types

The search page and the dialog list the types in this order.

| Kind name | Finds | Matches | Who sees a record |
|---|---|---|---|
| `projects` | Projects | Name, portal ID and external identifiers | Public projects, and projects the person holds a contribution level on |
| `datasets` | Datasets | Name, portal ID, external identifiers, descriptions and keywords | Datasets the person may open, as `Dataset.all_objects.visible_to(user)` decides |
| `samples` | Samples of every registered type | Name, local ID and portal ID | Samples the person may open, as `Sample.objects.visible_to(user)` decides |
| `measurements` | Measurements of every registered type | Name, local ID and portal ID | Measurements the person may open, as `Measurement.objects.visible_to(user)` decides |
| `people` | People | Name and alternative names | Every person except superusers and the anonymous user |
| `organizations` | Organizations | Name and alternative names | Everyone |
| `literature` | References | Citation key, titles, contributors' names and identifiers, as the literature catalogue matches them | Everyone |

A record the person may not open is neither listed nor counted. Each result links to the record's own page, and a registered sample or measurement type links to the page of its own type. Each type's results are ordered by name or title, then by primary key, so paging is stable.

## What a result shows

| Kind | Line under the title |
|---|---|
| Projects, people, organizations, literature | The record type |
| Datasets | The dataset's project, when the person may open that project |
| Samples | The sample's type, then its local ID and dataset |
| Measurements | The measurement's type, then its sample, when the person may open that sample |

## Limits

A visitor who is not signed in may search 30 times a minute and 1000 times a day, counted by network address under the scopes `search_anon_burst` and `search_anon_day`. Past a limit, the results page and the dialog's address answer `429 Too Many Requests` with a `Retry-After` header, and no search runs. A signed-in person is not limited. [How to change the API rate limits](../../how-to/rest-api/change-the-api-rate-limits.md) changes the rates.

## How matching works

A kind runs the `q` filter of its type's list page over the records the person may open, and the list page and the pickers that choose a record of that kind search the same fields. The header and the list page therefore agree on what matches. A query that is only a DOI prefix such as `doi:` matches no references.

The `search_fields` of a registered sample or measurement type match only in that type's own table. The site search uses the base filter, so a field named only there does not match.

## Names

| Name | What it is |
|---|---|
| `fairdm.search.RecordKind` | Base class of the seven kinds. It sets `filterset_class` and `ordering`, and defines `records(user)` and `describe(item)`. |
| `ProjectKind`, `DatasetKind`, `SampleKind`, `MeasurementKind`, `PeopleKind`, `OrganizationKind`, `LiteratureKind` | The seven kinds in `fairdm.search`, one for each row of the table above, each built on `RecordKind`. |
| `fairdm.search.register_kinds()` | Registers the seven kinds in the order above. |
| `mvp-search`, `mvp-search-panel` | The names of django-mvp's search page and dialog panel, mounted at `search/`. |
| `MVP_CONFIG["search"]["kinds"]` | django-mvp's setting that names the kinds to search, in the order their groups appear. Empty searches every registered kind. |
| `mvp.search.register` | django-mvp's function that registers a kind. |
