# Project

A project is a body of research that groups datasets. A dataset may belong to a project but does not have to.

## Fields

`fairdm.core.project.models.Project` has the fields of [every record](index.md#fields-every-record-has) and these.

| Field | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `uuid` | `ShortUUIDField` | Generated, prefix `p` | See [the fields every record has](index.md#fields-every-record-has). | Not editable. |
| `visibility` | `IntegerField` | `Visibility.PRIVATE` | Whether the project is public or private. | A value of [`Visibility`](index.md#choices). |
| `status` | `IntegerField` | `ProjectStatus.CONCEPT` | The project's stage. | A value of [`ProjectStatus`](#choices). |
| `funding` | `JSONField` | `None` | Funding awards in the shape of DataCite's funding reference. | `None`, or a list of objects. See below. Optional. |
| `owner` | `ForeignKey` to `contributors.Organization` | `None` | The organization that owns the project. Related name `owned_projects`. Deleting an organization that owns a project is refused. | An organization. Optional. |
| `created_by` | `ForeignKey` to `contributors.Person` | `None` | The person who created the project. Related name `created_projects`. Set to empty if that person's account is removed. | Not editable. |
| `contributors` | `GenericRelation` to `contributors.Contribution` | | The project's credits. | |

Each object in `funding` accepts these keys and no others:

| Key | Required | Accepts |
|---|---|---|
| `funderName` | Yes | Text. |
| `funderIdentifier` | No | Text. |
| `funderIdentifierType` | No | `ISNI`, `GRID`, `Crossref Funder ID`, `ROR` or `Other`. |
| `awardNumber` | No | Text. |
| `awardTitle` | No | Text. |
| `awardURI` | No | Text. |

A value that is not a list of such objects fails validation with one of the codes `funding_not_list`, `funding_unknown_key`, `funding_missing_funder_name`, `funding_invalid_type` or `funding_invalid_identifier_type`.

`tracker` is a `FieldTracker` from django-model-utils, which tells which fields a save changed. It adds no column.

## Class attributes

| Name | Value |
|---|---|
| `DEFAULT_ROLES` | `[PROJECT_MEMBER]`, the address of the project member role |
| `CONTRIBUTOR_ROLES` | The address of the project collection of the contributor roles. |
| `DATE_TYPES` | The address of the project collection of the date types. |
| `DESCRIPTION_TYPES` | The address of the project collection of the description types. |
| `STATUS_CHOICES` | `ProjectStatus` |
| `VISIBILITY` | `Visibility` |
| `STATUS_BADGE_VARIANTS` | The theme colour name of each status on a project card. |

## Properties and methods

| Name | Returns |
|---|---|
| `open_to_everyone` | Whether the visibility is public. |
| `is_active` | Whether the status is `IN_PROGRESS`. |
| `status_badge_variant` | The colour name for the status badge. `neutral` when the status has none. |
| `spatial_coverage(user=None)` | The box that holds the locations the viewer may see in the project's datasets, or `None`. |

## Deletion

Deleting a project deletes its datasets. A project that still has a public dataset cannot be deleted. The attempt raises `PublicDatasetsProtect`, which carries the blocking datasets.

## Choices

| Name | Members |
|---|---|
| `ProjectStatus` in `fairdm.core.choices` | `CONCEPT` (0), `PLANNING` (1), `IN_PROGRESS` (2), `COMPLETE` (3), `SEARCHING_FOR_COLLABORATORS` (4) |

## Querysets

The project queryset has these methods.

| Method | Returns |
|---|---|
| `get_visible()` | The public projects. |
| `with_contributors()` | The records with their credits loaded. |
| `with_metadata()` | The records with descriptions, dates, identifiers, credits and keywords loaded. A project also loads its owner. |
| `with_list_data()` | The records with what a list card draws loaded, and a count. A project gets `dataset_count`, which counts public datasets only. |
| `with_level(user, level)` | The records on which the user holds at least a level. |
| `accessible_to(user, level)` | The records the user may act on at a level, which is every record for a user with the matching portal-wide right. |

The two level methods are described in [Contribution levels and record access](../roles-and-permissions/contribution-levels-and-record-access.md).

## Descriptions, dates and identifiers

A project carries typed rows. A row model exists for each kind, such as `ProjectDescription` and `ProjectDate`. Every row model links back to its record by `related` and is reached from the record by `descriptions`, `dates` or `identifiers`.

| Rows | `type` is drawn from | `value` | Rules |
|---|---|---|---|
| Descriptions | The description types | Text of at most 20,000 characters. | One row of each type for each record. |
| Dates | The date types | A partial date: a year, a year and month, or a full date. See [Model fields](../../../portal-developers/reference/model-fields.md). | One row of each type for each record. The end may not be before the start. |
| Identifiers | The identifier types | Text of at most 255 characters. | One row of each type for each record. The value is unique across every kind of record. |

`type` is a `ConceptField` limited to the record's collection of the vocabulary, and holds the concept's address: the vocabulary's address, a slash and the identifier listed below. The start and end types are `start` and `end`. The rule lives in `AbstractDate`, which reads the two types from `START_TYPE` and `END_TYPE` and the wording of the error from `END_BEFORE_START_MESSAGE`. A date model sets those three attributes to opt in. The end is compared with the start at the coarser of their two precisions.

The types a project accepts, by identifier, in the order its collection lists them:

| Descriptions | Dates | Identifiers |
|---|---|---|
| `abstract`, `introduction`, `background`, `objectives`, `expected-output`, `conclusions`, `other` | `start`, `end` | `doi`, `grant-number`, `proposal-id` |

The roles a person or organization can hold on a project come from the contributor roles vocabulary, by identifier: `creator`, `project-leader`, `project-member`, `project-manager`, `contact-person` and `other`.

The vocabularies' addresses are constants in `fairdm.core.vocabularies`, and `get_type_concepts()` on a row model returns the concepts its collection offers. See [Controlled vocabularies](../../../about/standards.md).

## Permissions

A project declares the permissions `add_contributor`, `modify_contributor`, `modify_metadata`, `change_project_metadata` and `change_project_settings` beside Django's four. Who holds them on a record is decided by the level a person has on it, as described in [Record access](../../../users/explanation/record-access.md).

Projects are ordered by `-modified` and indexed on `modified`.
