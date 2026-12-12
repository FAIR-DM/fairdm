"""The API address of a person and of an organization."""

import pytest

from fairdm.contrib.contributors.models import Contributor
from fairdm.factories import OrganizationFactory, PersonFactory


@pytest.mark.django_db
class TestContributorGetApiUrl:
    def test_a_person_gives_their_own_address(self):
        person = PersonFactory.create()

        assert person.get_api_url() == f"/api/v1/people/{person.uuid}/"

    def test_an_organization_gives_its_own_address(self):
        organization = OrganizationFactory.create()

        assert (
            organization.get_api_url() == f"/api/v1/organizations/{organization.uuid}/"
        )

    def test_a_contributor_read_through_its_base_class_gives_its_real_address(self):
        person = PersonFactory.create()

        assert (
            Contributor.objects.get(pk=person.pk).get_api_url() == person.get_api_url()
        )

    def test_the_bare_base_class_gives_no_address(self):
        assert Contributor.objects.create(name="bare").get_api_url() is None
