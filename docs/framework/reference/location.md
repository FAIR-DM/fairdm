# Location

A record holds its own place as a value, not as a row of a model of its own.

A sample and a measurement carry `location`, `location_elevation` and `location_uncertainty`, an organization carries `location` alone and a person carries none. A measurement borrows its sample's place only for a viewer who may open the sample. `fairdm.contrib.location` has no model, and holds only the migrations of the shared `Point` model that the fields replaced.

## Fields

Three fields hold a place, and a model that declares them has the queryset methods, the input and the file columns that follow.

| Field | Type | Default | What it holds | Accepts |
|---|---|---|---|---|
| `location` | `PointField`, SRID 4326 | `None` | A point in WGS 84, longitude first | A GEOS `Point`, or nothing |
| `location_elevation` | `FloatField` | `None` | Metres above mean sea level, negative below it | Any number. Needs a `location` |
| `location_uncertainty` | `FloatField` | `None` | Metres from the point within which the true place lies | Zero or more. Needs a `location` |

A {py:class}`~fairdm.core.sample.models.Sample` and a {py:class}`~fairdm.core.measurement.models.Measurement` get all three by extending `LocatedModel`, an abstract model in `fairdm.core.abstract` that declares the fields and nothing else. Every type registered from either inherits them. `LocatedModel` leaves the two constraints and the index to each concrete model's own `Meta`, so a sample type that declares a `Meta` of its own lists them there. A portal's own type may not declare a field with one of these names. {py:class}`~fairdm.contributors.models.Organization` declares `location`, and has the properties `lat` and `lon`, which are `None` while it has no point.

```{literalinclude} ../example/reference/location.py
:language: python
:caption: reference/location.py
:start-at: def create_core
:end-before: def station_options
```

The database holds the rules. An elevation or an uncertainty on a record with no point is refused, and so is a negative uncertainty. Each model lists the two constraints and an index in its own `Meta`, built with the helpers below.

### {py:func}`~fairdm.contrib.location.db.location_constraints`

- **Signature**: `location_constraints()`
- **Returns**: Two check constraints named `<app_label>_<class>_uncertainty_not_negative` and `<app_label>_<class>_extras_need_location`.

### {py:func}`~fairdm.contrib.location.db.geography_index`

- **Signature**: `geography_index(name)`
- **Accepts**: A `name` of 30 characters or fewer.
- **Returns**: A GiST index on the location cast to a geography, which the distance lookups read.

```{literalinclude} ../example/reference/location.py
:language: python
:caption: reference/location.py
:start-at: def station_options
:end-before: def find_cores
```

## Queryset methods

{py:class}`~fairdm.contrib.location.managers.LocatedQuerySet` gives the lookups to the querysets of `Sample` and `Organization`. Each returns a queryset that combines with any other filter, and none hides a private record, so `visible_to(user)` goes on before a result is shown. A point given without a reference system is read as WGS 84.

### `inside()`

- **Signature**: `inside(area)`
- **Accepts**: A GEOS polygon, or `(west, south, east, north)` in degrees. `west` greater than `east` is a box across the 180th meridian.
- **Returns**: The records whose location lies in the area, the edge included. A record with no place is never inside.

### `within_distance()`

- **Signature**: `within_distance(point, distance)`
- **Accepts**: A GEOS point and a `D` measure or a number of metres.
- **Returns**: The records within the distance, measured on the ground.

### `nearest()`

- **Signature**: `nearest(point)`
- **Accepts**: A GEOS point.
- **Returns**: The records nearest first, each with `distance` as a `D`, or `None` and last for a record with no place.

```{literalinclude} ../example/reference/location.py
:language: python
:caption: reference/location.py
:start-at: def find_cores
:end-before: def effective_location
```

## Measurement lookups

{py:class}`~fairdm.core.measurement.managers.MeasurementQuerySet` has the same three methods and one more, and each takes a `user` after its other arguments. A measurement is found by its effective location: its own place, else its sample's place where the viewer may open the sample. `user=None` is a visitor.

