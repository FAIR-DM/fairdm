"""App configuration for contributors."""

from django.apps import AppConfig, apps
from django.utils.translation import gettext_lazy as _


class ContributorsConfig(AppConfig):
    """Configuration for the contributors app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "fairdm.contributors"
    label = "contributors"
    verbose_name = _("Community")

    def ready(self):
        """Connect the receivers for claiming, the shipped portal roles and the weekly refresh."""
        from allauth.account.signals import email_confirmed, user_signed_up
        from allauth.socialaccount.signals import (
            social_account_added,
            social_account_removed,
        )
        from django.contrib.auth.models import Group
        from django.db.models.signals import post_migrate, pre_delete, pre_save
        from hijack.signals import hijack_ended, hijack_started

        from .receivers import (
            refuse_shipped_role_deletion,
            refuse_shipped_role_rename,
            seed_refresh_task,
        )
        from .signals import (
            claim_verified_sign_up,
            handle_email_confirmed,
            link_orcid_on_connect,
            record_impersonation_ended,
            record_impersonation_started,
            unlink_orcid_on_disconnect,
        )

        email_confirmed.connect(handle_email_confirmed)
        user_signed_up.connect(
            claim_verified_sign_up, dispatch_uid="contributors.claim_verified_sign_up"
        )
        hijack_started.connect(
            record_impersonation_started,
            dispatch_uid="contributors.record_impersonation_started",
        )
        hijack_ended.connect(
            record_impersonation_ended,
            dispatch_uid="contributors.record_impersonation_ended",
        )
        social_account_added.connect(
            link_orcid_on_connect, dispatch_uid="contributors.link_orcid_on_connect"
        )
        social_account_removed.connect(
            unlink_orcid_on_disconnect,
            dispatch_uid="contributors.unlink_orcid_on_disconnect",
        )
        pre_delete.connect(
            refuse_shipped_role_deletion,
            sender=Group,
            dispatch_uid="contributors.refuse_shipped_role_deletion",
        )
        pre_save.connect(
            refuse_shipped_role_rename,
            sender=Group,
            dispatch_uid="contributors.refuse_shipped_role_rename",
        )
        post_migrate.connect(
            seed_refresh_task,
            sender=apps.get_app_config("django_celery_beat"),
            dispatch_uid="contributors.seed_refresh_task",
        )
