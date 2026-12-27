"""The Measurement reference page holds: ``reference/measurement.md``.

Every value the page quotes is checked against FairDM's measurement model and the
example's grain size measurement, and every example the page includes from
``reference/measurement.py`` runs.
"""

import importlib
import inspect
import re
from decimal import Decimal
from pathlib import Path

import pytest
from django.contrib.contenttypes.fields import GenericRelation
from django.contrib.gis.db.models import PointField
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from reference import measurement as examples
from sediments.factories import GrainSizeMeasurementFactory, SedimentSampleFactory
from sediments.models import GrainSizeMeasurement

from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.core.measurement.config import COMMON_FIELDS, BaseMeasurementConfiguration
from fairdm.core.measurement.models import (
    EffectiveLocation,
    Measurement,
    MeasurementDate,
    MeasurementDescription,
    MeasurementIdentifier,
)
from fairdm.core.vocabularies import (
    CONTRIBUTOR_ROLES,
    DATE_TYPES,
    DESCRIPTION_TYPES,
    IDENTIFIER_TYPES,
)
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.templatetags.fairdm import ureg
from fairdm.utils.choices import Visibility

EXAMPLE = Path(__file__).resolve().parents[1]
PAGE = EXAMPLE.parent / "reference" / "measurement.md"
INCLUDE = re.compile(r"```\{literalinclude\} (\S+)\n(.*?)```", re.S)
LAB = (8.4037, 49.0069)


def page():
    return PAGE.read_text(encoding="utf-8")


def section(heading):
    """The text of a page section, from its heading to the next of its level."""
    level = heading.split(" ")[0]
    text = page().split(f"\n{heading}\n", 1)[1]
    return re.split(rf"\n{level} ", text, maxsplit=1)[0]


def table(heading):
    """The rows of the first table in a section, each a list of its cells."""
    lines = section(heading).splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("| "))
    rows = []
    for line in lines[start + 2 :]:
        if not line.startswith("| "):
            break
        rows.append([cell.strip() for cell in line.strip("|").split(" | ")])
    return rows


def codes(text):
    return re.findall(r"`([^`]+)`", text)


def includes():
    """Each file the page includes, with the options of its directive."""
    found = []
    for path, body in INCLUDE.findall(page()):
        options = dict(re.findall(r'^:([\w-]+): "?(.*?)"?$', body, re.M))
        found.append(((PAGE.parent / path).resolve(), options))
    return found


def entries():
    """The entry headings that link to a generated page, with the signature given."""
    return re.findall(
        r"^### \{py:meth\}`~([\w.]+)`\n\n- \*\*Signature\*\*: `([^`]+)`",
        page(),
        re.M,
    )


def resolve(dotted):
    module, _, rest = dotted.partition(".")
    target = importlib.import_module(module)
    for part in rest.split("."):
        try:
            target = getattr(target, part)
        except AttributeError:
            target = importlib.import_module(f"{target.__name__}.{part}")
    return target


def plain_signature(function, name):
    """A signature as the page writes it, without annotations."""
    parts = []
    for parameter in inspect.signature(function).parameters.values():
        if parameter.name == "self":
            continue
        if parameter.kind is parameter.VAR_POSITIONAL:
            parts.append(f"*{parameter.name}")
        elif parameter.kind is parameter.VAR_KEYWORD:
            parts.append(f"**{parameter.name}")
        elif parameter.default is parameter.empty:
            parts.append(parameter.name)
        else:
            parts.append(f"{parameter.name}={parameter.default!r}")
    return f"{name}({', '.join(parts)})"


@pytest.fixture
def sample():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(
        dataset=dataset, location=examples.Point(*LAB, srid=4326)
    )


@pytest.fixture
def measurement(sample):
    return examples.create_measurement(sample)


@pytest.fixture
def reported():
    """The grain size the methods' examples call them on."""
    return GrainSizeMeasurement(
        name="Run 1",
        value=ureg.Quantity(Decimal("48.25"), "micrometer"),
        uncertainty=ureg.Quantity(Decimal("0.5"), "micrometer"),
    )


