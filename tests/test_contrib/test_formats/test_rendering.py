"""A record's API address answers each format its kind has, by key and by media type."""

import json

import pytest
from django.core.cache.backends.locmem import LocMemCache
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils.text import slugify
from rest_framework.test import APIClient
from rest_framework.throttling import SimpleRateThrottle

from demo.factories import RockSampleFactory, XRFMeasurementFactory
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.formats.registry import KINDS, formats, kind_of
from fairdm.contrib.formats.writers.citation import written
from fairdm.factories import (
    ContributionFactory,
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
    UserFactory,
)
from fairdm.utils.choices import Visibility

CITATION_FORMATS = [f for f in formats.by_key.values() if f.family == "citation"]
LACKING = {"person": "datacite-xml", "organization": "bibtex"}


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
    return APIClient()


def address_of(record):
    address = record.get_api_url()
    assert address, f"{record!r} has no API address"
    return address


def expected_type(metadata_format):
    return f"{metadata_format.media_type}; charset=utf-8"


def pairs(records):
    """Every kind with each format it has, as ``(kind, key)``."""
    return [
        (kind, f.key) for kind in records for f in formats.for_kind(kind) if f.writer
    ]


@pytest.mark.django_db
class TestEachFormatOfEachKind:
    def test_every_format_a_kind_has_answers_by_key_and_by_media_type(
        self, client, every_kind
    ):
        failures = []
        for kind, key in pairs(every_kind):
            record = every_kind[kind]
            metadata_format = formats.get(key)
            by_key = client.get(address_of(record), {"format": key})
            by_accept = client.get(
                address_of(record), HTTP_ACCEPT=metadata_format.media_type
            )
            for how, response in (("key", by_key), ("accept", by_accept)):
                if response.status_code != 200:
                    failures.append(f"{kind} {key} by {how}: {response.status_code}")
                elif response["Content-Type"] != expected_type(metadata_format):
                    failures.append(
                        f"{kind} {key} by {how}: {response['Content-Type']}"
                    )
            if by_key.status_code == 200 and by_key.content != by_accept.content:
                failures.append(f"{kind} {key}: key and Accept differ")
        assert not failures, failures

    def test_the_bytes_are_what_the_format_writes(self, client, every_kind):
        record = every_kind["dataset"]
        response = client.get(address_of(record), {"format": "datacite"})
        response_text = response.content.decode()

        assert json.loads(response_text)["titles"][0]["title"] == record.name

    def test_the_media_type_matches_without_the_profile_the_format_carries(
        self, client, every_kind
    ):
        accept = 'application/ld+json; profile="https://schema.org/"'

        response = client.get(address_of(every_kind["dataset"]), HTTP_ACCEPT=accept)

        assert response.status_code == 200
        assert response["Content-Type"].startswith("application/ld+json")

    def test_json_and_no_format_answer_as_the_api_always_has(self, client, every_kind):
        record = every_kind["project"]
        plain = client.get(address_of(record))
        by_key = client.get(address_of(record), {"format": "json"})
        by_accept = client.get(address_of(record), HTTP_ACCEPT="application/json")

        assert plain.status_code == by_key.status_code == by_accept.status_code == 200
        assert plain["Content-Type"].startswith("application/json")
        assert plain.json()["uuid"] == by_key.json()["uuid"] == by_accept.json()["uuid"]

    def test_a_browser_still_gets_the_browsable_page(self, client, every_kind):
        response = client.get(
            address_of(every_kind["project"]),
            HTTP_ACCEPT="text/html,application/xhtml+xml,*/*;q=0.8",
        )

        assert response.status_code == 200
        assert response["Content-Type"].startswith("text/html")


