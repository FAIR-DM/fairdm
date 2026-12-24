from django.utils.translation import gettext_lazy as _

from fairdm import plugins
from fairdm.core.sample.models import Sample
from fairdm.plugins import Plugin
from fairdm.views import FairDMTemplateView

from .access import on_the_team
from .pages import LoanDecision, LoanRequest


@plugins.register(Sample, label=_("Loans"), icon="share", order=500)
class Loans(Plugin, FairDMTemplateView):
    """List who has asked to borrow the sample, for the sample's team."""

    template_name = "loans/loans.html"
    page_title = _("Loans")
    check = staticmethod(on_the_team)
    extra_views = [LoanRequest, LoanDecision]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["loans"] = self.base_object.loans.select_related("borrower")
        return context
