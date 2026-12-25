from fairdm.contrib.plugins.access import can_open
from fairdm.plugins import reverse

from .pages import LoanRequest


def loan_links(request, sample):
    """Find the loan pages the viewer may use on a sample, keyed by what each does.

    A page the viewer would be refused is left out, so the overview draws no control for it.
    """
    if can_open(LoanRequest, request, sample):
        return {"request": reverse(sample, "loans-loan-request")}
    return {}
