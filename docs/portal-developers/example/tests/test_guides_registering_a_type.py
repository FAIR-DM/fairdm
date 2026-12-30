"""The registering a type guide's claims hold for the example's registrations.

Checks ``docs/portal-developers/guides/registering-a-type.md`` against
``sediments/config.py`` and the example's ``guides/registering_a_type.py``.
"""

import re
from pathlib import Path

import pytest
from django.contrib import admin
from django.db import connection
from django.urls import reverse
from guides.registering_a_type import CORE_NUMBER_INDEX, sediment_sample_listing
from sediments.config import SedimentSampleConfig
from sediments.factories import SedimentSampleFactory
from sediments.models import GrainSizeMeasurement, SedimentSample
from sediments.tables import GrainSizeMeasurementTable

from fairdm.core.measurement.config import COMMON_FIELDS, BaseMeasurementConfiguration
from fairdm.factories import DatasetFactory, ProjectFactory
from fairdm.registry import registry
from fairdm.registry.exceptions import FieldValidationError
from fairdm.utils.choices import Visibility

PAGE = (
    Path(__file__).resolve().parents[2] / "guides" / "registering-a-type.md"
).read_text(encoding="utf-8")
COLUMNS = ["name", "core_number", "depth", "texture", "dataset"]


class TestARegistration:
    """The registry checks a registration as it is built."""

    def test_a_misspelt_field_stops_the_portal_with_the_message_the_page_quotes(self):
        with pytest.raises(FieldValidationError) as error:
            SedimentSampleConfig(fields=["core_numbr"])

        message = str(error.value)
        assert message == (
            "Invalid field 'core_numbr' in SedimentSample.fields: no such field on "
            "SedimentSample. Did you mean: core_number?"
        )
        assert message in PAGE

    def test_the_sediment_sample_is_registered(self):
        assert registry.is_registered("sediments.sedimentsample")


class TestWhatItProduces:
    """One registration gives the type a listing, an API and an admin page."""

    @pytest.mark.django_db
    def test_the_listing_answers_at_the_address_the_page_gives(self, client):
        assert client.get("/collections/samples/sedimentsample/").status_code == 200
        assert "`/collections/samples/sedimentsample/`" in PAGE

    def test_the_api_is_named_after_the_plural(self):
        assert reverse("api:samples-sediment-samples-list") == (
            "/api/v1/samples/sediment-samples/"
        )
        assert "`/api/v1/samples/sediment-samples/`" in PAGE

    def test_each_part_has_an_accessor(self):
        config = registry.get_for_model(SedimentSample)

        for part in ("form", "table", "filterset", "serializer", "admin"):
            assert getattr(config, f"get_{part}_class")() is not None
        assert SedimentSample in admin.site._registry


class TestFieldListsForEachPart:
    """A part's own list replaces `fields`, and `None` falls back to it."""

    def test_the_table_shows_its_own_columns(self):
        table, columns = sediment_sample_listing()

        assert columns == COLUMNS
        assert table is not None
        assert '# ["name", "core_number", "depth", "texture", "dataset"]' in (
            Path(__file__).resolve().parents[1] / "guides" / "registering_a_type.py"
        ).read_text(encoding="utf-8")

    def test_none_means_use_fields_and_an_empty_list_means_none(self):
        config = registry.get_for_model(SedimentSample)

        assert config.form_fields is None
        assert config.resolve_fields("form") == config.fields
        assert SedimentSampleConfig(admin_list_display=[]).resolve_fields("admin") == []

    def test_the_measurement_base_starts_each_part_from_the_common_fields(self):
        for part in ("form_fields", "table_fields", "filterset_fields"):
            assert getattr(BaseMeasurementConfiguration, part) is None
        config = BaseMeasurementConfiguration(
            model=GrainSizeMeasurement, fields=["method"]
        )

        assert config.resolve_fields("form") == [*COMMON_FIELDS["form"], "method"]

    def test_an_accessor_builds_the_class_again_on_each_call(self):
        config = registry.get_for_model(SedimentSample)

        assert config.get_table_class() is not config.get_table_class()

    def test_a_part_cant_have_both_a_list_and_a_class(self):
        with pytest.raises(Exception, match="table"):
            SedimentSampleConfig(
                table_fields=["name"], table_class=GrainSizeMeasurementTable
            )


class TestSearchingMoreFields:
    """`search_fields` adds the core number to the default search paths."""

    def test_the_core_number_is_searched_beside_the_defaults(self):
        config = registry.get_for_model(SedimentSample)

        assert config.get_search_fields() == ["name", "local_id", "uuid", "core_number"]

    def test_a_path_that_isnt_text_stops_the_portal(self):
        with pytest.raises(FieldValidationError):
            SedimentSampleConfig(search_fields=["depth"])

    @pytest.mark.django_db
    def test_c_14_finds_the_samples_cut_from_core_c_14(self, client):
        project = ProjectFactory(visibility=Visibility.PUBLIC)
        dataset = DatasetFactory(
            project=project, visibility=Visibility.PUBLIC, published=True
        )
        SedimentSampleFactory(dataset=dataset, core_number="C-14", name="Top")
        SedimentSampleFactory(dataset=dataset, core_number="C-15", name="Bottom")
        filterset = registry.get_for_model(SedimentSample).get_filterset_class()

        found = filterset({"q": "C-14"}, queryset=SedimentSample.all_objects.all()).qs

        assert [sample.core_number for sample in found] == ["C-14", "C-15"]


class TestAnIndexIsYoursToAdd:
    """The index the guide shows is the trigram index a search over core numbers
    reads.
    """

    @pytest.mark.django_db
    def test_the_index_is_a_trigram_index_on_the_core_number(self):
        with connection.schema_editor() as editor:
            sql = str(CORE_NUMBER_INDEX.create_sql(SedimentSample, editor))

        assert CORE_NUMBER_INDEX.name == "sediment_core_trgm_idx"
        assert len(CORE_NUMBER_INDEX.name) <= 30
        assert "gin_trgm_ops" in sql
        assert '"core_number"' in sql

    @pytest.mark.django_db
    def test_fairdms_migrations_install_pg_trgm(self):
        with connection.cursor() as cursor:
            cursor.execute("SELECT extname FROM pg_extension")
            extensions = {row[0] for row in cursor.fetchall()}

        assert "pg_trgm" in extensions
        assert "`pg_trgm`" in PAGE

    def test_the_page_names_the_index_the_example_defines(self):
        assert re.search(r"indexes = \[CORE_NUMBER_INDEX\]", PAGE)
