# Overview plugins

An overview page's numbers, lists and cards are worked out by a plugin registered as the first tab of the record.

The entries below give which plugin computes what, the attribute that tunes it and the method that returns it. Every overview is a plugin, so its registration, address and access follow the rules in [Plugins](plugins.md), and the template blocks that draw its context are in [Overview page blocks](overview-page-blocks.md).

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
| `Overview` | `fairdm.contributors.plugins.overview` | `Contributor` | `contributors/overview/person.html` or `organization.html` |

Each core `Overview` has `url_path = None`, so the overview sits at the record's own address, and each is registered at `order=0`. `OverviewPlugin` sets `page_lead = "Overview"` and `page_icon = "overview"`, and takes its page title from the record's string form.

Pages in each overview's `extra_views`:

| Page | Module | Address | URL name | On |
|---|---|---|---|---|
| `CitationFile` | `fairdm.core.plugins` | `cite/<format>/` | `<namespace>:overview-citation` | Project, dataset, sample, measurement |
| `SamplePoints` | `fairdm.core.plugins` | `sample-points/` | `<namespace>:overview-sample-points` | Project, dataset |
| `OverviewRedirect` | `fairdm.core.sample.plugins` | `overview/` | `sample:overview-redirect` | Sample |
| `Update` | `fairdm.contributors.plugins.update` | `update/` | `contributor:overview-update` | Contributor |

`SamplePoints` answers the samples the page's map draws as GeoJSON, from the overview's `get_map_samples()` through `get_sample_points()`, and answers "not found" wherever the overview does. `OverviewRedirect` sends a sample's `overview/` address to the record's own with a permanent redirect. `RecordOverviewPlugin` sets `extra_views` to `[CitationFile]`, the sample overview to `[OverviewRedirect, CitationFile]` and the project and dataset overviews add `SamplePoints` in `get_extra_views()`. A subclass that sets its own `extra_views` keeps the addresses only by listing these pages again.

`RecordOverviewPlugin` and the contributor overview mix in `FormatRedirectMixin`. A request with `?format=<key>`, or an `Accept` header that names a format's media type and not HTML, is answered 303 to the format's address. Any other request gets the page, with every format in its `Link` header and in `format_links`.

## `RecordOverviewPlugin`

What every record overview works out the same way. Each entry gives its default or signature, and what it holds or returns.

### `people_named`

- **Type**: `int`
- **Default**: `6`
- **What it does**: Credits the People panel names, with their roles

### `people_faces`

- **Type**: `int`
- **Default**: `10`
- **What it does**: Faces drawn after them before the rest are counted

### `map_counts_datasets`

- **Type**: `bool`
- **Default**: `False`
- **What it does**: Whether the samples map counts the datasets its samples come from. The project overview sets `True`

### `resolvable_identifier_types`

- **Type**: Tuple of addresses
- **Default**: DOI and IGSN
- **What it does**: The identifier types that link to doi.org. A value links only when it starts with `10.`

```{literalinclude} ../example/reference/overview_plugins.py
:language: python
:start-at: def panel_sizes
:end-before: def people_methods
:caption: reference/overview_plugins.py
```

### `get_context_data`

