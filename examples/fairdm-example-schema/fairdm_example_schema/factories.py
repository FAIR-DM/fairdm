import factory

from fairdm.factories import MeasurementFactory, SampleFactory

from .models import DensityMeasurement, SnowSample


class SnowSampleFactory(SampleFactory):
    class Meta:
        model = SnowSample

    pit = "Pit A"
    layer_depth = 25


class DensityMeasurementFactory(MeasurementFactory):
    class Meta:
        model = DensityMeasurement

    sample = factory.SubFactory(
        SnowSampleFactory, dataset=factory.SelfAttribute("..dataset")
    )
    method = "density cutter"
