"""The forms, tables, filters and admin guide's claims hold for the example's classes.

Checks ``docs/portal-developers/guides/forms-tables-filters-and-the-admin.md``
against ``sediments/forms.py``, ``sediments/tables.py``, ``sediments/filters.py``,
``sediments/admin.py``, ``sediments/config.py`` and the example's
``guides/forms_tables_filters_and_the_admin.py``.
"""

from pathlib import Path

import pytest
from django.contrib import admin
from guides.card_sort import o as card_sort
from guides.forms_tables_filters_and_the_admin import GrainSizeSearchFilter
from sediments.admin import GrainSizeMeasurementAdmin
from sediments.config import SedimentSampleConfig
from sediments.factories import GrainSizeMeasurementFactory
from sediments.filters import GrainSizeMeasurementFilter
from sediments.forms import GrainSizeMeasurementForm, SedimentSampleForm
from sediments.models import GrainSizeMeasurement, SedimentSample
from sediments.tables import GrainSizeMeasurementTable

from fairdm.core.measurement.admin import MeasurementChildAdmin
from fairdm.core.sorting import record_sort
from fairdm.core.vocabularies import SAMPLE_STATUS_UNKNOWN
from fairdm.registry import registry
from fairdm.templatetags.fairdm import ureg

PAGE = (
    Path(__file__).resolve().parents[2]
    / "guides"
    / "forms-tables-filters-and-the-admin.md"
).read_text(encoding="utf-8")


class TestNamingTheClasses:
    """The configurations name the classes, and a list beside a class is refused."""

    def test_the_measurement_names_four_classes_and_no_lists(self):
        config = registry.get_for_model(GrainSizeMeasurement)

        assert config.get_form_class() is GrainSizeMeasurementForm
        assert config.get_table_class() is GrainSizeMeasurementTable
        assert config.get_filterset_class() is GrainSizeMeasurementFilter
        assert isinstance(
            admin.site._registry[GrainSizeMeasurement], GrainSizeMeasurementAdmin
        )
        assert (config.form_fields, config.table_fields, config.filterset_fields) == (
            None,
            None,
            None,
        )

    def test_the_sample_names_only_its_form(self):
        config = registry.get_for_model(SedimentSample)

        assert config.get_form_class() is SedimentSampleForm
        assert config.form_class is SedimentSampleForm
        assert config.table_class is None

    def test_an_admin_class_must_extend_the_child_admin(self):
        with pytest.raises(Exception, match="admin"):
            SedimentSampleConfig(admin_class=admin.ModelAdmin)


class TestAForm:
    """The sample form names the mixin's fields, lays them out and cleans them."""

    def test_the_mixin_fields_are_in_meta_fields(self):
        assert {"dataset", "status", "location"} <= set(SedimentSampleForm.Meta.fields)

    @pytest.mark.django_db
    def test_the_status_starts_at_unknown(self):
        assert SedimentSampleForm()["status"].value() == SAMPLE_STATUS_UNKNOWN

    @pytest.mark.django_db
    def test_the_layout_groups_the_fields_under_legends(self):
        helper = SedimentSampleForm().helper

        assert helper.form_tag is False
        legends = [getattr(part, "legend", None) for part in helper.layout.fields]
        assert "Core" in legends
        assert "Where and in what state" in legends

    def test_a_core_number_is_stored_in_capitals(self):
        form = SedimentSampleForm.__new__(SedimentSampleForm)
        form.cleaned_data = {"core_number": "c-14"}

        assert form.clean_core_number() == "C-14"
        assert '"c-14" and "C-14" are one core' in PAGE

    @pytest.mark.django_db
    def test_a_form_without_the_request_offers_no_dataset(self):
        GrainSizeMeasurementFactory()

        form = SedimentSampleForm()

        assert "dataset" not in form.fields or not form.fields["dataset"].queryset


