# Project

A project groups the datasets of one body of research and carries its funding, status and owner.

The entries below give a project's fields, the rows it carries, its queryset methods and the one deletion rule it enforces. A project is one of the four [records](../guides/records.md). The fields every record has (`image`, `name`, `keywords`, `tags`, `options`, `added` and `modified`) and the methods every record has are on the Records guide, and {py:class}`~fairdm.core.project.models.Project` adds what follows. The `project` namespace and its pages are on [Plugins](plugins.md) and [Overview plugins](overview-plugins.md), and access is on [Contribution levels and record access](contribution-levels-and-record-access.md).

```pycon
>>> from fairdm.core.project.models import Project
>>> from fairdm.utils.choices import Visibility
>>> project = Project.objects.create(name="Alpine lake sediments")
>>> project.visibility == Visibility.PRIVATE, project.uuid.startswith("p")
(True, True)
```

## Fields

| Field | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `uuid` | `ShortUUIDField` | Generated, prefix `p` | The project's short identifier, which its addresses use | Not editable |
| `visibility` | `IntegerField` | `Visibility.PRIVATE` | Whether the project is shown to everyone | A `Visibility` value |
| `funding` | `JSONField` | `None` | Funding awards in the shape of DataCite's funding reference | `None`, or a list of funding objects |
| `status` | `IntegerField` | `ProjectStatus.CONCEPT` | The project's stage | A `ProjectStatus` value |
| `contributors` | `GenericRelation` to `contributors.Contribution` | | The project's credits | |
| `created_by` | `ForeignKey` to `contributors.Person`, related name `created_projects` | `None` | Who created the project. Emptied when that person's account is removed | Not editable |
| `owner` | `ForeignKey` to `contributors.Organization`, related name `owned_projects` | `None` | The organization that owns the project. Deleting an organization that owns a project is refused | An organization, or nothing |

`tracker` is a `FieldTracker` that tells which fields a save changed, and adds no column. The model sets `default_related_name = "projects"`, orders by `-modified`, and indexes `modified` as `project_modified_idx`, `visibility` as `project_visibility_idx` and `status` as `project_status_idx`. The `name` and `uuid` carry trigram indexes, `project_name_trgm_idx` and `project_uuid_trgm_idx`, which the list's search reads.

### The funding value

`funding` is checked by {py:func}`~fairdm.core.project.validators.validate_funding`. It takes a list of objects, each with these keys and no others:

| Key | Required | Accepts |
|---|---|---|
| `funderName` | Yes | A non-empty string |
| `funderIdentifier` | No | A string |
| `funderIdentifierType` | No | One of `FUNDER_IDENTIFIER_TYPES`: `ISNI`, `GRID`, `Crossref Funder ID`, `ROR` or `Other` |
| `awardNumber` | No | A string |
| `awardTitle` | No | A string |
| `awardURI` | No | A string |

`FUNDING_REFERENCE_KEYS` in `fairdm.core.project.validators` holds the six keys. A value that fails raises a `ValidationError` with one of these codes:

| Code | Raised when |
|---|---|
| `funding_not_list` | The value, or a member of it, is not a list of objects |
| `funding_unknown_key` | A member has a key outside the six |
| `funding_missing_funder_name` | A member has no `funderName`, or an empty one |
| `funding_invalid_type` | Any other key holds something that is not a string |
| `funding_invalid_identifier_type` | `funderIdentifierType` names a scheme outside the five |

```pycon
>>> from django.core.exceptions import ValidationError
>>> from fairdm.core.project.validators import validate_funding
>>> validate_funding([{"funderName": "Swiss National Science Foundation"}])
>>> try:
...     validate_funding([{"funderName": "SNSF", "grant": "1"}])
... except ValidationError as error:
...     error.code
'funding_unknown_key'
```

## Class attributes

| Name | Value |
|---|---|
| `CONTRIBUTOR_ROLES` | The address of the project collection of the contributor roles |
| `DATE_TYPES` | The address of the project collection of the date types |
| `DESCRIPTION_TYPES` | The address of the project collection of the description types |
| `STATUS_CHOICES` | `ProjectStatus` |
| `VISIBILITY` | `Visibility` |
| `STATUS_BADGE_VARIANTS` | The theme colour of each status on a project card |

`ProjectStatus` is in `fairdm.core.choices`, and `Visibility` is in `fairdm.utils.choices`.

| `ProjectStatus` member | Value | Badge colour |
|---|---|---|
| `CONCEPT` | 0 | `neutral` |
| `PLANNING` | 1 | `info` |
| `IN_PROGRESS` | 2 | `success` |
| `COMPLETE` | 3 | `neutral` |
| `SEARCHING_FOR_COLLABORATORS` | 4 | `accent` |

