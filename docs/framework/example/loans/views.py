from fairdm.core.sample.models import Sample
from fairdm.views import FairDMListView
from fairdm.views.mixins import RelatedObjectMixin

from .models import Loan


class SampleLoans(RelatedObjectMixin, FairDMListView):
    """List the loans of the sample the address names, at an address of the addon's own."""

    base_model = Sample
    model = Loan
    page_title = "Loans of this sample"

    def get_queryset(self):
        return Loan.objects.filter(sample=self.base_object)