class TestValidationAcrossFields:
    """The measurement form refuses an uncertainty larger than the value."""

    def test_the_uncertainty_cant_be_larger_than_the_value(self):
        form = GrainSizeMeasurementForm.__new__(GrainSizeMeasurementForm)
        form.instance = GrainSizeMeasurement()
        form.fields = {}
        errors = {}
        form.add_error = lambda field, message: errors.setdefault(field, message)
        form.cleaned_data = {
            "value": ureg.Quantity(48, "micrometer"),
            "uncertainty": ureg.Quantity(0.1, "millimeter"),
        }

        form.clean()

        assert errors == {
            "uncertainty": "The uncertainty can't be larger than the value."
        }


class TestATable:
    """The table keeps `id`, shows the result as text and has the base's columns."""

    def test_the_columns(self):
        assert "id" in GrainSizeMeasurementTable.Meta.fields
        assert {"latitude", "longitude"} <= set(GrainSizeMeasurementTable.base_columns)

    def test_the_value_is_shown_as_the_measurement_writes_it(self):
        measurement = GrainSizeMeasurement(
            name="Run 1",
            value=ureg.Quantity(48.25, "micrometer"),
            uncertainty=ureg.Quantity(0.5, "micrometer"),
        )

        shown = GrainSizeMeasurementTable([]).render_value(record=measurement)
        assert shown == "48.25 ± 0.50 μm"
        assert "`48.25 ± 0.50 μm`" in PAGE


class TestAFilterSet:
    """The filter set adds a method filter and a grain size range to the mixin's."""

    def test_the_filters(self):
        filters = GrainSizeMeasurementFilter.base_filters

        assert {
            "method",
            "finer_than",
            "coarser_than",
            "q",
            "dataset",
            "sample",
        } <= set(filters)
        assert filters["finer_than"].label == "Finer than (μm)"
        assert filters["coarser_than"].label == "Coarser than (μm)"

    @pytest.mark.django_db
    def test_finer_than_compares_the_number_in_micrometres(self):
        measurement = GrainSizeMeasurementFactory()  # 48.25 μm
        filterset = GrainSizeMeasurementFilter(
            {"finer_than": "50"}, queryset=GrainSizeMeasurement.all_objects.all()
        )

        assert list(filterset.qs) == [measurement]


class TestSearchLivesInTheFilterSet:
    """A filter set of its own searches the paths its `q` names."""

    def test_q_searches_the_name_and_the_method(self):
        assert GrainSizeSearchFilter.base_filters["q"].search_fields == [
            "name",
            "method",
        ]

    @pytest.mark.django_db
    def test_a_search_finds_a_measurement_by_its_method(self):
        measurement = GrainSizeMeasurementFactory(method="laser diffraction")
        GrainSizeMeasurementFactory(method="sieving")

        filterset = GrainSizeSearchFilter(
            {"q": "laser"}, queryset=GrainSizeMeasurement.all_objects.all()
        )

        assert list(filterset.qs) == [measurement]


class TestTheAdminPage:
    """The admin class starts each list from the base's."""

    def test_the_lists_start_from_the_base(self):
        for name in ("list_display", "list_filter", "search_fields"):
            base = list(getattr(MeasurementChildAdmin, name))
            assert getattr(GrainSizeMeasurementAdmin, name)[: len(base)] == base

    def test_the_fieldsets(self):
        titles = [title for title, _ in GrainSizeMeasurementAdmin.fieldsets]

        assert titles == [None, "Grain size", "Location"]


class TestSortingAListOfCards:
    """The sort control the note builds offers the shared sorts, then its own."""

    def test_the_shared_sorts_come_first_and_the_extra_one_last(self):
        assert [option[0] for option in card_sort.options] == [
            "name",
            "-name",
            "-added",
            "added",
            "-depth",
        ]

    def test_updated_adds_most_recently_updated_first(self):
        keys = [option[0] for option in record_sort(updated=True).options]

        assert "-modified" in keys

    def test_each_sort_ends_with_the_primary_key(self):
        assert all(option[2][-1] == "pk" for option in card_sort.options)
