# Locations

A sample, a measurement and an organization hold their place as a value of their own, and FairDM's forms, lookups, files and API all read it from there. No record points to a shared place, so correcting one sample's coordinates moves that sample alone.

Where a core was cut matters to everyone who later uses it, and a portal's records are only as findable by place as their coordinates are trustworthy. This guide builds on [records](records.md) and on [the fields guide](../../portal-developers/guides/fields.md#a-place-on-the-map), which sets a place from a form. It places two sediment cores, finds them by area and distance, and follows the place into a file and the API. [ADR 0032](../../adr/0032-a-location-is-a-value-on-each-record.md) records why the place is a value and not a row of its own.

```python
from django.contrib.gis.geos import Point
from sediments.models import SedimentSample

SedimentSample.objects.create(
    name="Core 14",
    core_number="C-14",
    dataset=dataset,
    location=Point(8.4115, 49.0094, srid=4326),
    location_elevation=112.5,
    location_uncertainty=25,
)
```

## Three fields

A `Sample` and a `Measurement` declare `location`, a point in WGS 84 with the longitude first, `location_elevation` in metres above mean sea level and `location_uncertainty` in metres. All three are optional, and they are declared on the two models themselves, so a type you register inherits them. An `Organization` has `location` alone, and a `Person` has none. An organization also has the properties `lat` and `lon`, which are `None` without a point.

The database holds the rules, so no code path can break them. An elevation or an uncertainty on a record with no point is refused, and so is a negative uncertainty. `fairdm.utils.location.db` gives a model of your own that holds a `location` the same two pieces for its `Meta`: `location_constraints()` and `geography_index(name)`, the index the distance lookups read.

`fairdm.contrib.location` holds only the migrations of the shared `Point` model the fields replaced, which older databases still need. It has no model to import.

## Finding records by place

`Sample.objects` and `Organization.objects` carry three lookups from `LocatedQuerySet`. Each returns a queryset, so it combines with other filters in either order. The examples use a core at Karlsruhe, one at Zurich and one with no place:

```python
from django.contrib.gis.geos import Point
from django.contrib.gis.measure import D
from fairdm.core.sample.models import Sample

Sample.objects.inside((8.0, 47.0, 9.0, 48.0))  # C-15, at Zurich
Sample.objects.within_distance(Point(8.4037, 49.0069, srid=4326), D(km=5))  # C-14
```

`inside` takes a `(west, south, east, north)` tuple in degrees or a GEOS polygon. A point on the edge counts, and a record with no place is never inside. `within_distance` takes a point and a `D` measure or a number of metres, measured on the ground, so a kilometre is a kilometre near a pole too. A point given without a reference system is read as WGS 84.

`nearest` orders by distance and gives each record a `distance`, a `D`. Records with no place come last, with `None`:

```python
from django.contrib.gis.geos import Point

from fairdm.core.sample.models import Sample

karlsruhe = Point(8.4037, 49.0069, srid=4326)
for sample in Sample.objects.nearest(karlsruhe):
    print(sample.core_number, sample.distance)
```

The first line prints `C-14` and a distance of about 635 m, the second `C-15` and more than 100 km, and the last `C-16` and `None`.

:::{admonition} A lookup does not hide private records
:class: warning

`inside`, `within_distance` and `nearest` search every record. Add `visible_to(user)` before you show a result, or a visitor learns where an unpublished sample was taken: `Sample.objects.visible_to(request.user).inside(box)`. A lookup can also join another model through a queryset. The loans of the samples within 5 km of a site are `Loan.objects.filter(sample__in=nearby.values("pk"))`, where `nearby` is the lookup above after `visible_to(None)`.
:::

## Where a measurement is

A measurement may have a place of its own, such as a probe moved along a transect, and otherwise it is where its sample is. The sample's place counts only for a viewer who may open the sample, so a measurement can't give away the place of a sample that is private. [ADR 0033](../../adr/0033-a-measurement-borrows-its-samples-location-only-for-a-viewer-who-may-open-the-sample.md) records the rule. A measurement is therefore found by its effective location for a viewer, and its lookups take that viewer:

