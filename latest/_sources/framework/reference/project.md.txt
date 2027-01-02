# Project

A project groups the datasets of one body of research and carries its funding, status and owner.

A project is one of the four [records](../guides/records.md), so it has the fields every record has (`image`, `name`, `keywords`, `tags`, `options`, `added` and `modified`) and the methods every record has, and {py:class}`~fairdm.core.project.models.Project` adds what the entries below give. The `project` namespace and its pages are on [Plugins](plugins.md) and [Overview plugins](overview-plugins.md), and who may see and change a project is on [Contribution levels and record access](contribution-levels-and-record-access.md).

## Fields

A project declares these fields beyond the ones every record has. `visibility` and `created_by` come from `VisibleModel`, the abstract model in `fairdm.core.abstract` that a project and a dataset share, so the two behave the same way.

| Field | Type | Default | What it holds | Accepts |
|---|---|---|---|---|
| `uuid` | `ShortUUIDField` | Generated, prefix `p` | The project's short identifier, which its addresses use | Not editable |
| `visibility` | `IntegerField`, indexed | `Visibility.PRIVATE` | Whether the project is shown to everyone | A `Visibility` value |
| `funding` | `JSONField` | `None` | Funding awards in the shape of DataCite's funding reference | `None`, or a list of funding objects |
| `status` | `IntegerField` | `ProjectStatus.CONCEPT` | The project's stage | A `ProjectStatus` value |
| `contributors` | `GenericRelation` to `contributors.Contribution` | | The project's credits | |
| `created_by` | `ForeignKey` to `contributors.Person`, related name `created_projects` | `None` | Who created the project. Emptied when that person's account is removed | Not editable |
| `owner` | `ForeignKey` to `contributors.Organization`, related name `owned_projects` | `None` | The organization that owns the project. Deleting an organization that owns a project is refused | An organization, or nothing |

`tracker` is a `FieldTracker` that tells which fields a save changed, and adds no column. The model sets `default_related_name = "projects"`, orders by `-modified`, and indexes `modified` as `project_modified_idx` and `status` as `project_status_idx`, and `visibility` is indexed on the column. The `name` and `uuid` carry trigram indexes, `project_name_trgm_idx` and `project_uuid_trgm_idx`, which the list's search reads.

```{literalinclude} ../example/reference/project.py
:language: python
:caption: reference/project.py
:start-at: def create_project
:end-before: def check_funding
```

### {py:func}`~fairdm.core.project.validators.validate_funding`

- **Signature**: `validate_funding(value)`
- **What it does**: Checks the value of `funding`. `FUNDING_REFERENCE_KEYS` in `fairdm.core.project.validators` holds the six keys below.
- **Accepts**: A list of objects, each with these keys and no others:

| Key | Required | Accepts |
|---|---|---|
| `funderName` | Yes | A non-empty string |
| `funderIdentifier` | No | A string |
| `funderIdentifierType` | No | One of `FUNDER_IDENTIFIER_TYPES`: `ISNI`, `GRID`, `Crossref Funder ID`, `ROR` or `Other` |
| `awardNumber` | No | A string |
| `awardTitle` | No | A string |
| `awardURI` | No | A string |

- **Raises**: A `ValidationError` with one of these codes:

| Code | Raised when |
|---|---|
| `funding_not_list` | The value, or a member of it, is not a list of objects |
| `funding_unknown_key` | A member has a key outside the six |
| `funding_missing_funder_name` | A member has no `funderName`, or an empty one |
| `funding_invalid_type` | Any other key holds something that is not a string |
| `funding_invalid_identifier_type` | `funderIdentifierType` names a scheme outside the five |

```{literalinclude} ../example/reference/project.py
:language: python
:caption: reference/project.py
:start-at: def check_funding
:end-before: def status_and_visibility
```

## Class attributes

Each attribute names the vocabulary collection or the choices the project's rows and fields draw on.

### `CONTRIBUTOR_ROLES`

- **What it does**: Holds the address of the project collection of the contributor roles.

### `DATE_TYPES`

- **What it does**: Holds the address of the project collection of the date types.

### `DESCRIPTION_TYPES`

- **What it does**: Holds the address of the project collection of the description types.

### `IDENTIFIER_TYPES`

- **What it does**: Holds the address of the project collection of the identifier types.

### `STATUS_CHOICES`

- **What it does**: Names the choices of `status`, which are in `fairdm.core.choices`.
- **Returns**: `ProjectStatus`.

### `VISIBILITY_CHOICES`

- **What it does**: Names the choices of `visibility`, which are in `fairdm.utils.choices`. A dataset has the same name.
- **Returns**: `Visibility`.

### `STATUS_BADGE_VARIANTS`

- **What it does**: Gives the theme colour of each status on a project card.
- **Returns**: A mapping from each `ProjectStatus` member to its colour:

| `ProjectStatus` member | Value | Badge colour |
|---|---|---|
| `CONCEPT` | 0 | `neutral` |
| `PLANNING` | 1 | `info` |
| `IN_PROGRESS` | 2 | `success` |
| `COMPLETE` | 3 | `neutral` |

## Properties and methods

The project answers what stage it is in and where it lies with these.

### `open_to_everyone`

- **Signature**: Property.
- **Returns**: `True` when the visibility is public.

### `is_active`

- **Signature**: Property.
- **Returns**: `True` when the status is `IN_PROGRESS`.

### `status_badge_variant`

- **Signature**: Property.
- **Returns**: The colour of the status in `STATUS_BADGE_VARIANTS`, or `neutral` when it has none.

```{literalinclude} ../example/reference/project.py
:language: python
:caption: reference/project.py
:start-at: def status_and_visibility
:end-before: def spatial_coverage
```

### {py:meth}`~fairdm.core.project.models.Project.spatial_coverage`

