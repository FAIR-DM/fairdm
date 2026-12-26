"""The registry guide says what the code does."""

from decimal import Decimal

import pytest
from cores.grain_sizes import GrainSizeQuerySet
from django.contrib import admin
from django.template import Context, Template
from django_tables2 import Table
from loans.models import Loan
from loans.summary import loans_by_type
from sediments.factories import GrainSizeMeasurementFactory, SedimentSampleFactory
from sediments.filters import GrainSizeMeasurementFilter
from sediments.forms import GrainSizeMeasurementForm
from sediments.models import GrainSizeMeasurement, SedimentSample
from sediments.tables import GrainSizeMeasurementTable

from fairdm.core.measurement.models import Measurement
from fairdm.core.sample.models import Sample
from fairdm.factories import DatasetFactory, PersonFactory
from fairdm.registry import ModelConfiguration, registry
from fairdm.registry.config import COMPONENTS
from fairdm.registry.exceptions import NotRegisteredError
from fairdm.utils.choices import Visibility


def test_the_registry_holds_the_types_the_portal_registered():
    assert SedimentSample in registry.samples
    assert GrainSizeMeasurement in registry.measurements
    assert set(registry.models) == {*registry.samples, *registry.measurements}
    assert Sample not in registry.models
    assert all(issubclass(model, Sample) for model in registry.samples)
    assert all(issubclass(model, Measurement) for model in registry.measurements)


def test_a_type_is_found_by_class_or_by_label():
    by_class = registry.get_for_model(SedimentSample)

    assert by_class.model is SedimentSample
    assert registry.get_for_model("sediments.sedimentsample") is by_class
    assert registry.get_config(SedimentSample) is by_class
    assert [c for c in registry.get_all_configs() if c.model is SedimentSample] == [
        by_class
    ]


def test_an_unregistered_model_raises_and_is_registered_asks():
    with pytest.raises(NotRegisteredError) as refused:
        registry.get_for_model(Sample)

    assert isinstance(refused.value, KeyError)
    assert str(refused.value.args[0]) == (
        "sample.Sample is not registered with the FairDM registry. "
        "Register it with @fairdm.register, or use registry.is_registered() "
        "to ask without raising."
    )
    assert registry.is_registered(SedimentSample)
    assert not registry.is_registered(Sample)
    assert not registry.is_registered("nowhere")


def test_the_registry_returns_new_lists():
    registry.samples.clear()

    assert registry.samples


def test_five_parts_are_built_from_a_registration():
    assert list(COMPONENTS) == ["form", "table", "filterset", "serializer", "admin"]


def test_a_part_takes_its_own_list_then_the_shared_list_then_the_default():
    config = registry.get_for_model(SedimentSample)
    shared = ModelConfiguration(SedimentSample, fields=["name", "core_number"])

    assert config.resolve_fields("table") == [
        "name",
        "core_number",
        "depth",
        "texture",
        "dataset",
    ]
    assert shared.resolve_fields("form") == ["name", "core_number"]
    assert ModelConfiguration(
        SedimentSample, fields=["name", "core_number"], exclude=["name"]
    ).resolve_fields("form") == ["core_number"]
    assert ModelConfiguration(
        SedimentSample, fields=["name", ("core_number", "depth")]
    ).resolve_fields("form") == ["name", "core_number", "depth"]
    defaults = ModelConfiguration(SedimentSample)
    assert "core_number" in defaults.resolve_fields("form")
    assert "options" in defaults.resolve_fields("form")
    assert "options" not in defaults.resolve_fields("serializer")
    assert "tags" not in defaults.resolve_fields("serializer")


def test_a_part_is_built_each_time_it_is_asked_for_unless_supplied():
    config = registry.get_for_model(SedimentSample)
    supplied = registry.get_for_model(GrainSizeMeasurement)

    assert issubclass(config.get_table_class(), Table)
    assert config.get_table_class() is not config.get_table_class()
    assert supplied.get_table_class() is GrainSizeMeasurementTable
    assert supplied.get_form_class() is GrainSizeMeasurementForm
    assert supplied.get_filterset_class() is GrainSizeMeasurementFilter


@pytest.mark.django_db
def test_the_registration_reaches_the_admin_the_api_and_the_listing(client):
    config = registry.get_for_model(SedimentSample)

    assert admin.site.is_registered(SedimentSample)
    assert client.get("/api/v1/samples/sediment-samples/").status_code == 200
    assert (
        f"/collections/samples/{config.get_slug()}/"
        == "/collections/samples/sedimentsample/"
    )
    assert client.get("/collections/samples/sedimentsample/").status_code == 200


@pytest.mark.django_db
def test_loans_by_type_has_a_row_for_each_registered_sample_type():
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    sample = SedimentSampleFactory(dataset=dataset)
    Loan.objects.create(sample=sample, borrower=PersonFactory(), purpose="Pollen")

    rows = loans_by_type()

    assert len(rows) == len(registry.samples)
    assert {
        "name": "sediment samples",
        "loans": 1,
        "url": "/collections/samples/sedimentsample/",
    } in rows
    assert [row["name"] for row in rows][-1] == "sediment samples"


@pytest.mark.django_db
def test_a_template_asks_what_the_registry_knows_without_raising():
    dataset = DatasetFactory()
    sample = SedimentSampleFactory(dataset=dataset)
    template = Template(
        "{% load fairdm %}{% get_registry_info object as info %}"
        "{% if info %}{{ info.get_verbose_name_plural }}{% else %}none{% endif %}"
    )

    assert template.render(Context({"object": sample})) == "sediment samples"
    assert template.render(Context({"object": dataset})) == "none"


@pytest.mark.django_db
def test_queryset_methods_chain_with_the_ones_every_measurement_has():
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    sample = SedimentSampleFactory(dataset=dataset)
    sure = GrainSizeMeasurementFactory(
        dataset=dataset,
        sample=sample,
        method="Laser diffraction",
        uncertainty=Decimal("1.50"),
    )
    GrainSizeMeasurementFactory(
        dataset=dataset, sample=sample, method="Laser diffraction"
    )
    GrainSizeMeasurementFactory(
        dataset=dataset, sample=sample, method="Sieving", uncertainty=Decimal("2.00")
    )

    results = (
        GrainSizeQuerySet(model=GrainSizeMeasurement)
        .by_method("laser diffraction")
        .with_uncertainty()
        .published()
        .with_related()
    )

    assert list(results) == [sure]
    assert type(results[0]) is GrainSizeMeasurement


def test_the_generated_table_has_the_name_the_guide_shows():
    config = registry.get_for_model(SedimentSample)

    assert config.get_table_class().__name__ == "SedimentSampleAutogeneratedTable"


def test_the_configuration_refuses_a_bad_field_and_a_list_with_its_class():
    from django.core.exceptions import ImproperlyConfigured

    from fairdm.registry.exceptions import FieldValidationError

    with pytest.raises(FieldValidationError):
        ModelConfiguration(SedimentSample, fields=["core_numbr"])
    with pytest.raises(ImproperlyConfigured):
        ModelConfiguration(
            SedimentSample,
            table_fields=["name"],
            table_class=GrainSizeMeasurementTable,
        )


class TestRegistryReferenceImports:
    def test_the_names_the_page_imports_are_the_process_registry(self):
        from reference.registry import import_the_registry_names

        import fairdm

        registry_class, register, registry = import_the_registry_names()

        assert isinstance(registry, registry_class)
        assert fairdm.register is register
        assert fairdm.registry is registry
