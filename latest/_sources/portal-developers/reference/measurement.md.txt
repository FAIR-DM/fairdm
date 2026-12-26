# Measurement

`Measurement` is the base every measurement type extends, and holds what all measurements share.

`Measurement` is a polymorphic base. A measurement type is a subclass that adds its own fields, and each type has a [table of its own](../guides/sample-types.md#how-types-are-stored). The sections below give its fields, methods, queryset and base configuration.

## Base model

```python
from fairdm.core.measurement.models import Measurement
```

Every attribute and method is also in the {py:class}`generated API reference <fairdm.core.measurement.models.Measurement>`. The examples on this page use the `GrainSizeMeasurement` type from the [measurement types guide](../guides/measurement-types.md).

:::{admonition} The base model can't be saved
:class: warning

Validating a bare `Measurement` raises a `ValidationError`, and `MeasurementForm` refuses to create one. Every measurement is a record of a registered type.
:::

## Fields

A measurement has the fields of [every record](../../framework/guides/records.md#what-every-record-has) and these.

| Field | Type | Default | What it does | Accepts |
|---|---|---|---|---|
| `uuid` | `ShortUUIDField` | Generated, prefix `m` | The identifier used in addresses and the API. | Not editable. Unique. |
| `dataset` | `ForeignKey` to `dataset.Dataset` | None | The dataset the measurement belongs to. It may differ from the sample's dataset. Related name `measurements`. Deleting the dataset deletes the measurement. | A dataset. Required. |
| `sample` | `ForeignKey` to `sample.Sample` | None | The sample the measurement was made on. Deleting a sample that still has measurements is refused, unless they are deleted in the same operation. | A sample of any type. Required. |
| `local_id` | `CharField`, 255 characters, indexed | `None` | The creator's own identifier for the measurement within its dataset. | Text. Optional. |
| `location` | `PointField`, SRID 4326 | `None` | Where the measurement was made, when that differs from where its sample was taken. | A point. Optional. |
| `location_elevation` | `FloatField` | `None` | Metres above mean sea level. Negative below it. | A number. Needs a location. |
| `location_uncertainty` | `FloatField` | `None` | The distance in metres from the location within which the true place lies. | A number of zero or more. Needs a location. |
| `contributors` | `GenericRelation` to `contributors.Contribution` | | The measurement's credits. | |

A measurement with no location of its own takes its sample's, for a viewer who may open the sample, as [ADR 0033](../../adr/0033-a-measurement-borrows-its-samples-location-only-for-a-viewer-who-may-open-the-sample.md) records. `location`, `location_elevation` and `location_uncertainty` are the three location fields that [Location fields](../../framework/reference/location.md) documents.

```python
from sediments.models import GrainSizeMeasurement

measurement = GrainSizeMeasurement.objects.create(
    name="Run 1",
    sample=sample,
    dataset=sample.dataset,
    method="laser diffraction",
    value=48.25,
)
sample.measurements.all()  # every measurement made on the sample, each as its own type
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

- Fields: `id`, `polymorphic_ctype`, `added`, `modified`, `image`, `name`, `keywords`, `tags`, `options`, `dataset`, `uuid`, `sample`, `local_id`, `location`, `location_elevation`, `location_uncertainty`, `contributors`.
- Reverse accessors: `descriptions`, `dates`, `identifiers`.

As with samples, Django refuses a type that reuses one of them when the portal starts, with a `FieldError` that names the field.

## Class attributes

| Name | Value |
|---|---|
| `CONTRIBUTOR_ROLES` | The address of the measurement collection of the contributor roles. |
| `DATE_TYPES` | The address of the measurement collection of the date types. |
| `DESCRIPTION_TYPES` | The address of the measurement collection of the description types. |
| `type_of` | `Measurement`. A class property that polymorphic queries use. |

```python
from sediments.models import GrainSizeMeasurement

GrainSizeMeasurement.DATE_TYPES  # "https://w3id.org/fairdm/vocabularies/date-types/measurement"
```

## Descriptions, dates and identifiers

`MeasurementDescription`, `MeasurementDate` and `MeasurementIdentifier` link to a measurement by `related` and are reached as `descriptions`, `dates` and `identifiers`. A measurement has at most one row of each type. `type` is a `ConceptField` limited to the measurement collection of its vocabulary, and holds the concept's address. Saving a row with a `type` outside the collection raises a `ValidationError`, even through `objects.create()`. The types, by identifier:

| Rows | Types | `value` |
|---|---|---|
| `MeasurementDescription` | `measurement-conditions`, `measurement-setup`, `measurement-tear-down`, `other` | Text of at most 20,000 characters. |
| `MeasurementDate` | `setup`, `tear-down` | A [partial date](model-fields.md#partialdatefield). |
| `MeasurementIdentifier` | `doi` | Text of at most 255 characters, unique across every kind of record. |

The roles a person or organization can hold on a measurement, by identifier, are `measurement-preparation`, `measurement-collection` and `support`.

```python
from fairdm.core.measurement.models import MeasurementDate
from fairdm.core.vocabularies import DATE_TYPES

MeasurementDate.objects.create(related=measurement, type_id=f"{DATE_TYPES}/setup", value="2025-06")
measurement.dates.get().value  # a partial date, June 2025
```

## Methods

| Name | Returns |
|---|---|
| `get_value()` | The `value`, paired with the `uncertainty` when the value supports it and the uncertainty can be applied. The measurement's `name` when the type declares no `value`. |
| `print_value()` | The result of `get_value()` as text. |
| `__str__()` | The value as text when there is one, otherwise the `name`, otherwise the `uuid`. |
| `effective_location_for(user=None)` | An `EffectiveLocation` for the viewer, or `None`. |
| `get_absolute_url()` | The address of the measurement's overview page. |

`clean()` refuses to move a measurement to a dataset when that would leave nobody able to manage it.

```python
measurement.print_value()  # "48.25 ± 0.50 μm"
located = measurement.effective_location_for(request.user)
located.source if located else None  # "sample" when it has no location of its own
```

### EffectiveLocation

`EffectiveLocation` is a named tuple that `effective_location_for()` returns.

| Attribute | Type | What it holds |
|---|---|---|
| `point` | `Point`, SRID 4326 | The location. |
| `elevation` | `float` or `None` | Metres above mean sea level. |
| `uncertainty` | `float` or `None` | Metres. |
| `source` | `str` | `"own"` for the measurement's location and `"sample"` for its sample's. |

## Queryset

`Measurement.objects` serves `MeasurementQuerySet`, which is polymorphic. Every method returns a queryset and chains with the others. A type's own queryset should extend it, as [the registry guide shows](../../framework/guides/the-registry.md#queries-on-a-type).

| Method | Returns |
|---|---|
| `with_related()` | The measurements with sample, dataset, credits and their roles loaded. |
| `with_metadata()` | The measurements with descriptions, dates and identifiers loaded. |
| `with_effective_location(user=None)` | The measurements with `effective_location` added: their own location, otherwise their sample's when the viewer may open the sample. |
| `inside(area, user=None)` | The measurements whose effective location lies in a polygon or a `(west, south, east, north)` box. |
| `within_distance(point, distance, user=None)` | The measurements whose effective location is within a distance of a point. |
| `nearest(point, user=None)` | The measurements ordered by distance of their effective location, each carrying `distance`. |
| `published()` | The measurements whose own dataset is published. |
| `outside_private_projects()` | The measurements whose own dataset has no project or a public one. |
| `visible_to(user)` | The measurements the user may see. |
| `with_level(user, level)` | The measurements on which the user holds at least a level. |
| `accessible_to(user, level)` | The measurements the user may act on at a level. |
| `instance_of(*types)` and `not_instance_of(*types)` | Measurements that are, or are not, of the given types. These come from [django-polymorphic](https://django-polymorphic.readthedocs.io/). |

```python
from django.contrib.gis.geos import Point

site = Point(8.4037, 49.0069, srid=4326)
GrainSizeMeasurement.objects.within_distance(site, 5_000, user=request.user)
GrainSizeMeasurement.objects.with_related().published()
```

A measurement follows its own dataset for access, not its sample's. The visibility and level methods that apply this are in [Contribution levels and record access](../../framework/reference/contribution-levels-and-record-access.md).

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
