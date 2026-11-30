from django.apps import AppConfig


class OnboardingConfig(AppConfig):
    name = "fairdm.contrib.onboarding"
    label = "onboarding"
    verbose_name = "Signing up"

    def ready(self):
        from . import menus, signals  # noqa: F401

        # FAKED: allauth's test provider stands in for ORCID on the dev server, so its button
        # on allauth's sign-in and sign-up pages says ORCID.
        from django.conf import settings

        if "allauth.socialaccount.providers.dummy" in settings.INSTALLED_APPS:
            from allauth.socialaccount.providers.dummy.provider import DummyProvider

            DummyProvider.name = "ORCID"
