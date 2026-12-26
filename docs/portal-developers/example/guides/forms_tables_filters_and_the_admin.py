"""The code the forms, tables, filters and admin guide shows."""

from mvp.filters import SearchFilter
from sediments.filters import GrainSizeMeasurementFilter


class GrainSizeSearchFilter(GrainSizeMeasurementFilter):
    """The grain size filters, with a search box over the method as well."""

    q = SearchFilter(fields=["name", "method"])
