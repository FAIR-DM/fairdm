"""The examples of the Model fields reference page, each with the imports it needs.

The sediment portal's own types use `QuantityField`, `DecimalQuantityField`,
`PartialDateField` and `ConceptField`. The other field types are declared here on
abstract models, which a sample or measurement type can extend. A comment naming the
entry opens each example, so the page can show one whole.
"""

# ruff: noqa: E402, F811

# Quantity fields

from quantityfield.units import ureg


def store_depth(sample):
    sample.depth = 120 * ureg.centimeter
    sample.save()
    sample.refresh_from_db()
    return sample.depth  # 1.2 meter


# QuantityField

from fairdm.db import models


class CoreDepth(models.Model):
    depth = models.QuantityField("meter", unit_choices=["centimeter", "foot"])

    class Meta:
        abstract = True


# DecimalQuantityField

from fairdm.db import models


class MedianGrainSize(models.Model):
    value = models.DecimalQuantityField("micrometer", max_digits=10, decimal_places=2)

    class Meta:
        abstract = True


# IntegerQuantityField

from fairdm.db import models


class StorageTime(models.Model):
    storage_time = models.IntegerQuantityField("day")

    class Meta:
        abstract = True


# BigIntegerQuantityField

from fairdm.db import models


class DepositAge(models.Model):
    age = models.BigIntegerQuantityField("year")

    class Meta:
        abstract = True


# PositiveIntegerQuantityField

from fairdm.db import models


class GrainCount(models.Model):
    grains_counted = models.PositiveIntegerQuantityField("dimensionless")

    class Meta:
        abstract = True


# PartialDateField

from sediments.models import SedimentSample


def date_samples(year_only, month_known, full_date):
    year_only.collected_on = "1987"  # a year
    month_known.collected_on = "1987-06"  # a year and month
    full_date.collected_on = "1987-06-14"  # a full date
    for sample in (year_only, month_known, full_date):
        sample.save()
    # The two samples whose recorded date reaches June 1987 or later
    return SedimentSample.all_objects.filter(collected_on__gte="1987-06")


# ConceptField

from sediments.models import SEDIMENT_TEXTURE


def describe_texture(sample):
    sample.texture_id = f"{SEDIMENT_TEXTURE}/clay"
    sample.save()
    label = sample.texture.display_label()  # "Clay", in the reader's language
    address = sample.get_texture_uri()  # the concept's address
    return label, address


# MultiConceptField declared

from controlled_vocabularies.fields import MultiConceptField
from sediments.models import SEDIMENT_TEXTURE

from fairdm.db import models


class Textures(models.Model):
    textures = MultiConceptField(vocabulary=SEDIMENT_TEXTURE, blank=True)

    class Meta:
        abstract = True


# MultiConceptField used

from controlled_vocabularies.models import Record
from sediments.models import SEDIMENT_TEXTURE


def add_keywords(sample):
    clay = Record.objects.get(uri=f"{SEDIMENT_TEXTURE}/clay")
    silt = Record.objects.get(uri=f"{SEDIMENT_TEXTURE}/silt")
    sample.keywords.add(clay, silt)
    # each concept's label, in the reader's language
    return sample.get_keywords_labels()