```python
from fairdm.core.measurement.models import Measurement

Measurement.objects.visible_to(user).inside((8.0, 48.0, 9.0, 50.0), user=user)
found = measurement.effective_location_for(user)
found.source, found.point.y  # ("sample", 49.0094)
```

`effective_location_for` returns an `EffectiveLocation` with `point`, `elevation`, `uncertainty` and `source`, which is `"own"` or `"sample"`, or `None` when the viewer has nothing to see. `with_effective_location(user)` annotates a queryset by the same rule. `user=None` is a visitor, and `visible_to()` can't tell a lookup who is asking, so the viewer goes to both.

A dataset or project says where its records are as a `Coverage`, the smallest box that holds the places the viewer may see:

```python
box = dataset.spatial_coverage(user)
box.west, box.south, box.east, box.north  # (8.4115, 47.3769, 8.5417, 49.0094)
```

A box across the 180th meridian has `west` greater than `east`, so places at 176 and -176 degrees give a narrow box. `spatial_coverage(*pairs)`, in `fairdm.utils.location.coverage`, does the same for any querysets, and a dataset's DataCite record carries its box as one `geoLocationBox`.

## The input

A form takes a place through `LocationField`. It reads a latitude and a longitude and, by default, an elevation and an uncertainty, and cleans to a `Location` or to `None` when every input is empty:

```pycon
>>> from fairdm.utils.location.forms import LocationField
>>> location = LocationField().clean(["49.0094", "8.4115", "112", "5"])
>>> location.point.srid, location.elevation, location.uncertainty
(4326, 112.0, 5.0)
```

Coordinates are signed decimal degrees in WGS 84, the system a GPS receiver records, so south and west are negative. The field has no reference-system input. It refuses a coordinate that is not a number or out of range, one coordinate without the other (code `incomplete`) and an elevation or uncertainty with no point (code `no_point`). `SampleFormMixin` and `MeasurementFormMixin` include `LocationFormMixin`, which puts this input in place of the three model fields. `LocationField(full=False)` asks for the point alone, as an organization's form does.

## In files and the API

A type whose fields list `location` has four columns in its file instead of one: `latitude`, `longitude`, `location_elevation` and `location_uncertainty`. They come last in the order of columns. An export writes a placed record as `49.0094,8.4115,112.5,25` and an unplaced one as four empty cells, and a measurement never writes its sample's place. An import reads the cells under the input's own rules:

```text
Name,Core number,Latitude,Longitude,Location elevation,Location uncertainty
Core 14,C-14,49.0094,8.4115,112.5,25
Core 15,C-15,,,,
```

A file without the four columns leaves every place as it was, and a file with some of them changes only those. An empty cell clears the value, and clearing a point clears the elevation and uncertainty with it, so a file that empties both coordinates of a record that holds either must carry those columns too. A row the input would refuse is a problem of the check, with the input's own message, and the file is not imported:

```python
{"column": "location", "message": "Enter both coordinates, or neither."}
```

The API returns a sample's and a measurement's place as `location`, a GeoJSON `Point` with the longitude first and the elevation as a third coordinate, and `location_uncertainty` beside it, because GeoJSON has no place for it. A record with no place returns `null` for both. All three fields are read-only, and a request that sends one leaves the place as it was.

```json
{
  "location": {"type": "Point", "coordinates": [8.4115, 49.0094, 112.5]},
  "location_uncertainty": 25.0
}
```

## Organizations on a map

An organization's point is a plain `location`, so `Organization.objects.inside(box)` finds it like a sample, and `lat` and `lon` read it. It has no elevation or uncertainty. A form of your own sets it with [a `LocationField` of one point](../how-to/place-an-organization-on-a-map.md). The [import and export guide](import-and-export.md) follows the same columns into a file.
