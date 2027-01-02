# Sample

`Sample` is the base every sample type extends, and holds what all samples share.

`Sample` is a polymorphic base. A sample type is a subclass that adds its own fields, and each type has a [table of its own](../guides/sample-types.md#how-types-are-stored). The sections below give its fields, methods, queryset and base configuration.

## Base model

The base is {py:class}`~fairdm.core.sample.models.Sample`, in the module `fairdm.core.sample.models`. The examples on this page use the `SedimentSample` type from the [sample types guide](../guides/sample-types.md).

:::{admonition} The base model can't be saved
:class: warning

Saving a bare `Sample` by any route raises a `ValidationError`, and `full_clean()` on one reports the same error. Every sample is a record of a registered type.
:::

## Fields

A sample has the fields of [every record](../../framework/guides/records.md#what-every-record-has) and these.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `uuid` | `ShortUUIDField` | Generated, prefix `s` | The identifier used in addresses and the API. Not editable, and unique. |
| `dataset` | `ForeignKey` to `dataset.Dataset` | None | The dataset the sample belongs to. Related name `samples`. Deleting the dataset deletes the sample. Required. |
| `local_id` | `CharField`, 255 characters, indexed | `None` | The creator's own identifier for the sample within its dataset, as text. It need not be unique. Optional. |
| `status` | `ConceptField` on the sample status vocabulary | The address of `unknown` | The custody state of the physical specimen, as the address of a [status](#status). |
| `location` | `PointField`, SRID 4326 | `None` | Where the sample was taken, as a point in WGS 84. Optional. |
| `location_elevation` | `FloatField` | `None` | Metres above mean sea level. Negative below it. Needs a location. |
| `location_uncertainty` | `FloatField` | `None` | The distance in metres from the location within which the true place lies, zero or more. Needs a location. |
| `contributors` | `GenericRelation` to `contributors.Contribution` | | The sample's credits. |
| `related` | `ManyToManyField` to `Sample` through `SampleRelation` | Empty | The samples this one is related to. Not symmetrical. Related name `related_from`. Optional. |

Two check constraints keep the location fields consistent: an uncertainty is empty or zero or more, and an elevation or uncertainty needs a location. `location`, `location_elevation` and `location_uncertainty` are the three location fields that [Location fields](../../framework/reference/location.md) documents, and each record keeps its own location, as [ADR 0032](../../adr/0032-a-location-is-a-value-on-each-record.md) records.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# Fields"
:end-before: "# Status"
```

### Names a type cannot reuse

A field on a sample type that has one of these names clashes with an inherited field or a reverse accessor.

- Fields: `id`, `polymorphic_ctype`, `added`, `modified`, `image`, `name`, `keywords`, `tags`, `tagged_items`, `options`, `dataset`, `uuid`, `local_id`, `status`, `location`, `location_elevation`, `location_uncertainty`, `contributors`, `related`.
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

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# Status"
:end-before: "# Class attributes"
```

## Class attributes

Each sample type inherits these from `Sample`.

| Name | Value |
|---|---|
| `CONTRIBUTOR_ROLES` | The address of the sample collection of the contributor roles. |
| `DATE_TYPES` | The address of the sample collection of the date types. |
| `DESCRIPTION_TYPES` | The address of the sample collection of the description types. |
| `IDENTIFIER_TYPES` | The address of the sample collection of the identifier types. |
| `type_of` | `Sample`. A class property that polymorphic queries use. |

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# Class attributes"
:end-before: "# Descriptions, dates and identifiers"
```

## Descriptions, dates and identifiers

`SampleDescription`, `SampleDate` and `SampleIdentifier` link to a sample by `related` and are reached as `descriptions`, `dates` and `identifiers`. A sample has at most one row of each type. `type` is a `ConceptField` limited to the sample collection of its vocabulary, and holds the concept's address. Saving a row with a `type` outside the collection raises a `ValidationError`, even through `objects.create()`. The types, by identifier, in the order their collections list them:

| Rows | Types | `value` |
|---|---|---|
| `SampleDescription` | `sample-collection`, `sample-preparation`, `sample-storage`, `sample-destruction`, `other` | Text of at most 20,000 characters. |
| `SampleDate` | `created`, `destroyed`, `collected`, `returned`, `prepared`, `archival`, `restored` | A {ref}`partial date <model-fields-partial-date-field>`. |
| `SampleIdentifier` | `igsn`, `doi` | Text of at most 255 characters, unique across every kind of record. |

When an identifier is validated, a common display prefix is removed first: `https://doi.org/`, `http://doi.org/`, `https://dx.doi.org/`, `http://dx.doi.org/`, `https://igsn.org/`, `hdl.handle.net/`, `doi:` or `igsn:`. A DOI must then have the form `10.<registrant>/<suffix>`. An IGSN must be a DataCite DOI in that form or a legacy handle beginning `10273/`. The same check applies to every kind of record's DOI and runs in `AbstractIdentifier.clean()`, so a model form, the editing page and `full_clean()` all refuse a wrong form. `fairdm.core.identifiers.validate_identifier()` is the check for code that stores an identifier some other way. A type other than DOI and IGSN is not checked.

The roles a person or organization can hold on a sample, by identifier, are `collection`, `preparation`, `storage`, `destruction` and `restoration`.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# Descriptions, dates and identifiers"
:end-before: "# SampleRelation"
```

:::{admonition} `create()` skips the type check
:class: warning

`full_clean()` refuses a `type` outside the sample collection, but `objects.create()` doesn't call it. Validate a row before saving it, as above, wherever its type comes from outside your code.
:::

## SampleRelation

`SampleRelation` records that one sample came from another. It has no timestamps.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `type` | `CharField`, 255 characters | None | The kind of relationship. `child_of` is the only type. |
| `source` | `ForeignKey` to `Sample` | None | The child sample. Related name `related_samples`. |
| `target` | `ForeignKey` to `Sample` | None | The parent sample. Related name `related_to`. |

The combination of source, target and type is unique. Both `clean()` and `save()` refuse a sample related to itself and a link whose reverse already exists with the same type. The [Records guide](../../framework/guides/records.md#sample-relationships) covers the steps.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleRelation"
:end-before: "# Sample.get_all_relationships()"
```

## Methods

Every sample type inherits these methods. The examples call them on a core and on a slice cut from it, linked by a `child_of` relation.

### {py:meth}`~fairdm.core.sample.models.Sample.get_all_relationships`

- **Signature**: `get_all_relationships()`
- **Returns**: The `SampleRelation` objects in which the sample is the source or the target.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# Sample.get_all_relationships()"
:end-before: "# Sample.get_related_samples()"
```

### {py:meth}`~fairdm.core.sample.models.Sample.get_related_samples`

- **Signature**: `get_related_samples(relationship_type=None)`
- **Default**: `relationship_type` is `None`, which follows relations of every type.
- **Returns**: The samples related to this one in either direction, optionally of one type.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# Sample.get_related_samples()"
:end-before: "# Sample.get_children()"
```

### {py:meth}`~fairdm.core.sample.models.Sample.get_children`

- **Signature**: `get_children()`
- **Returns**: The samples that are children of this one.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# Sample.get_children()"
:end-before: "# Sample.get_parents()"
```

### {py:meth}`~fairdm.core.sample.models.Sample.get_parents`

- **Signature**: `get_parents()`
- **Returns**: The samples that are parents of this one.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# Sample.get_parents()"
:end-before: "# Sample.get_descendants()"
```

### {py:meth}`~fairdm.core.sample.models.Sample.get_descendants`

- **Signature**: `get_descendants(depth=None)`
- **Default**: `depth` is `None`, which means unlimited. `1` means direct children only.
- **Returns**: The descendants, to a depth.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# Sample.get_descendants()"
:end-before: "# Sample.get_ancestors()"
```

### {py:meth}`~fairdm.core.sample.models.Sample.get_ancestors`

- **Signature**: `get_ancestors(depth=None)`
- **Default**: `depth` is `None`, which means unlimited.
- **Returns**: The ancestors, to a depth.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# Sample.get_ancestors()"
:end-before: "# Sample.get_absolute_url()"
```

### {py:meth}`~fairdm.core.sample.models.Sample.get_absolute_url`

- **Signature**: `get_absolute_url()`
- **Returns**: The address of the sample's overview page.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# Sample.get_absolute_url()"
:end-before: "# SampleQuerySet.with_related()"
```

`clean()` also refuses to move a sample to a dataset when that would leave nobody able to manage it.

## Queryset

`Sample.objects` is a {py:class}`~fairdm.core.sample.managers.SampleManager` built on {py:class}`~fairdm.core.managers.ReleasedRecordsManager`. It serves {py:class}`~fairdm.core.sample.managers.SampleQuerySet`, which is polymorphic, and holds only the samples whose own dataset is public and published. `Sample.all_objects` holds every sample, and so does every registered type's own `all_objects`. Reverse relations such as `dataset.samples` follow the default manager, so they hold released samples only. Use `SedimentSample.all_objects.filter(dataset=dataset)` for every row. Every method returns a queryset and chains with the others.

### {py:meth}`~fairdm.core.sample.managers.SampleQuerySet.with_related`

- **Signature**: `with_related()`
- **Returns**: The samples with dataset, project and credits loaded.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.with_related()"
:end-before: "# SampleQuerySet.with_metadata()"
```

### {py:meth}`~fairdm.core.sample.managers.SampleQuerySet.with_metadata`

- **Signature**: `with_metadata()`
- **Returns**: The samples with descriptions, dates and identifiers loaded.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.with_metadata()"
:end-before: "# SampleQuerySet.with_keywords()"
```

### {py:meth}`~fairdm.core.sample.managers.SampleQuerySet.with_keywords`

- **Signature**: `with_keywords()`
- **Returns**: The samples with keywords loaded.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.with_keywords()"
:end-before: "# SampleQuerySet.by_relationship()"
```

### {py:meth}`~fairdm.core.sample.managers.SampleQuerySet.by_relationship`

- **Signature**: `by_relationship(related_to=None, relationship_type=None)`
- **Default**: `related_to` and `relationship_type` are `None`.
- **Returns**: With `related_to`, the children of that sample. Without it, every sample in a matching relation.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.by_relationship()"
:end-before: "# SampleQuerySet.get_descendants()"
```

### {py:meth}`~fairdm.core.sample.managers.SampleQuerySet.get_descendants`

- **Signature**: `get_descendants(sample, max_depth=None)`
- **Default**: `max_depth` is `None`, which means unlimited.
- **Returns**: The descendants of a sample.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.get_descendants()"
:end-before: "# SampleQuerySet.get_ancestors()"
```

### {py:meth}`~fairdm.core.sample.managers.SampleQuerySet.get_ancestors`

- **Signature**: `get_ancestors(sample, max_depth=None)`
- **Default**: `max_depth` is `None`, which means unlimited.
- **Returns**: The ancestors of a sample.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.get_ancestors()"
:end-before: "# SampleQuerySet.inside()"
```

### {py:meth}`~fairdm.location.managers.LocatedQuerySet.inside`

- **Signature**: `inside(area)`
- **Accepts**: A polygon, or a `(west, south, east, north)` box in degrees.
- **Returns**: The samples located in the area.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.inside()"
:end-before: "# SampleQuerySet.within_distance()"
```

### {py:meth}`~fairdm.location.managers.LocatedQuerySet.within_distance`

- **Signature**: `within_distance(point, distance)`
- **Accepts**: A point, and a distance as a `D` measure or a number of metres.
- **Returns**: The samples within the distance of the point, measured on the ground.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.within_distance()"
:end-before: "# SampleQuerySet.nearest()"
```

### {py:meth}`~fairdm.location.managers.LocatedQuerySet.nearest`

- **Signature**: `nearest(point)`
- **Returns**: The samples ordered by distance, each carrying `distance`.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.nearest()"
:end-before: "# SampleQuerySet.published()"
```

`inside`, `within_distance` and `nearest` filter by place, and [Location fields](../../framework/reference/location.md) gives their arguments in full.

### {py:meth}`~fairdm.core.managers.RecordVisibilityMixin.published`

- **Signature**: `published()`
- **Returns**: The samples whose own dataset is published.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.published()"
:end-before: "# SampleQuerySet.released()"
```

### {py:meth}`~fairdm.core.managers.RecordVisibilityMixin.released`

- **Signature**: `released()`
- **Returns**: The samples anyone may see: those whose own dataset is public and published. The dataset's project has no bearing.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.released()"
:end-before: "# SampleQuerySet.with_open_parents()"
```

### {py:meth}`~fairdm.core.managers.RecordVisibilityMixin.with_open_parents`

- **Signature**: `with_open_parents(user)`
- **Accepts**: A user, or `None` for a visitor.
- **Returns**: The samples, each carrying `dataset_open`: whether the user may open the sample's dataset. A listing that names or links a parent reads these marks, so a parent is named only to someone who may see it.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.with_open_parents()"
:end-before: "# SampleQuerySet.visible_to()"
```

### {py:meth}`~fairdm.core.managers.RecordVisibilityMixin.visible_to`

- **Signature**: `visible_to(user)`
- **What it does**: Is called on `all_objects`, because the default manager has already left out what is not released and no method widens a narrowed query.
- **Returns**: The samples the user may see: the released ones, and those the user holds a level on.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.visible_to()"
:end-before: "# SampleQuerySet.with_level()"
```

### {py:meth}`~fairdm.core.managers.RecordLevelMixin.with_level`

- **Signature**: `with_level(user, level)`
- **Accepts**: A user, and a `ContributionLevel`.
- **Returns**: The samples on which the user holds at least the level.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.with_level()"
:end-before: "# SampleQuerySet.accessible_to()"
```

### {py:meth}`~fairdm.core.managers.RecordLevelMixin.accessible_to`

- **Signature**: `accessible_to(user, level)`
- **Accepts**: A user, and a `ContributionLevel`.
- **Returns**: The samples the user may act on at the level.

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.accessible_to()"
:end-before: "# SampleQuerySet.instance_of()"
```

`visible_to()` and the level methods are in [Contribution levels and record access](../../framework/reference/contribution-levels-and-record-access.md).

### `instance_of()`

- **Signature**: `instance_of(*args)`
- **Accepts**: One or more types.
- **Returns**: The samples that are of the given types. It comes from [django-polymorphic](https://django-polymorphic.readthedocs.io/).

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.instance_of()"
:end-before: "# SampleQuerySet.not_instance_of()"
```

### `not_instance_of()`

- **Signature**: `not_instance_of(*args)`
- **Accepts**: One or more types.
- **Returns**: The samples that are not of the given types. It comes from [django-polymorphic](https://django-polymorphic.readthedocs.io/).

```{literalinclude} ../example/reference/sample.py
:language: python
:start-after: "# SampleQuerySet.not_instance_of()"
```

## Meta

| Option | Value |
|---|---|
| `ordering` | `["added"]` |
| `default_related_name` | `samples` |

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
