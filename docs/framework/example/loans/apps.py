from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class LoansConfig(AppConfig):
    name = "loans"
    verbose_name = _("Loans")

    def ready(self):
        from fairdm.api.router import fairdm_api_router

        from . import merging  # noqa: F401
        from .api import LoanViewSet

        fairdm_api_router.register(r"loans", LoanViewSet, basename="loan")
