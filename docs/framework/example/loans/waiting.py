from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.core.sample.models import Sample

from .models import Loan


def waiting_for(user):
    """Return the requests still waiting for ``user`` to decide.

    A person decides on the loans of the samples they may edit, so the samples come from the
    same rule the decision page applies. A visitor, and a person who may edit no sample, get none.
    """
    samples = Sample.objects.accessible_to(user, ContributionLevel.EDIT)
    return (
        Loan.objects.filter(
            status=Loan.Status.REQUESTED, sample__in=samples.values("pk")
        )
        .select_related("borrower", "sample")
        .order_by("requested")
    )
