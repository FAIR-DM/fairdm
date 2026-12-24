from django.utils.translation import gettext_lazy as _

from fairdm.plugins import Plugin, reverse
from fairdm.views import FairDMCreateView, FairDMUpdateView

from .access import can_edit, signed_in
from .models import Loan


class LoanRequest(Plugin, FairDMCreateView):
    """Ask to borrow the sample."""

    model = Loan
    fields = ["purpose"]
    url_path = "request"
    page_title = _("Request a loan")
    check = staticmethod(signed_in)

    def form_valid(self, form):
        form.instance.sample = self.base_object
        form.instance.borrower = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return self.base_object.get_absolute_url()


class LoanDecision(Plugin, FairDMUpdateView):
    """Approve, decline or close one loan of the sample."""

    model = Loan
    fields = ["status"]
    url_path = "<int:pk>/decide"
    page_title = _("Decide on a loan")
    check = staticmethod(can_edit)

    def get_queryset(self):
        return Loan.objects.filter(sample=self.base_object)

    def get_success_url(self):
        return reverse(self.base_object, "loans")
