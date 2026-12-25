from crispy_forms.layout import Layout
from django.db.models import Value
from django.utils.translation import gettext_lazy as _
from mvp_forms.layout import ToolbarDropdown

from fairdm import plugins
from fairdm.core.sample.models import Sample
from fairdm.plugins import Plugin
from fairdm.views import FairDMListView

from .access import can_edit, on_the_team
from .filters import LoanFilter
from .models import Loan
from .pages import LoanDecision, LoanRequest


@plugins.register(Sample, label=_("Loans"), icon="share", order=500)
class Loans(Plugin, FairDMListView):
    """List who has asked to borrow the sample, for the sample's team."""

    model = Loan
    page_title = _("Loans")
    empty_state_heading = _("Nobody has asked to borrow this sample")
    empty_state_message = None
    filterset_class = LoanFilter
    filter_layout = Layout(ToolbarDropdown("status"))
    check = staticmethod(on_the_team)
    extra_views = [LoanRequest, LoanDecision]

    def get_queryset(self):
        loans = Loan.objects.filter(sample=self.base_object)
        decides = can_edit(self.request, self.base_object)
        return loans.select_related("borrower", "sample").annotate(
            can_decide=Value(decides)
        )
