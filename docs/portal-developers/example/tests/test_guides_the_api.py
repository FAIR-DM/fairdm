"""The API guide's claims hold for the example's types, format and rate limits.

Checks ``docs/portal-developers/guides/the-api.md`` against ``sediments/config.py``,
``sediments/serializers.py``, ``sediments/models.py``, ``sediments/apps.py`` and the
rate limit ``config/settings.py`` sets.
"""

import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest
from django.urls import reverse
from sediments.config import SedimentSampleConfig
from sediments.factories import GrainSizeMeasurementFactory, SedimentSampleFactory
from sediments.models import SEDIMENT_TEXTURE, SedimentSample

from fairdm.api import checks
from fairdm.api.endpoints import model_to_slug
from fairdm.api.settings import REST_FRAMEWORK as API_SETTINGS
from fairdm.contrib.formats.registry import formats
from fairdm.factories import DatasetFactory, ProjectFactory
from fairdm.registry import registry
from fairdm.utils.choices import Visibility

EXAMPLE = Path(__file__).resolve().parents[1]
PAGE = (Path(__file__).resolve().parents[2] / "guides" / "the-api.md").read_text(
    encoding="utf-8"
)


def public_dataset():
    """A published dataset in a public project, which anyone may open."""
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)


class TestWhatTheApiServes:
    """Each type is served at the addresses the page lists."""

    @pytest.mark.django_db
    def test_the_addresses_answer(self, client):
        sample = SedimentSampleFactory(dataset=public_dataset())

        for address in (
            "/api/v1/samples/sediment-samples/",
            f"/api/v1/samples/sediment-samples/{sample.uuid}/",
            "/api/v1/measurements/grain-size-measurements/",
        ):
            assert client.get(address).status_code == 200, address
            assert address.replace(str(sample.uuid), "{uuid}") in PAGE

    @pytest.mark.django_db
    @pytest.mark.parametrize("address", ["/api/v1/schema/", "/api/v1/docs/"])
    def test_the_description_and_its_documentation_answer(self, client, address):
        assert client.get(address).status_code == 200
        assert f"`{address}`" in PAGE


class TestTheFieldsATypeReturns:
    """A sediment sample returns the shared fields and its serializer fields."""

    @pytest.mark.django_db
    def test_a_sample_returns_the_shared_fields_then_its_own(self, client):
        SedimentSampleFactory(
            dataset=public_dataset(),
            depth=1.2,
            texture_id=f"{SEDIMENT_TEXTURE}/clay",
        )

        row = client.get("/api/v1/samples/sediment-samples/").json()["results"][0]

        assert {"uuid", "name", "local_id", "status", "dataset"} <= set(row)
        assert {"core_number", "depth", "collected_on", "texture"} <= set(row)
        assert "image" not in row
        assert row["depth"] == {"value": 1.2, "unit": "meter"}
        assert row["texture"] == "Clay"
        assert "a texture as its term's label, such as `Clay`" in PAGE

    def test_a_required_field_left_out_is_reported_as_the_page_quotes(
        self, monkeypatch
    ):
        narrow = SedimentSampleConfig(serializer_fields=["depth"])
        real = registry.get_for_model
        monkeypatch.setattr(
            registry,
            "get_for_model",
            lambda model: narrow if model is SedimentSample else real(model),
        )

        (error,) = [
            e for e in checks.check_registered_types(None) if e.obj is SedimentSample
        ]

        assert error.id == "fairdm.E600"
        quoted = re.search(r"\(fairdm\.E600\) (.*?)\n```", PAGE, re.DOTALL).group(1)
        assert " ".join(quoted.split()) == error.msg


class TestASerializerOfItsOwn:
    """The grain size measurement returns its result as text."""

    @pytest.mark.django_db
    def test_the_result_is_written_the_way_the_portal_shows_it(self, client):
        measurement = GrainSizeMeasurementFactory(dataset=public_dataset())
        measurement.refresh_from_db()

        rows = client.get("/api/v1/measurements/grain-size-measurements/").json()

        assert rows["results"][0]["result"] == str(measurement)


class TestTheTypesAddress:
    """A type's address is its plural in lower case with hyphens."""

    def test_the_address_follows_the_plural(self):
        assert SedimentSample._meta.verbose_name_plural == "sediment samples"
        assert model_to_slug(SedimentSample) == "sediment-samples"

    def test_a_model_with_no_meta_is_served_at_its_class_name(self):
        meta = SimpleNamespace(verbose_name_plural="xrf measurements")

        # Django makes "xrf measurements" from `XRFMeasurement` when no Meta sets it.
        assert model_to_slug(SimpleNamespace(_meta=meta)) == "xrf-measurements"
        assert "`xrf-measurements`" in PAGE

    def test_the_route_names_follow_the_address(self):
        assert reverse("api:samples-sediment-samples-list") == (
            "/api/v1/samples/sediment-samples/"
        )


class TestAFormatOfItsOwn:
    """The dataset summary is served to whoever asks for it by key."""

    def test_the_format_is_for_datasets_in_the_json_family(self):
        summary = formats.get("dataset-summary")

        assert summary.kinds == ("dataset",)
        assert summary.family == "json"

    @pytest.mark.django_db
    def test_a_dataset_answers_with_the_summary_and_a_project_with_406(self, client):
        dataset = public_dataset()

        answer = client.get(f"/api/v1/datasets/{dataset.uuid}/?format=dataset-summary")
        project = client.get(
            f"/api/v1/projects/{dataset.project.uuid}/?format=dataset-summary"
        )

        assert answer.status_code == 200
        assert json.loads(answer.content) == {
            "name": dataset.name,
            "uuid": str(dataset.uuid),
        }
        assert project.status_code == 406
        assert "`?format=dataset-summary`" in PAGE


class TestHowCallersAreLimited:
    """The rates the page gives are FairDM's, and the example raises one."""

    def test_the_default_rates(self):
        rates = API_SETTINGS["DEFAULT_THROTTLE_RATES"]
        scopes = ("anon_burst", "anon_day", "user_burst", "user_day")

        assert {scope: rates[scope] for scope in scopes} == {
            "anon_burst": "30/minute",
            "anon_day": "2000/day",
            "user_burst": "120/minute",
            "user_day": "20000/day",
        }
        for phrase in (
            "30 requests a minute and 2,000 a day",
            "120 a minute and 20,000",
        ):
            assert phrase in PAGE
        assert ", ".join(f"`{scope}`" for scope in scopes[:3]) in PAGE

    def test_the_example_allows_a_signed_in_caller_50000_a_day(self):
        settings = (EXAMPLE / "config" / "settings.py").read_text(encoding="utf-8")

        assert 'REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["user_day"] = "50000/day"' in (
            settings.splitlines()
        )
        assert "50,000 requests a day" in PAGE
