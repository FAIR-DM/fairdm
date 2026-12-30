"""The listing of a portal's public records that a crawler walks."""

import re

import pytest
from defusedxml import ElementTree
from django.test import Client

from demo.factories import RockSampleFactory, XRFMeasurementFactory
from fairdm.factories import DatasetFactory, ProjectFactory
from fairdm.utils.choices import Visibility

NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def locations(response):
    """The ``loc`` of every entry in a sitemap or sitemap index response."""
    return [
        e.text
        for e in ElementTree.fromstring(response.content).iterfind(".//s:loc", NS)
    ]


def listed(client):
    """Every address the listing leads to, following the index to its sections."""
    index = client.get("/sitemap.xml")
    assert index.status_code == 200
    addresses = []
    for section in locations(index):
        response = client.get(re.sub(r"^https?://[^/]+", "", section))
        assert response.status_code == 200
        addresses += locations(response)
    return addresses


def records_in(dataset):
    sample = RockSampleFactory(dataset=dataset)
    return sample, XRFMeasurementFactory(dataset=dataset, sample=sample)


@pytest.fixture
def client():
    return Client()


@pytest.mark.django_db
class TestWhatTheListingHolds:
    def test_every_public_kind_of_record_is_listed(self, client):
        project = ProjectFactory(funding=None, visibility=Visibility.PUBLIC)
        dataset = DatasetFactory(
            project=project, visibility=Visibility.PUBLIC, published=True
        )
        sample, measurement = records_in(dataset)

        addresses = listed(client)

        for record in (project, dataset, sample, measurement):
            assert f"http://testserver{record.get_absolute_url()}" in addresses

    def test_a_private_project_is_left_out_and_its_released_records_are_listed(
        self, client
    ):
        project = ProjectFactory(funding=None, visibility=Visibility.PRIVATE)
        dataset = DatasetFactory(
            project=project, visibility=Visibility.PUBLIC, published=True
        )
        sample, measurement = records_in(dataset)

        addresses = listed(client)

        assert f"http://testserver{project.get_absolute_url()}" not in addresses
        for record in (dataset, sample, measurement):
            assert f"http://testserver{record.get_absolute_url()}" in addresses

    def test_a_private_dataset_and_its_records_are_left_out(self, client):
        dataset = DatasetFactory(visibility=Visibility.PRIVATE, published=False)
        sample, measurement = records_in(dataset)

        addresses = listed(client)

        for record in (dataset, sample, measurement):
            assert f"http://testserver{record.get_absolute_url()}" not in addresses

    def test_records_of_a_dataset_that_is_not_published_are_left_out(self, client):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=False)
        sample, measurement = records_in(dataset)

        addresses = listed(client)

        for record in (sample, measurement):
            assert f"http://testserver{record.get_absolute_url()}" not in addresses

    def test_an_entry_carries_when_the_record_last_changed(self, client):
        DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        section = next(
            s for s in locations(client.get("/sitemap.xml")) if "datasets" in s
        )

        response = client.get(re.sub(r"^https?://[^/]+", "", section))

        assert (
            ElementTree.fromstring(response.content).find(".//s:lastmod", NS)
            is not None
        )


@pytest.mark.django_db
class TestWhatTheListingPromises:
    def test_an_empty_portal_has_a_listing_with_no_entries(self, client):
        assert listed(client) == []

    def test_addresses_use_the_host_the_crawler_asked(self, client):
        DatasetFactory(visibility=Visibility.PUBLIC, published=True)

        response = client.get("/sitemap.xml", HTTP_HOST="portal.example.org")

        assert all(
            loc.startswith("http://portal.example.org/") for loc in locations(response)
        )

    def test_every_listed_page_carries_its_schema_org_description(self, client):
        project = ProjectFactory(funding=None, visibility=Visibility.PUBLIC)
        dataset = DatasetFactory(
            project=project, visibility=Visibility.PUBLIC, published=True
        )
        records_in(dataset)
        addresses = listed(client)
        assert len(addresses) == 4

        missing = [
            a
            for a in addresses
            if "application/ld+json"
            not in client.get(re.sub(r"^https?://[^/]+", "", a)).content.decode()
        ]

        assert missing == []

    def test_a_section_larger_than_a_page_is_reached_through_the_index(
        self, client, monkeypatch
    ):
        from fairdm import sitemaps

        monkeypatch.setattr(sitemaps.PublicDatasets, "limit", 2)
        for _ in range(3):
            DatasetFactory(visibility=Visibility.PUBLIC, published=True)

        addresses = listed(client)

        assert len({a for a in addresses if "/datasets/" in a}) == 3
