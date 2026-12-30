"""Tests for Measurement registry configuration (BaseMeasurementConfiguration)."""

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.forms import ModelForm
from django_filters import FilterSet
from django_tables2 import Table

from demo.models import XRFMeasurement
from fairdm.core.measurement.config import BaseMeasurementConfiguration
from fairdm.registry import registry


class ReplacementTable(Table):
    class Meta:
        model = XRFMeasurement
        fields = ("name",)


class ReplacementForm(ModelForm):
    class Meta:
        model = XRFMeasurement
        fields = ("name",)


class ReplacementFilterSet(FilterSet):
    class Meta:
        model = XRFMeasurement
        fields = ("name",)


@pytest.mark.django_db
class TestReplacingOneComponent:
    def test_a_supplied_table_class_is_accepted_and_used(self):
        class Config(BaseMeasurementConfiguration):
            model = XRFMeasurement
            fields = ["name", "sample", "dataset", "element"]
            table_class = ReplacementTable

        config = Config()

        assert issubclass(config.get_table_class(), ReplacementTable)

    def test_the_other_components_keep_the_common_and_own_fields(self):
        class Config(BaseMeasurementConfiguration):
            model = XRFMeasurement
            fields = ["name", "sample", "dataset", "element"]
            table_class = ReplacementTable

        config = Config()

        assert {"name", "sample", "dataset", "image", "element"} <= set(
            config.get_form_class()().fields
        )
        assert {"sample", "dataset", "element"} <= set(
            config.get_filterset_class()().filters
        )

    @pytest.mark.parametrize(
        ("attr", "value", "getter"),
        [
            ("form_class", ReplacementForm, "get_form_class"),
            ("filterset_class", ReplacementFilterSet, "get_filterset_class"),
        ],
    )
    def test_a_supplied_form_or_filterset_class_is_accepted(self, attr, value, getter):
        config = type(
            "Config",
            (BaseMeasurementConfiguration,),
            {"model": XRFMeasurement, "fields": ["name"], attr: value},
        )()

        assert issubclass(getattr(config, getter)(), value)

    def test_a_field_list_and_a_class_for_one_component_are_still_refused(self):
        class Config(BaseMeasurementConfiguration):
            model = XRFMeasurement
            fields = ["name"]
            table_fields = ["name"]
            table_class = ReplacementTable

        with pytest.raises(ImproperlyConfigured, match="table_fields"):
            Config()

    def test_a_type_s_own_table_fields_replace_the_common_ones(self):
        class Config(BaseMeasurementConfiguration):
            model = XRFMeasurement
            fields = ["name", "element"]
            table_fields = ["name"]

        assert Config().resolve_fields("table") == ["name", "element"]


@pytest.mark.django_db
class TestRegistryAutoGenerateForms:
    def test_auto_generated_form_includes_the_type_s_own_fields(self):
        config = registry.get_for_model(XRFMeasurement)
        form = config.get_form_class()()

        assert {"name", "sample", "dataset"} <= set(form.fields)
        assert "element" in form.fields
        assert "concentration_ppm" in form.fields


@pytest.mark.django_db
class TestRegistryAutoGenerateFilters:
    def test_auto_generated_filter_includes_the_type_s_own_fields(self):
        config = registry.get_for_model(XRFMeasurement)
        filterset = config.get_filterset_class()()

        assert "sample" in filterset.filters
        assert "element" in filterset.filters
        assert "concentration_ppm" in filterset.filters


@pytest.mark.django_db
class TestRegistryAutoGenerateTables:
    def test_auto_generated_table_includes_the_type_s_own_fields(self):
        config = registry.get_for_model(XRFMeasurement)
        table = config.get_table_class()(XRFMeasurement.all_objects.none())

        column_names = list(table.columns.columns.keys())
        assert "sample" in column_names
        assert "element" in column_names
        assert "concentration_ppm" in column_names


@pytest.mark.django_db
class TestRegistryAutoGenerateAdmin:
    def test_auto_generated_admin_includes_the_type_s_own_fields(self):
        config = registry.get_for_model(XRFMeasurement)
        admin_class = config.get_admin_class()

        assert "element" in admin_class.list_display
