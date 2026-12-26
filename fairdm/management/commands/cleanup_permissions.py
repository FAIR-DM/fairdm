"""Management command that removes permission rows no model declares."""

from django.apps import apps
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand, CommandParser


class Command(BaseCommand):
    """Delete permissions that no model declares and no installed package creates."""

    help = (
        "Remove any permissions not defined in models' default_permissions or "
        "Meta.permissions, or created by django-adminactions."
    )

    def add_arguments(self, parser: CommandParser) -> None:
        """Add the ``--dry-run`` option."""
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="List the stale permissions and delete nothing.",
        )

    def handle(self, *args, **options) -> None:
        """Find the stale permissions, and delete them unless this is a dry run."""
        self.stdout.write(self.style.WARNING("Scanning for unused permissions..."))

        expected = self._expected_permissions()
        stale_perms = [
            perm
            for perm in Permission.objects.select_related("content_type")
            if (perm.content_type_id, perm.codename) not in expected
        ]

        if not stale_perms:
            self.stdout.write(self.style.SUCCESS("No stale permissions found."))
            return

        self.stdout.write(f"Found {len(stale_perms)} stale permissions:")
        for perm in stale_perms:
            self.stdout.write(f"  {perm.content_type.app_label}.{perm.codename}")

        if options["dry_run"]:
            self.stdout.write("Dry run: nothing was deleted.")
            return

        deleted_count, _ = Permission.objects.filter(
            id__in=[p.id for p in stale_perms]
        ).delete()

        self.stdout.write(
            self.style.SUCCESS(f"Deleted {deleted_count} stale permissions.")
        )

    @staticmethod
    def _expected_permissions() -> set[tuple[int, str]]:
        """Return ``(content type id, codename)`` for each permission that should exist.

        Django gives a proxy model its own content type, so each model is looked up
        under its own, not its concrete model's. django-adminactions adds one permission
        per action to the concrete model's content type, without declaring it in any
        ``Meta``.

        Returns:
            The permissions the installed models and packages create.
        """
        expected = set()
        adminactions_installed = apps.is_installed("adminactions")
        if adminactions_installed:
            from adminactions.actions import actions
            from adminactions.perms import get_permission_codename

        for model in apps.get_models():
            opts = model._meta
            content_type = ContentType.objects.get_for_model(
                model, for_concrete_model=False
            )

            for default_action in opts.default_permissions:
                expected.add((content_type.id, f"{default_action}_{opts.model_name}"))

            for codename, _ in opts.permissions:
                expected.add((content_type.id, codename))

            if adminactions_installed:
                concrete_type = ContentType.objects.get_for_model(model)
                for admin_action in actions:
                    # Each action function carries the permission it needs as an
                    # attribute, which the stubs do not declare.
                    perm = admin_action.base_permission  # type: ignore[attr-defined]
                    codename = get_permission_codename(perm, opts)
                    expected.add((concrete_type.id, codename[:100]))

        return expected
