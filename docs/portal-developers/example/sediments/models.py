from controlled_vocabularies.fields import ConceptField
from django.core.validators import MinValueValidator

from fairdm.core.measurement.models import Measurement
from fairdm.core.sample.models import Sample
from fairdm.db import models

SEDIMENT_TEXTURE = "https://vocab.example.org/sediment-texture"


class SedimentSample(Sample):
    """A sediment sample cut from a core."""

    core_number = models.CharField(
        max_length=50,
        help_text="The number printed on the core tube.",
    )
    depth = models.QuantityField(
        "meter",
        validators=[MinValueValidator(0)],
        null=True,
        blank=True,
        help_text="Depth in the core at which the sample was cut.",
    )
    collected_on = models.PartialDateField(
        null=True,
        blank=True,
        help_text="A year, a year and month, or a full date.",
    )
    texture = ConceptField(
        vocabulary=SEDIMENT_TEXTURE,
        null=True,
        blank=True,
        related_name="+",
        help_text="The dominant texture class.",
    )

    class Meta:
        verbose_name = "sediment sample"
        verbose_name_plural = "sediment samples"


class GrainSizeMeasurement(Measurement):
    """The median grain size of a sediment sample."""

    method = models.CharField(
        max_length=50,
        help_text="How the grain size was measured, such as laser diffraction.",
    )
    value = models.DecimalQuantityField(
        "micrometer",
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="The median grain size.",
    )
    uncertainty = models.DecimalQuantityField(
        "micrometer",
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="The uncertainty of the median grain size.",
    )

    class Meta:
        verbose_name = "grain size measurement"
        verbose_name_plural = "grain size measurements"
