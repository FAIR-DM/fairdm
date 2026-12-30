from rest_framework.filters import OrderingFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ReadOnlyModelViewSet

from fairdm.api.viewsets import under_heading
from fairdm.contributors.choices import ContributionLevel
from fairdm.core.sample.models import Sample

from .models import Loan
from .serializers import LoanSerializer


@under_heading("Loans", ("list", "retrieve"))
class LoanViewSet(ReadOnlyModelViewSet):
    """Loans of the samples the caller is on the team of."""

    serializer_class = LoanSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [OrderingFilter]
    ordering_fields = ["requested", "status"]

    def get_queryset(self):
        samples = Sample.all_objects.accessible_to(
            self.request.user, ContributionLevel.VIEW
        )
        return Loan.objects.filter(sample__in=samples.values("pk")).select_related(
            "sample", "borrower"
        )