- **Signature**: `get_context_data(**kwargs)`
- **Returns**: The context with `people_url` (the Contributors tab), `edit` (the [edit links](record-editing-pages.md#edit-links)), `record_kind` and `cover_image` (the record's image, or `None`) added

### `get_contributions`

- **Signature**: `get_contributions()`
- **Returns**: The record's credits, people then organizations, in the order of the Contributors tab, each with its real contributor and roles loaded

### `get_role_uris`

- **Signature**: `get_role_uris(contribution)`
- **Returns**: The set of the addresses of the roles held on one credit

### `get_contributors_with_role`

- **Signature**: `get_contributors_with_role(entries, role, *, cited_only=False)`
- **Returns**: The contributors of the credits that hold the role, given by its address. With `cited_only`, a credit left out of the citation is skipped

### `get_credits`

- **Signature**: `get_credits()`
- **Returns**: One dict per credit: `contributor`, `roles` (address to label), `affiliation` (or `None`) and `cited`

### `get_people`

- **Signature**: `get_people(entries=None)`
- **Returns**: The People panel: `named` (each with `contributor`, its first two `roles`, `more_roles` and `affiliation`), `faces`, `more` and `total`

### `get_identifiers`

- **Signature**: `get_identifiers()`
- **Returns**: One dict per identifier: `type`, `value` and `link`

### `get_primary_identifier`

- **Signature**: `get_primary_identifier(identifiers)`
- **Returns**: The first identifier with a `link`, or `None`

### `get_publisher`

- **Signature**: `get_publisher()`
- **Returns**: The current site's name, or an empty string when it has none

### `format_cited_names`

- **Signature**: `format_cited_names(names)`
- **Returns**: `CitedName` values written as a citation lists them: `Keller, A., Oliveira, T. & Brandt, L.`

### `get_citation`

- **Signature**: `get_citation(*, authors, year, title, link, publisher=None)`
- **Returns**: The citation as text: `Creators (Year). Title. Publisher. Identifier.` An empty part is left out

### `build_citation`

- **Signature**: `build_citation(*, authors, year, title, link, publisher=None, types=("misc", "GEN"))`
- **Returns**: The `Citation` the files are written from, keyed by the record's portal ID, with `doi` set when `link` is a doi.org link

### `get_cited_details`

- **Signature**: `get_cited_details(citation, text)`
- **Returns**: `{"work": citation}`, the key every record's citation context adds to its text

### `get_timeline`

- **Signature**: `get_timeline(steps, dates, descriptions, entries)`
- **Returns**: One dict per step that has a date, a person or a note: `label`, `date`, `day`, `people` and `note`, dated steps first. `steps` is a list of `(date_type, role, description_type, label)` addresses

### `get_license_entry`

- **Signature**: `get_license_entry(licence, note=None)`
- **Returns**: A row for [`c-overview.sheet`](components.md#c-overviewsheet), or a warning row when no licence is chosen

### `get_type_mix`

- **Signature**: `get_type_mix(samples, measurements)`
- **Returns**: `samples` and `measurements`, each `(type name, count)` largest first, and `max`. `None` when there is nothing to count

### `get_growth_chart`

- **Signature**: `get_growth_chart(samples, measurements)`
- **Returns**: `chart` and `description` for the running total by month, or `None` when the records span fewer than two months

### `get_sample_points`

- **Signature**: `get_sample_points(samples)`
- **Returns**: The located samples as a GeoJSON `FeatureCollection`, one `Point` for each, ordered by name, with the properties `name`, `type`, `dataset` and `url`

### `get_sample_map`

- **Signature**: `get_sample_map(samples, coverage, points_url, *, count_datasets=False)`
- **Returns**: What [`c-overview.coverage`](components.md#c-overviewcoverage) shows: `located`, `missing`, `bounds`, `area`, `points_url` and, when counted, `datasets`. `None` when `samples` is empty

### `add_sample_map`

- **Signature**: `add_sample_map(page, samples)`
- **Returns**: Sets `sample_map` and, when a sample is located, `has_map` in the context being built. The project and dataset overviews call it

```{literalinclude} ../example/reference/overview_plugins.py
:language: python
:start-at: def people_methods
:end-before: def citation_methods
:caption: reference/overview_plugins.py
```

### Citations

Every record's `citation` context entry carries `text`, the sentence `get_citation()` writes, and `work`, a `fairdm.core.citation.Citation` that writes the BibTeX and RIS files with `to_bibtex()` and `to_ris()`. Each format is also a file at the record's address followed by `cite/<format>/`, named `<namespace>:overview-citation`. The text comes from a list of cited names:

```{literalinclude} ../example/reference/overview_plugins.py
:language: python
:start-at: def citation_methods
:end-before: def citation_address
:caption: reference/overview_plugins.py
```


The BibTeX file of a sample sits at its own address:

```{literalinclude} ../example/reference/overview_plugins.py
:language: python
:start-at: def citation_address
:end-before: def template_names
:caption: reference/overview_plugins.py
```
`CitationFile` answers it. It asks the record's overview who may open the page, so a private record answers a stranger with 404, and so does an unknown format. The body is `written(citation, key)`, sent as an attachment named after the record's title.

| Format | `key` | Content type | Extension |
|---|---|---|---|
| Text | `text` | `text/x-bibliography; charset=utf-8` | `txt` |
| BibTeX | `bibtex` | `application/x-bibtex; charset=utf-8` | `bib` |
| RIS | `ris` | `application/x-research-info-systems; charset=utf-8` | `ris` |

A project and a sample are `misc` in BibTeX and `GEN` in RIS. A dataset and a measurement are `dataset` and `DATA`. A dataset cited as its data publication takes the type `publication_types(csl_type)` gives. A record with no DOI or IGSN gives its permalink as `url` and no `doi`.

## `TypedOverviewPlugin`

For the records portals subclass, samples and measurements. It subclasses `RecordOverviewPlugin`.

### `base_model`

- **Type**: Model class or `None`
- **Default**: `None`
- **What it does**: The core model the records share. A record opens only for a user the base model's `visible_to` admits, and a subclass with none opens no record

### `fallback_template`

- **Type**: `str` or `None`
- **Default**: `None`
- **What it does**: The template used when no type has one

### `get_template_names`

- **Signature**: `get_template_names()`
- **Returns**: For each concrete class from the record's own type up to `base_model`, `<app_label>/<model_name>_overview.html`, then `fallback_template`

### `get_type_info`

- **Signature**: `get_type_info()`
- **Returns**: `description`, `authority`, `citation` and `keywords` from the type's registry configuration, or `None` when the type is not registered or says nothing

### `handle_no_permission`

- **Signature**: `handle_no_permission()`
- **Returns**: Raises 404, so the address never confirms the record exists

```{literalinclude} ../example/reference/overview_plugins.py
:language: python
:start-at: def template_names
:end-before: def project_overview
:caption: reference/overview_plugins.py
```

## Project `Overview`

The project overview adds these entries to the shared ones.

### `dataset_preview`

- **Type**: `int`
- **Default**: `5`
- **What it does**: Datasets listed before the page hands over to the Datasets tab

### `lead_roles`

- **Type**: List of addresses
- **Default**: Project leader and project manager
- **What it does**: The roles that name the people a visitor sees first

### `get_descriptions`

- **Signature**: `get_descriptions()`
- **Returns**: The descriptions the project has text for, in the vocabulary's order

### `get_progress`

- **Signature**: `get_progress()`
- **Returns**: The start and end dates, `percent` elapsed, the year the project is in, the number of years and a `label`

### `get_team`

- **Signature**: `get_team()`
- **Returns**: `leads`, `contact`, `contact_is_lead`, `others`, `total`, `people`, `organizations` and `has_contact`

### `get_counts`

- **Signature**: `get_counts(datasets, samples, measurements, can_manage)`
- **Returns**: The three counts, each with a `_desc` line

### `get_datasets_preview`

- **Signature**: `get_datasets_preview(datasets)`
- **Returns**: `rows` (up to `dataset_preview`) and `more`

### `get_licenses`

- **Signature**: `get_licenses(datasets)`
- **Returns**: `items` (licence name and count, most common first) and `unlicensed`, over the public datasets

### `get_citation_details`

- **Signature**: `get_citation_details()`
- **Returns**: `text`, `link`, `has_doi` and `creators`, with `work`

### `get_readiness`

- **Signature**: `get_readiness(page)`
- **Returns**: `items`, `done`, `total` and `percent`. The checklist has ten items

### `get_details`

- **Signature**: `get_details(licenses)`
- **Returns**: The rows of the fact sheet

### `get_shared_context`

- **Signature**: `get_shared_context(page)`
- **Returns**: The entries every overview provides

### `get_map_samples`

- **Signature**: `get_map_samples()`
- **Returns**: The samples the page's Samples figure counts, which the map draws

```{literalinclude} ../example/reference/overview_plugins.py
:language: python
:start-at: def project_overview
:end-before: def dataset_overview
:caption: reference/overview_plugins.py
```

Context: `project`, `can_manage`, `descriptions`, `timeline`, `team`, `funding`, `counts`, `datasets_preview`, `licenses`, `mix`, `growth_chart`, `sample_map`, `has_map` when samples are located, `citation`, `json_ld`, `api_url`, `urls`, `readiness` for the team and the shared entries, among them `primary_identifier`. The plugin's `check` is `record_is_visible(request, obj)` from `fairdm.plugins.access`, which asks `obj.is_visible_to(request.user)`: a public project is visible to all and a private one to people who hold a level on it or a portal-wide right to view projects.

## Dataset `Overview`

The dataset overview adds these entries to the shared ones.

### `bookkeeping_fields`

- **Type**: `set` of names
- **Default**: `sample`, `dataset`, `id`, `name`, `uuid`, `added`, `modified`, `options`
- **What it does**: Fields that say nothing about a record's data, left out of `get_record_types()`

### `get_access`

- **Signature**: `get_access()`
- **Returns**: `state` (`private`, `public` or `published`) and its `label`

### `get_descriptions`

- **Signature**: `get_descriptions()`
- **Returns**: The descriptions the dataset has text for, in the vocabulary's order

### `get_dates`

- **Signature**: `get_dates()`
- **Returns**: `collection_start`, `collection_end`, `available`, `submitted`, `published` and `withdrawn`, each `None` or a partial date, and `withdrawn_text`

### `get_lifecycle`

- **Signature**: `get_lifecycle(dates)`
- **Returns**: The timeline's steps in the order they happened, each with `label`, `date`, `day`, `done` and `alert`

### `get_team`

- **Signature**: `get_team()`
- **Returns**: `creators`, `has_contact` and `total`

### `get_literature`

- **Signature**: `get_literature()`
- **Returns**: `items`, each with `relation`, `item`, `doi` and `year`

### `get_record_types`

- **Signature**: `get_record_types(samples, measurements)`
- **Returns**: One dict per registered type the dataset holds: `kind`, `label` and the labels of its `fields`

### `get_counts`

- **Signature**: `get_counts(samples, measurements, data_types)`
- **Returns**: The two counts, each with a `_desc` line

### `get_project_info`

- **Signature**: `get_project_info()`
- **Returns**: The project and how many other datasets in it the viewer may see, or `None` when the viewer may not see the project

### `get_citation_details`

- **Signature**: `get_citation_details(page)`
- **Returns**: `text`, `link`, `has_doi`, `from_reference` and `creators`, with `work`

### `get_readiness`

- **Signature**: `get_readiness(page)`
- **Returns**: `items`, `done`, `total`, `percent`, `ready` and `missing_required`. Seven items are required and three recommended

### `get_details`

- **Signature**: `get_details(project_info)`
- **Returns**: The rows of the fact sheet

### `get_shared_context`

- **Signature**: `get_shared_context(page)`
- **Returns**: The entries every overview provides

### `get_map_samples`

- **Signature**: `get_map_samples()`
- **Returns**: The samples the page counts, or none while the viewer may not see the dataset's records

```{literalinclude} ../example/reference/overview_plugins.py
:language: python
:start-at: def dataset_overview
:end-before: def sample_overview
:caption: reference/overview_plugins.py
```

Context: `dataset`, `can_manage`, `access`, `descriptions`, `dates`, `team`, `literature`, `data_types`, `counts`, `mix`, `growth_chart`, `sample_map`, `has_map`, `project_info`, `api_url`, `urls`, `citation`, `json_ld`, `lifecycle`, `readiness` for the team while the data is not public, and the shared entries. The plugin's `check` is `record_is_visible(request, obj)`, which asks `obj.is_visible_to(request.user)`: a public dataset is visible to all, whatever its project's visibility, and a private one to people who hold a level on it or its project, or a portal-wide right to view datasets.

## Sample `Overview`

The sample overview adds these entries to the shared ones.

### `lifecycle`

- **Type**: List of steps
- **Default**: Created, collected and further steps
- **What it does**: The steps of a sample's history, each `(date_type, role, description_type, label)` by address

### `status_variants`

- **Type**: `dict`
- **Default**: One entry for each custody status
- **What it does**: The badge colour of each status

### `status_meanings`

- **Type**: `dict`
- **Default**: One entry for each custody status
- **What it does**: What each status means for re-examining the specimen

### `measurements_shown`

- **Type**: `int`
- **Default**: `30`
- **What it does**: Measurements listed before the rest are counted

### `get_status`

- **Signature**: `get_status()`
- **Returns**: `value`, `label`, `variant` and `meaning`

### `get_visible_measurements`

- **Signature**: `get_visible_measurements()`
- **Returns**: The measurements made on the sample that the viewer may see, each checked against its own dataset by `Measurement.all_objects.visible_to(user)`

### `get_measurements`

- **Signature**: `get_measurements()`
- **Returns**: `items`, `total` and `more`, most recent first. Each item has `measurement`, `type`, `type_key` and `elsewhere`

### `get_measurement_types`

- **Signature**: `get_measurement_types()`
- **Returns**: One dict per measurement type among them, most measured first: `key`, `label` and `n`

### `get_related_samples`

- **Signature**: `get_related_samples()`
- **Returns**: `items`, `parents`, `children` and `hidden`, the relations the viewer may not see

### `get_relations_summary`

- **Signature**: `get_relations_summary(relations)`
- **Returns**: A caption such as "1 parent · 2 subsamples", or "None recorded"

### `get_citation_details`

- **Signature**: `get_citation_details(entries, dates, identifiers)`
- **Returns**: `title` and `text`, with `work` and a `note` when the sample has no IGSN

### `get_details`

- **Signature**: `get_details(project, status)`
- **Returns**: The rows of the fact sheet. `project` is `None` when the viewer may not see it

```{literalinclude} ../example/reference/overview_plugins.py
:language: python
:start-at: def sample_overview
:end-before: def measurement_overview
:caption: reference/overview_plugins.py
```

Context: `sample`, `record`, `can_manage`, `sample_type`, `status`, `lifecycle`, `notes`, `measurements`, `measurement_types`, `relations`, `location`, `has_map`, `primary_identifier`, `project`, `counts`, `citation`, `identifiers`, `api_url`, `type_info`, `people` and `details`. `fieldsets` is an empty list, since the overview edits no fields.

## Measurement `Overview`

The measurement overview adds these entries to the shared ones.

### `procedure_steps`

- **Type**: List of steps
- **Default**: Setup and further steps
- **What it does**: The steps of how a measurement was made, each `(date_type, role, description_type, label)` by address

### `siblings_shown`

- **Type**: `int`
- **Default**: `12`
- **What it does**: Rows in the table of other measurements on the same sample

### `get_result`

- **Signature**: `get_result()`
- **Returns**: `text` when the type declares a `value`, else `None`

### `get_sample_status`

- **Signature**: `get_sample_status()`
- **Returns**: The sample's status `label` and `variant`

### `get_siblings`

- **Signature**: `get_siblings()`
- **Returns**: The other measurements on the sample that the viewer may see: `rows`, `more` and `total`

### `get_citation_details`

- **Signature**: `get_citation_details(entries, dates, identifiers, sample)`
- **Returns**: `title` and `text`, with `work`, and `note`, `note_url` and `note_link` when there is no DOI. `sample` is `None` when the viewer may not see it

### `get_details`

- **Signature**: `get_details(project)`
- **Returns**: The rows of the fact sheet

### `get_page_title`

- **Signature**: `get_page_title()`
- **Returns**: The measurement's name, else its portal ID

```{literalinclude} ../example/reference/overview_plugins.py
:language: python
:start-at: def measurement_overview
:end-before: def contributor_overview
:caption: reference/overview_plugins.py
```

Context: `measurement`, `record`, `record_title`, `can_manage`, `measurement_type`, `result`, `type_info`, `procedure`, `notes`, `sample`, `sample_type`, `sample_status`, `sample_visible`, `effective_location`, `has_map`, `other_dataset`, `siblings`, `project`, `citation`, `identifiers`, `primary_identifier`, `api_url`, `people` and `details`.

## Contributor `Overview`

One plugin serves the person page and the organization page and chooses the template by `is_organization`. It does not subclass `RecordOverviewPlugin`.

### `collaborators_shown`

- **Type**: `int`
- **Default**: `18`
- **What it does**: Faces in the Frequent collaborators card

### `records_shown`

- **Type**: `int`
- **Default**: `5`
- **What it does**: Projects, and datasets, listed in each record card

### `member_slots`

- **Type**: `int`
- **Default**: `10`
- **What it does**: Places in the Members card, the "+n" entry included. The entry links to the Members tab described in [Plugins](plugins.md#members)

### `get_record_card`

- **Signature**: `get_record_card(entries, active=None)`
- **Returns**: A Projects or Datasets card's data, active records first and then the most recently updated, cut to `records_shown`

### `get_readiness`

- **Signature**: `get_readiness(items, title, about, badge)`
- **Returns**: A checklist for [`c-card.readiness`](components.md#c-cardreadiness)

### `get_shared_context`

- **Signature**: `get_shared_context()`
- **Returns**: `record`, `identifiers`, `identifier`, `identifier_url`, `links`, `languages`, `json_ld`, `api_url` and `urls`

### `get_person_context`

- **Signature**: `get_person_context()`
- **Returns**: The person page's context

### `get_organization_context`

- **Signature**: `get_organization_context()`
- **Returns**: The organization page's context

```{literalinclude} ../example/reference/overview_plugins.py
:language: python
:start-at: def contributor_overview
:end-before: def overview_helpers
:caption: reference/overview_plugins.py
```

Person context: `person`, `is_self`, `can_edit`, `update_url`, `is_unclaimed`, `is_inactive`, `affiliations`, `primary_organization`, `location_text`, `orcid_verified`, `portal_roles`, `people`, `counts`, `projects`, `datasets`, `roles`, `member_since` and, for the person, `readiness`. Organization context: `organization`, `can_manage`, `can_edit`, `update_url`, `is_member`, `members`, `projects`, `datasets`, `org_counts`, `hierarchy`, `location_text`, `has_map` and, for the people who keep the record, `readiness`. On the organization page `urls` also carries `members`.

## Helper functions

`fairdm.core.overview`:

### {py:func}`~fairdm.core.overview.format_authors`

- **Signature**: `format_authors(contributors)`
- **Returns**: Creators in citation style: `Keller, A., Oliveira, T. & Brandt, L.`

### {py:func}`~fairdm.core.overview.author_name`

- **Signature**: `author_name(contributor)`
- **Returns**: One creator: surname and first initial, or the contributor's string form

### {py:func}`~fairdm.core.overview.json_ld`

- **Signature**: `json_ld(data)`
- **Returns**: `data` serialised for an inline script element, with `<`, `>` and `&` escaped

### {py:func}`~fairdm.core.overview.as_date`

- **Signature**: `as_date(partial)`
- **Returns**: A plain date from a partial date, or `None`. For sorting and comparing, never for display

### {py:func}`~fairdm.core.overview.format_partial_date`

- **Signature**: `format_partial_date(partial)`
- **Returns**: A partial date as a day, a month and year, or a year, as recorded

### {py:func}`~fairdm.core.overview.sentence_case`

- **Signature**: `sentence_case(text)`
- **Returns**: The text with its first letter capitalised and the rest untouched

### {py:func}`~fairdm.core.overview.safe_reverse`

- **Signature**: `safe_reverse(name, **kwargs)`
- **Returns**: A URL, or `None` when the name does not resolve

### {py:func}`~fairdm.core.overview.describe_coverage`

- **Signature**: `describe_coverage(coverage)`
- **Returns**: A spatial coverage as text, such as `48.80° N to 49.20° N, 7.80° E to 8.70° E`

```{literalinclude} ../example/reference/overview_plugins.py
:language: python
:start-at: def overview_helpers
:end-before: def citation_helpers
:caption: reference/overview_plugins.py
```

`fairdm.core.citation`:

### {py:class}`~fairdm.core.citation.Citation`

- **What it does**: A record's citation: `key`, `authors`, `year`, `title`, `publisher`, `doi`, `url`, `bibtex_type` and `ris_type`, with `to_bibtex()`, `to_ris()` and `filename(extension)`

### {py:class}`~fairdm.core.citation.CitedName`

- **What it does**: One name: `family`, `given` and `suffix`, or one `literal`. `from_contributor(contributor)` and `from_item_name(name)` read a contributor and a django-literature name

### {py:func}`~fairdm.core.citation.publication_types`

- **Signature**: `publication_types(csl_type)`
- **What it does**: The BibTeX and RIS types for a CSL type, `("misc", "GEN")` for one it does not map

### {py:func}`~fairdm.core.citation.file_stem`

- **Signature**: `file_stem(title, key)`
- **What it does**: A file name stem from a title, cut at 60 characters, or the key when the title has no letters or digits

### {py:func}`~fairdm.core.citation.escape_tex`

- **Signature**: `escape_tex(value)`
- **What it does**: A value written so BibTeX reads it back as typed

### {py:func}`~fairdm.core.citation.collapse_whitespace`

- **Signature**: `collapse_whitespace(value)`
- **What it does**: A value on one line, each run of whitespace as one space

### {py:class}`~fairdm.core.citation.CitationWriter`

- **What it does**: Pybtex's BibTeX writer, with `doi` and `url` written as given

### {py:class}`~fairdm.core.citation.RisCitationWriter`

- **What it does**: Rispy's RIS writer with no counter line

```{literalinclude} ../example/reference/overview_plugins.py
:language: python
:start-at: def citation_helpers
:end-before: def profile_helpers
:caption: reference/overview_plugins.py
```

`fairdm.contributors.profiles`:

### {py:func}`~fairdm.contributors.profiles.ranked_shares`

- **Signature**: `ranked_shares(counts)`
- **Returns**: `label`, `count` and `percent` for each count, largest first, where the largest is 100

### {py:func}`~fairdm.contributors.profiles.fill_slots`

- **Signature**: `fill_slots(items, slots, reserve=False)`
- **Returns**: `shown`, `more` and `total`. With `reserve`, the last slot is kept for a "+n more" entry

### {py:func}`~fairdm.contributors.profiles.active_then_recent`

- **Signature**: `active_then_recent(items, modified, active=None)`
- **Returns**: The items with active ones first, each group most recently updated first

### {py:func}`~fairdm.contributors.profiles.checklist`

- **Signature**: `checklist(items)`
- **Returns**: The items with `done`, `total` and whether all are done

### {py:func}`~fairdm.contributors.profiles.link_host`

- **Signature**: `link_host(url)`
- **Returns**: The host without a leading `www.`, or the link as written when it has none

### {py:func}`~fairdm.contributors.profiles.language_names`

- **Signature**: `language_names(codes)`
- **Returns**: The name of each ISO 639-1 code in the active language

```{literalinclude} ../example/reference/overview_plugins.py
:language: python
:start-at: def profile_helpers
:end-before: def visible_samples
:caption: reference/overview_plugins.py
```

## Visibility methods

A sample or measurement overview decides who may open a record through the base model's `all_objects`, never the type's own. {py:class}`~fairdm.core.managers.RecordVisibilityMixin` gives a queryset these methods, and `SampleQuerySet` and `MeasurementQuerySet` have all of them:

### `published`

- **Signature**: `published()`
- **Returns**: The records whose own dataset is published

### `released`

- **Signature**: `released()`
- **Returns**: The records whose own dataset is public and published

### `visible_to`

- **Signature**: `visible_to(user)`
- **Returns**: The records in a public, published dataset, and those the user holds at least the view level on. Call it on `all_objects`

### `with_level`

- **Signature**: `with_level(user, level)`
- **Returns**: The records the user holds at least that level on

```{literalinclude} ../example/reference/overview_plugins.py
:language: python
:start-at: def visible_samples
:caption: reference/overview_plugins.py
```

The levels are on [contribution levels and record access](contribution-levels-and-record-access.md).