### `with_effective_location()`

- **Signature**: `with_effective_location(user=None)`
- **Returns**: The measurements with `effective_location` annotated, a WGS 84 point or `None`.

### `inside(area, user=None)`

- **Signature**: `inside(area, user=None)`
- **Returns**: The measurements whose effective location is in the area.

### `within_distance(point, distance, user=None)`

- **Signature**: `within_distance(point, distance, user=None)`
- **Returns**: The measurements whose effective location is within the distance.

### `nearest(point, user=None)`

- **Signature**: `nearest(point, user=None)`
- **Returns**: The measurements nearest their effective location first, each with `distance`.

### {py:meth}`~fairdm.core.measurement.models.Measurement.effective_location_for`

- **Signature**: `effective_location_for(user=None)`
- **What it does**: Answers the same for one measurement.
- **Returns**: An {py:class}`~fairdm.core.measurement.models.EffectiveLocation` of `point`, `elevation`, `uncertainty` and `source`, which is `"own"` or `"sample"`. It is `None` when the viewer has nothing to see.

```{literalinclude} ../example/reference/location.py
:language: python
:caption: reference/location.py
:start-at: def effective_location
:end-before: def coverage
```

## Expressions

{py:class}`~fairdm.contrib.location.managers.Spatial` groups the static methods the lookups share, and `WGS84` is `4326`.

### `Spatial.polygon()`

- **Signature**: `Spatial.polygon(area)`
- **Accepts**: A GEOS polygon, or a four-number tuple.
- **Returns**: The polygon, which takes SRID 4326 when a GEOS polygon has none. A tuple gives a box polygon, and a multipolygon for a box across the 180th meridian.

### `Spatial.point()`

- **Signature**: `Spatial.point(point)`
- **Accepts**: A GEOS point.
- **Returns**: The point, in SRID 4326.

### `Spatial.distance()`

- **Signature**: `Spatial.distance(distance)`
- **Accepts**: A `D` or a number of metres.
- **Returns**: A `D`.

### `Spatial.geography()`

- **Signature**: `Spatial.geography(field="location")`
- **Default**: `field` is `"location"`.
- **Accepts**: A point column or annotation.
- **Returns**: The cast the geography indexes are built on.

```{literalinclude} ../example/reference/location.py
:language: python
:caption: reference/location.py
:start-at: def spatial_helpers
:end-before: def location_columns
```

## Spatial coverage

Coverage is the smallest box around a set of places, which a dataset or a project reports for the records a viewer may see.

### {py:func}`~fairdm.contrib.location.coverage.spatial_coverage`

- **Signature**: `spatial_coverage(*querysets_and_fields)`
- **Accepts**: `(queryset, field)` pairs.
- **What it does**: Keeps the narrower of the box read as longitudes in -180 to 180 and as longitudes in 0 to 360, so places at 176 and -176 degrees give `west` greater than `east`. `Dataset.spatial_coverage(user)` and `Project.spatial_coverage(user)` call it for the records the viewer may see.
- **Returns**: The smallest box that holds every point, or `None` when none is located.

### {py:class}`~fairdm.contrib.location.coverage.Coverage`

- **Signature**: `Coverage(west, south, east, north)`
- **What it does**: Is a named tuple of the four edges, in WGS 84 degrees.

```{literalinclude} ../example/reference/location.py
:language: python
:caption: reference/location.py
:start-at: def coverage
:end-before: def clean_location
```

## The input

The input is how a form asks for a place. All the names below are in `fairdm.contrib.location.forms`.

### {py:class}`~fairdm.contrib.location.forms.Location`

- **Signature**: `Location(point, elevation=None, uncertainty=None)`
- **Default**: `elevation` and `uncertainty` are `None`.
- **What it does**: Is a named tuple that the input cleans to.

### {py:class}`~fairdm.contrib.location.forms.LocationField`

