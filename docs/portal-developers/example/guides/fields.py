"""The code the fields guide shows, one group for each of its sections.

Each group's imports sit directly above it, so the guide can show a group with them.
"""
# ruff: noqa: E402, F811 - each group of the guide starts with its own imports

from quantityfield.units import ureg


def give_the_depth_in_centimetres(sample):
    """Record a depth of 120 cm, which the field stores as 1.2 metres."""
    sample.depth = 120 * ureg.centimeter
    sample.save()
    sample.refresh_from_db()
    return sample.depth  # 1.2 meter


from sediments.models import SedimentSample

A_YEAR = "1987"
A_YEAR_AND_MONTH = "1987-06"
A_FULL_DATE = "1987-06-14"


def date_the_sample(sample, collected_on):
    """Record when a sample was collected, as precisely as anyone knows it."""
    sample.collected_on = collected_on
    sample.save()
    sample.refresh_from_db()
    return sample.collected_on


def samples_collected_since_1990():
    """The sediment samples collected in 1990 or later."""
    return SedimentSample.all_objects.filter(collected_on__gte="1990")


from sediments.models import SEDIMENT_TEXTURE, SedimentSample


def describe_as_clay(sample):
    """Give a sample the texture clay, and read the term back."""
    sample.texture_id = f"{SEDIMENT_TEXTURE}/clay"
    sample.save()
    # "https://vocab.example.org/sediment-texture/clay" and "Clay"
    return sample.get_texture_uri(), sample.get_texture_label()


def clay_samples():
    """The sediment samples whose texture is clay."""
    return SedimentSample.all_objects.filter(texture=f"{SEDIMENT_TEXTURE}/clay")


from django.contrib.gis.geos import Point


def place_the_sample(sample):
    """Record where a sample was taken, longitude first."""
    sample.location = Point(8.4115, 49.0094, srid=4326)
    sample.location_elevation = 112
    sample.location_uncertainty = 5
    sample.save()


from sediments.models import GrainSizeMeasurement

from fairdm.core.measurement.config import BaseMeasurementConfiguration


class FieldReadingConfig(BaseMeasurementConfiguration):
    """A grain size registration whose measurements record a location of their own."""

    model = GrainSizeMeasurement
    fields = [*BaseMeasurementConfiguration.fields, "location", "method", "value"]


from django.contrib.gis.geos import Point
from django.contrib.gis.measure import D
from sediments.models import GrainSizeMeasurement, SedimentSample

SITE = Point(8.4037, 49.0069, srid=4326)


def samples_within_5_km():
    """The sediment samples taken within 5 km of the site."""
    return SedimentSample.all_objects.within_distance(SITE, D(km=5))


def samples_in_the_box():
    """The sediment samples inside a box given as west, south, east, north."""
    return SedimentSample.all_objects.inside((8.0, 47.0, 9.0, 48.0))


def grain_sizes_nearest_the_site(request):
    """The grain size measurements the viewer may see, nearest the site first."""
    return GrainSizeMeasurement.all_objects.nearest(SITE, user=request.user)
