"""The sorts of the lists of records."""

import pytest

from fairdm.contrib.contributors.filters import OrganizationFilter, PersonFilter
from fairdm.core.dataset.filters import DatasetFilter
from fairdm.core.project.filters import ProjectFilter

LISTS = [ProjectFilter, DatasetFilter, PersonFilter, OrganizationFilter]


def options(filterset_class):
    return filterset_class.base_filters["o"].options


def keys(filterset_class):
    return [option[0] for option in options(filterset_class)]


def labels(filterset_class):
    return [str(option[1]) for option in options(filterset_class)]


class TestRecordSort:
    def test_every_list_offers_name_and_date_added_both_ways(self):
        for filterset_class in LISTS:
            assert {"name", "-name", "added", "-added"} <= set(keys(filterset_class))

    def test_projects_and_datasets_offer_the_same_sorts_in_the_same_order(self):
        assert keys(ProjectFilter) == keys(DatasetFilter)
        assert labels(ProjectFilter) == labels(DatasetFilter)

    def test_organisations_add_country_to_the_sorts_people_offer(self):
        organisations = keys(OrganizationFilter)

        assert [key for key in organisations if "country" not in key] == keys(
            PersonFilter
        )
        assert {"country", "-country"} <= set(organisations)

    @pytest.mark.parametrize("filterset_class", LISTS)
    def test_every_sort_ends_with_the_primary_key(self, filterset_class):
        for option in options(filterset_class):
            assert list(option[2])[-1] == "pk", option[0]
