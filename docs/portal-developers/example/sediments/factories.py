from decimal import Decimal

import factory

from fairdm.factories import MeasurementFactory, SampleFactory

from .models import GrainSizeMeasurement, SedimentSample


class SedimentSampleFactory(SampleFactory):
    class Meta:
        model = SedimentSample

    core_number = factory.Sequence(lambda n: f"C-{n}")
    depth = factory.Faker("pyfloat", min_value=0, max_value=30, right_digits=2)
    collected_on = factory.Faker("year")

    class Params:
        undated = factory.Trait(collected_on=None)


class GrainSizeMeasurementFactory(MeasurementFactory):
    class Meta:
        model = GrainSizeMeasurement

    sample = factory.SubFactory(
        SedimentSampleFactory, dataset=factory.SelfAttribute("..dataset")
    )
    method = "laser diffraction"
    value = factory.LazyFunction(lambda: Decimal("48.25"))
