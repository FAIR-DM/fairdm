"""A record's page sends programs to its formats and lists every format it has."""

import re
from urllib.parse import urlparse

import pytest
from django.test import Client
from django.urls import reverse

from demo.factories import RockSampleFactory, XRFMeasurementFactory
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.formats.addresses import format_address
from fairdm.contrib.formats.registry import formats, kind_of
from fairdm.factories import (
    ContributionFactory,
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
    UserFactory,
)
from fairdm.utils.choices import Visibility
from fairdm.views.permalink import get_permalink

BROWSER = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
LINK = re.compile(r"<([^>]*)>((?:;[^,<]*)*)")


@pytest.fixture
def every_kind(db):
    """One public record of each of the six kinds."""
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    sample = RockSampleFactory(dataset=dataset, name="Basalt cobble")
    return {
        "project": ProjectFactory(funding=None, visibility=Visibility.PUBLIC),
        "dataset": dataset,
        "sample": sample,
        "measurement": XRFMeasurementFactory(dataset=dataset, sample=sample),
        "person": PersonFactory(),
        "organization": OrganizationFactory(),
    }


@pytest.fixture
def client():
    return Client()


def links_of(response):
    """The ``Link`` header as ``(address, {parameter: value})`` entries."""
    entries = []
    for address, rest in LINK.findall(response["Link"]):
        parameters = {
            name.strip(): value.strip('"')
            for name, value in (
                part.split("=", 1) for part in rest.split(";") if "=" in part
            )
        }
        entries.append((address, parameters))
    return entries


def pairs(records):
    """Every kind with each format it has an address for, as ``(kind, key)``."""
    return [
        (kind, f.key)
        for kind, record in records.items()
        for f in formats.for_record(record)
        if format_address(record, f)
    ]


@pytest.mark.django_db
class TestTheRedirect:
    def test_every_format_of_every_kind_redirects_by_key_and_by_media_type(
        self, client, every_kind
    ):
        failures = []
        for kind, key in pairs(every_kind):
            record = every_kind[kind]
            fmt = formats.get(key)
            page = record.get_absolute_url()
            want = format_address(record, fmt)
            by_key = client.get(page, {"format": key})
            by_accept = client.get(page, HTTP_ACCEPT=fmt.media_type)
            for how, response in (("key", by_key), ("accept", by_accept)):
                if response.status_code != 303 or response["Location"] != want:
                    failures.append(
                        f"{kind} {key} by {how}: {response.status_code} "
                        f"{response.get('Location')}"
                    )
        assert not failures, failures

    def test_a_browser_gets_the_page(self, client, every_kind):
        record = every_kind["dataset"]

        response = client.get(record.get_absolute_url(), HTTP_ACCEPT=BROWSER)

        assert response.status_code == 200

    def test_an_accept_naming_html_and_a_format_gets_the_page(self, client, every_kind):
        record = every_kind["dataset"]
        accept = "text/html, application/ld+json;q=0.9"

        response = client.get(record.get_absolute_url(), HTTP_ACCEPT=accept)

        assert response.status_code == 200

    def test_a_format_refused_with_q_zero_gets_the_page(self, client, every_kind):
        record = every_kind["dataset"]
        accept = f"{formats.get('jsonld').media_type};q=0"

        response = client.get(record.get_absolute_url(), HTTP_ACCEPT=accept)

        assert response.status_code == 200

    def test_a_format_with_no_address_gets_the_page(
        self, client, every_kind, monkeypatch
    ):
        record = every_kind["dataset"]
        monkeypatch.setattr(type(record), "get_api_url", lambda self: None)

        by_key = client.get(record.get_absolute_url(), {"format": "jsonld"})
        by_accept = client.get(
            record.get_absolute_url(), HTTP_ACCEPT=formats.get("jsonld").media_type
        )

        assert by_key.status_code == by_accept.status_code == 200

    def test_anything_at_all_gets_the_page(self, client, every_kind):
        response = client.get(
            every_kind["dataset"].get_absolute_url(), HTTP_ACCEPT="*/*"
        )

        assert response.status_code == 200

    def test_an_unknown_key_gets_the_page(self, client, every_kind):
        response = client.get(
            every_kind["dataset"].get_absolute_url(), {"format": "nothing"}
        )

        assert response.status_code == 200

    def test_a_format_the_kind_lacks_gets_the_page(self, client, every_kind):
        person = every_kind["person"]

        by_key = client.get(person.get_absolute_url(), {"format": "datacite-xml"})
        by_accept = client.get(
            person.get_absolute_url(),
            HTTP_ACCEPT=formats.get("bibtex").media_type,
        )

        assert by_key.status_code == by_accept.status_code == 200

    def test_the_key_wins_over_the_accept(self, client, every_kind):
        record = every_kind["dataset"]

        response = client.get(
            record.get_absolute_url(),
            {"format": "bibtex"},
            HTTP_ACCEPT=formats.get("jsonld").media_type,
        )

        assert response["Location"] == format_address(record, formats.get("bibtex"))

    def test_every_response_varies_on_accept(self, client, every_kind):
        record = every_kind["dataset"]
        page = record.get_absolute_url()

        answers = [
            client.get(page),
            client.get(page, {"format": "jsonld"}),
            client.get(page, HTTP_ACCEPT="application/ld+json"),
        ]

        varied = [{name.strip() for name in r["Vary"].split(",")} for r in answers]
        assert all("Accept" in names for names in varied)