@pytest.mark.django_db
class TestCitationFormats:
    @pytest.mark.parametrize("fmt", CITATION_FORMATS, ids=lambda f: f.key)
    def test_the_api_gives_the_text_and_content_type_the_citation_address_gives(
        self, client, every_kind, fmt
    ):
        record = every_kind["dataset"]
        by_key = client.get(address_of(record), {"format": fmt.key})
        by_accept = client.get(address_of(record), HTTP_ACCEPT=fmt.media_type)
        page = client.get(record.get_absolute_url())
        served = written(page.context["citation"], fmt.key)
        content_type = f"{fmt.media_type}; charset=utf-8"

        assert by_key["Content-Type"] == content_type
        assert by_accept["Content-Type"] == content_type
        assert by_key.content.decode() == served == by_accept.content.decode()


@pytest.mark.django_db
class TestFormatsARecordLacks:
    def test_a_missing_format_is_406_naming_the_format_and_the_kind(
        self, client, every_kind
    ):
        failures = []
        for kind, key in LACKING.items():
            response = client.get(address_of(every_kind[kind]), {"format": key})
            detail = str(response.json().get("detail", ""))
            if response.status_code != 406 or key not in detail or kind not in detail:
                failures.append(f"{kind} {key}: {response.status_code} {detail}")
        assert not failures, failures

    def test_a_missing_format_asked_by_media_type_is_406_too(self, client, every_kind):
        xml = formats.get("datacite-xml")

        response = client.get(
            address_of(every_kind["person"]), HTTP_ACCEPT=xml.media_type
        )

        assert response.status_code == 406

    def test_a_key_no_format_has_is_404(self, client, every_kind):
        response = client.get(address_of(every_kind["project"]), {"format": "nope"})

        assert response.status_code == 404

    def test_a_media_type_no_format_has_is_406(self, client, every_kind):
        response = client.get(
            address_of(every_kind["project"]), HTTP_ACCEPT="application/x-nope"
        )

        assert response.status_code == 406


@pytest.mark.django_db
class TestDownload:
    def test_download_names_the_file_after_the_record_and_the_formats_extension(
        self, client, every_kind
    ):
        failures = []
        for kind, key in pairs(every_kind):
            record = every_kind[kind]
            stem = slugify(record.name)[:60].strip("-") or str(record.uuid)
            expected = f'attachment; filename="{stem}.{formats.get(key).extension}"'
            response = client.get(address_of(record), {"format": key, "download": "1"})
            if response.get("Content-Disposition") != expected:
                failures.append(f"{kind} {key}: {response.get('Content-Disposition')}")
        assert not failures, failures

    def test_a_record_with_no_letters_in_its_name_is_named_by_its_portal_id(
        self, client, db
    ):
        record = ProjectFactory(name="???", funding=None, visibility=Visibility.PUBLIC)

        response = client.get(
            address_of(record), {"format": "datacite", "download": "1"}
        )

        assert response["Content-Disposition"] == (
            f'attachment; filename="{record.uuid}.json"'
        )

    def test_a_refused_format_is_not_an_attachment(self, client, every_kind):
        response = client.get(
            address_of(every_kind["person"]),
            {"format": "datacite-xml", "download": "1"},
        )

        assert response.status_code == 406
        assert "Content-Disposition" not in response

    def test_without_download_the_answer_is_not_an_attachment(self, client, every_kind):
        response = client.get(address_of(every_kind["project"]), {"format": "datacite"})

        assert "Content-Disposition" not in response


@pytest.mark.django_db
class TestLists:
    def test_a_list_answers_json_alone(self, client, every_kind):
        failures = []
        for kind in KINDS:
            if kind in ("sample", "measurement"):
                continue
            url = reverse(f"api:{every_kind[kind]._meta.model_name}-list")
            ok = client.get(url, HTTP_ACCEPT="application/json")
            refused = client.get(
                url, HTTP_ACCEPT="application/vnd.datacite.datacite+json"
            )
            if ok.status_code != 200 or refused.status_code != 406:
                failures.append(f"{kind}: {ok.status_code} {refused.status_code}")
        assert not failures, failures

    def test_a_format_key_on_a_list_is_404(self, client, every_kind):
        response = client.get(reverse("api:project-list"), {"format": "datacite"})

        assert response.status_code == 404


