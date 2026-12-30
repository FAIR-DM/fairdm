"""The examples of the Measurement reference page, each with the imports it needs.

A comment naming the entry opens each example, so the page can show one whole.
"""

# ruff: noqa: E402, F811

# Fields

from sediments.models import GrainSizeMeasurement


def create_measurement(sample):
    measurement = GrainSizeMeasurement.objects.create(
        name="Run 1",
        sample=sample,
        dataset=sample.dataset,
        method="laser diffraction",
        value=48.25,
    )
    # sample.measurements.all() holds every measurement made on the sample,
    # each as its own type.
    return measurement


# Class attributes

from sediments.models import GrainSizeMeasurement


def measurement_date_types():
    # "https://w3id.org/fairdm/vocabularies/date-types/measurement"
    return GrainSizeMeasurement.DATE_TYPES


# Descriptions, dates and identifiers

from fairdm.core.measurement.models import MeasurementDate
from fairdm.core.vocabularies import DATE_TYPES


def date_setup(measurement):
    MeasurementDate.objects.create(
        related=measurement, type_id=f"{DATE_TYPES}/setup", value="2025-06"
    )
    return measurement.dates.get().value  # a partial date, June 2025


# Measurement.get_value()


def result_of(measurement):
    return measurement.get_value()  # 48.25 micrometer, plus or minus 0.50


# Measurement.print_value()


def printed_result_of(measurement):
    return measurement.print_value()  # "48.25 ± 0.50 μm"


# Measurement.__str__()


def name_of(measurement):
    return str(measurement)  # "48.25 ± 0.50 μm", or "Run 1" with no value


# Measurement.effective_location_for()


def where_made(measurement, user):
    located = measurement.effective_location_for(user)
    # "sample" when the measurement has no location of its own
    return located.source if located else None


# Measurement.get_absolute_url()


def overview_address(measurement):
    return measurement.get_absolute_url()  # the measurement's overview page


# MeasurementQuerySet.with_related()

from sediments.models import GrainSizeMeasurement


def measurements_with_credits():
    return GrainSizeMeasurement.objects.with_related()


# MeasurementQuerySet.with_metadata()

from sediments.models import GrainSizeMeasurement


def measurements_with_metadata():
    return GrainSizeMeasurement.objects.with_metadata()


# MeasurementQuerySet.with_effective_location()

from sediments.models import GrainSizeMeasurement


def measurements_located_for(user):
    # each carries .effective_location, a point or None
    return GrainSizeMeasurement.objects.with_effective_location(user)


# MeasurementQuerySet.inside()

from sediments.models import GrainSizeMeasurement


def measurements_around_karlsruhe(user):
    # (west, south, east, north), in degrees
    return GrainSizeMeasurement.objects.inside((8.3, 48.9, 8.5, 49.1), user=user)


# MeasurementQuerySet.within_distance()

from django.contrib.gis.geos import Point
from sediments.models import GrainSizeMeasurement


def measurements_near_the_lab(user):
    site = Point(8.4037, 49.0069, srid=4326)
    return GrainSizeMeasurement.objects.within_distance(site, 5_000, user=user)


# MeasurementQuerySet.nearest()

from django.contrib.gis.geos import Point
from sediments.models import GrainSizeMeasurement


def measurements_by_distance(user):
    site = Point(8.4037, 49.0069, srid=4326)
    return GrainSizeMeasurement.objects.nearest(site, user=user)  # with .distance


# MeasurementQuerySet.published()

from sediments.models import GrainSizeMeasurement


def published_measurements():
    return GrainSizeMeasurement.objects.with_related().published()


# MeasurementQuerySet.released()

from sediments.models import GrainSizeMeasurement


def listed_measurements():
    return GrainSizeMeasurement.all_objects.released()


# MeasurementQuerySet.with_open_parents()

from sediments.models import GrainSizeMeasurement


def measurements_with_open_parents(user):
    return GrainSizeMeasurement.all_objects.with_open_parents(
        user
    )  # each carries .dataset_open and .sample_open


# MeasurementQuerySet.visible_to()

from sediments.models import GrainSizeMeasurement


def measurements_for(user):
    return GrainSizeMeasurement.all_objects.visible_to(user)


# MeasurementQuerySet.with_level()

from sediments.models import GrainSizeMeasurement

from fairdm.contributors.choices import ContributionLevel


def measurements_user_edits(user):
    return GrainSizeMeasurement.all_objects.with_level(user, ContributionLevel.EDIT)


# MeasurementQuerySet.accessible_to()

from sediments.models import GrainSizeMeasurement

from fairdm.contributors.choices import ContributionLevel


def measurements_user_may_edit(user):
    return GrainSizeMeasurement.all_objects.accessible_to(user, ContributionLevel.EDIT)


# MeasurementQuerySet.instance_of()

from sediments.models import GrainSizeMeasurement

from fairdm.core.measurement.models import Measurement


def grain_sizes_among_all():
    return Measurement.objects.instance_of(GrainSizeMeasurement)


# MeasurementQuerySet.not_instance_of()

from sediments.models import GrainSizeMeasurement

from fairdm.core.measurement.models import Measurement


def other_measurements_among_all():
    return Measurement.objects.not_instance_of(GrainSizeMeasurement)


# is_protected_by_publication()

from fairdm.core.inlines import is_protected_by_publication


def protected(measurement):
    return is_protected_by_publication(measurement)
