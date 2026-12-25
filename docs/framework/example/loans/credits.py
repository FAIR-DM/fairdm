from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.core.vocabularies import CONTRIBUTOR_ROLES

from .models import Loan

ARCHIVIST = f"{CONTRIBUTOR_ROLES}/storage"


def credit_the_archivist(loan, decider):
    """Credit the person who decided a loan as an archivist of the sample.

    A person already on the sample keeps their level and place and gains the role.
    """
    return Crediting(loan.sample).credit(decider, roles=[ARCHIVIST])


def lend(loan, decider):
    """Approve a loan and credit the person who approved it."""
    loan.status = Loan.Status.APPROVED
    loan.save(update_fields=["status"])
    return credit_the_archivist(loan, decider)
