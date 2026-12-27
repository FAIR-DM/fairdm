# Measurement

`Measurement` is the base every measurement type extends, and holds what all measurements share.

`Measurement` is a polymorphic base. A measurement type is a subclass that adds its own fields, and each type has a [table of its own](../guides/sample-types.md#how-types-are-stored). The sections below give its fields, methods, queryset and base configuration.

## Base model

The base is {py:class}`~fairdm.core.measurement.models.Measurement`, in the module `fairdm.core.measurement.models`. The examples on this page use the `GrainSizeMeasurement` type from the [measurement types guide](../guides/measurement-types.md).

:::{admonition} The base model can't be saved
:class: warning

Validating a bare `Measurement` raises a `ValidationError`, and `MeasurementForm` refuses to create one. Every measurement is a record of a registered type.
:::

## Fields

A measurement has the fields of [every record](../../framework/guides/records.md#what-every-record-has) and these.

| Field | Type | Default | What it holds |
|---|---|---|---|
| `uuid` | `ShortUUIDField` | Generated, prefix `m` | The identifier used in addresses and the API. Not editable, and unique. |
| `dataset` | `ForeignKey` to `dataset.Dataset` | None | The dataset the measurement belongs to. It may differ from the sample's dataset. Related name `measurements`. Deleting the dataset deletes the measurement. Required. |
| `sample` | `ForeignKey` to `sample.Sample` | None | The sample the measurement was made on, of any type. Deleting a sample that still has measurements is refused, unless they are deleted in the same operation. Required. |
| `local_id` | `CharField`, 255 characters, indexed | `None` | The creator's own identifier for the measurement within its dataset, as text. Optional. |
| `location` | `PointField`, SRID 4326 | `None` | Where the measurement was made, when that differs from where its sample was taken. Optional. |
| `location_elevation` | `FloatField` | `None` | Metres above mean sea level. Negative below it. Needs a location. |
| `location_uncertainty` | `FloatField` | `None` | The distance in metres from the location within which the true place lies, zero or more. Needs a location. |
| `contributors` | `GenericRelation` to `contributors.Contribution` | | The measurement's credits. |

A measurement with no location of its own takes its sample's, for a viewer who may open the sample, as [ADR 0033](../../adr/0033-a-measurement-borrows-its-samples-location-only-for-a-viewer-who-may-open-the-sample.md) records. `location`, `location_elevation` and `location_uncertainty` are the three location fields that [Location fields](../../framework/reference/location.md) documents.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# Fields"
:end-before: "# Class attributes"
```

### The value fields

`Measurement` declares no `value` or `uncertainty` field. A type that records a result declares them, and `get_value()` and `print_value()` read them.

| Field | Declared by | Used for |
|---|---|---|
| `value` | The measurement type | The result. A quantity field, or a plain number. |
| `uncertainty` | The measurement type | The uncertainty of `value`. Optional. |

`get_value()` and `print_value()` follow the rules in [How a result is shown](../guides/measurement-types.md#how-a-result-is-shown).

```{literalinclude} ../example/sediments/models.py
:language: python
:caption: sediments/models.py
:start-at: value = models.DecimalQuantityField
:end-before: class Meta
:dedent: 4
```

### Names a type cannot reuse

A field on a measurement type that has one of these names clashes with an inherited field or a reverse accessor.

- Fields: `id`, `polymorphic_ctype`, `added`, `modified`, `image`, `name`, `keywords`, `tags`, `tagged_items`, `options`, `dataset`, `uuid`, `sample`, `local_id`, `location`, `location_elevation`, `location_uncertainty`, `contributors`.
- Reverse accessors: `descriptions`, `dates`, `identifiers`.

As with samples, Django refuses a type that reuses one of them when the portal starts, with a `FieldError` that names the field.

## Class attributes

Each measurement type inherits these from `Measurement`.

| Name | Value |
|---|---|
| `CONTRIBUTOR_ROLES` | The address of the measurement collection of the contributor roles. |
| `DATE_TYPES` | The address of the measurement collection of the date types. |
| `DESCRIPTION_TYPES` | The address of the measurement collection of the description types. |
| `IDENTIFIER_TYPES` | The address of the measurement collection of the identifier types. |
| `type_of` | `Measurement`. A class property that polymorphic queries use. |

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# Class attributes"
:end-before: "# Descriptions, dates and identifiers"
```

## Descriptions, dates and identifiers

`MeasurementDescription`, `MeasurementDate` and `MeasurementIdentifier` link to a measurement by `related` and are reached as `descriptions`, `dates` and `identifiers`. A measurement has at most one row of each type. `type` is a `ConceptField` limited to the measurement collection of its vocabulary, and holds the concept's address. Saving a row with a `type` outside the collection raises a `ValidationError`, even through `objects.create()`. The types, by identifier:

| Rows | Types | `value` |
|---|---|---|
| `MeasurementDescription` | `measurement-conditions`, `measurement-setup`, `measurement-tear-down`, `other` | Text of at most 20,000 characters. |
| `MeasurementDate` | `setup`, `tear-down` | A {ref}`partial date <model-fields-partial-date-field>`. |
| `MeasurementIdentifier` | `doi` | Text of at most 255 characters, unique across every kind of record. |

The roles a person or organization can hold on a measurement, by identifier, are `measurement-preparation`, `measurement-collection` and `support`.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# Descriptions, dates and identifiers"
:end-before: "# Measurement.get_value()"
```

## Methods

Every measurement type inherits these methods. The examples call them on a grain size measurement of 48.25 μm with an uncertainty of 0.50 μm.

### {py:meth}`~fairdm.core.measurement.models.Measurement.get_value`

- **Signature**: `get_value()`
- **Returns**: The `value`, paired with the `uncertainty` when the value supports it and the uncertainty can be applied. The measurement's `name` when the type declares no `value`.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# Measurement.get_value()"
:end-before: "# Measurement.print_value()"
```

### {py:meth}`~fairdm.core.measurement.models.Measurement.print_value`

- **Signature**: `print_value()`
- **Returns**: The result of `get_value()` as text.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# Measurement.print_value()"
:end-before: "# Measurement.__str__()"
```

### `__str__()`

- **Signature**: `__str__()`
- **Returns**: The value as text when there is one, otherwise the `name`, otherwise the `uuid`.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# Measurement.__str__()"
:end-before: "# Measurement.effective_location_for()"
```

### {py:meth}`~fairdm.core.measurement.models.Measurement.effective_location_for`

- **Signature**: `effective_location_for(user=None)`
- **Default**: `user` is `None`, a visitor who is not signed in.
- **Returns**: An `EffectiveLocation` for the viewer, as described below,, or `None`.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# Measurement.effective_location_for()"
:end-before: "# Measurement.get_absolute_url()"
```

### {py:meth}`~fairdm.core.measurement.models.Measurement.get_absolute_url`

- **Signature**: `get_absolute_url()`
- **Returns**: The address of the measurement's overview page.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# Measurement.get_absolute_url()"
:end-before: "# MeasurementQuerySet.with_related()"
```

`clean()` refuses to move a measurement to a dataset when that would leave nobody able to manage it.

### {py:class}`~fairdm.core.measurement.models.EffectiveLocation`

`EffectiveLocation` is a named tuple that `effective_location_for()` returns.

| Attribute | Type | What it holds |
|---|---|---|
| `point` | `Point`, SRID 4326 | The location. |
| `elevation` | `float` or `None` | Metres above mean sea level. |
| `uncertainty` | `float` or `None` | Metres. |
| `source` | `str` | `"own"` for the measurement's location and `"sample"` for its sample's. |

## Queryset

`Measurement.objects` serves {py:class}`~fairdm.core.measurement.managers.MeasurementQuerySet`, which is polymorphic. Every method returns a queryset and chains with the others. A type's own queryset should extend it, as [the registry guide shows](../../framework/guides/the-registry.md#queries-on-a-type).

### {py:meth}`~fairdm.core.measurement.managers.MeasurementQuerySet.with_related`

- **Signature**: `with_related()`
- **Returns**: The measurements with sample, dataset, credits and their roles loaded.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# MeasurementQuerySet.with_related()"
:end-before: "# MeasurementQuerySet.with_metadata()"
```

### {py:meth}`~fairdm.core.measurement.managers.MeasurementQuerySet.with_metadata`

- **Signature**: `with_metadata()`
- **Returns**: The measurements with descriptions, dates and identifiers loaded.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# MeasurementQuerySet.with_metadata()"
:end-before: "# MeasurementQuerySet.with_effective_location()"
```

### {py:meth}`~fairdm.core.measurement.managers.MeasurementQuerySet.with_effective_location`

- **Signature**: `with_effective_location(user=None)`
- **Default**: `user` is `None`, a visitor who is not signed in.
- **Returns**: The measurements with `effective_location` added: their own location, otherwise their sample's when the viewer may open the sample.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# MeasurementQuerySet.with_effective_location()"
:end-before: "# MeasurementQuerySet.inside()"
```

### {py:meth}`~fairdm.core.measurement.managers.MeasurementQuerySet.inside`

- **Signature**: `inside(area, user=None)`
- **Default**: `user` is `None`.
- **Accepts**: A polygon, or a `(west, south, east, north)` box in degrees.
- **Returns**: The measurements whose effective location lies in the area.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# MeasurementQuerySet.inside()"
:end-before: "# MeasurementQuerySet.within_distance()"
```

### {py:meth}`~fairdm.core.measurement.managers.MeasurementQuerySet.within_distance`

- **Signature**: `within_distance(point, distance, user=None)`
- **Default**: `user` is `None`.
- **Returns**: The measurements whose effective location is within a distance of a point.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# MeasurementQuerySet.within_distance()"
:end-before: "# MeasurementQuerySet.nearest()"
```

### {py:meth}`~fairdm.core.measurement.managers.MeasurementQuerySet.nearest`

- **Signature**: `nearest(point, user=None)`
- **Default**: `user` is `None`.
- **Returns**: The measurements ordered by distance of their effective location, each carrying `distance`.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# MeasurementQuerySet.nearest()"
:end-before: "# MeasurementQuerySet.published()"
```

### {py:meth}`~fairdm.core.managers.RecordVisibilityMixin.published`

- **Signature**: `published()`
- **Returns**: The measurements whose own dataset is published.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# MeasurementQuerySet.published()"
:end-before: "# MeasurementQuerySet.outside_private_projects()"
```

### {py:meth}`~fairdm.core.managers.RecordVisibilityMixin.outside_private_projects`

- **Signature**: `outside_private_projects()`
- **Returns**: The measurements whose own dataset has no project or a public one.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# MeasurementQuerySet.outside_private_projects()"
:end-before: "# MeasurementQuerySet.visible_to()"
```

### {py:meth}`~fairdm.core.managers.RecordVisibilityMixin.visible_to`

- **Signature**: `visible_to(user)`
- **Returns**: The measurements the user may see.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# MeasurementQuerySet.visible_to()"
:end-before: "# MeasurementQuerySet.with_level()"
```

### {py:meth}`~fairdm.core.managers.RecordLevelMixin.with_level`

- **Signature**: `with_level(user, level)`
- **Accepts**: A user, and a `ContributionLevel`.
- **Returns**: The measurements on which the user holds at least the level.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# MeasurementQuerySet.with_level()"
:end-before: "# MeasurementQuerySet.accessible_to()"
```

### {py:meth}`~fairdm.core.managers.RecordLevelMixin.accessible_to`

- **Signature**: `accessible_to(user, level)`
- **Accepts**: A user, and a `ContributionLevel`.
- **Returns**: The measurements the user may act on at the level.

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# MeasurementQuerySet.accessible_to()"
:end-before: "# MeasurementQuerySet.instance_of()"
```

A measurement follows its own dataset for access, not its sample's. The visibility and level methods that apply this are in [Contribution levels and record access](../../framework/reference/contribution-levels-and-record-access.md).

### `instance_of()`

- **Signature**: `instance_of(*args)`
- **Accepts**: One or more types.
- **Returns**: The measurements that are of the given types. It comes from [django-polymorphic](https://django-polymorphic.readthedocs.io/).

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# MeasurementQuerySet.instance_of()"
:end-before: "# MeasurementQuerySet.not_instance_of()"
```

### `not_instance_of()`

- **Signature**: `not_instance_of(*args)`
- **Accepts**: One or more types.
- **Returns**: The measurements that are not of the given types. It comes from [django-polymorphic](https://django-polymorphic.readthedocs.io/).

```{literalinclude} ../example/reference/measurement.py
:language: python
:start-after: "# MeasurementQuerySet.not_instance_of()"
```

## Meta

| Option | Value |
|---|---|
| `ordering` | `["-modified"]` |
| `default_related_name` | `measurements` |
| `permissions` | `add_contributor`, `modify_contributor`, `modify_metadata` |

## Base configuration

`BaseMeasurementConfiguration` in `fairdm.core.measurement.config` is the registry configuration to extend for a measurement type.

| Attribute | Value |
|---|---|
| `fields` | `name`, `sample`, `dataset`, `image` |

A generated form, table and filter set carry the fields every measurement has, then the type's own `fields`, minus anything in `exclude`:

| Component | Fields every measurement has |
|---|---|
| Form | `name`, `sample`, `dataset`, `image` |
| Table | `name`, `sample`, `dataset`, `added`, `modified` |
| Filter set | `sample`, `dataset`, `added` |

A type that declares `form_fields`, `table_fields` or `filterset_fields` replaces that component's list, and the type's own `fields` still follow it. A type that supplies `form_class`, `table_class` or `filterset_class` replaces only that component; the others are generated as before. The serializer, resource and admin read only the type's `fields`, so a type lists `name`, `sample` and `dataset` there too. The base declares no display name or description, so a type is named and described by its model's `verbose_name` unless it sets them.

```{literalinclude} ../example/sediments/config.py
:language: python
:caption: sediments/config.py
```

## Admin, form and filter bases

| Class | Module | Described on |
|---|---|---|
| `MeasurementChildAdmin` | `fairdm.core.measurement.admin` | [Forms, tables, filters and the admin](../guides/forms-tables-filters-and-the-admin.md#the-admin-page) |
| `MeasurementFormMixin` | `fairdm.core.measurement.forms` | [Form and filter mixins](form-and-filter-mixins.md) |
| `MeasurementFilterMixin` | `fairdm.core.measurement.filters` | [Form and filter mixins](form-and-filter-mixins.md). Its dataset, description and date filters come from `DatasetRecordFilterSet` in `fairdm.core.filters`. |
