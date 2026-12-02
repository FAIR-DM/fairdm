"""App configuration for onboarding."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class FairDMOnboardingConfig(AppConfig):
    """Configuration for the onboarding app."""

    name = "fairdm.contrib.onboarding"
    label = "onboarding"
    verbose_name = _("Onboarding")

    def ready(self):
        """Connect the receivers of allauth's sign-up signals and add the menu."""
        from . import menus, signals  # noqa: F401
