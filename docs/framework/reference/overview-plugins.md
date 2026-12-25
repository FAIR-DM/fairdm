# Overview plugins

An overview page's numbers, lists and cards are worked out by a plugin registered as the first tab of the record. Reach for this page to find which plugin computes what, the attribute that tunes it and the method that returns it.

Every overview is a plugin, so registration, addresses and access are on [Plugins](plugins.md), and the template blocks that draw the context are on [Overview page blocks](overview-page-blocks.md). The [overview pages guide](../guides/overview-pages.md#blocks-and-a-plugin) teaches how a portal extends one, and [ADR 0023](../../adr/0023-an-overview-page-is-extended-through-blocks-plugin-methods-and-type-templates.md) records the design.

## Classes

| Class | Module | Registered on | Template |
|---|---|---|---|
| {py:class}`~fairdm.core.plugins.OverviewPlugin` | `fairdm.core.plugins` | Base class, a tab labelled "Overview" | |
| {py:class}`~fairdm.core.plugins.RecordOverviewPlugin` | `fairdm.core.plugins` | Base class of the four core overviews | |
| {py:class}`~fairdm.core.plugins.TypedOverviewPlugin` | `fairdm.core.plugins` | Base class of the sample and measurement overviews | |
| `Overview` | `fairdm.core.project.plugins` | `Project` | `project/project_detail.html` |
| `Overview` | `fairdm.core.dataset.plugins` | `Dataset` | `dataset/dataset_detail.html` |
| `Overview` | `fairdm.core.sample.plugins` | `Sample` | A type's own, then `sample/sample_overview.html` |
| `Overview` | `fairdm.core.measurement.plugins` | `Measurement` | A type's own, then `measurement/measurement_overview.html` |
| `Overview` | `fairdm.contrib.contributors.plugins.overview` | `Contributor` | `contributors/overview/person.html` or `organization.html` |

Each core `Overview` has `url_path = None`, so the overview sits at the record's own address, and each is registered at `order=0`. `OverviewPlugin` sets `page_lead = "Overview"` and `page_icon = "overview"`, and takes its page title from the record's string form.

Pages in each overview's `extra_views`:

| Page | Module | Address | URL name | On |
|---|---|---|---|---|
| `CitationFile` | `fairdm.core.plugins` | `cite/<format>/` | `<namespace>:overview-citation` | Project, dataset, sample, measurement |
| `SamplePoints` | `fairdm.core.plugins` | `sample-points/` | `<namespace>:overview-sample-points` | Project, dataset |
| `OverviewRedirect` | `fairdm.core.sample.plugins` | `overview/` | `sample:overview-redirect` | Sample |
| `Update` | `fairdm.contrib.contributors.plugins.update` | `update/` | `contributor:overview-update` | Contributor |

`SamplePoints` answers the samples the page's map draws as GeoJSON, from the overview's `get_map_samples()` through `get_sample_points()`, and answers "not found" wherever the overview does. `OverviewRedirect` sends a sample's `overview/` address to the record's own with a permanent redirect. `RecordOverviewPlugin` sets `extra_views` to `[CitationFile]`, the sample overview to `[OverviewRedirect, CitationFile]` and the project and dataset overviews add `SamplePoints` in `get_extra_views()`. A subclass that sets its own `extra_views` keeps the addresses only by listing these pages again.

`RecordOverviewPlugin` and the contributor overview mix in `FormatRedirectMixin` from `fairdm.contrib.formats.negotiation`. A request with `?format=<key>`, or an `Accept` header that names a format's media type and not HTML, is answered 303 to the format's address. Any other request gets the page, with every format in its `Link` header and in `format_links`.

## `RecordOverviewPlugin`

What every record overview works out the same way. The tables give each entry's default or signature, and what it holds or returns.

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `people_named` | `int` | `6` | Credits the People panel names, with their roles |
| `people_faces` | `int` | `10` | Faces drawn after them before the rest are counted |
| `map_counts_datasets` | `bool` | `False` | Whether the samples map counts the datasets its samples come from. The project overview sets `True` |
| `resolvable_identifier_types` | tuple of addresses | DOI and IGSN from `fairdm.core.vocabularies` | The identifier types that link to doi.org. A value links only when it starts with `10.` |

```pycon
>>> from fairdm.core.sample.plugins import Overview
>>> Overview.people_named, Overview.people_faces
(6, 10)
```

| Method | Returns |
|---|---|
| `get_context_data(**kwargs)` | The context with `people_url` (the Contributors tab), `edit` (the [edit links](record-editing-pages.md#the-edit-links)), `record_kind` and `cover_image` (the record's image, or `None`) added |
| `get_contributions()` | The record's credits, people then organizations, in the order of the Contributors tab, each with its real contributor and roles loaded |
| `get_role_uris(contribution)` | The set of the addresses of the roles held on one credit |
| `get_contributors_with_role(entries, role, *, cited_only=False)` | The contributors of the credits that hold the role, given by its address. With `cited_only`, a credit left out of the citation is skipped |
| `get_credits()` | One dict per credit: `contributor`, `roles` (address to label), `affiliation` (or `None`) and `cited` |
| `get_people(entries=None)` | The People panel: `named` (each with `contributor`, its first two `roles`, `more_roles` and `affiliation`), `faces`, `more` and `total` |
| `get_identifiers()` | One dict per identifier: `type`, `value` and `link` |
| `get_primary_identifier(identifiers)` | The first identifier with a `link`, or `None` |
| `get_publisher()` | The current site's name, or an empty string when it has none |
| `format_cited_names(names)` | `CitedName` values written as a citation lists them: `Keller, A., Oliveira, T. & Brandt, L.` |
| `get_citation(*, authors, year, title, link, publisher=None)` | The citation as text: `Creators (Year). Title. Publisher. Identifier.` An empty part is left out |
| `build_citation(*, authors, year, title, link, publisher=None, types=("misc", "GEN"))` | The `Citation` the files are written from, keyed by the record's portal ID, with `doi` set when `link` is a doi.org link |
| `get_cited_details(citation, text)` | `{"work": citation}`, the key every record's citation context adds to its text |
| `get_timeline(steps, dates, descriptions, entries)` | One dict per step that has a date, a person or a note: `label`, `date`, `day`, `people` and `note`, dated steps first. `steps` is a list of `(date_type, role, description_type, label)` addresses |
| `get_license_entry(licence, note=None)` | A row for [`c-overview.sheet`](components.md#c-overviewsheet), or a warning row when no licence is chosen |
| `get_type_mix(samples, measurements)` | `samples` and `measurements`, each `(type name, count)` largest first, and `max`. `None` when there is nothing to count |
| `get_growth_chart(samples, measurements)` | `chart` and `description` for the running total by month, or `None` when the records span fewer than two months |
| `get_sample_points(samples)` | The located samples as a GeoJSON `FeatureCollection`, one `Point` for each, ordered by name, with the properties `name`, `type`, `dataset` and `url` |
| `get_sample_map(samples, coverage, points_url, *, count_datasets=False)` | What [`c-overview.coverage`](components.md#c-overviewcoverage) shows: `located`, `missing`, `bounds`, `area`, `points_url` and, when counted, `datasets`. `None` when `samples` is empty |
| `add_sample_map(page, samples)` | Sets `sample_map` and, when a sample is located, `has_map` in the context being built. The project and dataset overviews call it |

### Citations

Every record's `citation` context entry carries `text`, the sentence `get_citation()` writes, and `work`, a `fairdm.core.citation.Citation` that writes the BibTeX and RIS files with `to_bibtex()` and `to_ris()`. Each format is also a file at the record's address followed by `cite/<format>/`, named `<namespace>:overview-citation`:

```python
from django.urls import reverse

reverse(
    "sample:overview-citation",
    kwargs={"uuid": sample.uuid, "format": "bibtex"},
)
```

`CitationFile` answers it. It asks the record's overview who may open the page, so a private record answers a stranger with 404, and so does an unknown format. The body is `written(citation, key)` from `fairdm.contrib.formats.writers.citation`, sent as an attachment named after the record's title.

| Format | `key` | Content type | Extension |
|---|---|---|---|
| Text | `text` | `text/x-bibliography; charset=utf-8` | `txt` |
| BibTeX | `bibtex` | `application/x-bibtex; charset=utf-8` | `bib` |
| RIS | `ris` | `application/x-research-info-systems; charset=utf-8` | `ris` |

A project and a sample are `misc` in BibTeX and `GEN` in RIS. A dataset and a measurement are `dataset` and `DATA`. A dataset cited as its data publication takes the type `publication_types(csl_type)` gives. A record with no DOI or IGSN gives its permalink as `url` and no `doi`.

## `TypedOverviewPlugin`

For the records portals subclass, samples and measurements. It subclasses `RecordOverviewPlugin`.

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `base_model` | model class or `None` | `None` | The core model the records share. A record opens only for a user the base model's `visible_to` admits, and a subclass with none opens no record |
| `fallback_template` | `str` or `None` | `None` | The template used when no type has one |

| Method | Returns |
|---|---|
| `get_template_names()` | For each concrete class from the record's own type up to `base_model`, `<app_label>/<model_name>_overview.html`, then `fallback_template` |
| `get_type_info()` | `description`, `authority`, `citation` and `keywords` from the type's registry configuration, or `None` when the type is not registered or says nothing |
| `handle_no_permission()` | Raises 404, so the address never confirms the record exists |

```pycon
>>> from fairdm.core.sample.plugins import Overview
>>> view = Overview()
>>> view.base_object = sample
>>> view.get_template_names()
['sediments/sedimentsample_overview.html', 'sample/sample_overview.html']
```

## Project `Overview`

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `dataset_preview` | `int` | `5` | Datasets listed before the page hands over to the Datasets tab |
| `lead_roles` | list of addresses | Project leader and project manager | The roles that name the people a visitor sees first |

| Method | Returns |
|---|---|
| `get_descriptions()` | The descriptions the project has text for, in the vocabulary's order |
| `get_progress()` | The start and end dates, `percent` elapsed, the year the project is in, the number of years and a `label` |
| `get_team()` | `leads`, `contact`, `contact_is_lead`, `others`, `total`, `people`, `organizations`, `has_contact` and `reach` |
| `get_counts(datasets, samples, measurements, can_manage)` | The three counts, each with a `_desc` line |
| `get_datasets_preview(datasets)` | `rows` (up to `dataset_preview`) and `more` |
| `get_licenses(datasets)` | `items` (licence name and count, most common first) and `unlicensed`, over the public datasets |
| `get_citation_details()` | `text`, `link`, `has_doi` and `creators`, with `work` |
| `get_readiness(page)` | `items`, `done`, `total` and `percent`. The checklist has ten items |
| `get_details(licenses)` | The rows of the fact sheet |
| `get_shared_context(page)` | The entries every overview provides |
| `get_map_samples()` | The samples the page's Samples figure counts, which the map draws |

Context: `project`, `can_manage`, `descriptions`, `timeline`, `team`, `funding`, `counts`, `datasets_preview`, `licenses`, `mix`, `growth_chart`, `sample_map`, `has_map` when samples are located, `citation`, `json_ld`, `api_url`, `urls`, `readiness` for the team and the shared entries, among them `primary_identifier`. The plugin's `check` is `project_is_visible(request, obj)`, in the same module: a public project is visible to all and a private one to holders of `project.view_project`.

## Dataset `Overview`

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `bookkeeping_fields` | `set` of names | `sample`, `dataset`, `id`, `name`, `uuid`, `added`, `modified`, `options` | Fields that say nothing about a record's data, left out of `get_record_types()` |

| Method | Returns |
|---|---|
| `get_access()` | `state` (`private`, `public` or `published`) and its `label` |
| `get_descriptions()` | The descriptions the dataset has text for, in the vocabulary's order |
| `get_dates()` | `collection_start`, `collection_end`, `available`, `submitted`, `published` and `withdrawn`, each `None` or a partial date, and `withdrawn_text` |
| `get_lifecycle(dates)` | The timeline's steps in the order they happened, each with `label`, `date`, `day`, `done` and `alert` |
| `get_team()` | `creators`, `has_contact` and `total` |
| `get_literature()` | `items`, each with `relation`, `item`, `doi` and `year` |
| `get_record_types(samples, measurements)` | One dict per registered type the dataset holds: `kind`, `label` and the labels of its `fields` |
| `get_counts(samples, measurements, data_types)` | The two counts, each with a `_desc` line |
| `get_project_info()` | The project and how many other datasets in it the viewer may see, or `None` when the viewer may not see the project |
| `get_citation_details(page)` | `text`, `link`, `has_doi`, `from_reference` and `creators`, with `work` |
| `get_readiness(page)` | `items`, `done`, `total`, `percent`, `ready` and `missing_required`. Seven items are required and three recommended |
| `get_details(project_info)` | The rows of the fact sheet |
| `get_shared_context(page)` | The entries every overview provides |
| `get_map_samples()` | The samples the page counts, or none while the viewer may not see the dataset's records |

Context: `dataset`, `can_manage`, `access`, `descriptions`, `dates`, `team`, `literature`, `data_types`, `counts`, `mix`, `growth_chart`, `sample_map`, `has_map`, `project_info`, `api_url`, `urls`, `citation`, `json_ld`, `lifecycle`, `readiness` for the team while the data is not public, and the shared entries. The plugin's `check` is `dataset_is_visible(request, obj)`: a dataset no private project hides and that is open to everyone is visible to all, and any other to holders of `dataset.view_dataset`.

## Sample `Overview`

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `lifecycle` | list of steps | Created, collected and further steps | The steps of a sample's history, each `(date_type, role, description_type, label)` by address |
| `status_variants` | `dict` | One entry for each custody status | The badge colour of each status |
| `status_meanings` | `dict` | One entry for each custody status | What each status means for re-examining the specimen |
| `measurements_shown` | `int` | `30` | Measurements listed before the rest are counted |

| Method | Returns |
|---|---|
| `get_status()` | `value`, `label`, `variant` and `meaning` |
| `get_visible_measurements()` | The measurements made on the sample that the viewer may see, each checked against its own dataset |
| `get_measurements()` | `items`, `total` and `more`, most recent first. Each item has `measurement`, `type`, `type_key` and `elsewhere` |
| `get_measurement_types()` | One dict per measurement type among them, most measured first: `key`, `label` and `n` |
| `get_related_samples()` | `items`, `parents`, `children` and `hidden`, the relations the viewer may not see |
| `get_relations_summary(relations)` | A caption such as "1 parent · 2 subsamples", or "None recorded" |
| `get_citation_details(entries, dates, identifiers)` | `title` and `text`, with `work` and a `note` when the sample has no IGSN |
| `get_details(project, status)` | The rows of the fact sheet. `project` is `None` when the viewer may not see it |

Context: `sample`, `record`, `can_manage`, `sample_type`, `status`, `lifecycle`, `notes`, `measurements`, `measurement_types`, `relations`, `location`, `has_map`, `primary_identifier`, `project`, `counts`, `citation`, `identifiers`, `api_url`, `type_info`, `people` and `details`. `fieldsets` is an empty list, since the overview edits no fields.

## Measurement `Overview`

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `procedure_steps` | list of steps | Setup and further steps | The steps of how a measurement was made, each `(date_type, role, description_type, label)` by address |
| `siblings_shown` | `int` | `12` | Rows in the table of other measurements on the same sample |

| Method | Returns |
|---|---|
| `get_result()` | `text` when the type declares a `value`, else `None` |
| `get_sample_status()` | The sample's status `label` and `variant` |
| `get_siblings()` | The other measurements on the sample that the viewer may see: `rows`, `more` and `total` |
| `get_citation_details(entries, dates, identifiers, sample)` | `title` and `text`, with `work`, and `note`, `note_url` and `note_link` when there is no DOI. `sample` is `None` when the viewer may not see it |
| `get_details(project)` | The rows of the fact sheet |
| `get_page_title()` | The measurement's name, else its portal ID |

Context: `measurement`, `record`, `record_title`, `can_manage`, `measurement_type`, `result`, `type_info`, `procedure`, `notes`, `sample`, `sample_type`, `sample_status`, `sample_visible`, `effective_location`, `has_map`, `other_dataset`, `siblings`, `project`, `citation`, `identifiers`, `primary_identifier`, `api_url`, `people` and `details`.

## Contributor `Overview`

One plugin serves the person page and the organization page and chooses the template by `is_organization`. It does not subclass `RecordOverviewPlugin`.

| Attribute | Type | Default | What it sets |
|---|---|---|---|
| `collaborators_shown` | `int` | `18` | Faces in the Frequent collaborators card |
| `records_shown` | `int` | `5` | Projects, and datasets, listed in each record card |
| `member_slots` | `int` | `10` | Places in the Members card, the "+n" entry included. The entry links to the Members tab described in [Plugins](plugins.md#members) |

| Method | Returns |
|---|---|
| `get_record_card(entries, active=None)` | A Projects or Datasets card's data, active records first and then the most recently updated, cut to `records_shown` |
| `get_readiness(items, title, about, badge)` | A checklist for [`c-card.readiness`](components.md#c-cardreadiness) |
| `get_shared_context()` | `record`, `identifiers`, `identifier`, `identifier_url`, `links`, `languages`, `json_ld`, `api_url` and `urls` |
| `get_person_context()` | The person page's context |
| `get_organization_context()` | The organization page's context |

Person context: `person`, `is_self`, `can_edit`, `update_url`, `is_unclaimed`, `is_inactive`, `affiliations`, `primary_organization`, `location_text`, `orcid_verified`, `portal_roles`, `people`, `counts`, `projects`, `datasets`, `roles`, `member_since` and, for the person, `readiness`. Organization context: `organization`, `can_manage`, `can_edit`, `update_url`, `is_member`, `members`, `projects`, `datasets`, `org_counts`, `hierarchy`, `location_text`, `has_map` and, for the people who keep the record, `readiness`. On the organization page `urls` also carries `members`.

## Helper functions

`fairdm.core.overview`:

| Function | Returns |
|---|---|
| {py:func}`~fairdm.core.overview.format_authors` `(contributors)` | Creators in citation style: `Keller, A., Oliveira, T. & Brandt, L.` |
| {py:func}`~fairdm.core.overview.author_name` `(contributor)` | One creator: surname and first initial, or the contributor's string form |
| {py:func}`~fairdm.core.overview.json_ld` `(data)` | `data` serialised for an inline script element, with `<`, `>` and `&` escaped |
| {py:func}`~fairdm.core.overview.as_date` `(partial)` | A plain date from a partial date, or `None`. For sorting and comparing, never for display |
| {py:func}`~fairdm.core.overview.format_partial_date` `(partial)` | A partial date as a day, a month and year, or a year, as recorded |
| {py:func}`~fairdm.core.overview.sentence_case` `(text)` | The text with its first letter capitalised and the rest untouched |
| {py:func}`~fairdm.core.overview.safe_reverse` `(name, **kwargs)` | A URL, or `None` when the name does not resolve |
| {py:func}`~fairdm.core.overview.describe_coverage` `(coverage)` | A spatial coverage as text, such as `48.80° N to 49.20° N, 7.80° E to 8.70° E` |

`fairdm.core.citation`:

| Name | What it is |
|---|---|
| {py:class}`~fairdm.core.citation.Citation` | A record's citation: `key`, `authors`, `year`, `title`, `publisher`, `doi`, `url`, `bibtex_type` and `ris_type`, with `to_bibtex()`, `to_ris()` and `filename(extension)` |
| {py:class}`~fairdm.core.citation.CitedName` | One name: `family`, `given` and `suffix`, or one `literal`. `from_contributor(contributor)` and `from_item_name(name)` read a contributor and a django-literature name |
| {py:func}`~fairdm.core.citation.publication_types` `(csl_type)` | The BibTeX and RIS types for a CSL type, `("misc", "GEN")` for one it does not map |
| {py:func}`~fairdm.core.citation.file_stem` `(title, key)` | A file name stem from a title, cut at 60 characters, or the key when the title has no letters or digits |
| {py:func}`~fairdm.core.citation.escape_tex` `(value)` | A value written so BibTeX reads it back as typed |
| {py:func}`~fairdm.core.citation.collapse_whitespace` `(value)` | A value on one line, each run of whitespace as one space |
| {py:class}`~fairdm.core.citation.CitationWriter` | pybtex's BibTeX writer, with `doi` and `url` written as given |
| {py:class}`~fairdm.core.citation.RisCitationWriter` | rispy's RIS writer with no counter line |

`fairdm.contrib.contributors.profiles`:

| Function | Returns |
|---|---|
| {py:func}`~fairdm.contrib.contributors.profiles.ranked_shares` `(counts)` | `label`, `count` and `percent` for each count, largest first, where the largest is 100 |
| {py:func}`~fairdm.contrib.contributors.profiles.fill_slots` `(items, slots, reserve=False)` | `shown`, `more` and `total`. With `reserve`, the last slot is kept for a "+n more" entry |
| {py:func}`~fairdm.contrib.contributors.profiles.active_then_recent` `(items, modified, active=None)` | The items with active ones first, each group most recently updated first |
| {py:func}`~fairdm.contrib.contributors.profiles.checklist` `(items)` | The items with `done`, `total` and whether all are done |
| {py:func}`~fairdm.contrib.contributors.profiles.link_host` `(url)` | The host without a leading `www.`, or the link as written when it has none |
| {py:func}`~fairdm.contrib.contributors.profiles.language_names` `(codes)` | The name of each ISO 639-1 code in the active language |

## Visibility methods

A sample or measurement overview decides who may open a record through the base model's manager, never the type's own. {py:class}`~fairdm.core.managers.RecordVisibilityMixin` gives a queryset these methods, and `SampleQuerySet` and `MeasurementQuerySet` have all three:

| Method | Keeps |
|---|---|
| `published()` | The records whose own dataset is published |
| `outside_private_projects()` | The records no private project hides |
| `visible_to(user)` | The records in a public, published dataset outside a private project, and those the user holds at least the view level on |
| `with_level(user, level)` | The records the user holds at least that level on |

```python
from sediments.models import SedimentSample

SedimentSample.objects.visible_to(request.user)
```

The levels are on [contribution levels and record access](contribution-levels-and-record-access.md).
