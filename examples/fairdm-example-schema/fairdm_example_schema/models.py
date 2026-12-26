from django.core.validators import MinValueValidator

from fairdm.core.measurement.models import Measurement
from fairdm.core.sample.models import Sample
from fairdm.db import models


class SnowSample(Sample):
    """A sample of snow taken from one layer of a snow pit."""

    pit = models.CharField(
        max_length=50,
        help_text="The name of the snow pit the sample was taken from.",
    )
    layer_depth = models.QuantityField(
        "centimeter",
        validators=[MinValueValidator(0)],
        null=True,
        blank=True,
        help_text="Depth of the layer below the snow surface.",
    )

    class Meta:
        verbose_name = "snow sample"
        verbose_name_plural = "snow samples"


class DensityMeasurement(Measurement):
    """The density of a snow sample."""

    method = models.CharField(
        max_length=50,
        help_text="How the density was measured, such as a density cutter.",
    )
    value = models.DecimalQuantityField(
        "kilogram / meter ** 3",
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="The density of the snow.",
    )
    uncertainty = models.DecimalQuantityField(
        "kilogram / meter ** 3",
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="The uncertainty of the density.",
    )

    class Meta:
        verbose_name = "density measurement"
        verbose_name_plural = "density measurements"
