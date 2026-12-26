"""The model configuration reference page (`reference/model-configuration.md`) holds.

Every value the page quotes is checked against FairDM and the example, and every
file the page includes is loaded.
"""

import importlib
import re
from dataclasses import fields as dataclass_fields
from pathlib import Path

import pytest
from django.contrib import admin
from django.core.exceptions import ImproperlyConfigured
from django.forms import ModelForm
from django_filters import FilterSet
from django_tables2 import Table
from rest_framework.serializers import BaseSerializer
from sediments.forms import GrainSizeMeasurementForm, SedimentSampleForm
from sediments.models import GrainSizeMeasurement, SedimentSample
from sediments.tables import GrainSizeMeasurementTable

from fairdm.core.measurement.config import BaseMeasurementConfiguration
from fairdm.core.models import Measurement, Sample
from fairdm.core.sample.config import BaseSampleConfiguration
from fairdm.registry import (
    Authority,
    Citation,
    MeasurementConfig,
    ModelConfiguration,
    ModelMetadata,
    SampleConfig,
    register,
    registry,
)
from fairdm.registry.config import COMPONENTS, _component_base
from fairdm.registry.exceptions import (
    ConfigurationError,
    DuplicateRegistrationError,
    FieldValidationError,
    RegistryError,
)

EXAMPLE = Path(__file__).resolve().parents[1]
PAGE = EXAMPLE.parent / "reference" / "model-configuration.md"


def page():
    return PAGE.read_text(encoding="utf-8")


def table_rows(text, header):
    """The rows of the Markdown table whose header row starts with `header`."""
    block = re.search(
        rf"^\| {re.escape(header)} \|.*\n\|[-| ]+\|\n((?:\|.*\n)+)", text, re.M
    )
    rows = []
    for line in block.group(1).splitlines():
        cells = re.split(r"(?<!\\)\|", line.strip())[1:-1]
        rows.append([cell.strip() for cell in cells])
    return rows


def code_name(cell):
    """The name a table cell shows, whether as plain code or as a `{py:…}` role."""
    return re.search(r"`~?([\w.]+)`", cell).group(1).split(".")[-1]


def section(text, heading):
    start = text.index(f"\n## {heading}\n")
    end = text.find("\n## ", start + 1)
    return text[start : end if end != -1 else None]


def build(**options):
    return ModelConfiguration(model=SedimentSample, **options)


class TestTheIncludedFiles:
    """Every file the page includes loads, and every included range exists."""

    def test_every_included_file_loads(self):
        included = re.findall(r"\{literalinclude\} \.\./example/(\S+)\.py", page())

        assert sorted(set(included)) == [
            "reference/model_configuration",
            "sediments/config",
        ]
        for path in set(included):
            importlib.import_module(path.replace("/", "."))

    def test_every_marker_the_page_names_is_in_the_reference_module(self):
        module = (EXAMPLE / "reference" / "model_configuration.py").read_text()
        markers = re.findall(r':(?:start-after|end-before): "(.*)"', page())

        assert markers
        for marker in markers:
            assert module.count(marker + "\n") == 1, marker

    def test_no_python_is_pasted_on_the_page(self):
        assert "```python" not in page()


class TestTheDeclaredConfiguration:
    """A configuration built by hand, and the arguments it takes."""

    def test_an_instance_built_by_hand_resolves_its_own_table_fields(self):
        from reference import model_configuration

        assert model_configuration.table == ["name", "depth"]
        assert (
            '# ["name", "depth"]'
            in (EXAMPLE / "reference" / "model_configuration.py").read_text()
        )

    def test_only_the_options_the_page_lists_can_be_overridden(self):
        assert set(ModelConfiguration._OVERRIDABLE) == {
            "metadata",
            "fields",
            "exclude",
            "search_fields",
            "form_fields",
            "table_fields",
            "filterset_fields",
            "serializer_fields",
            "admin_list_display",
            "resource_fields",
            "form_class",
            "table_class",
            "filterset_class",
            "serializer_class",
            "admin_class",
            "display_name",
            "description",
        }
        with pytest.raises(TypeError):
            build(model_name="x")

    def test_each_instance_gets_its_own_copy_of_fields_and_exclude(self):
        first, second = build(), build()
        first.fields.append("name")
        first.exclude.append("name")

        assert second.fields == []
        assert second.exclude == []


