from fairdm.core.sample.models import Sample

from .models import Loan


def requests_a_viewer_may_see(borrower, viewer):
    """The borrower's requests, for the samples the viewer may see."""
    samples = Sample.all_objects.visible_to(viewer).values("pk")
    return Loan.objects.filter(borrower=borrower, sample__in=samples)