- **Signature**: `LocationField(full=True, **kwargs)`
- **What it does**: Is a field of a latitude and a longitude, and an elevation and an uncertainty unless `full=False`. It is not required unless told, and it cleans to `None` when every input is empty.
- **Accepts**: A latitude from -90 to 90, a longitude from -180 to 180, any number for an elevation and zero or more for an uncertainty.
- **Returns**: A `Location`, or `None`.
- **Raises**: `incomplete`, when one coordinate is given without the other, with the message "Enter both coordinates, or neither." And `no_point`, when an elevation or an uncertainty is given without coordinates, with the message "Enter the coordinates the elevation and uncertainty belong to."

### {py:class}`~fairdm.contrib.location.forms.LocationWidget`

- **Signature**: `LocationWidget(full=True, attrs=None)`
- **What it does**: Draws the inputs with `location/widgets/location.html`, with `full` and `parts` in the context.

### {py:class}`~fairdm.contrib.location.forms.LocationFormMixin`

- **What it does**: Puts a full `LocationField` in place of `location` on a `ModelForm`, and drops `location_elevation` and `location_uncertainty` from its fields. `SampleFormMixin` and `MeasurementFormMixin` include it.

```{literalinclude} ../example/reference/location.py
:language: python
:caption: reference/location.py
:start-at: def clean_location
```

## Columns in a file

A type whose `fields`, or `resource_fields`, list `location` has four columns in its import and export file in place of one, written where `location` stood in the order.

| Column | Holds | Accepts |
|---|---|---|
| `latitude` | Degrees north, or south when negative | A number from -90 to 90 |
| `longitude` | Degrees east, or west when negative | A number from -180 to 180 |
| `location_elevation` | Metres above mean sea level | A number |
| `location_uncertainty` | Metres | A number, zero or more |

An export writes the record's own values and four empty cells for a record with none, and a measurement never writes its sample's place. An import reads the cells by the input's rules and reports a row it refuses with the input's own message, and the row is not saved. A file without the four columns leaves every place as it was, a file with some changes only those, and an empty cell clears the value. Clearing a point clears the elevation and uncertainty with it, so a file that empties both coordinates of a record that holds either must carry those two columns too. The cells are always WGS 84.

```{literalinclude} ../example/reference/data/cores.csv
:language: text
:caption: reference/data/cores.csv
```

### {py:data}`~fairdm.contrib.location.resources.LOCATION_COLUMNS`

- **What it does**: Names the four columns, in order.

### {py:func}`~fairdm.contrib.location.resources.location_fields`

- **Signature**: `location_fields()`
- **Returns**: The four fields, keyed by column name.

### {py:class}`~fairdm.contrib.location.resources.LocatedResourceMixin`

- **What it does**: Replaces `location` among a resource's fields with the four columns, and has `expand_order(order)`, `set_location(instance, row)` and the import and export orders. `RecordResource` includes it.

### {py:class}`~fairdm.contrib.location.resources.CoordinateField`

- **Signature**: `CoordinateField(axis)`
- **Accepts**: `axis` as `"lat"` or `"lon"`.
- **What it does**: Is the `latitude` or `longitude` column. It reads `None` for a record with no point.

### {py:class}`~fairdm.contrib.location.resources.MeasureWidget`

- **What it does**: Reads a number cell, writes the number or an empty cell, and refuses `nan` and infinite values.

```{literalinclude} ../example/reference/location.py
:language: python
:caption: reference/location.py
:start-at: def location_columns
```

A file reaches a record through the import job that [Records import](records-import.md) describes.

## In the API

A sample and a measurement return `location` and `location_uncertainty`, and an organization returns `location`. `location` is a GeoJSON `Point` in WGS 84 with the longitude first and the elevation as a third coordinate where the record holds one, and `null` for a record with no point. `location_uncertainty` is in metres, beside it. All three fields are read-only, and a request that sends one leaves the record as it was. A measurement returns its own place only. The serializers that return these fields are in the [REST API reference](rest-api.md).

```json
{
  "location": {"type": "Point", "coordinates": [8.4115, 49.0094, 112.5]},
  "location_uncertainty": 25.0
}
```