class TestTheOptions:
    """The type, default and behaviour of each option."""

    def test_the_defaults(self):
        assert ModelConfiguration.model is None
        assert ModelConfiguration.metadata is None
        assert ModelConfiguration.fields == []
        assert ModelConfiguration.exclude == []
        assert ModelConfiguration.search_fields is None
        assert ModelConfiguration.display_name == ""
        assert ModelConfiguration.description == ""

    def test_built_defaults_fill_in_metadata_and_name_the_type_by_its_model(self):
        config = build()

        assert config.metadata == ModelMetadata()
        assert config.display_name == ""
        assert config.get_display_name() == "sediment sample"
        assert config.get_description() == "sediment sample"

    def test_a_configuration_without_a_model_is_refused(self):
        with pytest.raises(ConfigurationError):
            ModelConfiguration()

    def test_the_options_example_resolves_its_grouped_fields_and_exclusion(self):
        from reference.model_configuration import SedimentSampleConfig

        config = SedimentSampleConfig()

        assert config.resolve_fields("form") == [
            "name",
            "dataset",
            "local_id",
            "status",
            "location",
            "core_number",
            "depth",
            "collected_on",
            "texture",
        ]
        assert config.get_search_fields() == ["name", "local_id", "uuid", "core_number"]
        assert config.get_display_name() == "Sediment sample"
        assert config.get_description() == (
            "A slice of a sediment core, cut at a recorded depth."
        )

    def test_a_path_whose_segment_does_not_resolve_is_refused(self):
        build(fields=["dataset__name"])
        with pytest.raises(FieldValidationError):
            build(fields=["dataset__nothing"])

    def test_a_search_path_must_end_in_a_text_field(self):
        build(search_fields=["core_number"])
        for path in ("depth", "collected_on", "location", "nothing"):
            with pytest.raises(FieldValidationError):
                build(search_fields=[path])

    def test_listing_a_path_already_searched_changes_nothing(self):
        assert build(search_fields=["name"]).get_search_fields() == [
            "name",
            "local_id",
            "uuid",
        ]

    def test_metadata_description_wins_over_the_description_option(self):
        config = build(
            description="Option.", metadata=ModelMetadata(description="Metadata.")
        )

        assert config.get_description() == "Metadata."
        assert build(description="Option.").get_description() == "Option."

    def test_exclude_accepts_names_that_are_not_fields(self):
        assert "core_number" not in build(
            exclude=["nothing", "core_number"]
        ).resolve_fields("table")


