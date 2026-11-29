from django.apps import AppConfig


class OnboardingConfig(AppConfig):
    name = "fairdm.contrib.onboarding"
    label = "onboarding"
    verbose_name = "Signing up"

    def ready(self):
        from . import menus  # noqa: F401