class TestIncludedFiles:
    @pytest.mark.parametrize(
        ("path", "options"), includes(), ids=lambda value: str(value)[-40:]
    )
    def test_each_included_file_loads_and_its_range_starts_at_the_imports(
        self, path, options
    ):
        module = ".".join(path.relative_to(EXAMPLE).with_suffix("").parts)
        importlib.import_module(module)
        lines = path.read_text(encoding="utf-8").splitlines()
        if "start-after" not in options:
            return
        start = options["start-after"]
        assert lines.count(start) == 1, start
        if "end-before" in options:
            assert lines.count(options["end-before"]) == 1
        first = next(line for line in lines[lines.index(start) + 1 :] if line)
        assert first.startswith(("from ", "import ", "def ", "class ")), first

    def test_the_value_fields_range_shows_both_fields_of_the_example(self):
        text = (EXAMPLE / "sediments" / "models.py").read_text(encoding="utf-8")
        shown = text.split("    value = models.DecimalQuantityField", 1)[1]
        shown = shown.split("class Meta", 1)[0]

        assert "uncertainty = models.DecimalQuantityField" in shown

    def test_the_page_includes_its_reference_module_and_pastes_no_python(self):
        paths = {path.name for path, _ in includes()}

        assert {"measurement.py", "models.py", "config.py"} <= paths
        assert "```python" not in page()


class TestEntries:
    @pytest.mark.parametrize(("dotted", "signature"), entries())
    def test_each_entry_gives_the_signature_of_the_method_it_links_to(
        self, dotted, signature
    ):
        name = dotted.rsplit(".", 1)[1]

        assert plain_signature(resolve(dotted), name) == signature

    def test_the_entries_without_a_generated_page_give_their_signature(self):
        text = page()
        queryset = Measurement.objects.all()
        for name in ("instance_of", "not_instance_of"):
            signature = plain_signature(getattr(queryset, name), name)
            assert f"- **Signature**: `{signature}`" in text
        assert "- **Signature**: `__str__()`" in text
        assert plain_signature(Measurement.__str__, "__str__") == "__str__()"

    def test_every_method_and_queryset_method_has_an_entry(self):
        listed = {dotted.rsplit(".", 1)[1] for dotted, _ in entries()}

        assert {
            "get_value",
            "print_value",
            "effective_location_for",
            "get_absolute_url",
            "with_related",
            "with_metadata",
            "with_effective_location",
            "inside",
            "within_distance",
            "nearest",
            "published",
            "outside_private_projects",
            "visible_to",
            "with_level",
            "accessible_to",
        } <= listed


@pytest.mark.django_db
class TestBaseModel:
    def test_a_bare_measurement_fails_validation(self, sample):
        bare = Measurement(name="bare", sample=sample, dataset=sample.dataset)

        with pytest.raises(ValidationError):
            bare.full_clean()


class TestFields:
    def test_the_table_gives_each_field_its_type_and_default(self):
        rows = {codes(row[0])[0]: row for row in table("## Fields")}
        field = Measurement._meta.get_field

        assert field("uuid").prefix == "m"
        assert not field("uuid").editable
        assert field("uuid").unique
        assert "prefix `m`" in rows["uuid"][2]
        dataset = field("dataset").remote_field
        assert dataset.related_name == "measurements"
        assert getattr(dataset.on_delete, "action", dataset.on_delete) is (
            models.CASCADE
        )
        sample = field("sample").remote_field
        assert getattr(sample.on_delete, "action", sample.on_delete) is (
            models.RESTRICT
        )
        assert field("sample").related_model._meta.label == "sample.Sample"
        assert field("local_id").max_length == 255
        assert field("local_id").db_index
        assert "255 characters, indexed" in rows["local_id"][1]
        assert isinstance(field("location"), PointField)
        assert field("location").srid == 4326
        for name in ("location_elevation", "location_uncertainty"):
            assert isinstance(field(name), models.FloatField)
        assert isinstance(field("contributors"), GenericRelation)

    def test_the_table_has_the_columns_of_a_model_field_table(self):
        header = section("## Fields").split("\n| ", 1)[1].split("\n", 1)[0]

        assert header == "Field | Type | Default | What it holds |"

    @pytest.mark.django_db
    def test_the_example_creates_a_measurement_its_sample_lists(self, measurement):
        sample = measurement.sample
        measurement.refresh_from_db()

        assert measurement.uuid.startswith("m")
        assert measurement.value == ureg.Quantity(Decimal("48.25"), "micrometer")
        assert list(sample.measurements.all()) == [measurement]
        assert type(sample.measurements.get()) is GrainSizeMeasurement

    @pytest.mark.django_db
    def test_deleting_a_sample_with_measurements_is_refused(self, measurement):
        with pytest.raises(models.RestrictedError):
            measurement.sample.delete()

    def test_the_base_declares_no_value_fields_and_the_example_type_does(self):
        names = {field.name for field in Measurement._meta.get_fields()}
        rows = [codes(row[0])[0] for row in table("### The value fields")]

        assert rows == ["value", "uncertainty"]
        assert not {"value", "uncertainty"} & names
        for name in rows:
            GrainSizeMeasurement._meta.get_field(name)


