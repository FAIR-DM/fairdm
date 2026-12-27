"""Application config for the FairDM framework app."""

from django.apps import AppConfig
from django.utils.module_loading import autodiscover_modules

# Imported at module level, not in `ready()`, so the navigation exists regardless of
# which optional apps are installed. `fairdm.menus` imports no models.
from fairdm import menus as _menus  # noqa: F401

# Imported at module level so the checks also run under `manage.py check --deploy`
# when the production-configuration guard in `ready()` is skipped.
from fairdm.conf import checks as conf_checks  # noqa: F401
from fairdm.conf.environment import NON_PRODUCTION_ENVIRONMENTS


class FairDMConfig(AppConfig):
    """Wire the FairDM framework into Django's startup."""

    name = "fairdm"

    def resolved_environment(self) -> str:
        """Return the environment ``fairdm.setup()`` resolved, defaulting to ``production``.

        Returns:
            The value of the ``DJANGO_ENV`` setting.
        """
        from django.conf import settings

        return getattr(settings, "DJANGO_ENV", "production")

    def import_models(self) -> None:
        """Re-check the parler language settings before any model imports parler."""
        # A portal may narrow LANGUAGES after setup() returns. parler validates during
        # this model-import phase, so `ready()` is too late to give FairDM's named error.
        self._check_parler_languages()

        return super().import_models()

    def _check_parler_languages(self) -> None:
        """Raise when ``PARLER_LANGUAGES`` disagrees with ``LANGUAGES``."""
        from django.conf import settings

        from fairdm.conf.checks import raise_on_parler_languages_mismatch

        raise_on_parler_languages_mismatch(
            getattr(settings, "LANGUAGES", []),
            getattr(settings, "PARLER_LANGUAGES", {}),
            getattr(settings, "PARLER_DEFAULT_LANGUAGE_CODE", None),
        )

    def ready(self) -> None:
        """Discover portal config and plugin modules and install FairDM's startup hooks."""
        autodiscover_modules("config")
        autodiscover_modules("plugins")

        self.load_celery_app()

        from django_filters import compat

        # Stops django-filter rendering through crispy forms.
        compat.is_crispy = lambda: False

        self._install_quantity_formatter()

        self._connect_portal_roles_reconciliation()

        self._check_production_configuration()

        # Importing the module connects its receiver, which sets how close a word
        # must be for the search to match it on each database connection.
        from fairdm.db import signals  # noqa: F401
        from fairdm.search import register_kinds

        register_kinds()

        return super().ready()

    @staticmethod
    def load_celery_app() -> None:
        """Make FairDM's Celery application the one every task runs on.

        Creating it sets it as Celery's current application, which is the one each
        ``shared_task`` binds to, so a portal needs no module of its own to load it.
        """
        import fairdm.conf.celery  # noqa: F401

    def _install_quantity_formatter(self) -> None:
        """Install the framework's quantity formatter on the shared pint unit registry."""
        # Done at start-up, not in the template tag module, which Django imports only
        # once a template loads it, so values formatted elsewhere would miss it.
        from quantityfield import settings as qsettings

        from fairdm.utils.units import QuantityFormatter

        ureg = qsettings.DJANGO_PINT_UNIT_REGISTER
        ureg.formatter = QuantityFormatter(registry=ureg)

    def _connect_portal_roles_reconciliation(self) -> None:
        """Reconcile the four portal roles after every ``migrate`` run."""
        # Connected with no sender: `fairdm` precedes the apps whose permissions the
        # roles need, so its own `post_migrate` would fire before those exist.
        from django.db.models.signals import post_migrate

        post_migrate.connect(
            self._reconcile_portal_roles,
            dispatch_uid="fairdm.reconcile_portal_roles",
        )

    @staticmethod
    def _reconcile_portal_roles(**kwargs) -> None:
        """Install the shipped portal roles."""
        from fairdm.portal_roles import PortalRoles

        PortalRoles.reconcile()

    def _check_production_configuration(self) -> None:
        """Refuse to boot on the production baseline when a critical check fails.

        The gate is the composed settings, not an exact match on ``production``, so an
        unrecognised ``DJANGO_ENV`` (``prod``, the empty string) is checked as
        production. Every failure is named in one error. Only checks that read the
        configuration run here, because this runs in every process the portal starts.
        The checks that read the database or run ``gpg`` carry ``DeployTags.web_start``
        and run once per start of the web service.

        Raises:
            SystemCheckError: A production-critical deployment check reported a serious issue.
        """
        from fairdm.conf.checks import DeployTags

        run_serious_checks(DeployTags.production_critical)


def run_serious_checks(tag: str) -> None:
    """Run the deployment checks carrying ``tag`` and stop on a serious issue.

    ``SILENCED_SYSTEM_CHECKS`` is not read, so a portal in production cannot silence
    a check that guards it. A development environment is exempt.

    Args:
        tag: The check tag to run, ``production_critical`` or ``web_start``.

    Raises:
        SystemCheckError: A check reported an error or worse; one error names them all.
    """
    from django.conf import settings
    from django.core.checks.registry import registry
    from django.core.management.base import SystemCheckError

    if getattr(settings, "DJANGO_ENV", "production") in NON_PRODUCTION_ENVIRONMENTS:
        return

    errors = [
        issue
        for issue in registry.run_checks(tags=[tag], include_deployment_checks=True)
        if issue.is_serious()
    ]
    if errors:
        raise SystemCheckError(
            "FairDM production configuration is invalid:\n\n"
            + "\n\n".join(str(error) for error in errors)
        )
