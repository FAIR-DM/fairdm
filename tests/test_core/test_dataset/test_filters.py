"""Tests for ``DatasetFilter`` in ``fairdm.core.dataset.filters``."""

import pytest
from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory
from licensing.models import License

from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.core.dataset.filters import DatasetFilter
from fairdm.core.dataset.models import Dataset
from fairdm.factories import (
    ContributionFactory,
    DatasetFactory,
    ProjectFactory,
    UserFactory,
)
from fairdm.utils.choices import Visibility


@pytest.mark.django_db
class TestLicenseFilter:
    def test_filter_by_license_exact_match(self):
        cc_by = License.objects.get(name="CC BY 4.0")
        cc0 = License.objects.get(name="CC0 1.0")

        match = DatasetFactory(license=cc_by, project=None)
        DatasetFactory(license=cc0, project=None)

        # `DatasetFactory()` defaults to PRIVATE, which the default manager would
        # exclude before the filter runs, hence `all_objects` throughout.
        filterset = DatasetFilter(
            data={"license": cc_by.id}, queryset=Dataset.all_objects.all()
        )

        assert filterset.is_valid()
        assert list(filterset.qs) == [match]


@pytest.mark.django_db
class TestProjectFilter:
    def request_for(self, user=None):
        request = RequestFactory().get("/")
        request.user = user or AnonymousUser()
        return request

    def test_two_ticked_projects_narrow_the_list_to_the_datasets_of_either(self):
        project1, project2, project3 = (
            ProjectFactory(visibility=Visibility.PUBLIC) for _ in range(3)
        )
        wanted = [
            DatasetFactory(project=project1),
            DatasetFactory(project=project2),
        ]
        DatasetFactory(project=project3)

        filterset = DatasetFilter(
            data={"project": [project1.id, project2.id]},
            queryset=Dataset.all_objects.all(),
            request=self.request_for(),
        )

        assert filterset.is_valid(), filterset.errors
        assert set(filterset.qs) == set(wanted)

    def test_a_private_project_is_refused_even_to_a_member(self):
        member = UserFactory()
        private = ProjectFactory()
        ContributionFactory(
            content_object=private, contributor=member, level=ContributionLevel.EDIT
        )

        filterset = DatasetFilter(
            data={"project": [private.id]},
            queryset=Dataset.all_objects.all(),
            request=self.request_for(member),
        )

        assert not filterset.is_valid()
        assert "project" in filterset.errors


@pytest.mark.django_db
class TestOfferedFilters:
    def test_it_offers_no_description_type_or_date_type_filter(self):
        offered = DatasetFilter().form.fields

        assert "description_type" not in offered
        assert "date_type" not in offered