@pytest.mark.django_db
class TestTheLinkHeader:
    def test_every_kind_lists_each_of_its_formats_and_its_permalink(
        self, client, every_kind
    ):
        failures = []
        for kind, record in every_kind.items():
            response = client.get(record.get_absolute_url())
            entries = links_of(response)
            described = {
                address: parameters
                for address, parameters in entries
                if parameters.get("rel") == "describedby"
            }
            for fmt in formats.for_record(record):
                address = format_address(record, fmt)
                if address is None:
                    continue
                address = response.wsgi_request.build_absolute_uri(address)
                got = described.get(address)
                if got is None:
                    failures.append(f"{kind} {fmt.key}: no entry")
                elif got.get("type") != fmt.media_type:
                    failures.append(f"{kind} {fmt.key}: type {got.get('type')}")
                elif got.get("profile", "") != fmt.profile:
                    failures.append(f"{kind} {fmt.key}: profile {got.get('profile')}")
            cite_as = [a for a, p in entries if p.get("rel") == "cite-as"]
            permalink = get_permalink(record, response.wsgi_request)
            if cite_as != [permalink] or entries[0][1].get("rel") != "cite-as":
                failures.append(f"{kind}: cite-as {cite_as}")
        assert not failures, failures

    def test_a_formats_link_type_is_the_content_type_its_address_answers(
        self, client, every_kind
    ):
        failures = []
        for kind, record in every_kind.items():
            response = client.get(record.get_absolute_url())
            for address, parameters in links_of(response):
                if parameters.get("rel") != "describedby":
                    continue
                answer = client.get(address)
                served = answer["Content-Type"].split(";")[0]
                if answer.status_code != 200 or served != parameters["type"]:
                    failures.append(
                        f"{kind} {address}: {answer.status_code} {served} "
                        f"!= {parameters['type']}"
                    )
        assert not failures, failures

    def test_the_head_lists_the_same_addresses_as_the_header(self, client, every_kind):
        failures = []
        for kind, record in every_kind.items():
            response = client.get(record.get_absolute_url())
            html = response.content.decode()
            heads = re.findall(r'<link rel="describedby"[^>]*>', html)
            for address, parameters in links_of(response):
                if parameters.get("rel") != "describedby":
                    continue
                profile = parameters.get("profile")
                if not any(
                    f'href="{address}"' in head
                    and f'type="{parameters["type"]}"' in head
                    and (not profile or f'profile="{profile}"' in head)
                    for head in heads
                ):
                    failures.append(f"{kind} {address}")
        assert not failures, failures

    def test_a_record_with_no_api_address_gets_none_of_the_api_entries(
        self, client, every_kind, monkeypatch
    ):
        record = every_kind["dataset"]
        monkeypatch.setattr(type(record), "get_api_url", lambda self: None)

        response = client.get(record.get_absolute_url())

        addresses = [a for a, p in links_of(response) if p.get("rel") == "describedby"]
        assert addresses
        assert not any(urlparse(a).path.startswith("/api/") for a in addresses)


@pytest.mark.django_db
class TestAPrivateRecord:
    @pytest.fixture
    def private(self):
        dataset = DatasetFactory(visibility=Visibility.PRIVATE, published=False)
        sample = RockSampleFactory(dataset=dataset)
        return {
            "project": ProjectFactory(visibility=Visibility.PRIVATE),
            "dataset": dataset,
            "sample": sample,
            "measurement": XRFMeasurementFactory(dataset=dataset, sample=sample),
        }

    def test_a_stranger_gets_404_and_no_location_for_every_way_of_asking(
        self, client, private
    ):
        failures = []
        for kind, record in private.items():
            page = reverse(f"{kind_of(record)}:overview", kwargs={"uuid": record.uuid})
            for how, response in (
                ("plain", client.get(page)),
                ("key", client.get(page, {"format": "datacite"})),
                ("accept", client.get(page, HTTP_ACCEPT="application/ld+json")),
            ):
                if response.status_code != 404 or "Location" in response:
                    failures.append(f"{kind} {how}: {response.status_code}")
        assert not failures, failures


@pytest.mark.django_db
class TestAPrivateRecordsOwner:
    def test_a_person_on_the_team_is_redirected_for_every_format(self, client):
        user = UserFactory()
        dataset = DatasetFactory(visibility=Visibility.PRIVATE, published=False)
        sample = RockSampleFactory(dataset=dataset)
        records = {
            "project": ProjectFactory(visibility=Visibility.PRIVATE),
            "dataset": dataset,
            "sample": sample,
            "measurement": XRFMeasurementFactory(dataset=dataset, sample=sample),
        }
        for record in (records["project"], dataset):
            ContributionFactory(
                content_object=record, contributor=user, level=ContributionLevel.VIEW
            )
        client.force_login(user)
        failures = []
        for kind, key in pairs(records):
            record = records[kind]
            page = reverse(f"{kind_of(record)}:overview", kwargs={"uuid": record.uuid})
            for how, response in (
                ("key", client.get(page, {"format": key})),
                ("accept", client.get(page, HTTP_ACCEPT=formats.get(key).media_type)),
            ):
                if response.status_code != 303:
                    failures.append(f"{kind} {key} by {how}: {response.status_code}")
        assert not failures, failures
