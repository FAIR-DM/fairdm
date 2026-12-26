# Sample

`Sample` is the base every sample type extends, and holds what all samples share.

`Sample` is a polymorphic base. A sample type is a subclass that adds its own fields, and each type has a [table of its own](../guides/sample-types.md#how-types-are-stored). The sections below give its fields, methods, queryset and base configuration.

## Base model

```python
from fairdm.core.sample.models import Sample
```

Every attribute and method is also in the {py:class}`generated API reference <fairdm.core.sample.models.Sample>`. The examples on this page use the `SedimentSample` type from the [sample types guide](../guides/sample-types.md).

:::{admonition} The base model can't be saved
:class: warning

Saving a bare `Sample` by any route raises a `ValidationError`, and `full_clean()` on one reports the same error. Every sample is a record of a registered type.
:::

## Fields

A sample has the fields of [every record](../../framework/guides/records.md#what-every-record-has) and these.

| Field | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `uuid` | `ShortUUIDField` | Generated, prefix `s` | The identifier used in addresses and the API. | Not editable. Unique. |
| `dataset` | `ForeignKey` to `dataset.Dataset` | None | The dataset the sample first appeared in. Related name `samples`. Deleting the dataset deletes the sample. | A dataset. Required. |
| `local_id` | `CharField`, 255 characters | `None` | The creator's own identifier for the sample within its dataset. It need not be unique. | Text. Optional. |
| `status` | `ConceptField` on the sample status vocabulary | The address of `unknown` | The custody state of the physical specimen. | The address of a [status](#status). |
| `location` | `PointField`, SRID 4326 | `None` | Where the sample was taken, as a point in WGS 84. | A point. Optional. |
| `location_elevation` | `FloatField` | `None` | Metres above mean sea level. Negative below it. | A number. Needs a location. |
| `location_uncertainty` | `FloatField` | `None` | The distance in metres from the location within which the true place lies. | A number of zero or more. Needs a location. |
| `contributors` | `GenericRelation` to `contributors.Contribution` | | The sample's credits. | |
| `related` | `ManyToManyField` to `Sample` through `SampleRelation` | Empty | The samples this one is related to. Not symmetrical. Related name `related_from`. | Samples. Optional. |

Two check constraints keep the location fields consistent: an uncertainty is empty or zero or more, and an elevation or uncertainty needs a location. `location`, `location_elevation` and `location_uncertainty` are the three location fields that [Location fields](../../framework/reference/location.md) documents, and each record keeps its own location, as [ADR 0032](../../adr/0032-a-location-is-a-value-on-each-record.md) records.

```python
from django.contrib.gis.geos import Point

from sediments.models import SedimentSample

sample = SedimentSample.objects.create(
    name="C-14, 0.30 m",
    dataset=dataset,
    local_id="C-14/030",
    core_number="C-14",
    depth=0.3,
    location=Point(8.4115, 49.0094, srid=4326),
)
sample.uuid  # a short identifier beginning with "s"
dataset.samples.all()  # every sample of the dataset, each as its own type
```

### Names a type cannot reuse

A field on a sample type that has one of these names clashes with an inherited field or a reverse accessor.

- Fields: `id`, `polymorphic_ctype`, `added`, `modified`, `image`, `name`, `keywords`, `tags`, `options`, `dataset`, `uuid`, `local_id`, `status`, `location`, `location_elevation`, `location_uncertainty`, `contributors`, `related`.
- Reverse accessors: `descriptions`, `dates`, `identifiers`, `measurements`, `related_samples`, `related_to`, `related_from`.

Django refuses the model when the portal starts:

```text
django.core.exceptions.FieldError: Local field 'name' in class 'SedimentSample' clashes with field
of the same name from base class 'Sample'.
```

## Status

`Sample.status` holds the address of one of the concepts of the sample status vocabulary, `https://w3id.org/fairdm/vocabularies/sample-status`, which `fairdm.core.vocabularies` names `SAMPLE_STATUS`. A concept's address is the vocabulary's address, a slash and the identifier below. A sample can move from any status to any other, including out of `destroyed`.

| Identifier | Label | Meaning |
|---|---|---|
| `available` | Available | Accessible and not checked out, in storage or destroyed. |
| `in-use` | In Use | Checked out or in active use. |
| `stored` | Stored | In long-term storage. |
| `destroyed` | Destroyed | Consumed, destroyed or otherwise no longer physically available. |
| `unknown` | Unknown | The custody state is not known. |

```python
from fairdm.core.vocabularies import SAMPLE_STATUS

sample.status_id = f"{SAMPLE_STATUS}/stored"
sample.save()
sample.get_status_label()  # "Stored"
```

## Class attributes

| Name | Value |
|---|---|
| `CONTRIBUTOR_ROLES` | The address of the sample collection of the contributor roles. |
| `DATE_TYPES` | The address of the sample collection of the date types. |
| `DESCRIPTION_TYPES` | The address of the sample collection of the description types. |
| `type_of` | `Sample`. A class property that polymorphic queries use. |

```python
from sediments.models import SedimentSample

SedimentSample.DESCRIPTION_TYPES  # "https://w3id.org/fairdm/vocabularies/description-types/sample"
```

## Descriptions, dates and identifiers

`SampleDescription`, `SampleDate` and `SampleIdentifier` link to a sample by `related` and are reached as `descriptions`, `dates` and `identifiers`. A sample has at most one row of each type. `type` is a `ConceptField` limited to the sample collection of its vocabulary, and holds the concept's address. `full_clean()` refuses a `type` outside the collection, but a plain `objects.create()` does not call it. The types, by identifier, in the order their collections list them:

| Rows | Types | `value` |
|---|---|---|
| `SampleDescription` | `sample-collection`, `sample-preparation`, `sample-storage`, `sample-destruction`, `other` | Text of at most 20,000 characters. |
| `SampleDate` | `created`, `destroyed`, `collected`, `returned`, `prepared`, `archival`, `restored` | A [partial date](model-fields.md#partialdatefield). |
| `SampleIdentifier` | `igsn`, `doi` | Text of at most 255 characters, unique across every kind of record. |

When an identifier is validated, a common display prefix is removed first: `https://doi.org/`, `http://doi.org/`, `https://igsn.org/`, `hdl.handle.net/`, `doi:` or `igsn:`. A DOI must then have the form `10.<registrant>/<suffix>`. An IGSN must be a DataCite DOI in that form or a legacy handle beginning `10273/`. The same check applies to every kind of record's DOI and runs in `AbstractIdentifier.clean()`, so a model form, the editing page and `full_clean()` all refuse a wrong form. `fairdm.core.identifiers.validate_identifier()` is the check for code that stores an identifier some other way. A type other than DOI and IGSN is not checked.

The roles a person or organization can hold on a sample, by identifier, are `collection`, `preparation`, `storage`, `destruction` and `restoration`.

```python
from fairdm.core.sample.models import SampleDescription
from fairdm.core.vocabularies import DESCRIPTION_TYPES

description = SampleDescription(
    related=sample,
    type_id=f"{DESCRIPTION_TYPES}/sample-collection",
    value="Cut from the core with a wire saw.",
)
description.full_clean()
description.save()
sample.descriptions.count()  # 1
```

:::{admonition} `create()` skips the type check
:class: warning

`full_clean()` refuses a `type` outside the sample collection, but `objects.create()` doesn't call it. Validate a row before saving it, as above, wherever its type comes from outside your code.
:::

## SampleRelation

`SampleRelation` records that one sample came from another. It has no timestamps.

| Field | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `type` | `CharField`, 255 characters | None | The kind of relationship. | `child_of`. It is the only type. |
| `source` | `ForeignKey` to `Sample` | None | The child. Related name `related_samples`. | A sample. |
| `target` | `ForeignKey` to `Sample` | None | The parent. Related name `related_to`. | A sample. |

The combination of source, target and type is unique. Both `clean()` and `save()` refuse a sample related to itself and a link whose reverse already exists with the same type. The [Records guide](../../framework/guides/records.md#sample-relationships) covers the steps.

```python
from fairdm.core.sample.models import SampleRelation

SampleRelation.objects.create(source=slice_, target=core, type="child_of")
```

## Methods

| Name | Returns |
|---|---|
| `get_all_relationships()` | The `SampleRelation` objects in which the sample is the source or the target. |
| `get_related_samples(relationship_type=None)` | The samples related to this one in either direction, optionally of one type. |
| `get_children()` | The samples that are children of this one. |
| `get_parents()` | The samples that are parents of this one. |
| `get_descendants(depth=None)` | The descendants, to a depth. `None` means unlimited and `1` means direct children only. |
| `get_ancestors(depth=None)` | The ancestors, to a depth. |
| `get_absolute_url()` | The address of the sample's overview page. |

```python
core.get_children()  # the slices cut from the core
core.get_descendants(depth=1)  # the same, as direct children only
slice_.get_ancestors()  # the core, and any sample it came from
```

`clean()` also refuses to move a sample to a dataset when that would leave nobody able to manage it.

## Queryset

`Sample.objects` serves `SampleQuerySet`, which is polymorphic. Every method returns a queryset and chains with the others.

| Method | Returns |
|---|---|
| `with_related()` | The samples with dataset, project and credits loaded. |
| `with_metadata()` | The samples with descriptions, dates and identifiers loaded. |
| `with_keywords()` | The samples with keywords loaded. |
| `by_relationship(related_to=None, relationship_type=None)` | With `related_to`, the children of that sample. Without it, every sample in a matching relation. |
| `get_descendants(sample, max_depth=None)` | The descendants of a sample. |
| `get_ancestors(sample, max_depth=None)` | The ancestors of a sample. |
| `inside(area)` | The samples located in a polygon or a `(west, south, east, north)` box. |
| `within_distance(point, distance)` | The samples within a distance of a point, measured on the ground. |
| `nearest(point)` | The samples ordered by distance, each carrying `distance`. |
| `published()` | The samples whose own dataset is published. |
| `outside_private_projects()` | The samples whose own dataset has no project or a public one. |
| `visible_to(user)` | The samples the user may see. |
| `with_level(user, level)` | The samples on which the user holds at least a level. |
| `accessible_to(user, level)` | The samples the user may act on at a level. |
| `instance_of(*types)` and `not_instance_of(*types)` | Samples that are, or are not, of the given types. These come from [django-polymorphic](https://django-polymorphic.readthedocs.io/). |

```python
from fairdm.core.sample.models import Sample
from sediments.models import SedimentSample

Sample.objects.instance_of(SedimentSample).visible_to(request.user).with_related()
SedimentSample.objects.published().outside_private_projects()
```

`inside`, `within_distance` and `nearest` filter by place, and [Location fields](../../framework/reference/location.md) gives their arguments. `visible_to()` and the level methods are in [Contribution levels and record access](../../framework/reference/contribution-levels-and-record-access.md).

## Meta

| Option | Value |
|---|---|
| `ordering` | `["added"]` |
| `default_related_name` | `samples` |
| `permissions` | `add_contributor`, `modify_contributor`, `modify_metadata`, `import_data` |

## Base configuration

`BaseSampleConfiguration` in `fairdm.core.sample.config` is the registry configuration to extend for a sample type. It sets only `fields`.

| Attribute | Value |
|---|---|
| `fields` | `name`, `dataset`, `local_id`, `status`, `location`, `image` |

It sets no per-component field list, so a subclass that sets `fields` changes every component at once. Every other option is one of those in the [model configuration reference](model-configuration.md).

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
```
