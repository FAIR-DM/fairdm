# Dataset

A dataset is the unit a portal cites and distributes, with the samples and measurements beneath it.

The entries below give its fields, the two managers that decide which datasets a query sees, its queryset methods and the rows it carries. A dataset is one of the four [records](../guides/records.md). The fields and methods every record has are on the Records guide, and {py:class}`~fairdm.core.dataset.models.Dataset` adds what follows. Its pages are on [Overview plugins](overview-plugins.md), and access is on [Contribution levels and record access](contribution-levels-and-record-access.md).

```pycon
>>> from fairdm.core.dataset.models import Dataset
>>> dataset = Dataset.objects.create(name="Grain size of Lake Brienz", visibility=1)
>>> dataset.uuid.startswith("d"), dataset.published
(True, False)
```

## Fields

| Field | Type | Default | What it does | Accepts |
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

`default` for `license` is {py:func}`~fairdm.core.dataset.models.get_default_license_pk`. It reads the setting when a dataset is created and falls back to `CC BY 4.0` where the portal sets none. It answers `None` while the portal has not loaded its licences. `tracker` is a `FieldTracker` that adds no column. The model sets `default_related_name = "datasets"`, orders by `-modified` and indexes `modified` as `dataset_modified_idx`. The `name` and `uuid` carry trigram indexes, `dataset_name_trgm_idx` and `dataset_uuid_trgm_idx`, which the list's search reads.

## Class attributes

| Name | Value |
|---|---|
| `CONTRIBUTOR_ROLES` | The address of the dataset collection of the contributor roles |
| `DATE_TYPES` | The address of the dataset collection of the date types |
| `DESCRIPTION_TYPES` | The address of the dataset collection of the description types |
| `IDENTIFIER_TYPES` | The address of the dataset collection of the identifier types |
| `VISIBILITY_CHOICES` | `Visibility` |

## Properties and methods

| Name | Signature | Returns |
|---|---|---|
| `open_to_everyone` | property | `True` when the visibility is public and the dataset has no project or a public one |
| `data_is_public` | property | `True` when the visibility is public and `published` is set. A private project above still hides the records from anyone without a level |
| `clean` | `clean()` | Refuses a change of `project` that would leave nobody able to manage the dataset |
| `get_absolute_url` | `get_absolute_url()` | The address of `dataset:overview` for the dataset |
| `has_data` | cached property | `True` when any sample or measurement hangs beneath the dataset, in one query |
| `spatial_coverage` | `spatial_coverage(user=None)` | The `Coverage` that holds the places of the dataset's records the viewer may see, or `None` |