- **Signature**: `spatial_coverage(user=None)`
- **Default**: `user` is `None`, a visitor.
- **What it does**: Is the project's version of the dataset's, so what a viewer sees is set out in [Dataset](dataset.md#properties-and-methods) and [Location](location.md#spatial-coverage). It counts only records the viewer may see.
- **Returns**: The `Coverage` that holds the places in the project's public datasets and those the viewer holds a level on. `None` when none is located.

```{literalinclude} ../example/reference/project.py
:language: python
:caption: reference/project.py
:start-at: def spatial_coverage
:end-before: def dataset_count
```

### {py:meth}`~fairdm.core.project.models.Project.get_absolute_url`

- **Signature**: `get_absolute_url()`
- **Returns**: The address of `project:overview` for the project.

## Queryset methods

A project has two managers, and each queryset method below chains with the standard queryset operations.

### {py:class}`Project.objects <fairdm.core.project.managers.ProjectManager>`

- **What it does**: Is the default manager, built on {py:class}`~fairdm.core.managers.ReleasedRecordsManager`, which leaves out what `released()` leaves out.
- **Returns**: Every public project.

### {py:class}`Project.all_objects <fairdm.core.project.managers.ProjectQuerySet>`

- **Returns**: Every project. Call `visible_to()` and the other methods below on it, because no method widens a queryset the default manager has narrowed.

### {py:meth}`~fairdm.core.project.managers.ProjectQuerySet.released`

- **Signature**: `released()`
- **Returns**: The public projects, which anyone may open.

### {py:meth}`~fairdm.core.managers.RecordLevelMixin.visible_to`

- **Signature**: `visible_to(user=None)`
- **Default**: `user` is `None`, a visitor.
- **Returns**: The projects `released()` returns and those the user holds a level on. Every project for a user whom one of `every_record_permissions`, here `("project.view_project",)`, reaches portal-wide.

### `with_contributors()`

- **Signature**: `with_contributors()`
- **Returns**: The projects with their credits and the contributors behind them loaded.

### `with_metadata()`

- **Signature**: `with_metadata()`
- **Returns**: The projects with owner, descriptions, dates, identifiers, credits and keywords loaded.

### `with_list_data()`

- **Signature**: `with_list_data()`
- **Returns**: The projects with what a card draws loaded, and `dataset_count` annotated, which counts the datasets that are not private.

### {py:meth}`~fairdm.core.managers.RecordLevelMixin.with_level`

- **Signature**: `with_level(user, level)`
- **What it does**: Comes from `RecordLevelMixin`, and a level's meaning is defined in [Contribution levels and record access](contribution-levels-and-record-access.md).
- **Returns**: The projects the user holds at least `level` on. None for a visitor.

### {py:meth}`~fairdm.core.managers.RecordLevelMixin.accessible_to`

- **Signature**: `accessible_to(user, level)`
- **What it does**: Comes from `RecordLevelMixin` as well.
- **Returns**: The projects the user may act on at `level`, and every project for a user a portal-wide right reaches.

```{literalinclude} ../example/reference/project.py
:language: python
:caption: reference/project.py
:start-at: def dataset_count
:end-before: def date_types
```

## Rows a project carries

Each kind of row has a model with a `related` foreign key to the project and a `type` that holds a concept address from the project's collection of the vocabulary. A project reaches them as `descriptions`, `dates` and `identifiers`, and each pair of `related` and `type` is unique. `get_type_concepts()` on a row model returns the concepts its collection offers, and `in_order()` on its manager returns the rows in the collection's order.

### {py:class}`~fairdm.core.project.models.ProjectDescription`

- **What it does**: Holds a description, reached as `descriptions`. `clean()` refuses a second row of a type.
- **Accepts**: Text in `value`, at most 20,000 characters, of type `abstract`, `introduction`, `background`, `objectives`, `expected-output`, `conclusions` or `other`.

### {py:class}`~fairdm.core.project.models.ProjectDate`

- **What it does**: Holds a date, reached as `dates`. The `end` date may not precede the `start` date, with the message in `END_BEFORE_START_MESSAGE`. `PROJECT_START` and `PROJECT_END` in `fairdm.core.vocabularies` are the two date addresses.
- **Accepts**: A partial date in `value`, of type `start` or `end`.

### {py:class}`~fairdm.core.project.models.ProjectIdentifier`

- **What it does**: Holds an identifier, reached as `identifiers`. The value is unique across every kind of record.
- **Accepts**: Text in `value`, at most 255 characters, of type `doi`, `grant-number` or `proposal-id`.

The contributor roles of the collection, in the order it lists them, are `creator`, `project-leader`, `project-member`, `project-manager`, `contact-person` and `other`.

```{literalinclude} ../example/reference/project.py
:language: python
:caption: reference/project.py
:start-at: def date_types
:end-before: def delete
```

## Deleting a project

A project that holds a published dataset cannot be deleted, because the dataset cannot be. A project whose datasets are all unpublished, public or private, is deleted, and its datasets go with it.

### {py:class}`~fairdm.core.dataset.models.PublishedDatasetProtect`

- **What it does**: Is raised through the deletion of the project by the dataset's own rule, {py:func}`~fairdm.core.dataset.receivers.prevent_published_dataset_deletion`, as [Dataset](dataset.md#deleting-a-dataset) describes.
- **Raises**: {py:class}`~fairdm.core.dataset.models.PublishedDatasetProtect`, whose `dataset` is the published dataset.

```{literalinclude} ../example/reference/project.py
:language: python
:caption: reference/project.py
:start-at: def delete
```

## Permissions

A project declares only Django's four. Who holds each on a record follows the level a person has on it, which the [permissions guide](../guides/permissions.md) sets out.
