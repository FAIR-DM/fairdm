from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.translation import gettext_lazy as _

from fairdm.views import FairDMListView

from .models import Loan


class MyLoans(LoginRequiredMixin, FairDMListView):
    """List the loans the signed-in person has asked for, across every sample."""

    model = Loan
    page_title = _("My loans")
    empty_state_heading = _("You have not asked to borrow a sample")
    empty_state_message = None

    def get_queryset(self):
        return Loan.objects.filter(borrower=self.request.user).select_related(
            "borrower", "sample"
        )