class TestTheComponents:
    """The component field lists, classes, factories and their bases."""

    def test_the_field_list_table_names_every_component_list(self):
        names = [
            code_name(row[0])
            for row in table_rows(page(), "Name | Component | What it lists")
        ]

        assert names == [
            *(
                spec.fields_attr
                for spec in COMPONENTS.values()
                if spec.fields_attr != "admin_list_display"
            ),
            "resource_fields",
            "admin_list_display",
        ]
        for name in names:
            assert getattr(ModelConfiguration, name) is None

    def test_the_lists_example_resolves_each_components_own_list(self):
        from reference.model_configuration import SedimentSampleListsConfig

        config = SedimentSampleListsConfig()

        assert config.resolve_fields("table") == [
            "name",
            "core_number",
            "depth",
            "texture",
            "dataset",
        ]
        assert config.resolve_fields("serializer") == [
            "core_number",
            "depth",
            "collected_on",
            "texture",
        ]
        assert config.resolve_fields("form") == BaseSampleConfiguration.fields

    def test_an_empty_list_is_not_the_same_as_none(self):
        assert build(table_fields=[]).resolve_fields("table") == []
        assert build(table_fields=None).resolve_fields("table")

    def test_the_class_table_gives_each_components_base(self):
        rows = table_rows(page(), "Name | Component | The class must subclass")
        bases = {
            "form_class": ModelForm,
            "table_class": Table,
            "filterset_class": FilterSet,
            "serializer_class": BaseSerializer,
            "admin_class": admin.ModelAdmin,
        }

        assert [code_name(row[0]) for row in rows] == list(bases)
        for name, spec in COMPONENTS.items():
            assert _component_base(name) is bases[spec.class_attr]
            assert getattr(ModelConfiguration, spec.class_attr) is None
            base = bases[spec.class_attr]
            row = next(r for r in rows if code_name(r[0]) == spec.class_attr)
            assert f"`{base.__module__.split('.')[0]}" in row[2]
            assert base.__name__ in row[2]

    def test_the_classes_example_takes_a_class_and_a_dotted_path(self):
        from reference.model_configuration import GrainSizeMeasurementConfig

        config = GrainSizeMeasurementConfig()

        assert config.get_form_class() is GrainSizeMeasurementForm
        assert config.get_table_class() is GrainSizeMeasurementTable

    def test_a_wrong_dotted_path_fails_when_the_instance_is_built(self):
        with pytest.raises(ImportError):
            build(table_class="sediments.tables.NoSuchTable")

    def test_a_class_and_an_inherited_field_list_are_refused_together(self):
        class WithAFormList(BaseSampleConfiguration):
            form_fields = ["name"]

        class Both(WithAFormList):
            model = SedimentSample
            form_class = SedimentSampleForm

        with pytest.raises(ImproperlyConfigured):
            Both()

    def test_a_measurement_type_replaces_one_component_with_its_class(self):
        class OwnForm(BaseMeasurementConfiguration):
            model = GrainSizeMeasurement
            form_class = GrainSizeMeasurementForm

        config = OwnForm()

        assert config.get_form_class() is GrainSizeMeasurementForm
        assert "method" not in config.resolve_fields("table")

    def test_the_components_table_matches_the_component_rows(self):
        rows = table_rows(page(), "Component | Field list | Class | Factory")
        names = {"filter set": "filterset"}

        assert len(rows) == len(COMPONENTS) == 5
        for kind, fields_attr, class_attr, factory, left_out in rows:
            spec = COMPONENTS[names.get(kind, kind)]
            assert fields_attr == f"`{spec.fields_attr}`"
            assert class_attr == f"`{spec.class_attr}`"
            assert factory == f"`{spec.factory}`"
            assert left_out == ", ".join(f"`{n}`" for n in spec.default_exclude)

    def test_the_factories_take_the_arguments_the_page_names(self):
        import inspect

        from fairdm.registry import factories

        assert {"model", "fields"} <= set(
            inspect.signature(factories.ComponentFactory).parameters
        )
        assert "declared" in inspect.signature(factories.FormFactory).parameters
        assert "search_fields" in inspect.signature(factories.FilterFactory).parameters
        for spec in COMPONENTS.values():
            assert hasattr(getattr(factories, spec.factory), "generate")


class TestTheFieldResolution:
    """The order a field list is chosen in, and the framework's own choice."""

    def test_a_components_own_list_wins_then_fields_then_the_default(self):
        assert build(fields=["name"], table_fields=["depth"]).resolve_fields(
            "table"
        ) == ["depth"]
        assert build(fields=["name"]).resolve_fields("table") == ["name"]
        assert build().resolve_fields("table") == ModelConfiguration.get_default_fields(
            SedimentSample
        )

    def test_tuples_are_flattened_and_exclude_removed(self):
        config = build(fields=[("name", "depth"), "texture"], exclude=["texture"])

        assert config.resolve_fields("table") == ["name", "depth"]

    def test_the_default_choice_leaves_out_keys_pointers_and_type_columns(self):
        names = ModelConfiguration.get_default_fields(SedimentSample)

        assert not {"id", "uuid", "polymorphic_ctype", "added", "modified"} & set(names)
        assert not [name for name in names if name.endswith("_ptr")]


