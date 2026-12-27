"""Tests for the fixture upload in the administration."""

import json

import pytest
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from fairdm.factories import PersonFactory
from fairdm.portal_roles import PortalRoles

GROUP_FIXTURE = json.dumps(
    [{"model": "auth.group", "pk": 9001, "fields": {"name": "Loaded group"}}]
)


def post_fixture(client):
    return client.post(
        reverse("admin:upload_fixture"),
        {"fixture_file": SimpleUploadedFile("groups.json", GROUP_FIXTURE.encode())},
    )


@pytest.mark.django_db
class TestFixtureUploadView:
    def test_a_superuser_loads_a_fixture_in_development(self, client, admin_user):
        client.force_login(admin_user)

        assert client.get(reverse("admin:upload_fixture")).status_code == 200
        response = post_fixture(client)

        assert response.status_code == 302
        assert Group.objects.filter(name="Loaded group").exists()

    @pytest.mark.parametrize("method", ["get", "post"])
    def test_a_superuser_is_refused_in_production(
        self, client, admin_user, settings, method
    ):
        settings.DJANGO_ENV = "production"
        client.force_login(admin_user)

        if method == "get":
            response = client.get(reverse("admin:upload_fixture"))
        else:
            response = post_fixture(client)

        assert response.status_code == 403
        assert not Group.objects.filter(name="Loaded group").exists()

    def test_a_role_holder_who_is_not_a_superuser_is_refused_not_sent_to_sign_in(
        self, client
    ):
        PortalRoles.reconcile()
        person = PersonFactory(password="password")
        person.groups.add(Group.objects.get(name=PortalRoles.PORTAL_ADMINISTRATOR.name))
        client.force_login(person)

        response = post_fixture(client)

        assert response.status_code == 403
        assert not Group.objects.filter(name="Loaded group").exists()
