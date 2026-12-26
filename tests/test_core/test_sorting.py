"""The sorts of the lists of records."""

import pytest

from fairdm.contrib.contributors.filters import OrganizationFilter, PersonFilter
from fairdm.core.dataset.filters import DatasetFilter
from fairdm.core.project.filters import ProjectFilter

LISTS = [ProjectFilter, DatasetFilter, PersonFilter, OrganizationFilter]


def sorts(filterset_class):
    options = filterset_class.base_filters["o"].options
    return [(key, str(label)) for key, label, _columns in options]


class TestRecordSort:
    def test_every_list_offers_name_and_date_added_both_ways(self):
        for filterset_class in LISTS:
            keys = {key for key, _label in sorts(filterset_class)}
            assert {"name", "-name", "added", "-added"} <= keys

    def test_projects_and_datasets_offer_the_same_sorts_in_the_same_order(self):
        assert sorts(ProjectFilter) == sorts(DatasetFilter)

    def test_organisations_add_country_to_the_sorts_people_offer(self):
        people = [key for key, _label in sorts(PersonFilter)]
        organisations = [key for key, _label in sorts(OrganizationFilter)]

        assert [key for key in organisations if "country" not in key] == people
        assert {"country", "-country"} <= set(organisations)

    @pytest.mark.parametrize("filterset_class", LISTS)
    def test_every_sort_ends_with_the_primary_key(self, filterset_class):
        for key, _label, columns in filterset_class.base_filters["o"].options:
            assert list(columns)[-1] == "pk", key
