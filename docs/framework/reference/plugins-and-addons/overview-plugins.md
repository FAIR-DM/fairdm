# Overview plugins

An overview page's numbers, lists and cards are worked out by a plugin registered as the first tab of the record. This page lists those plugin classes, their attributes and methods, the context each provides and the helper functions they share. It does not describe the template blocks that draw the context, which [Overview page blocks](../record-pages/overview-page-blocks.md) covers, or how to register a plugin, which [Plugins](plugins.md) covers.

## Classes

| Class | Module | Registered on | Template |
|---|---|---|---|
| `OverviewPlugin` | `fairdm.core.plugins` | Base class. A tab with the label "Overview" and the page title taken from the record's string form. | |
| `RecordOverviewPlugin` | `fairdm.core.plugins` | Base class of the four core overview plugins. | |
| `TypedOverviewPlugin` | `fairdm.core.plugins` | Base class of the sample and measurement overviews. | |
| `Overview` | `fairdm.core.project.plugins` | `Project` | `project/project_detail.html` |
| `Overview` | `fairdm.core.dataset.plugins` | `Dataset` | `dataset/dataset_detail.html` |
| `Overview` | `fairdm.core.sample.plugins` | `Sample` | `sample/sample_overview.html`, or a type's own |
| `Overview` | `fairdm.core.measurement.plugins` | `Measurement` | `measurement/measurement_overview.html`, or a type's own |
| `Overview` | `fairdm.contrib.contributors.plugins.overview` | `Contributor` | `contributors/overview/person.html` or `organization.html` |

Each core `Overview` has `url_path = None`, so the overview sits at the record's own address. `OverviewRedirect` in `fairdm.core.sample.plugins` sends a sample's `overview/` address to the record's own with a permanent redirect.

`SamplePoints` in `fairdm.core.plugins` is an additional view of the project and dataset overviews, at the record's address followed by `sample-points/` and named `project:overview-sample-points` and `dataset:overview-sample-points`. It answers the samples the page's map draws, from the overview's `get_map_samples()` through `get_sample_points()`, as GeoJSON. It asks the overview whether the viewer may open the record, so it answers "not found" wherever the page does.

## `RecordOverviewPlugin`

It holds what every record overview works out the same way. A portal changes one piece of a page by subclassing a record's `Overview` and overriding one attribute or method.

### Attributes

| Attribute | Default | What it sets |
|---|---|---|
| `people_named` | `6` | How many credits the People panel names, with their roles. |
| `people_faces` | `10` | How many faces it draws after them before it counts the rest. |
| `map_counts_datasets` | `False` | Whether the samples map counts the datasets its samples come from. The project overview sets it to `True`. |
| `resolvable_identifier_types` | `(DOI, IGSN)`, the addresses from `fairdm.core.vocabularies` | The identifier types that link to doi.org. A value links only when it starts with `10.`. |

### Methods

