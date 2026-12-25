from fairdm.core.measurement.managers import MeasurementQuerySet


class GrainSizeQuerySet(MeasurementQuerySet):
    """Queries on grain size measurements that a page or a report repeats."""

    def by_method(self, method):
        return self.filter(method__iexact=method)

    def with_uncertainty(self):
        return self.exclude(uncertainty__isnull=True)
