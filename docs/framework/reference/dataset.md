# Dataset

A dataset is the unit a portal cites and distributes, with the samples and measurements beneath it.

A dataset is one of the four [records](../guides/records.md), so it has the fields and methods every record has, and {py:class}`~fairdm.core.dataset.models.Dataset` adds what the entries below give. Its pages are on [Overview plugins](overview-plugins.md), and who may see and change it is on [Contribution levels and record access](contribution-levels-and-record-access.md).

## Fields

A dataset declares these fields beyond the ones every record has. `visibility` and `created_by` come from `VisibleModel`, the abstract model in `fairdm.core.abstract` that a project and a dataset share. It also deletes inside a savepoint, so a caught refusal to delete leaves the transaction usable.

| Field | Type | Default | What it holds | Accepts |
|---|---|---|---|---|
| `uuid` | `ShortUUIDField` | Generated, prefix `d` | The dataset's short identifier, which its addresses use | Not editable |
| `visibility` | `IntegerField`, indexed | `Visibility.PRIVATE` | Whether the dataset's metadata is shown to everyone | A `Visibility` value |
| `published` | `BooleanField`, indexed | `False` | Whether the data beneath the dataset may be shown publicly. It is independent of `visibility`, and the administration interface sets it | `True` or `False` |
| `contributors` | `GenericRelation` to `contributors.Contribution`, query name `dataset` | | The dataset's credits | |
| `created_by` | `ForeignKey` to `contributors.Person`, related name `created_datasets` | `None` | Who created the dataset. Emptied when that person's account is removed | Not editable |
| `project` | `ForeignKey` to `project.Project`, related name `datasets` | `None` | The project the dataset belongs to. Deleting the project deletes the dataset | A project, or nothing |
| `reference` | `OneToOneField` to `literature.Item` | `None` | The data publication for the dataset. Emptied when the item is deleted | A literature item, or nothing |
| `related_literature` | `ManyToManyField` to `literature.Item` through `DatasetLiteratureRelation`, related name `related_datasets` | Empty | Literature related to the dataset | Literature items |
| `license` | `LicenseField` | The licence named by `FAIRDM_DEFAULT_LICENSE` | The licence the data is published under | A licence, or nothing |

The default of `license` is {py:func}`~fairdm.core.dataset.models.get_default_license_pk`. It reads the setting when a dataset is created and falls back to `CC BY 4.0` where the portal sets none. It answers `None` while the portal has not loaded its licences. `tracker` is a `FieldTracker` that adds no column. The model sets `default_related_name = "datasets"`, orders by `-modified` and indexes `modified` as `dataset_modified_idx`. The `name` and `uuid` carry trigram indexes, `dataset_name_trgm_idx` and `dataset_uuid_trgm_idx`, which the list's search reads.

```{literalinclude} ../example/reference/dataset.py
:language: python
:caption: reference/dataset.py
:start-at: def create_dataset
:end-before: def flags
```

## Class attributes

Each attribute names the vocabulary collection or the choices the dataset's rows draw on.

### `CONTRIBUTOR_ROLES`

- **What it does**: Holds the address of the dataset collection of the contributor roles.

### `DATE_TYPES`

- **What it does**: Holds the address of the dataset collection of the date types.

### `DESCRIPTION_TYPES`

- **What it does**: Holds the address of the dataset collection of the description types.

### `IDENTIFIER_TYPES`

- **What it does**: Holds the address of the dataset collection of the identifier types.

### `VISIBILITY_CHOICES`

- **What it does**: Names the choices of `visibility`, which are in `fairdm.utils.choices`. A project has the same name.
- **Returns**: `Visibility`.

## Properties and methods

The dataset answers who may see it and what it holds with these.

### `open_to_everyone`

- **Signature**: Property.
- **What it does**: Tells whether the metadata is open to everyone.
- **Returns**: `True` when the visibility is public. The dataset's project has no bearing.

### `data_is_public`

- **Signature**: Property.
- **What it does**: Tells whether the data beneath the dataset is open to everyone, whatever the project's visibility.
- **Returns**: `True` when the visibility is public and `published` is set.

```{literalinclude} ../example/reference/dataset.py
:language: python
:caption: reference/dataset.py
:start-at: def flags
:end-before: def has_data
```

### `clean`

- **Signature**: `clean()`
- **What it does**: Checks the dataset before it is saved.
- **Raises**: A `ValidationError` for a change of `project` that would leave nobody able to manage the dataset.

### {py:meth}`~fairdm.core.dataset.models.Dataset.get_absolute_url`

- **Signature**: `get_absolute_url()`
- **Returns**: The address of `dataset:overview` for the dataset.

### `has_data`

