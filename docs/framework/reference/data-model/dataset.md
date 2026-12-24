# Dataset

A dataset is the unit a portal cites and distributes. Samples and measurements hang beneath it.

## Fields

`fairdm.core.dataset.models.Dataset` has the fields of [every record](index.md#fields-every-record-has) and these.

| Field | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `uuid` | `ShortUUIDField` | Generated, prefix `d` | See [the fields every record has](index.md#fields-every-record-has). | Not editable. |
| `visibility` | `IntegerField`, indexed | `Visibility.PRIVATE` | Whether the dataset's metadata is shown to everyone. | A value of [`Visibility`](index.md#choices). |
| `published` | `BooleanField`, indexed | `False` | Whether the data beneath the dataset may be shown publicly. It is independent of `visibility`, which governs metadata only. | `True` or `False`. Set in the administration interface. |
| `project` | `ForeignKey` to `project.Project` | `None` | The project the dataset belongs to. Related name `datasets`. Deleting the project deletes the dataset. | A project. Optional. |
| `reference` | `OneToOneField` to `literature.Item` | `None` | The data publication for the dataset. | A literature item. Optional. |
| `related_literature` | `ManyToManyField` to `literature.Item` through `DatasetLiteratureRelation` | Empty | Literature related to the dataset. | Literature items. Optional. |
| `license` | `LicenseField` | The licence named by `FAIRDM_DEFAULT_LICENSE` | The licence the dataset's data is published under. | A licence. Optional. |
| `created_by` | `ForeignKey` to `contributors.Person` | `None` | The person who created the dataset. Related name `created_datasets`. | Not editable. |
| `contributors` | `GenericRelation` to `contributors.Contribution` | | The dataset's credits. | |

`FAIRDM_DEFAULT_LICENSE` is described on [Settings](../../../portal-developers/reference/settings.md). The default is read when a dataset is created. If the portal has not loaded its licences yet, the default is empty.

`tracker` is a `FieldTracker` from django-model-utils, which tells which fields a save changed. It adds no column.

## Class attributes

| Name | Value |
|---|---|
| `DEFAULT_ROLES` | `[PROJECT_MEMBER]`, the address of the project member role |
| `CONTRIBUTOR_ROLES` | The address of the dataset collection of the contributor roles. |
| `DATE_TYPES` | The address of the dataset collection of the date types. |
| `DESCRIPTION_TYPES` | The address of the dataset collection of the description types. |
| `IDENTIFIER_TYPES` | The address of the dataset collection of the identifier types. |
| `VISIBILITY_CHOICES` | `Visibility` |

## Properties and methods

| Name | Returns |
|---|---|
| `open_to_everyone` | Whether the visibility is public and no private project holds the dataset. |
| `data_is_public` | Whether the visibility is public and the dataset is published. A private project above still hides its records. |
| `has_data` | Whether any sample or measurement hangs beneath the dataset. A cached property. |
| `spatial_coverage(user=None)` | The box that holds the locations the viewer may see in the dataset's samples and measurements, or `None`. |

`clean()` refuses to move a dataset to a project when that would leave nobody able to manage it.

## Managers

| Manager | Returns |
|---|---|
| `Dataset.objects` | Every dataset that is not private. |
| `Dataset.all_objects` | Every dataset. |

Use `all_objects` whenever you need private datasets. Following a relation to a dataset and cascading a deletion are not narrowed by `objects`. The reasoning for the separate publication flag is in [ADR 0014](../../../adr/0014-publication-is-a-separate-flag-from-visibility.md).

## DatasetLiteratureRelation

`DatasetLiteratureRelation` links a dataset to a literature item with a DataCite relation type.

| Field | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `dataset` | `ForeignKey` to `Dataset` | None | The dataset. Related name `literature_relations`. | A dataset. |
| `literature_item` | `ForeignKey` to `literature.Item` | None | The literature item. Related name `dataset_relations`. | A literature item. |
| `relationship_type` | `CharField`, 50 characters | None | How the dataset relates to the item. | One of the 34 relation types of DataCite Metadata Schema 4.4, such as `IsCitedBy`, `Cites` or `IsDocumentedBy`. |

The combination of dataset, item and type is unique.

## Querysets

The dataset queryset has these methods.

| Method | Returns |
|---|---|
| `get_visible()` | The public datasets that are not inside a private project. |
| `visible_to(user)` | The datasets `get_visible()` returns and those the user holds `VIEW` on, on the dataset or its project. Every dataset for a user with `view_dataset` across the portal. Call it on `all_objects`. |
| `published()` | The datasets whose `published` flag is set. Call it on `all_objects`. |
| `outside_private_projects()` | The datasets with no project or a public one. |
| `with_contributors()` | The records with their credits loaded. |
| `with_metadata()` | The records with descriptions, dates, identifiers, credits and keywords loaded. |
| `with_related()` | The records with project and credits loaded. |
| `with_list_data()` | The records with what a list card draws loaded, and a count. A dataset gets `sample_count` and `measurement_count`. |
| `with_level(user, level)` | The records on which the user holds at least a level. |
| `accessible_to(user, level)` | The records the user may act on at a level, which is every record for a user with the matching portal-wide right. |

The two level methods are described in [Contribution levels and record access](../roles-and-permissions/contribution-levels-and-record-access.md).

## Descriptions, dates and identifiers

A dataset carries typed rows. A row model exists for each kind, such as `DatasetDescription` and `DatasetDate`. Every row model links back to its record by `related` and is reached from the record by `descriptions`, `dates` or `identifiers`.

| Rows | `type` is drawn from | `value` | Rules |
|---|---|---|---|
| Descriptions | The description types | Text of at most 20,000 characters. | One row of each type for each record. |
| Dates | The date types | A partial date: a year, a year and month, or a full date. See [Model fields](../../../portal-developers/reference/model-fields.md). | One row of each type for each record. The end may not be before the start. |
| Identifiers | The identifier types | Text of at most 255 characters. | One row of each type for each record. The value is unique across every kind of record. |

`type` is a `ConceptField` limited to the record's collection of the vocabulary, and holds the concept's address: the vocabulary's address, a slash and the identifier listed below. The start and end types are `collection-start` and `collection-end`. The rule lives in `AbstractDate`, which reads the two types from `START_TYPE` and `END_TYPE` and the wording of the error from `END_BEFORE_START_MESSAGE`. A date model sets those three attributes to opt in. The end is compared with the start at the coarser of their two precisions.

The types a dataset accepts, by identifier, in the order its collection lists them:

| Descriptions | Dates | Identifiers |
|---|---|---|
| `abstract`, `methods`, `series-information`, `technical-info`, `other` | `available`, `collection-start`, `collection-end`, `submitted`, `published`, `withdrawn` | `doi` |

The roles a person or organization can hold on a dataset come from the contributor roles vocabulary, by identifier: `creator`, `contact-person`, `data-collector`, `data-curator`, `data-manager`, `editor`, `producer`, `related-person`, `researcher`, `project-leader`, `project-manager`, `project-member`, `supervisor`, `work-package-leader`, `rights-holder` and `other`.

The vocabularies' addresses are constants in `fairdm.core.vocabularies`, and `get_type_concepts()` on a row model returns the concepts its collection offers. See [Controlled vocabularies](../../../about/standards.md).

## Permissions

A dataset declares the permissions `add_contributor`, `modify_contributor`, `modify_metadata`, `import_data`, `can_publish`, `change_dataset_metadata` and `change_dataset_settings` beside Django's four. Who holds them on a record is decided by the level a person has on it, as described in [Record access](../../../users/explanation/record-access.md).

Datasets are ordered by `-modified` and indexed on `modified`.
