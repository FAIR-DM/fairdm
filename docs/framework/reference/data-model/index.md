# Data model

Every record in a FairDM portal is a project, a dataset, a sample or a measurement, and all four share the same fields and methods.

## How the models relate

Import the models from their own modules:

```python
from fairdm.core.dataset.models import Dataset
from fairdm.core.project.models import Project
```

`fairdm.core.models` also re-exports `Project`, `Dataset`, `Sample` and `Measurement`.

```{mermaid}
erDiagram
    Organization |o--o{ Project : owns
    Project |o--o{ Dataset : holds
    Dataset ||--o{ Sample : holds
    Dataset ||--o{ Measurement : holds
    Sample ||--o{ Measurement : "is measured by"
    Sample }o--o{ Sample : "SampleRelation"
```

## Fields every record has

`Project`, `Dataset`, `Sample` and `Measurement` all inherit these fields. `BaseModel` in `fairdm.core.abstract` supplies the first group, and `Model` in `fairdm.db.models` supplies `added` and `modified`.

| Field | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `id` | `BigAutoField` | Assigned on save | The database key. | Not editable. |
| `uuid` | `ShortUUIDField` | Generated on save | The identifier used in addresses and the API. A prefix names the kind of record: `p`, `d`, `s` or `m`, followed by 22 characters. | Not editable. Unique. |
| `name` | `CharField` | None | The record's title. | Up to 300 characters. Required. |
| `image` | `ThumbnailerImageField` | `None` | A picture of the record. The stored source is limited to 2400 by 1600 pixels without cropping. | An image file. Optional. |
| `keywords` | `MultiConceptField` | Empty | Controlled keywords for discoverability. | Concepts from any loaded vocabulary. Optional. |
| `tags` | `TaggableManager` through `fairdm.models.TaggedItem` | Empty | Free words. | Any text. Optional. |
| `options` | `JSONField` | `None` | A place for settings of your own. | Any JSON value. Optional. |
| `added` | `DateTimeField` | The time of creation | When the record was added. | Not editable. |
| `modified` | `DateTimeField` | The time of each save | When the record was last saved. | Not editable. |

## Methods every record has

Methods are listed by name only, and their signatures are in the [Python API](../python-api.md).

| Name | Returns |
|---|---|
| `title` | The record's `name`. A property. |
| `icon` | The icon name for the model. A property. |
| `get_absolute_url()` | The address of the record's overview page. |
| `get_api_url()` | The address of the record's API detail endpoint, or `None` when the record's class has no API route. |
| `add_contributor(contributor, with_roles=None)` | The contributor's credit on the record, created or extended with the roles. Refuses a superuser, the visitor account and a role the type does not offer. |
| `is_contributor(user)` | Whether the user has a credit on the record. |
| `get_direct_contributors()` | The people and organizations credited on the record. |
| `get_affiliated_organizations()` | The organizations named as affiliations on the record's credits. |
| `get_all_contributors()` | The credited contributors together with those affiliated organizations. |
| `get_abstract()` | The record's description of type `Abstract`, or `None`. |
| `get_abstract_summary()` | The abstract as plain text of at most 400 characters. |
| `get_meta_description()` | The abstract's full text, or `None`. |
| `get_descriptions` | The record's descriptions as a list. A cached property. |
| `verbose_name()` and `verbose_name_plural()` | The model's names. |
| `get_non_polymorphic_instance()` | The record fetched again as its polymorphic base (`Sample` or `Measurement`), or the record itself when it has none. |

## Choices

| Name | Members |
|---|---|
| `Visibility` in `fairdm.utils.choices` | `PRIVATE` (0), `PUBLIC` (1) |

## The four models

- [Project](project.md) is a body of research that groups datasets.
- [Dataset](dataset.md) is the unit a portal cites and distributes.
- [Sample](../../../portal-developers/reference/sample.md) is the base model that every sample type extends.
- [Measurement](../../../portal-developers/reference/measurement.md) is the base model that every measurement type extends.

```{toctree}
:hidden:

project
dataset
location
```
