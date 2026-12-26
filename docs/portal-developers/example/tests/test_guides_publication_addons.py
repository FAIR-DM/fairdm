"""The publication addons guide's claims hold for the example's schema and functions.

Checks ``docs/portal-developers/guides/publication-addons.md`` against
``sediments/apps.py`` and ``sediments/publication.py``.
"""

import json
import re
from pathlib import Path

import pytest
from django.contrib.auth.models import AnonymousUser
from django.contrib.sites.models import Site
from django.test import RequestFactory
from partial_dates import PartialDate
from sediments.apps import CORE_ARCHIVE
from sediments.factories import SedimentSampleFactory
from sediments.publication import gaps_before_submitting, record_doi, served_metadata

from fairdm.contrib.formats.publication import (
    DATACITE_SCHEMA,
    publisher_schemas,
    what_is_missing,
)
from fairdm.core.vocabularies import CONTRIBUTOR_ROLES, DATE_TYPES, DESCRIPTION_TYPES
from fairdm.factories import (
    DatasetDateFactory,
    DatasetDescriptionFactory,
    DatasetFactory,
    PersonFactory,
)
from fairdm.utils.choices import Visibility

PAGE = (
    Path(__file__).resolve().parents[2] / "guides" / "publication-addons.md"
).read_text(encoding="utf-8")


def a_request():
    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    request.site = Site.objects.get_current()
    return request


def a_dataset_without_an_abstract():
    """A dataset with everything the DataCite schema asks for but an abstract."""
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    DatasetDescriptionFactory(
        related=dataset, type_id=f"{DESCRIPTION_TYPES}/methods", value="Drilled."
    )
    DatasetDateFactory(
        related=dataset,
        type_id=f"{DATE_TYPES}/collection-start",
        value=PartialDate.fromisoformat("2024-01-01"),
    )
    dataset.add_contributor(
        PersonFactory(is_active=True),
        with_roles=[
            f"{CONTRIBUTOR_ROLES}/creator",
            f"{CONTRIBUTOR_ROLES}/contact-person",
        ],
    )
    SedimentSampleFactory(dataset=dataset)
    return dataset


class TestTheDataciteSchema:
    def test_the_table_lists_its_elements_in_order(self):
        table = re.findall(r"^\| `(\w+)` \| ", PAGE, re.M)

        assert table == [
            requirement.key for requirement in DATACITE_SCHEMA.requirements
        ]


class TestTheCoreArchive:
    def test_it_is_registered_from_ready(self):
        assert publisher_schemas.get("core-archive") is CORE_ARCHIVE

    def test_it_asks_for_datacites_elements_then_where_the_cores_were_taken(self):
        keys = [requirement.key for requirement in CORE_ARCHIVE.requirements]

        assert keys == [
            *(requirement.key for requirement in DATACITE_SCHEMA.requirements),
            "geoLocations",
        ]
        assert CORE_ARCHIVE.format_key == "datacite"

    def test_a_located_dataset_meets_the_last_requirement(self):
        requirement = CORE_ARCHIVE.requirements[-1]

        assert not requirement.present({})
        assert requirement.present({"geoLocations": [{"geoLocationPlace": "Lake"}]})


@pytest.mark.django_db
class TestWhatTheAddonAsks:
    def test_the_served_metadata_is_the_datacite_json(self):
        dataset = a_dataset_without_an_abstract()

        data = json.loads(served_metadata(dataset, a_request()))

        assert data["titles"][0]["title"] == dataset.name

    def test_the_gaps_are_named_in_the_order_the_schema_lists_them(self):
        dataset = a_dataset_without_an_abstract()

        assert gaps_before_submitting(dataset, a_request()) == [
            "An abstract",
            "Where the cores were taken",
        ]

    def test_a_key_no_schema_has_names_the_registered_schemas(self):
        dataset = DatasetFactory()

        with pytest.raises(ValueError, match="core-archive"):
            what_is_missing(dataset, "no-such-archive", a_request())

    def test_recording_a_doi_returns_it_without_the_resolver(self):
        dataset = DatasetFactory()

        assert record_doi(dataset, "https://doi.org/10.1234/example") == (
            "10.1234/example"
        )
        assert "`10.1234/example`" in PAGE