class TestNamesATypeCannotReuse:
    def listed(self, label):
        line = next(
            line
            for line in section("### Names a type cannot reuse").splitlines()
            if line.startswith(f"- {label}:")
        )
        return codes(line)

    def test_the_fields_are_the_fields_a_measurement_inherits(self):
        fields = [
            field.name
            for field in Measurement._meta.get_fields()
            if not field.auto_created or field.concrete
        ]

        assert sorted(self.listed("Fields")) == sorted(fields)

    def test_the_reverse_accessors_are_the_ones_on_every_measurement(self):
        reverse_names = {
            field.get_accessor_name()
            for field in Measurement._meta.get_fields()
            if field.auto_created and not field.concrete
            if not (field.one_to_one and field.parent_link)
            if field.related_model._meta.app_label == "measurement"
        }

        assert set(self.listed("Reverse accessors")) == reverse_names


class TestClassAttributes:
    def test_each_attribute_names_the_measurement_collection(self):
        assert f"{CONTRIBUTOR_ROLES}/measurement" == Measurement.CONTRIBUTOR_ROLES
        assert f"{DATE_TYPES}/measurement" == Measurement.DATE_TYPES
        assert f"{DESCRIPTION_TYPES}/measurement" == Measurement.DESCRIPTION_TYPES
        assert f"{IDENTIFIER_TYPES}/measurement" == Measurement.IDENTIFIER_TYPES
        assert GrainSizeMeasurement.type_of is Measurement
        names = [codes(row[0])[0] for row in table("## Class attributes")]
        assert names == [
            "CONTRIBUTOR_ROLES",
            "DATE_TYPES",
            "DESCRIPTION_TYPES",
            "IDENTIFIER_TYPES",
            "type_of",
        ]

    def test_the_example_returns_the_address_its_comment_gives(self):
        source = inspect.getsource(examples.measurement_date_types)
        quoted = re.search(r'# "(.*)"', source).group(1)

        assert examples.measurement_date_types() == quoted
        assert quoted == "https://w3id.org/fairdm/vocabularies/date-types/measurement"


@pytest.mark.django_db
class TestDescriptionsDatesAndIdentifiers:
    heading = "## Descriptions, dates and identifiers"

    def collection(self, address):
        from controlled_vocabularies.models import Record

        members = Record.objects.get(uri=address).member_uris()
        return [uri.rsplit("/", 1)[1] for uri in members]

    def test_the_types_are_those_of_each_collection(self):
        rows = {codes(row[0])[0]: codes(row[1]) for row in table(self.heading)}

        assert rows["MeasurementDescription"] == self.collection(
            Measurement.DESCRIPTION_TYPES
        )
        assert rows["MeasurementDate"] == self.collection(Measurement.DATE_TYPES)
        assert rows["MeasurementIdentifier"] == self.collection(
            f"{IDENTIFIER_TYPES}/measurement"
        )

    def test_the_roles_are_those_of_the_measurement_collection(self):
        line = next(
            line
            for line in section(self.heading).splitlines()
            if line.startswith("The roles a person")
        )

        assert codes(line) == self.collection(Measurement.CONTRIBUTOR_ROLES)

    def test_the_values_have_the_limits_the_table_gives(self):
        description = MeasurementDescription._meta.get_field("value")

        assert [v.limit_value for v in description.validators] == [20000]
        assert MeasurementIdentifier._meta.get_field("value").max_length == 255
        assert type(MeasurementDate._meta.get_field("value")).__name__ == (
            "PartialDateField"
        )

    def test_create_refuses_a_type_outside_the_collection(self, measurement):
        with pytest.raises(ValidationError):
            MeasurementDate.objects.create(
                related=measurement, type_id=f"{DATE_TYPES}/collected", value="2025"
            )

    def test_the_example_dates_the_setup_to_june_2025(self, measurement):
        value = examples.date_setup(measurement)

        assert (value.year, value.month, value.day) == (2025, 6, None)