- **Signature**: Cached property.
- **What it does**: Looks for data in one query.
- **Returns**: `True` when any sample or measurement hangs beneath the dataset.

```{literalinclude} ../example/reference/dataset.py
:language: python
:caption: reference/dataset.py
:start-at: def has_data
:end-before: def spatial_coverage
```

### {py:meth}`~fairdm.core.dataset.models.Dataset.spatial_coverage`

- **Signature**: `spatial_coverage(user=None)`
- **Default**: `user` is `None`, a visitor.
- **What it does**: Counts a sample by its own place and a measurement by its effective place for the viewer, as [Location](location.md#spatial-coverage) sets out.
- **Returns**: The `Coverage` that holds the places of the dataset's records the viewer may see, or `None`.

```{literalinclude} ../example/reference/dataset.py
:language: python
:caption: reference/dataset.py
:start-at: def spatial_coverage
:end-before: def managers
```

## Managers

Two managers decide which datasets a query sees. A dataset's own visibility decides, and its project's visibility has no bearing. `objects` is declared first, so it is the default manager. Following a relation to a private dataset and cascading a deletion use the unfiltered base manager, and `objects` does not narrow them. The reason publication is its own flag is [ADR 0014](../../adr/0014-publication-is-a-separate-flag-from-visibility.md), and why it is a queryset method is [ADR 0018](../../adr/0018-publication-is-a-queryset-method-not-a-default-manager.md).

### {py:class}`Dataset.objects <fairdm.core.dataset.managers.DatasetManager>`

- **What it does**: Is the default manager. It is built on {py:class}`~fairdm.core.managers.ReleasedRecordsManager`, which leaves out what `released()` leaves out.
- **Returns**: Every public dataset, whatever its project.

### {py:class}`Dataset.all_objects <fairdm.core.dataset.managers.DatasetQuerySet>`

- **Returns**: Every dataset.

```{literalinclude} ../example/reference/dataset.py
:language: python
:caption: reference/dataset.py
:start-at: def managers
:end-before: def visible_datasets
```

## Queryset methods

None of the methods widens a queryset that is already narrowed, so call the ones that need private datasets on `all_objects`.

### {py:meth}`~fairdm.core.dataset.managers.DatasetQuerySet.released`

- **Signature**: `released()`
- **Returns**: The public datasets, which anyone may open.

### `visible_to()`

- **Signature**: `visible_to(user=None)`
- **Default**: `user` is `None`, a visitor.
- **Returns**: The datasets `released()` returns and those the user holds `VIEW` on, on the dataset or its project. Every dataset for a user `view_dataset` reaches portal-wide, as `every_record_permissions` names it.

### `published()`

- **Signature**: `published()`
- **Returns**: The datasets whose `published` flag is set.

### `with_related()`

- **Signature**: `with_related()`
- **Returns**: The datasets with project and credits loaded.

### `with_contributors()`

- **Signature**: `with_contributors()`
- **Returns**: The datasets with their credits loaded, which is lighter than `with_related()`.

### `with_list_data()`

- **Signature**: `with_list_data()`
- **Returns**: The datasets with what a card draws loaded, and `sample_count` and `measurement_count` annotated.

### `with_metadata()`

- **Signature**: `with_metadata()`
- **Returns**: The datasets with descriptions, dates, identifiers, credits and keywords loaded.

### {py:meth}`~fairdm.core.managers.RecordLevelMixin.with_level`

- **Signature**: `with_level(user, level)`
- **What it does**: Comes from `RecordLevelMixin`, and a level's meaning is defined in [Contribution levels and record access](contribution-levels-and-record-access.md).
- **Returns**: The datasets the user holds at least `level` on, on the dataset or its project.

### {py:meth}`~fairdm.core.managers.RecordLevelMixin.accessible_to`

- **Signature**: `accessible_to(user, level)`
- **What it does**: Comes from `RecordLevelMixin` as well.
- **Returns**: The datasets the user may act on at `level`, and every dataset for a user a portal-wide right reaches.

```{literalinclude} ../example/reference/dataset.py
:language: python
:caption: reference/dataset.py
:start-at: def visible_datasets
:end-before: def literature_relation
```

## Rows a dataset carries

Each kind of row has a model with a `related` foreign key to the dataset and a `type` that holds a concept address from the dataset's collection of the vocabulary. A dataset reaches them as `descriptions`, `dates` and `identifiers`, and each pair of `related` and `type` is unique. `get_type_concepts()` on a row model returns the concepts its collection offers.

### {py:class}`~fairdm.core.dataset.models.DatasetDescription`

- **What it does**: Holds a description, reached as `descriptions`. `clean()` refuses a second row of a type.
- **Accepts**: Text in `value`, at most 20,000 characters, of type `abstract`, `methods`, `series-information`, `technical-info` or `other`.

### {py:class}`~fairdm.core.dataset.models.DatasetDate`

- **What it does**: Holds a date, reached as `dates`. The `collection-end` date may not precede `collection-start`.
- **Accepts**: A partial date in `value`, of type `available`, `collection-start`, `collection-end`, `submitted`, `published` or `withdrawn`.

### {py:class}`~fairdm.core.dataset.models.DatasetIdentifier`

- **What it does**: Holds an identifier, reached as `identifiers`. The value is unique across every kind of record.
- **Accepts**: Text in `value`, at most 255 characters, of type `doi`.

The contributor roles of the collection, in the order it lists them, are `creator`, `contact-person`, `data-collector`, `data-curator`, `data-manager`, `editor`, `producer`, `related-person`, `researcher`, `project-leader`, `project-manager`, `project-member`, `supervisor`, `work-package-leader`, `rights-holder` and `other`.

### {py:class}`~fairdm.core.dataset.models.DatasetLiteratureRelation`

- **What it does**: Links a dataset to a literature item with a DataCite relation type. The three fields together are unique, and `relationship_type` is indexed.
- **Accepts**: A dataset, a literature item and one of the 34 values of `DATACITE_RELATIONSHIP_TYPES`, a list of `(value, label)` pairs in `fairdm.core.dataset.models` taken from DataCite Metadata Schema 4.4, such as `IsCitedBy`, `Cites` or `IsDocumentedBy`.

| Field | Type | What it holds | Accepts |
|---|---|---|---|
| `dataset` | `ForeignKey` to `Dataset`, related name `literature_relations` | The dataset | A dataset |
| `literature_item` | `ForeignKey` to `literature.Item`, related name `dataset_relations` | The literature item | A literature item |
| `relationship_type` | `CharField`, 50 characters | How the dataset relates to the item | A value of `DATACITE_RELATIONSHIP_TYPES` |

```{literalinclude} ../example/reference/dataset.py
:language: python
:caption: reference/dataset.py
:start-at: def literature_relation
:end-before: def delete
```

## Publishing a dataset

Setting `published` makes the dataset public when it is saved. A published dataset stays public: a change that makes it private is refused. A dataset published before this rule may still be private, and it stays as it is until its visibility changes.

### `makes_published_private()`

- **Signature**: `makes_published_private()`
- **What it does**: Tells whether the unsaved change in hand makes a published dataset private. {py:meth}`~fairdm.core.dataset.models.Dataset.clean` uses it for the details page and the administration interface. The API refuses the same change in `DatasetSerializer.validate_visibility`.
- **Returns**: `True` when the dataset is published and the change being saved sets its visibility to anything but public.

### `published_stays_public_message()`

- **Signature**: `published_stays_public_message()`, a static method.
- **Returns**: The reason given for the refusal: "A published dataset stays public: other people may cite it. Only a granted takedown request can withdraw it."
- **Raises**: Nothing. `clean()` raises a `ValidationError` on `visibility` with this message, and the API answers `400` on `visibility`.

```{literalinclude} ../example/reference/dataset.py
:language: python
:caption: reference/dataset.py
:start-at: def publish
:end-before: def delete
```

## Deleting a dataset

A published dataset cannot be deleted. An unpublished dataset is deleted, public or private. The samples and measurements of a published dataset cannot be deleted either.

### {py:func}`~fairdm.core.dataset.receivers.prevent_published_dataset_deletion`

- **Signature**: A `pre_delete` receiver.
- **What it does**: Stops the deletion of a published dataset. It fires for `dataset.delete()`, for a queryset's `delete()` and for the deletion of the project that holds the dataset, so the delete page, the REST API and the administration interface refuse it alike.
- **Raises**: {py:class}`~fairdm.core.dataset.models.PublishedDatasetProtect`, whose `dataset` is the published dataset and whose `record` is `None`.

### `prevent_published_record_deletion`

- **Signature**: A `pre_delete` receiver, connected for `Sample` and `Measurement`.
- **What it does**: Stops the deletion of a sample or measurement whose dataset is published, however the deletion is reached.
- **Raises**: {py:class}`~fairdm.core.dataset.models.PublishedDatasetProtect`, whose `dataset` is the published dataset and whose `record` is the sample or measurement.

```{literalinclude} ../example/reference/dataset.py
:language: python
:caption: reference/dataset.py
:start-at: def delete
```

## Permissions

A dataset declares `import_data`, beside Django's four. A person holds each one through the level they have on the dataset, as the [permissions guide](../guides/permissions.md) sets out.