class TestTheMethods:
    """The values the methods return for the sediment sample's registration."""

    def test_each_accessor_returns_what_the_page_says(self):
        from reference import model_configuration as example

        assert example.form_class is SedimentSampleForm
        assert issubclass(example.table_class, Table)
        assert issubclass(example.filterset_class, FilterSet)
        assert issubclass(example.serializer_class, BaseSerializer)
        assert issubclass(example.admin_class, admin.ModelAdmin)
        assert example.table_fields == [
            "name",
            "core_number",
            "depth",
            "texture",
            "dataset",
        ]
        assert example.search_fields == ["name", "local_id", "uuid", "core_number"]
        assert example.display_name == "sediment sample"
        assert example.slug == "sedimentsample"
        assert example.verbose_name == "sediment sample"
        assert example.verbose_name_plural == "sediment samples"
        assert example.default_fields == ModelConfiguration.get_default_fields(
            SedimentSample
        )

    def test_the_comments_quote_what_the_methods_return(self):
        module = (EXAMPLE / "reference" / "model_configuration.py").read_text()

        assert '# ["name", "local_id", "uuid", "core_number"]' in module
        assert '# "sediment sample"' in module
        assert '# "sedimentsample"' in module
        assert "# SedimentSampleForm" in module

    def test_a_sample_and_a_measurement_are_searched_by_the_same_paths(self):
        measurement = ModelConfiguration(model=GrainSizeMeasurement)

        assert measurement.get_search_fields() == ["name", "local_id", "uuid"]
        assert build().get_search_fields() == ["name", "local_id", "uuid"]

    def test_get_default_fields_is_a_class_method(self):
        assert isinstance(
            ModelConfiguration.__dict__["get_default_fields"], classmethod
        )

    def test_every_method_on_the_page_is_a_method_of_the_class(self):
        names = re.findall(r"ModelConfiguration\.(\w+)`\n", section(page(), "Methods"))

        assert len(names) == 13
        for name in names:
            assert callable(getattr(ModelConfiguration, name))

    def test_no_accessor_caches_its_class(self):
        config = build()

        assert config.get_form_class() is not config.get_form_class()


class TestTheMetadata:
    """The `ModelMetadata`, `Authority` and `Citation` tables."""

    def test_the_metadata_table_matches_the_dataclass(self):
        rows = table_rows(page(), "Attribute | Type | Default | What it holds")
        empty = ModelMetadata()

        assert [row[0] for row in rows] == [
            f"`{field.name}`" for field in dataclass_fields(ModelMetadata)
        ]
        for name, default in [(row[0], row[2]) for row in rows]:
            value = getattr(empty, name.strip("`"))
            assert default == (
                "`None`" if value is None else f"`{value!r}`".replace("'", '"')
            )

    def test_the_authority_and_citation_table_matches_the_dataclasses(self):
        rows = table_rows(page(), "Class | Attribute | Type | Default | What it holds")
        classes = {"Authority": Authority, "Citation": Citation}

        assert [(row[0], row[1]) for row in rows] == [
            (f"`{name}`", f"`{field.name}`")
            for name, cls in classes.items()
            for field in dataclass_fields(cls)
        ]
        assert Authority(name="A") == Authority(name="A", short_name="", website="")
        assert Citation() == Citation(text="", doi="")
        for cls in (Authority, Citation):
            assert cls.__dataclass_params__.kw_only
        with pytest.raises(TypeError):
            Authority()

    def test_the_metadata_example_builds(self):
        from reference.model_configuration import metadata

        assert metadata.authority.short_name == "SCWG"
        assert metadata.citation.doi.startswith("10.")


