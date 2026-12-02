"""Tests for the organisation forms."""

import pytest
from django.contrib.gis.geos import Point

from fairdm.contrib.contributors.forms.organization import OrganizationProfileForm
from fairdm.factories import OrganizationFactory
from fairdm.utils.location.forms import LocationField


@pytest.mark.django_db
class TestOrganizationProfileForm:
    def test_the_location_is_a_point_only_input(self):
        field = OrganizationProfileForm().fields["location"]

        assert isinstance(field, LocationField)
        assert field.full is False

    def test_the_point_typed_is_saved(self):
        organization = OrganizationFactory(location=None)
        form = OrganizationProfileForm(
            data={
                "name": organization.name,
                "country": "DE",
                "location_first": "48.9353",
                "location_second": "8.4021",
            },
            instance=organization,
        )
        assert form.is_valid(), form.errors

        form.save()

        organization.refresh_from_db()
        assert organization.location.equals(Point(8.4021, 48.9353, srid=4326))