class TestMethods:
    def test_the_value_examples_return_what_their_comments_say(self, reported):
        result = examples.result_of(reported)

        assert result.value == ureg.Quantity(Decimal("48.25"), "micrometer")
        assert result.error == ureg.Quantity(Decimal("0.5"), "micrometer")
        assert examples.printed_result_of(reported) == "48.25 ± 0.50 μm"
        assert examples.name_of(reported) == "48.25 ± 0.50 μm"
        assert examples.name_of(GrainSizeMeasurement(name="Run 1")) == "Run 1"

    def test_the_effective_location_has_the_attributes_the_table_gives(self):
        names = [codes(row[0])[0] for row in table("### {py:class}" + self.target)]

        assert names == list(EffectiveLocation._fields)

    target = "`~fairdm.core.measurement.models.EffectiveLocation`"

    @pytest.mark.django_db
    def test_a_measurement_without_a_location_takes_its_sample_s(self, measurement):
        assert examples.where_made(measurement, None) == "sample"

        measurement.location = examples.Point(8.5, 49.1, srid=4326)
        measurement.save()
        assert examples.where_made(measurement, None) == "own"

    @pytest.mark.django_db
    def test_the_overview_address_is_the_measurement_s_page(self, measurement):
        assert examples.overview_address(measurement) == reverse(
            "measurement:overview", kwargs={"uuid": measurement.uuid}
        )


@pytest.mark.django_db
class TestQueryset:
    def test_the_loading_methods_return_every_measurement(self, measurement):
        assert list(examples.measurements_with_credits()) == [measurement]
        assert list(examples.measurements_with_metadata()) == [measurement]
        located = examples.measurements_located_for(None).get()
        assert located.effective_location.coords == LAB

    def test_the_place_methods_use_the_effective_location(self, measurement):
        far_sample = SedimentSampleFactory(
            dataset=measurement.dataset, location=examples.Point(13.4, 52.5, srid=4326)
        )
        far = GrainSizeMeasurementFactory(
            sample=far_sample, dataset=measurement.dataset
        )

        assert list(examples.measurements_around_karlsruhe(None)) == [measurement]
        assert list(examples.measurements_near_the_lab(None)) == [measurement]
        assert list(examples.measurements_by_distance(None)) == [measurement, far]

    def test_the_access_methods_follow_the_measurement_s_own_dataset(self, measurement):
        private = DatasetFactory()
        hidden = GrainSizeMeasurementFactory(sample=measurement.sample, dataset=private)
        person = PersonFactory()
        contribution = Crediting(private).add(person)
        Crediting(private).update(contribution, roles=[], level=ContributionLevel.EDIT)

        assert list(examples.published_measurements()) == [measurement]
        assert list(examples.listed_measurements()) == [measurement]
        assert set(examples.measurements_for(person)) == {measurement, hidden}
        assert list(examples.measurements_for(None)) == [measurement]
        assert list(examples.measurements_user_edits(person)) == [hidden]
        assert list(examples.measurements_user_may_edit(person)) == [hidden]

    def test_the_type_filters_split_the_measurements_by_type(self, measurement):
        assert list(examples.grain_sizes_among_all()) == [measurement]
        assert list(examples.other_measurements_among_all()) == []


class TestMetaConfigurationAndBases:
    def test_the_meta_table_gives_the_model_s_options(self):
        rows = {codes(row[0])[0]: row[1] for row in table("## Meta")}
        permissions = [codename for codename, _ in Measurement._meta.permissions]

        assert rows["ordering"] == f"`{Measurement._meta.ordering}`".replace("'", '"')
        assert Measurement._meta.default_related_name == "measurements"
        assert codes(rows["default_related_name"]) == ["measurements"]
        assert codes(rows["permissions"]) == permissions

    def test_the_base_configuration_table_gives_each_attribute(self):
        rows = {codes(row[0])[0]: row[1] for row in table("## Base configuration")}
        base = BaseMeasurementConfiguration

        assert list(rows) == ["fields"]
        assert codes(rows["fields"]) == base.fields
        common = {
            found.group(1): codes(found.group(2))
            for found in re.finditer(
                r"^\| (Form|Table|Filter set) \| (.*) \|$",
                section("## Base configuration"),
                re.M,
            )
        }
        assert common == {
            "Form": COMMON_FIELDS["form"],
            "Table": COMMON_FIELDS["table"],
            "Filter set": COMMON_FIELDS["filterset"],
        }

    def test_the_type_s_own_fields_follow_the_base_list(self):
        from sediments.config import GrainSizeMeasurementConfig

        config = BaseMeasurementConfiguration(
            model=GrainSizeMeasurement, fields=["method"]
        )

        assert config.resolve_fields("table") == [
            *COMMON_FIELDS["table"],
            "method",
        ]
        assert GrainSizeMeasurementConfig.form_fields is None

    def test_each_base_class_is_in_the_module_the_table_names(self):
        for name, module, _ in table("## Admin, form and filter bases"):
            importlib.import_module(codes(module)[0]).__dict__[codes(name)[0]]
