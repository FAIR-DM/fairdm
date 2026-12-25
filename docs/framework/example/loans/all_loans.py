from fairdm.contrib.autocomplete.fields import SampleMultipleChoiceField
from fairdm.contrib.autocomplete.filters import RecordMultipleFilter
from fairdm.views import FairDMTableView

from .filters import LoanFilter
from .models import Loan
from .tables import LoanTable


class AllLoansFilter(LoanFilter):
    sample = RecordMultipleFilter(
        SampleMultipleChoiceField, scope="view", field_name="sample"
    )

    class Meta(LoanFilter.Meta):
        fields = ["status", "sample"]


class AllLoans(FairDMTableView):
    """Every loan of the portal, one row each."""

    model = Loan
    table_class = LoanTable
    filterset_class = AllLoansFilter
    toolbar_filters = ["status"]
    page_title = "All loans"
