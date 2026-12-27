"""Examples for the Location reference page."""


def create_core(dataset):
    from django.contrib.gis.geos import Point
    from sediments.models import SedimentSample

    return SedimentSample.objects.create(
        name="Core 14",
        core_number="C-14",
        dataset=dataset,
        location=Point(8.4115, 49.0094, srid=4326),
        location_elevation=112.5,
        location_uncertainty=25,
    )


def station_options():
    from fairdm.contrib.location.db import geography_index, location_constraints

    # The two lists a model of your own puts in its Meta
    indexes = [geography_index("station_location_geog_idx")]
    constraints = location_constraints()
    return indexes, constraints


def find_cores():
    from django.contrib.gis.geos import Point
    from django.contrib.gis.measure import D
    from sediments.models import SedimentSample

    karlsruhe = Point(8.4037, 49.0069, srid=4326)
    near = SedimentSample.objects.within_distance(karlsruhe, D(km=5))
    nearest = SedimentSample.objects.nearest(karlsruhe).first()
    return [core.core_number for core in near], round(nearest.distance.m)
    # (["C-14"], 635)


def effective_location(measurement):
    found = measurement.effective_location_for(None)
    return found.source, found.point.y
    # ("sample", 49.0094)


def coverage(dataset):
    box = dataset.spatial_coverage(None)
    return box.west, box.south, box.east, box.north
    # (8.4115, 47.3769, 8.5417, 49.0094)


def clean_location():
    from fairdm.contrib.location.forms import LocationField

    location = LocationField().clean(["49.0094", "8.4115", "112", "5"])
    return location.point.srid, location.elevation, location.uncertainty
    # (4326, 112.0, 5.0)


def spatial_helpers():
    from django.contrib.gis.geos import Point

    from fairdm.contrib.location.managers import Spatial

    box = Spatial.polygon((170, -20, -170, -10))
    point = Spatial.point(Point(8.4037, 49.0069))
    distance = Spatial.distance(500)
    return type(box).__name__, point.srid, distance.m
    # ("MultiPolygon", 4326, 500.0)


def location_columns():
    from fairdm.contrib.location.resources import LOCATION_COLUMNS, location_fields

    return LOCATION_COLUMNS, list(location_fields())
    # (("latitude", "longitude", "location_elevation", "location_uncertainty"), ...)