@pytest.mark.django_db
class TestPrivateRecords:
    def test_a_stranger_gets_404_on_every_format_of_every_kind(self, client, db):
        dataset = DatasetFactory(visibility=Visibility.PRIVATE)
        sample = RockSampleFactory(dataset=dataset)
        records = {
            "project": ProjectFactory(funding=None, visibility=Visibility.PRIVATE),
            "dataset": dataset,
            "sample": sample,
            "measurement": XRFMeasurementFactory(dataset=dataset, sample=sample),
        }
        failures = []
        for kind, key in pairs(records):
            address = address_of(records[kind])
            by_key = client.get(address, {"format": key})
            by_accept = client.get(address, HTTP_ACCEPT=formats.get(key).media_type)
            for how, response in (("key", by_key), ("accept", by_accept)):
                if response.status_code != 404:
                    failures.append(f"{kind} {key} by {how}: {response.status_code}")
        assert not failures, failures


@pytest.mark.django_db
class TestAPrivateRecordsOwner:
    def test_a_person_on_the_team_gets_every_format_of_every_kind(self, client, db):
        user = UserFactory()
        dataset = DatasetFactory(visibility=Visibility.PRIVATE)
        sample = RockSampleFactory(dataset=dataset)
        records = {
            "project": ProjectFactory(funding=None, visibility=Visibility.PRIVATE),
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
            address = address_of(records[kind])
            by_key = client.get(address, {"format": key})
            by_accept = client.get(address, HTTP_ACCEPT=formats.get(key).media_type)
            for how, response in (("key", by_key), ("accept", by_accept)):
                if response.status_code != 200:
                    failures.append(f"{kind} {key} by {how}: {response.status_code}")
        assert not failures, failures


@pytest.mark.django_db
class TestGeneratedTypeRoutes:
    def test_a_registered_sample_type_and_measurement_type_answer(
        self, client, every_kind
    ):
        for kind in ("sample", "measurement"):
            record = every_kind[kind]
            assert type(record).__name__ not in ("Sample", "Measurement")

            response = client.get(address_of(record), {"format": "jsonld"})

            assert response.status_code == 200
            assert kind_of(record) == kind


@pytest.fixture
def counting_cache(monkeypatch):
    """Give the throttles a cache that stores counts; the test settings store none."""
    cache = LocMemCache("formats-throttle", {})
    cache.clear()
    monkeypatch.setattr(SimpleRateThrottle, "cache", cache)
    yield cache
    cache.clear()


@pytest.mark.django_db
class TestThrottle:
    def test_a_format_request_past_the_limit_is_429(
        self, client, every_kind, counting_cache, settings, monkeypatch
    ):
        rates = settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]
        monkeypatch.setitem(rates, "anon_burst", "1/minute")
        address = address_of(every_kind["project"])

        first = client.get(address, {"format": "datacite"})
        second = client.get(address, {"format": "datacite"})

        assert (first.status_code, second.status_code) == (200, 429)


QUERY_KEYS = ("datacite", "datacite-xml", "jsonld")


def queries_for(dataset, key):
    client = APIClient()
    with CaptureQueriesContext(connection) as captured:
        response = client.get(dataset.get_api_url(), {"format": key})
    assert response.status_code == 200
    return len(captured)


@pytest.mark.django_db
class TestQueriesDoNotGrowWithRows:
    @pytest.mark.parametrize("key", QUERY_KEYS)
    def test_more_samples_and_measurements_cost_no_more_queries(self, key):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        sample = RockSampleFactory(dataset=dataset)
        XRFMeasurementFactory(dataset=dataset, sample=sample)
        queries_for(dataset, key)
        few = queries_for(dataset, key)

        for _ in range(8):
            sample = RockSampleFactory(dataset=dataset)
            XRFMeasurementFactory(dataset=dataset, sample=sample)

        assert queries_for(dataset, key) == few
