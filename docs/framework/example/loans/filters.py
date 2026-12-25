import django_filters
from django.utils.translation import gettext_lazy as _
from mvp.filters import SearchFilter, SortFilter

from .models import Loan


class LoanFilter(django_filters.FilterSet):
    q = SearchFilter(fields=["borrower__name", "purpose"])
    o = SortFilter(
        options=[
            ("newest", _("Newest first"), ["-requested", "-pk"]),
            ("oldest", _("Oldest first"), ["requested", "pk"]),
            ("status", _("Status"), ["status", "-requested", "-pk"]),
        ]
    )

    class Meta:
        model = Loan
        fields = ["status"]
