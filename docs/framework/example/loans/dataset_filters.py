import django_filters
from mvp.filters import SearchFilter

from fairdm.contrib.autocomplete.fields import DatasetMultipleChoiceField
from fairdm.contrib.autocomplete.filters import RecordMultipleFilter

from .models import Loan


class LoansByDatasetFilter(django_filters.FilterSet):
    """Narrow a list of loans by the dataset of the sample, and search the purpose."""

    q = SearchFilter(fields=["purpose"])
    dataset = RecordMultipleFilter(
        DatasetMultipleChoiceField, field_name="sample__dataset", label="Dataset"
    )

    class Meta:
        model = Loan
        fields = ["dataset"]
