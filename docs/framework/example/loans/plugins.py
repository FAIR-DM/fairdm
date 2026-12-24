from django.utils.translation import gettext_lazy as _

from fairdm import plugins
from fairdm.core.sample.models import Sample
from fairdm.plugins import Plugin, holds_level, reverse
from fairdm.views import FairDMCreateView, FairDMTemplateView, FairDMUpdateView

from .models import Loan


def on_the_team(request, sample):
    """Pass anyone who holds a level on the sample, or on the dataset or project above it."""
    return holds_level(request, "view", sample)


def can_edit(request, sample):
    """Pass anyone who may edit the sample."""
    return holds_level(request, "edit", sample)


def signed_in(request, sample):
    """Pass anyone with an account."""
    return request.user.is_authenticated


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
