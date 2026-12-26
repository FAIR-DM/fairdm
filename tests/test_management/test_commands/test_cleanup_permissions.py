"""Tests for the ``cleanup_permissions`` management command."""

from io import StringIO

import pytest
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management import call_command

from tests.registry_models.models import ConcreteMeasurement, ProxyMeasurement


def run(*arguments) -> str:
    out = StringIO()
    call_command("cleanup_permissions", *arguments, stdout=out)
    return out.getvalue()


def permission(codename: str, model) -> Permission:
    return Permission.objects.get(
        codename=codename,
        content_type=ContentType.objects.get_for_model(model, for_concrete_model=False),
    )


@pytest.fixture
def stale_permission(db):
    return Permission.objects.create(
        codename="removed_from_meta",
        name="Can no longer be declared",
        content_type=ContentType.objects.get_for_model(ConcreteMeasurement),
    )


@pytest.mark.django_db
class TestCleanupPermissions:
    def test_a_proxy_models_own_permissions_survive(self):
        view_proxy = permission("view_proxymeasurement", ProxyMeasurement)

        run()

        assert Permission.objects.filter(pk=view_proxy.pk).exists()

    def test_the_permissions_django_adminactions_creates_survive(self):
        adminactions = list(
            Permission.objects.filter(codename__startswith="adminactions_")
        )
        assert adminactions, "the test database holds no adminactions permissions"

        run()

        remaining = Permission.objects.filter(codename__startswith="adminactions_")
        assert set(remaining) == set(adminactions)

    def test_a_permission_no_model_declares_is_deleted(self, stale_permission):
        output = run()

        assert not Permission.objects.filter(pk=stale_permission.pk).exists()
        assert stale_permission.codename in output

    def test_dry_run_lists_a_stale_permission_and_deletes_nothing(
        self, stale_permission
    ):
        output = run("--dry-run")

        assert Permission.objects.filter(pk=stale_permission.pk).exists()
        assert stale_permission.codename in output