## Properties and methods

| Name | Signature | Returns |
|---|---|---|
| `open_to_everyone` | property | `True` when the visibility is public |
| `is_active` | property | `True` when the status is `IN_PROGRESS` |
| `status_badge_variant` | property | The colour of the status in `STATUS_BADGE_VARIANTS`, or `neutral` when it has none |
| `spatial_coverage` | `spatial_coverage(user=None)` | The `Coverage` that holds the places in the project's public datasets and those the viewer holds a level on, counting only records the viewer may see. `None` when none is located |
| `get_absolute_url` | `get_absolute_url()` | The address of `project:overview` for the project |

{py:meth}`~fairdm.core.project.models.Project.spatial_coverage` is the project's version of the dataset's. What a viewer sees is set out in [Dataset](dataset.md#properties-and-methods) and [Location](location.md#spatial-coverage).

## Queryset methods

`Project.objects` is a {py:class}`~fairdm.core.project.models.ProjectQuerySet` manager and hides nothing, so it returns private projects too.

| Method | Returns |
|---|---|
| `get_visible()` | The public projects |
| `with_contributors()` | The projects with their credits and the contributors behind them loaded |
| `with_metadata()` | The projects with owner, descriptions, dates, identifiers, credits and keywords loaded |
| `with_list_data()` | The projects with what a card draws loaded, and `dataset_count` annotated, which counts datasets that are not private |
| `with_level(user, level)` | The projects the user holds at least `level` on. None for a visitor |
| `accessible_to(user, level)` | The projects the user may act on at `level`, and every project for a user a portal-wide right reaches |

The last two come from {py:class}`~fairdm.core.managers.RecordLevelMixin` and a level's meaning is defined in [Contribution levels and record access](contribution-levels-and-record-access.md).

```pycon
>>> from fairdm.core.project.models import Project
>>> card = Project.objects.with_list_data().get(pk=project.pk)
>>> card.dataset_count  # one public dataset and one private one
1
```

## Rows a project carries

Each kind of row has a model with a `related` foreign key to the project and a `type` that holds a concept address from the project's collection of the vocabulary. A project reaches them as `descriptions`, `dates` and `identifiers`, and each pair of `related` and `type` is unique.

| Model | Related name | `value` | Rule |
|---|---|---|---|
| {py:class}`~fairdm.core.project.models.ProjectDescription` | `descriptions` | Text, at most 20,000 characters | `clean()` refuses a second row of a type |
| {py:class}`~fairdm.core.project.models.ProjectDate` | `dates` | A partial date | The `end` date may not precede the `start` date, with the message in `END_BEFORE_START_MESSAGE` |
| {py:class}`~fairdm.core.project.models.ProjectIdentifier` | `identifiers` | Text, at most 255 characters | The value is unique across every kind of record |

The types a project accepts, in the order its collection lists them:

| Rows | Types |
|---|---|
| Descriptions | `abstract`, `introduction`, `background`, `objectives`, `expected-output`, `conclusions`, `other` |
| Dates | `start`, `end` |
| Identifiers | `doi`, `grant-number`, `proposal-id` |
| Contributor roles | `creator`, `project-leader`, `project-member`, `project-manager`, `contact-person`, `other` |

`get_type_concepts()` on a row model returns the concepts its collection offers, and `in_order()` on its manager returns the rows in the collection's order. `PROJECT_START` and `PROJECT_END` in `fairdm.core.vocabularies` are the two date addresses.

```pycon
>>> from fairdm.core.project.models import ProjectDate
>>> [concept.uri.rsplit("/", 1)[-1] for concept in ProjectDate.get_type_concepts()]
['start', 'end']
```

## Deleting a project

A project that still has a public dataset cannot be deleted. A `pre_delete` receiver, {py:func}`~fairdm.core.project.models.prevent_project_deletion_with_datasets`, raises {py:class}`~fairdm.core.project.models.PublicDatasetsProtect`, whose `datasets` holds the blocking queryset. A project with only private datasets is deleted, and its datasets go with it.

```pycon
>>> from fairdm.core.project.models import PublicDatasetsProtect
>>> try:
...     project.delete()
... except PublicDatasetsProtect as error:
...     print(error)
Cannot delete project: 1 public dataset must be made private or deleted first.
```

## Permissions

A project declares `add_contributor`, `modify_contributor` and `modify_metadata`, from `CORE_PERMISSIONS` in `fairdm.core.utils`, and adds `change_project_metadata` and `change_project_settings`, beside Django's four. Who holds each on a record follows the level a person has on it, which the [permissions guide](../guides/permissions.md) sets out.
