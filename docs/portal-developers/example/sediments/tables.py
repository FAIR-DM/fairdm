import django_tables2 as tables

from fairdm.contrib.collections.tables import MeasurementTable

from .models import GrainSizeMeasurement


class GrainSizeMeasurementTable(MeasurementTable):
    value = tables.Column(verbose_name="Median grain size")

    class Meta(MeasurementTable.Meta):
        model = GrainSizeMeasurement
        fields = ["id", "dataset", "name", "sample", "method", "value"]

    def render_value(self, record):
        return str(record)
