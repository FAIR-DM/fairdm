# Location

A record holds its own place as a value, not as a row of a model of its own. Reach for this page to find the fields that hold a place, the queryset methods that search by place, the form input and the columns a place takes in a file.

A sample and a measurement carry `location`, `location_elevation` and `location_uncertainty`, an organization carries `location` alone and a person carries none. [Locations](../guides/locations.md) teaches how to place a record and find it again, and [ADR 0032](../../adr/0032-a-location-is-a-value-on-each-record.md) records why the place is a value and [ADR 0033](../../adr/0033-a-measurement-borrows-its-samples-location-only-for-a-viewer-who-may-open-the-sample.md) why a measurement borrows its sample's. `fairdm.contrib.location` has no model, and holds only the migrations of the shared `Point` model that the fields replaced.

```python
from django.contrib.gis.geos import Point
from sediments.models import SedimentSample

core = SedimentSample.objects.create(
    name="Core 14",
    core_number="C-14",
    dataset=dataset,
    location=Point(8.4115, 49.0094, srid=4326),
    location_elevation=112.5,
    location_uncertainty=25,
)
```

## Fields

| Field | Type | Default | What it holds | Accepts |
|---|---|---|---|---|
| `location` | `PointField`, SRID 4326 | `None` | A point in WGS 84, longitude first | A GEOS `Point`, or nothing |
| `location_elevation` | `FloatField` | `None` | Metres above mean sea level, negative below it | Any number. Needs a `location` |
| `location_uncertainty` | `FloatField` | `None` | Metres from the point within which the true place lies | Zero or more. Needs a `location` |

A {py:class}`~fairdm.core.sample.models.Sample` and a {py:class}`~fairdm.core.measurement.models.Measurement` declare all three, so every type registered from either inherits them. A portal's own type may not declare a field with one of these names. {py:class}`~fairdm.contrib.contributors.models.Organization` declares `location`, and has the properties `lat` and `lon`, which are `None` while it has no point.

The database holds the rules. An elevation or an uncertainty on a record with no point is refused, and so is a negative uncertainty. Each model lists the two constraints and an index in its own `Meta`, with the helpers below, from `fairdm.utils.location.db`.

| Function | Returns |
|---|---|
| {py:func}`~fairdm.utils.location.db.location_constraints` | Two check constraints named `<app_label>_<class>_uncertainty_not_negative` and `<app_label>_<class>_extras_need_location` |
| {py:func}`~fairdm.utils.location.db.geography_index` `(name)` | A GiST index on the location cast to a geography, which the distance lookups read. `name` has 30 characters or fewer |

```python
from django.contrib.gis.db.models import PointField
from fairdm.db import models
from fairdm.utils.location.db import geography_index, location_constraints


class Station(models.Model):
    location = PointField(srid=4326, null=True, blank=True)
    location_elevation = models.FloatField(null=True, blank=True)
    location_uncertainty = models.FloatField(null=True, blank=True)

    class Meta:
        indexes = [geography_index("station_location_geog_idx")]
        constraints = location_constraints()
```

## Queryset methods

{py:class}`~fairdm.utils.location.managers.LocatedQuerySet` gives the lookups to the querysets of `Sample` and `Organization`. Each returns a queryset that combines with any other filter, and none hides a private record, so `visible_to(user)` goes on before a result is shown.

| Method | Takes | Returns |
|---|---|---|
| `inside(area)` | A GEOS polygon, or `(west, south, east, north)` in degrees. `west` greater than `east` is a box across the 180th meridian | The records whose location lies in the area, the edge included. A record with no place is never inside |
| `within_distance(point, distance)` | A GEOS point and a `D` measure or a number of metres | The records within the distance, measured on the ground |
| `nearest(point)` | A GEOS point | The records nearest first, each with `distance` as a `D`, or `None` and last for a record with no place |

A point given without a reference system is read as WGS 84.

```pycon
>>> from django.contrib.gis.geos import Point
>>> from django.contrib.gis.measure import D
>>> from sediments.models import SedimentSample
>>> karlsruhe = Point(8.4037, 49.0069, srid=4326)
>>> [core.core_number for core in SedimentSample.objects.within_distance(karlsruhe, D(km=5))]
['C-14']
>>> round(SedimentSample.objects.nearest(karlsruhe).first().distance.m)
635
```

### Measurements

{py:class}`~fairdm.core.measurement.managers.MeasurementQuerySet` has the same three methods and one more, and each takes a `user` after its other arguments. A measurement is found by its effective location: its own place, else its sample's place where the viewer may open the sample. `user=None` is a visitor.

| Method | Returns |
|---|---|
| `with_effective_location(user=None)` | The measurements with `effective_location` annotated, a WGS 84 point or `None` |
| `inside(area, user=None)` | The measurements whose effective location is in the area |
| `within_distance(point, distance, user=None)` | The measurements whose effective location is within the distance |
| `nearest(point, user=None)` | The measurements nearest their effective location first, each with `distance` |

{py:meth}`~fairdm.core.measurement.models.Measurement.effective_location_for` `(user=None)` answers the same for one measurement, with an {py:class}`~fairdm.core.measurement.models.EffectiveLocation` of `point`, `elevation`, `uncertainty` and `source`, which is `"own"` or `"sample"`. It is `None` when the viewer has nothing to see.