class TestTheBaseConfigurations:
    """The kind-named configurations and the base configurations."""

    def test_the_kind_named_configurations_add_nothing(self):
        for cls in (SampleConfig, MeasurementConfig):
            assert cls.__bases__ == (ModelConfiguration,)
            assert [name for name in vars(cls) if not name.startswith("__")] == []

    def test_the_sample_kind_example_uses_the_frameworks_own_choice(self):
        from reference.model_configuration import default_config

        assert default_config.resolve_fields("table") == (
            ModelConfiguration.get_default_fields(SedimentSample)
        )

    def test_the_base_configuration_table_names_their_modules(self):
        rows = table_rows(page(), "Class | Module | Described on")

        assert [(code_name(row[0]), row[1]) for row in rows] == [
            (cls.__name__, f"`{cls.__module__}`")
            for cls in (BaseSampleConfiguration, BaseMeasurementConfiguration)
        ]
        assert BaseSampleConfiguration.fields
        assert BaseMeasurementConfiguration.fields

    def test_the_import_section_names_what_fairdm_registry_exports(self):
        package = importlib.import_module("fairdm.registry")

        text = section(page(), "Import")
        for name in re.findall(r"`(\w+)`", text.split(" are imported")[0]):
            assert hasattr(package, name), name


class TestTheRefusals:
    """What the registry refuses, with the exception and message the page gives."""

    def test_the_registry_exceptions_subclass_registry_error(self):
        for error in (
            ConfigurationError,
            FieldValidationError,
            DuplicateRegistrationError,
        ):
            assert issubclass(error, RegistryError)

    def test_a_component_with_a_field_list_and_a_class_is_refused(self):
        with pytest.raises(ImproperlyConfigured):
            build(form_fields=["name"], form_class=SedimentSampleForm)

    def test_a_class_with_the_wrong_base_is_refused(self):
        with pytest.raises(ConfigurationError):
            build(table_class=SedimentSampleForm)

    def test_an_admin_that_is_not_a_child_admin_is_refused(self):
        class PlainAdmin(admin.ModelAdmin):
            pass

        with pytest.raises(ConfigurationError):
            build(admin_class=PlainAdmin)

    def test_the_registry_refuses_models_it_cannot_register(self):
        from fairdm.contrib.contributors.models import Person
        from fairdm.core.abstract import BaseModel

        for model in (BaseModel, Sample, Measurement, Person):
            with pytest.raises(ConfigurationError):
                registry.register(model)
        assert not registry.is_registered(Person)

    def test_register_refuses_a_class_without_a_model(self):
        class NoModel(ModelConfiguration):
            pass

        with pytest.raises(ValueError, match="must specify a 'model'"):
            register(NoModel)

    def test_the_field_errors_read_as_the_page_shows(self):
        quoted = re.findall(r"```text\n(Invalid field .*)\n```", page())

        def ours(text):
            text = text.replace("RockSample", "SedimentSample")
            return text.replace("rock_type", "core_number").replace(
                "rock_typ", "core_numbr"
            )

        with pytest.raises(FieldValidationError) as close:
            build(fields=["core_numbr"])
        with pytest.raises(FieldValidationError) as stopped:
            build(fields=["core_number__x"])

        assert [str(close.value), str(stopped.value)] == [ours(q) for q in quoted]

    def test_a_duplicate_registration_names_the_first_registration(self):
        quoted = re.search(r"```text\n(RockSample already .*)\n```", page()).group(1)
        expected = quoted.replace("RockSample", "SedimentSample").replace(
            "rocks.config", "sediments.config"
        )

        with pytest.raises(DuplicateRegistrationError) as duplicate:
            registry.register(SedimentSample)

        first, _, _ = expected.partition(" Attempted")
        message = str(duplicate.value)
        assert message.startswith(first + " Attempted duplicate registration from ")
        test = self.test_a_duplicate_registration_names_the_first_registration
        assert message.endswith(f"{__name__}.{type(self).__name__}.{test.__name__}.")
