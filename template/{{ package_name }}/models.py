"""An example sample type and measurement type.

Replace them with the samples and measurements your community records, then run
`python manage.py makemigrations` to describe the change in a migration.
"""

from fairdm.core.measurement.models import Measurement
from fairdm.core.sample.models import Sample
from fairdm.db import models


class RockSample(Sample):
    """A rock collected in the field."""

    rock_type = models.CharField(max_length=100)
    collection_date = models.DateField()
    weight_grams = models.FloatField(null=True, blank=True)

    class Meta:
        verbose_name = "Rock Sample"
        verbose_name_plural = "Rock Samples"


class DensityMeasurement(Measurement):
    """The density of a rock sample."""

    value = models.FloatField(help_text="Density in grams per cubic centimetre.")
    uncertainty = models.FloatField(null=True, blank=True)
    method = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = "Density Measurement"
        verbose_name_plural = "Density Measurements"
