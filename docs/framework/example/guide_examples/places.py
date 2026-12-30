"""Placing sediment cores, finding them by area and distance, and reading a place."""


def place_a_core(dataset):
    """Create a core with a place, an elevation and an uncertainty."""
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


def cores_in_an_area_and_near_a_site():
    """Find the cores inside a box and the cores within 5 km of Karlsruhe."""
    from django.contrib.gis.geos import Point
    from django.contrib.gis.measure import D

    from fairdm.core.sample.models import Sample

    zurich = Sample.objects.inside((8.0, 47.0, 9.0, 48.0))  # C-15, at Zurich
    karlsruhe = Sample.objects.within_distance(
        Point(8.4037, 49.0069, srid=4326), D(km=5)
    )  # C-14
    return zurich, karlsruhe


def cores_by_distance():
    """Print each core, the nearest to Karlsruhe first, with its distance."""
    from django.contrib.gis.geos import Point

    from fairdm.core.sample.models import Sample

    karlsruhe = Point(8.4037, 49.0069, srid=4326)
    for sample in Sample.objects.nearest(karlsruhe):
        print(sample.core_number, sample.distance)


def where_a_measurement_is(user, measurement):
    """Find the measurements inside a box and read where one of them is."""
    from fairdm.core.measurement.models import Measurement

    inside = Measurement.all_objects.visible_to(user).inside(
        (8.0, 48.0, 9.0, 50.0), user=user
    )
    found = measurement.effective_location_for(user)
    place = found.source, found.point.y  # ("sample", 49.0094)
    return inside, place


def the_box_around_a_dataset(dataset, user):
    """Read the smallest box that holds the places the viewer may see."""
    box = dataset.spatial_coverage(user)
    edges = box.west, box.south, box.east, box.north
    # (8.4115, 47.3769, 8.5417, 49.0094)
    return edges