{py:meth}`~fairdm.core.dataset.models.Dataset.spatial_coverage` counts a sample by its own place and a measurement by its effective place for the viewer. [Location](location.md#spatial-coverage) has the rule.

```pycon
>>> dataset.has_data
False
>>> dataset.open_to_everyone, dataset.data_is_public
(True, False)
```

## Managers

| Manager | Returns |
|---|---|
| `Dataset.objects` | Every dataset that is not private. A {py:class}`~fairdm.core.dataset.models.DatasetManager` |
| `Dataset.all_objects` | Every dataset. A {py:class}`~fairdm.core.dataset.models.DatasetQuerySet` manager |

`objects` is declared first, so it is the default manager. Following a relation to a private dataset and cascading a deletion use the unfiltered base manager, and `objects` does not narrow them. The reason publication is its own flag is [ADR 0014](../../adr/0014-publication-is-a-separate-flag-from-visibility.md), and why it is a queryset method is [ADR 0018](../../adr/0018-publication-is-a-queryset-method-not-a-default-manager.md).

```pycon
>>> Dataset.objects.filter(pk=private.pk).exists(), Dataset.all_objects.filter(pk=private.pk).exists()
(False, True)
```

## Queryset methods

None of the methods widens a queryset that is already narrowed, so call the ones that need private datasets on `all_objects`.

| Method | Returns |
|---|---|
| `get_visible()` | The public datasets that no private project hides |
| `outside_private_projects()` | The datasets with no project or a public one |
| `visible_to(user=None)` | The datasets `get_visible()` returns and those the user holds `VIEW` on, on the dataset or its project. Every dataset for a user `view_dataset` reaches portal-wide |
| `published()` | The datasets whose `published` flag is set |
| `with_related()` | The datasets with project and credits loaded |
| `with_contributors()` | The datasets with their credits loaded, which is lighter than `with_related()` |
| `with_list_data()` | The datasets with what a card draws loaded, and `sample_count` and `measurement_count` annotated |
| `with_metadata()` | The datasets with descriptions, dates, identifiers, credits and keywords loaded |
| `with_level(user, level)` | The datasets the user holds at least `level` on, on the dataset or its project |
| `accessible_to(user, level)` | The datasets the user may act on at `level`, and every dataset for a user a portal-wide right reaches |

The last two are {py:class}`~fairdm.core.managers.RecordLevelMixin`'s, and a level's meaning is defined in [Contribution levels and record access](contribution-levels-and-record-access.md).

```pycon
>>> from fairdm.core.dataset.models import Dataset
>>> Dataset.all_objects.visible_to(None).count()
1
```

## Rows a dataset carries

Each kind of row has a model with a `related` foreign key to the dataset and a `type` that holds a concept address from the dataset's collection of the vocabulary. A dataset reaches them as `descriptions`, `dates` and `identifiers`, and each pair of `related` and `type` is unique.

| Model | Related name | `value` | Rule |
|---|---|---|---|
| {py:class}`~fairdm.core.dataset.models.DatasetDescription` | `descriptions` | Text, at most 20,000 characters | `clean()` refuses a second row of a type |
| {py:class}`~fairdm.core.dataset.models.DatasetDate` | `dates` | A partial date | The `collection-end` date may not precede `collection-start` |
| {py:class}`~fairdm.core.dataset.models.DatasetIdentifier` | `identifiers` | Text, at most 255 characters | The value is unique across every kind of record |

| Rows | Types, in the order the collection lists them |
|---|---|
| Descriptions | `abstract`, `methods`, `series-information`, `technical-info`, `other` |
| Dates | `available`, `collection-start`, `collection-end`, `submitted`, `published`, `withdrawn` |
| Identifiers | `doi` |
| Contributor roles | `creator`, `contact-person`, `data-collector`, `data-curator`, `data-manager`, `editor`, `producer`, `related-person`, `researcher`, `project-leader`, `project-manager`, `project-member`, `supervisor`, `work-package-leader`, `rights-holder`, `other` |

`get_type_concepts()` on a row model returns the concepts its collection offers.

## DatasetLiteratureRelation

{py:class}`~fairdm.core.dataset.models.DatasetLiteratureRelation` links a dataset to a literature item with a DataCite relation type.

| Field | Type | What it does | Accepts |
|---|---|---|---|
| `dataset` | `ForeignKey` to `Dataset`, related name `literature_relations` | The dataset | A dataset |
| `literature_item` | `ForeignKey` to `literature.Item`, related name `dataset_relations` | The literature item | A literature item |
| `relationship_type` | `CharField`, 50 characters | How the dataset relates to the item | One of the 34 values of `DATACITE_RELATIONSHIP_TYPES`, such as `IsCitedBy`, `Cites` or `IsDocumentedBy` |

The three fields together are unique, and `relationship_type` is indexed. `DATACITE_RELATIONSHIP_TYPES` is a list of `(value, label)` pairs in `fairdm.core.dataset.models`, taken from DataCite Metadata Schema 4.4.

```pycon
>>> from fairdm.core.dataset.models import DatasetLiteratureRelation
>>> relation = DatasetLiteratureRelation(
...     dataset=dataset, literature_item=item, relationship_type="IsDocumentedBy"
... )
>>> relation.get_relationship_type_display()
'Is Documented By'
```

## Deleting a dataset

A published dataset cannot be deleted. A `pre_delete` receiver, {py:func}`~fairdm.core.dataset.models.prevent_published_dataset_deletion`, raises {py:class}`~fairdm.core.dataset.models.PublishedDatasetProtect`, whose `dataset` is the published dataset. It fires for `dataset.delete()`, for a queryset's `delete()` and for the deletion of the project that holds the dataset, so the delete page, the REST API and the administration interface refuse it alike. An unpublished dataset is deleted, public or private.

```pycon
>>> from fairdm.core.dataset.models import PublishedDatasetProtect
>>> try:
...     dataset.delete()
... except PublishedDatasetProtect as error:
...     print(error)
A published dataset cannot be deleted: other people may cite it.
```

## Permissions

A dataset declares `add_contributor`, `modify_contributor` and `modify_metadata`, from `CORE_PERMISSIONS` in `fairdm.core.utils`, and adds `import_data`, `can_publish`, `change_dataset_metadata` and `change_dataset_settings`, beside Django's four. A person holds each one through the level they have on the dataset, as the [permissions guide](../guides/permissions.md) sets out.