```pycon
>>> found = measurement.effective_location_for(None)
>>> found.source, found.point.y
('sample', 49.0094)
```

### Expressions

{py:class}`~fairdm.utils.location.managers.Spatial` groups the static methods the lookups share, and `WGS84` is `4326`.

| Method | Reads | Returns |
|---|---|---|
| `Spatial.polygon(area)` | A GEOS polygon, or a four-number tuple | The polygon, which takes SRID 4326 when a GEOS polygon has none. A tuple gives a box polygon, and a multipolygon for a box across the 180th meridian |
| `Spatial.point(point)` | A GEOS point | The point, in SRID 4326 |
| `Spatial.distance(distance)` | A `D` or a number of metres | A `D` |
| `Spatial.geography(field="location")` | A point column or annotation | The cast the geography indexes are built on |

## Spatial coverage

{py:func}`~fairdm.utils.location.coverage.spatial_coverage` `(*querysets_and_fields)` takes `(queryset, field)` pairs and returns the smallest box that holds every point, or `None` when none is located. It keeps the narrower of the box read as longitudes in -180 to 180 and as longitudes in 0 to 360, so places at 176 and -176 degrees give `west` greater than `east`. `Dataset.spatial_coverage(user)` and `Project.spatial_coverage(user)` call it for the records the viewer may see.

{py:class}`~fairdm.utils.location.coverage.Coverage` is a named tuple of `west`, `south`, `east` and `north`, in WGS 84 degrees.

```pycon
>>> box = dataset.spatial_coverage(None)
>>> box.west, box.south, box.east, box.north
(8.4115, 47.3769, 8.5417, 49.0094)
```

## The input

All the names below are in `fairdm.utils.location.forms`.

| Name | Is |
|---|---|
| {py:class}`~fairdm.utils.location.forms.Location` | A named tuple of `point`, `elevation` (default `None`) and `uncertainty` (default `None`), which the input cleans to |
| {py:class}`~fairdm.utils.location.forms.LocationField` `(full=True, **kwargs)` | A field of a latitude and a longitude, and an elevation and an uncertainty unless `full=False`. Not required unless told |
| {py:class}`~fairdm.utils.location.forms.LocationWidget` `(full=True, attrs=None)` | The inputs, drawn by `location/widgets/location.html` with `full` and `parts` in the context |
| {py:class}`~fairdm.utils.location.forms.LocationFormMixin` | Puts a full `LocationField` in place of `location` on a `ModelForm`, and drops `location_elevation` and `location_uncertainty` from its fields |

`LocationField` accepts a latitude from -90 to 90, a longitude from -180 to 180, any number for an elevation and zero or more for an uncertainty. It cleans to `None` when every input is empty. `SampleFormMixin` and `MeasurementFormMixin` include `LocationFormMixin`.

| Error code | Raised when |
|---|---|
| `incomplete` | One coordinate is given without the other. The message is "Enter both coordinates, or neither." |
| `no_point` | An elevation or an uncertainty is given without coordinates. The message is "Enter the coordinates the elevation and uncertainty belong to." |

```pycon
>>> from fairdm.utils.location.forms import LocationField
>>> location = LocationField().clean(["49.0094", "8.4115", "112", "5"])
>>> location.point.srid, location.elevation, location.uncertainty
(4326, 112.0, 5.0)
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

```text
name,core_number,latitude,longitude,location_elevation,location_uncertainty
Core 14,C-14,49.0094,8.4115,112.5,25
Core 15,C-15,,,,
```

| Name | Is |
|---|---|
| {py:data}`~fairdm.utils.location.resources.LOCATION_COLUMNS` | The four column names, in order |
| {py:func}`~fairdm.utils.location.resources.location_fields` | The four fields, keyed by column name |
| {py:class}`~fairdm.utils.location.resources.LocatedResourceMixin` | Replaces `location` among a resource's fields with the four columns, and has `expand_order(order)`, `set_location(instance, row)` and the import and export orders. `RecordResource` includes it |
| {py:class}`~fairdm.utils.location.resources.CoordinateField` `(axis)` | The `latitude` or `longitude` column, for `axis` `"lat"` or `"lon"`. Reads `None` for a record with no point |
| {py:class}`~fairdm.utils.location.resources.MeasureWidget` | Reads a number cell, writes the number or an empty cell, and refuses `nan` and infinite values |

[Import and export](../guides/import-and-export.md) teaches how a file reaches a record, and [Records import](records-import.md) is its reference.

## In the API

A sample and a measurement return `location` and `location_uncertainty`, and an organization returns `location`. `location` is a GeoJSON `Point` in WGS 84 with the longitude first and the elevation as a third coordinate where the record holds one, and `null` for a record with no point. `location_uncertainty` is in metres, beside it. All three fields are read-only, and a request that sends one leaves the record as it was. A measurement returns its own place only. [REST API](rest-api.md) has the serializers.

```json
{
  "location": {"type": "Point", "coordinates": [8.4115, 49.0094, 112.5]},
  "location_uncertainty": 25.0
}
```