| Method | Returns |
|---|---|
| `get_context_data(**kwargs)` | The context with `people_url` (the record's Contributors tab), `edit` (the [edit links](../record-pages/record-editing-pages.md#the-edit-links)), `record_kind` (the word for the record's kind) and `cover_image` (the record's image, or `None`) added. |
| `get_contributions()` | The record's credits, people first and then organizations, each in the order set on the Contributors tab, each with its real contributor and roles loaded. |
| `get_role_uris(contribution)` | The set of the addresses of the roles held on one credit. |
| `get_contributors_with_role(entries, role, *, cited_only=False)` | The contributors of every entry in `get_credits()` that holds the role, given by its address. With `cited_only`, anyone whose credit is left out of the citation is skipped. |
| `get_credits()` | One dictionary per credit, in the order of `get_contributions()`: `contributor`, `roles` (a dictionary of role address to label) and `affiliation` (the organization recorded on the credit, or `None`) and `cited` (false for a person the Reorder sheet leaves out of the citation). |
| `get_people(entries=None)` | What the People panel shows: `named` (up to `people_named` credits, each with `contributor`, its first two `roles`, `more_roles`, how many more it holds, and `affiliation`), `faces` (the next `people_faces` contributors), `more` (how many are left) and `total`. |
| `get_identifiers()` | One dictionary per identifier: `type`, the identifier type's concept, `value` and `link`. |
| `get_primary_identifier(identifiers)` | The first identifier from `get_identifiers()` with a `link`, the one a reader looks for first, or `None`. The project and dataset pages show it among the header's key facts. |
| `get_publisher()` | The publisher a citation names: the current site's name, or an empty string when the site has none. |
| `get_citation(*, authors, year, title, link, publisher=None)` | The citation as text: `Creators (Year). Title. Publisher. Identifier.` `authors` are contributors, or [`CitedName`](#citations) values. `publisher` defaults to `get_publisher()`. A part that is empty, `link` included, is left out. |
| `build_citation(*, authors, year, title, link, publisher=None, types=("misc", "GEN"))` | The [`Citation`](#citations) the files are written from, keyed by the record's portal ID. Its `doi` is set when `link` is a doi.org link. |
| `get_citation_formats(citation, text)` | One dictionary per citation format: `key`, `label`, `value`, `url` and `download`. `url` is `None` when the portal's plugin does not mount `CitationFile`. |
| `get_timeline(steps, dates, descriptions, entries)` | One dictionary per step that has a date, a person or a note, with `label`, `date`, `day`, `people` and `note`. Dated steps come first. `steps` is a list of `(date_type, role, description_type, label)`, each type and role given by its address. |
| `get_license_entry(licence, note=None)` | A row for [`c-overview.sheet`](../site-pages-and-appearance/components.md#c-overviewsheet), or a warning row when no licence is chosen. |
| `get_type_mix(samples, measurements)` | The records by registered type for [`c-overview.mix`](../site-pages-and-appearance/components.md#c-overviewmix): `samples` and `measurements`, each a list of `(type name, count)` largest first, and `max`, the largest count. `None` when there is nothing to count. |
| `get_growth_chart(samples, measurements)` | A dictionary of `chart` and `description` for the running total by month, or `None` when the records span fewer than two months. |
| `get_sample_points(samples)` | The located samples as a GeoJSON `FeatureCollection` for the samples map, one `Point` per sample, ordered by name, with the properties `name`, `type`, `dataset` and `url`. Read in one query. |
| `get_sample_map(samples, coverage, points_url, *, count_datasets=False)` | What [`c-overview.coverage`](../site-pages-and-appearance/components.md#c-overviewcoverage) shows: `located`, `missing`, `bounds`, `area`, `points_url`, and `datasets` when `count_datasets` is true. `bounds` and `area` are `None` when nothing is located. `None` when `samples` is empty. |
| `add_sample_map(page, samples)` | Sets `sample_map` in the context dictionary being built, from `get_sample_map()` with the record's own coverage and its `overview-sample-points` address, and `has_map` when a sample is located. The project and dataset overviews call it. `map_counts_datasets` decides whether the panel counts datasets. It is true on the project overview only. |

```python
from fairdm.core.plugins import RecordOverviewPlugin


class Summary(RecordOverviewPlugin):
    people_named = 3
```

### Citations

Every record's `citation` context entry carries its citation in three formats. `work` is a `fairdm.core.citation.Citation`, the value both files are written from. `formats` lists the formats in the order of `fairdm.core.citation.FORMATS`: Text, BibTeX and RIS. Text is the sentence `get_citation()` writes. BibTeX and RIS are written from `work` with `work.to_bibtex()` and `work.to_ris()`.

Each format is also a file, at the record's address followed by `cite/<format>/`, where the format is `text`, `bibtex` or `ris`. The route is named `<namespace>:overview-citation`:

```python
from django.urls import reverse

reverse(
    "project:overview-citation",
    kwargs={"uuid": project.uuid, "format": "bibtex"},
)
```

`CitationFile`, in `fairdm.core.plugins`, answers it. It asks the record's overview who may open the page, so a private record answers a stranger with the page's own 404 and an unknown record or an unknown format answers 404. The body is the format's `value` from the page's `citation["formats"]`, sent as an attachment named after the record's title, for example `seismic-survey.bib`.

| Format | `key` | Content type | Extension | Download offered |
|---|---|---|---|---|
| Text | `text` | `text/plain; charset=utf-8` | `txt` | No |
| BibTeX | `bibtex` | `application/x-bibtex; charset=utf-8` | `bib` | Yes |
| RIS | `ris` | `application/x-research-info-systems; charset=utf-8` | `ris` | Yes |

The entry type follows the record. A project and a sample are `misc` in BibTeX and `GEN` in RIS. A dataset and a measurement are `dataset` and `DATA`. A dataset cited as its data publication takes the publication's own type, read from its CSL type by `fairdm.core.citation.publication_types(csl_type)`, which gives `("misc", "GEN")` for a type it does not map. A record with no DOI or IGSN gives its permalink as `url` and no `doi`. A legacy IGSN that does not resolve gives neither.

To change a record's citation, override a method of its overview. `get_publisher()` changes the publisher in the text and in both files:

```python
from fairdm.core.project.plugins import Overview


class PortalProjectOverview(Overview):
    def get_publisher(self):
        return "Rhine Data Portal"
```

`CitationFile` is mounted through `extra_views`, which `RecordOverviewPlugin` sets to `[CitationFile]` and the sample overview sets to `[OverviewRedirect, CitationFile]`. A portal plugin that sets its own `extra_views` must include `CitationFile` to keep the addresses. Without it the page still renders, and each format's `url` is `None`:

```python
from fairdm.core.plugins import CitationFile
from fairdm.core.sample.plugins import Overview, OverviewRedirect


class PortalSampleOverview(Overview):
    extra_views = [OverviewRedirect, CitationFile]
```

## `TypedOverviewPlugin`

It subclasses `RecordOverviewPlugin` for the records portals subclass: samples and measurements.

| Attribute | Default | What it sets |
|---|---|---|
| `base_model` | `None` | The core model the records share. A subclass that names it opens a record only for a user the base model's `visible_to` admits. A subclass with none opens no record. |
| `fallback_template` | `None` | The template used when no type has one. |

| Method | Returns |
|---|---|
| `get_template_names()` | For each concrete class from the record's own type up to `base_model`, `<app_label>/<model_name>_overview.html`, then `fallback_template`. |
| `get_type_info()` | A dictionary of `description`, `authority`, `citation` and `keywords` read from the type's registry configuration, or `None` when the type is not registered or the registry holds nothing to say. |
| `handle_no_permission()` | Raises a 404, so the address never confirms the record exists. |

## Project `Overview`

| Attribute | Default | What it sets |
|---|---|---|
| `dataset_preview` | `5` | Datasets listed before the page hands over to the Datasets tab. |
| `lead_roles` | The addresses of the project leader and project manager roles | The roles that name the people a visitor sees first. |

| Method | Returns |
|---|---|
| `get_descriptions()` | The descriptions the project has text for, in the vocabulary's order. |
| `get_progress()` | The start and end dates, `percent` elapsed, the year the project is in, the number of years and a `label`. |
| `get_team()` | `leads`, `contact`, `contact_is_lead`, `others`, `total`, `people`, `organizations`, `has_contact` and `reach`. |
| `get_counts(datasets, samples, measurements, can_manage)` | The counts of datasets, samples and measurements, each with a `_desc` line. |
| `get_datasets_preview(datasets)` | `rows` (up to `dataset_preview`) and `more`. |
| `get_licenses(datasets)` | `items` (licence name and count, most common first) and `unlicensed`, over the public datasets. |
| `get_citation_details()` | `text`, `link`, `has_doi` and `creators`, with `work` and `formats` from the [citations](#citations). |
| `get_readiness(page)` | The checklist: `items`, `done`, `total` and `percent`. The project checklist has ten items. |
| `get_details(licenses)` | The rows of the fact sheet. |
| `get_shared_context(page)` | The entries every overview provides. |
| `get_map_samples()` | The samples the page's Samples figure counts, which the map draws. |

Context entries: `project`, `can_manage`, `descriptions`, `timeline` (from `get_progress()`), `team`, `funding`, `counts`, `datasets_preview`, `licenses`, `mix` (from `get_type_mix()`), `growth_chart`, `sample_map` (from `get_sample_map()`, `None` when the viewer may open no sample), `has_map` when samples are located, `citation`, `json_ld`, `api_url`, `urls`, and for the team `readiness`, plus the shared entries, which on the project page include `primary_identifier`.

`project_is_visible(request, obj)` in the same module is the plugin's `check`: a public project is visible to all and a private one to holders of `project.view_project`.

## Dataset `Overview`

| Attribute | Default | What it sets |
|---|---|---|
| `bookkeeping_fields` | a set of field names | Fields every record carries that say nothing about its data, left out of `get_record_types()`. |

| Method | Returns |
|---|---|
| `get_access()` | `state` (`private`, `public` or `published`) and its `label`. |
| `get_descriptions()` | The descriptions the dataset has text for, in the vocabulary's order. |
| `get_dates()` | `collection_start`, `collection_end`, `available`, `submitted`, `published` and `withdrawn`, each `None` or a partial date, and `withdrawn_text`. |
| `get_lifecycle(dates)` | The timeline's steps in the order they happened, each with `label`, `date`, `day`, `done` and `alert`. Without a Published date, publication is a step of its own: done and undated once the data is public, still to come before. It sits before a withdrawal. |
| `get_team()` | `creators`, `has_contact` and `total`. |
| `get_literature()` | `items`, each with `relation` (worded from the publication's side), `item`, `doi` and `year`. |
| `get_record_types(samples, measurements)` | One dictionary per registered type the dataset holds, with `kind`, `label` and the labels of its `fields`. |
| `get_counts(samples, measurements, data_types)` | The counts of samples and measurements, each with a `_desc` line. |
| `get_project_info()` | The project and how many other datasets in it the viewer may see, or `None` when the viewer may not see the project. |
| `get_citation_details(page)` | `text`, `link`, `has_doi`, `from_reference` and `creators`, with `work` and `formats` from the [citations](#citations). |
| `get_schema_org(page)` | The schema.org `Dataset` description for the page head. |
| `get_readiness(page)` | The checklist: `items`, `done`, `total`, `percent`, `ready` and `missing_required`. It has seven required and three recommended items. |
| `get_details(project_info)` | The rows of the fact sheet. |
| `get_shared_context(page)` | The entries every overview provides. |
| `get_map_samples()` | The samples the page counts, which the map draws, or none while the viewer may not see the dataset's records. |

Context entries: `dataset`, `can_manage`, `access`, `descriptions`, `dates`, `team`, `literature`, `data_types`, `counts`, `mix` (from `get_type_mix()`), `growth_chart`, `sample_map`, `has_map` when samples are located, `project_info`, `api_url`, `urls`, `citation`, `json_ld`, `lifecycle`, and for the team, while the dataset's data is not public, `readiness`, plus the shared entries, which on the dataset page include `primary_identifier`.

`dataset_is_visible(request, obj)` is the plugin's `check`.

## Sample `Overview`

| Attribute | Default | What it sets |
|---|---|---|
| `lifecycle` | a list of steps | The steps of a sample's history, each `(date_type, role, description_type, label)`, by address. Replace it in a subclass. |
| `status_variants` | a dictionary | The badge colour of each custody status. |
| `status_meanings` | a dictionary | What each status means for re-examining the specimen. |
| `measurements_shown` | `30` | Measurements listed before the rest are counted. The page filters the list by type, so it holds enough of each. |

| Method | Returns |
|---|---|
| `get_status()` | `value`, `label`, `variant` and `meaning`. |
| `get_visible_measurements()` | The measurements made on the sample that the viewer may see, each checked against its own dataset. |
| `get_measurements()` | The measurements the viewer may see, most recent first: `items`, `total` and `more`. Each item has `measurement`, `type`, `type_key` and `elsewhere`. |
| `get_measurement_types()` | One dictionary per measurement type among them, the most measured first, for the filter above the list: `key` (the model's label, which each item carries as `type_key`), `label` and `n`. |
| `get_related_samples()` | `items`, `parents`, `children` and `hidden`, the number of relations the viewer may not see. |
| `get_relations_summary(relations)` | A caption such as "1 parent · 2 subsamples", or "None recorded". |
| `get_citation_details(entries, dates, identifiers)` | `title` and `text`, with `work` and `formats` from the [citations](#citations) and a `note` when the sample has no IGSN. |
| `get_details(project, status)` | The rows of the fact sheet. `project` is `None` when the viewer may not see it. |

Context entries: `sample`, `record`, `can_manage`, `sample_type`, `status`, `lifecycle`, `notes`, `measurements`, `measurement_types`, `relations`, `location`, `has_map` (set when the sample has a location), `primary_identifier` (the first identifier that resolves, shown in the header), `project`, `counts`, `citation`, `identifiers`, `api_url`, `type_info`, `people` and `details`.

## Measurement `Overview`

| Attribute | Default | What it sets |
|---|---|---|
| `procedure_steps` | a list of steps | The steps of how a measurement was made, each `(date_type, role, description_type, label)`, by address. Replace it in a subclass. |
| `siblings_shown` | `12` | Rows in the table of other measurements on the same sample. |

| Method | Returns |
|---|---|
| `get_result()` | A dictionary with `text` when the type declares a `value`, else `None`. |
| `get_sample_status()` | The sample's status `label` and `variant`. |
| `get_siblings()` | The other measurements on the same sample that the viewer may see: `rows`, `more` and `total`. |
| `get_citation_details(entries, dates, identifiers, sample)` | `title` and `text`, with `work` and `formats` from the [citations](#citations), and `note`, `note_url` and `note_link` when there is no DOI. `sample` is `None` when the viewer may not see it. |
| `get_details(project)` | The rows of the fact sheet. |
| `get_page_title()` | The measurement's name, else its portal ID. |

Context entries: `measurement`, `record`, `record_title`, `can_manage`, `measurement_type`, `result`, `type_info`, `procedure`, `notes`, `sample`, `sample_type`, `sample_status`, `sample_visible`, `effective_location` (from `Measurement.effective_location_for(user)`, with `point`, `elevation`, `uncertainty` and `source`), `has_map` (set when there is an `effective_location`), `other_dataset` (true when the viewer may open the sample and it is in another dataset), `siblings`, `project`, `citation`, `identifiers`, `primary_identifier` (from `get_primary_identifier()`, shown in the header's key facts), `api_url`, `people` and `details`.

## Contributor `Overview`

One plugin serves the person page and the organization page and chooses the template by `is_organization`. It does not subclass `RecordOverviewPlugin`.

| Attribute | Default | What it sets |
|---|---|---|
| `collaborators_shown` | `18` | Faces in the Frequent collaborators card. |
| `records_shown` | `5` | Projects, and datasets, listed in each record card. |
| `member_slots` | `10` | Places in the Members card, the "+n" entry included. The "+n" entry links to the organization's Members tab, `OrganizationMembers` in [Plugins](plugins.md#members-tab). |

| Method | Returns |
|---|---|
| `get_record_card(entries, active=None)` | A Projects or Datasets card's data, active records first and then the most recently updated, cut to `records_shown`. |
| `get_readiness(items, title, about, badge)` | A checklist shaped for [`c-card.readiness`](../site-pages-and-appearance/components.md#c-cardreadiness). |
| `get_shared_context()` | `record`, `identifiers`, `identifier`, `identifier_url`, `links`, `languages`, `json_ld`, `api_url` and `urls`. |
| `get_person_context()` | The person page's context. |
| `get_organization_context()` | The organization page's context. |

Person context entries: `person`, `is_self`, `can_edit`, `update_url`, `is_unclaimed`, `is_inactive`, `affiliations`, `primary_organization`, `location_text`, `orcid_verified`, `portal_roles`, `people`, `counts` (with `project` and `dataset`), `projects`, `datasets`, `roles`, `member_since`, and, for the person themselves, `readiness`.

Organization context entries: `organization`, `can_manage`, `can_edit`, `update_url`, `is_member`, `members`, `projects`, `datasets`, `org_counts`, `hierarchy`, `location_text`, `has_map`, and, for the people who keep the record, `readiness`. On the organization page `urls` also carries `members`, the address of the Members tab.

Models supply the data: `Person.get_affiliation_history()`, `Person.get_profile_completeness()`, `Organization.get_current_memberships()`, `Organization.get_hierarchy()`, `Organization.get_public_projects()`, `Organization.get_public_datasets()`, `Organization.get_record_completeness()`, `Organization.is_managed_by(user)` and `Organization.is_editable_by(user)`.

## Helper functions

`fairdm.core.overview`:

| Function | Returns |
|---|---|
| `format_authors(contributors)` | Creators in citation style: `Keller, A., Oliveira, T. & Brandt, L.` |
| `author_name(contributor)` | One creator: surname and first initial, or the contributor's string form when there is no first and last name. |
| `json_ld(data)` | `data` serialised for an inline script element, with `<`, `>` and `&` escaped. |
| `as_date(partial)` | A plain date from a partial date, or `None`. Use it to sort and compare, never to show. |
| `format_partial_date(partial)` | A partial date as a day, a month and year, or a year, as it was recorded. |
| `sentence_case(text)` | The text with its first letter capitalised and the rest untouched. |
| `safe_reverse(name, **kwargs)` | A URL, or `None` when the name does not resolve. |
| `describe_coverage(coverage)` | A spatial coverage as text, for instance `48.80° N to 49.20° N, 7.80° E to 8.70° E`, or one point when the coverage is a single spot. |

`fairdm.core.citation`, the citation the Cite panel and the format files are written from:

| Name | What it is |
|---|---|
| `Citation` | A record's citation: `key`, `authors`, `year`, `title`, `publisher`, `doi`, `url`, `bibtex_type` and `ris_type`. `to_bibtex()` and `to_ris()` write it, and `filename(extension)` names its file. |
| `CitedName` | One name in a citation: `family`, `given` and `suffix` for a person, or one `literal` for an organisation. `CitedName.from_contributor(contributor)` and `CitedName.from_item_name(name)` read a contributor and a django-literature name. |
| `CitationFormat` | One format a citation is offered in: its `key`, `label`, `content_type`, `extension` and whether Download is offered. |
| `FORMATS` | The three formats, Text, BibTeX and RIS, in the order the panel shows them. |
| `publication_types(csl_type)` | The BibTeX and RIS entry types for a CSL type, or `("misc", "GEN")`. |
| `escape_tex(value)` | A value written so BibTeX reads it back as typed: `\`, `$`, `^` and unpaired braces as TeX commands, whitespace runs as one space. |
| `collapse_whitespace(value)` | A value on one line, every run of whitespace written as one space. |
| `CitationWriter` | pybtex's BibTeX writer, except that `doi` and `url` are written as given rather than TeX-encoded. |
| `RisCitationWriter` | rispy's RIS writer with no counter line, so an entry starts with its `TY` line. |

`fairdm.contrib.contributors.profiles`:

| Function | Returns |
|---|---|
| `ranked_shares(counts)` | `label`, `count` and `percent` for each count, largest first, where the largest is 100. |
| `fill_slots(items, slots, reserve=False)` | `shown`, `more` and `total`. With `reserve`, the last slot is kept for a "+n more" entry. |
| `active_then_recent(items, modified, active=None)` | The items with active ones first, each group most recently updated first. |
| `checklist(items)` | The items with `done`, `total` and whether all are done. |

## Visibility methods

A sample or measurement overview decides who may open a record through the base model's manager, never the type's own. `fairdm.core.managers.RecordVisibilityMixin` gives a queryset these methods:

| Method | Keeps |
|---|---|
| `published()` | The records whose own dataset is published. |
| `outside_private_projects()` | The records no private project hides: their own dataset has no project or a public one. |
| `visible_to(user)` | The records in a dataset that is public and published and not in a private project, and those the user holds at least the view level on, on the record or from its dataset or that dataset's project. |
| `with_level(user, level)` | The records the user holds at least that level on. |

`SampleQuerySet` and `MeasurementQuerySet` have all three. A queryset of your own for a record with a `dataset` foreign key can use the mixin. See [Record access](../../../users/explanation/record-access.md).
