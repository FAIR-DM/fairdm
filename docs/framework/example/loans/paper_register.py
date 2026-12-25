from fairdm.contrib.contributors.models import Person

from .models import Loan


def record_a_paper_loan(sample, first_name, last_name, purpose):
    """Enter a loan from the lab's paper register, for a borrower with no account.

    The borrower is a ghost: a profile with a name, no email address and no way
    to sign in, which can still be named on the loan.
    """
    borrower = Person.objects.create_unclaimed(
        first_name=first_name, last_name=last_name
    )
    return Loan.objects.create(
        sample=sample,
        borrower=borrower,
        purpose=purpose,
        status=Loan.Status.RETURNED,
    )
