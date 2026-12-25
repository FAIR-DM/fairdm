"""The Model fields reference page holds: ``reference/model-fields.md``.

Every value the page quotes is checked against FairDM's field classes and the
vocabulary package's, and every example the page includes from
``reference/model_fields.py`` and ``sediments/models.py`` loads or runs.
"""

import datetime
import importlib
import inspect
import re
from pathlib import Path

import pytest
from controlled_vocabularies.fields import ConceptField, MultiConceptField
from controlled_vocabularies.models import Record
from django.core.exceptions import ValidationError
from django.db import connection
from django.db import models as django_models
from pint.errors import DimensionalityError, UndefinedUnitError
from reference import model_fields as examples
from sediments.factories import SedimentSampleFactory
from sediments.models import SEDIMENT_TEXTURE, GrainSizeMeasurement, SedimentSample

from fairdm.contrib.contributors.models import Contribution
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.core.sample.models import Sample
from fairdm.db import fields, models
from fairdm.factories import PersonFactory
from fairdm.templatetags.fairdm import ureg

EXAMPLE = Path(__file__).resolve().parents[1]
PAGE = EXAMPLE.parent / "reference" / "model-fields.md"
INCLUDE = re.compile(r"```\{literalinclude\} (\S+)\n(.*?)```", re.S)
LABELS = ["Signature", "Default", "What it does", "Accepts", "Stores", "Form field"]
QUANTITY_FIELDS = [
    "QuantityField",
    "DecimalQuantityField",
    "IntegerQuantityField",
    "BigIntegerQuantityField",
    "PositiveIntegerQuantityField",
]


def page():
    return PAGE.read_text(encoding="utf-8")


def codes(text):
    return re.findall(r"`([^`]+)`", text)


def includes():
    """Each file the page includes, with the options of its directive."""
    found = []
    for path, body in INCLUDE.findall(page()):
        options = dict(re.findall(r'^:([\w-]+): "?(.*?)"?$', body, re.M))
        found.append(((PAGE.parent / path).resolve(), options))
    return found


def entry(name):
    """The bullets of a field type's entry, by label, in the page's order."""
    heading = re.search(
        rf"^#+ (?:\{{py:class\}}`~[\w.]+\.{name}`|`{name}`)\n\n((?:- .*\n)+)",
        page(),
        re.M,
    )
    return dict(re.findall(r"^- \*\*(.+?)\*\*: (.*)$", heading.group(1), re.M))


def plain_signature(function, name):
    """A signature as the page writes it, without annotations."""
    parts = []
    for parameter in inspect.signature(function).parameters.values():
        if parameter.kind is parameter.VAR_POSITIONAL:
            parts.append(f"*{parameter.name}")
        elif parameter.kind is parameter.VAR_KEYWORD:
            parts.append(f"**{parameter.name}")
        elif parameter.default is parameter.empty:
            parts.append(parameter.name)
        else:
            parts.append(f"{parameter.name}={parameter.default!r}")
    return f"{name}({', '.join(parts)})"


def dotted(cls):
    return f"{cls.__module__}.{cls.__qualname__}"


@pytest.fixture
def sample():
    return SedimentSampleFactory(core_number="C-14", undated=True)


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
        if "start-after" in options:
            start = options["start-after"]
            assert lines.count(start) == 1, start
            if "end-before" in options:
                assert lines.count(options["end-before"]) == 1
            first = next(line for line in lines[lines.index(start) + 1 :] if line)
        else:
            first = next(line for line in lines if options["start-at"] in line)
        assert first.startswith(("from ", "import ", "def ", "class ")), first

    def test_the_declaring_range_shows_the_sediment_sample_s_fields(self):
        text = (EXAMPLE / "sediments" / "models.py").read_text(encoding="utf-8")
        shown = text.split("from controlled_vocabularies.fields import ConceptField")
        shown = shown[1].split("class Meta", 1)[0]

        for declaration in (
            "models.QuantityField(",
            "models.PartialDateField(",
            "ConceptField(",
        ):
            assert declaration in shown

    def test_the_page_includes_its_examples_and_pastes_no_python(self):
        paths = {path.name for path, _ in includes()}

        assert paths == {"model_fields.py", "models.py"}
        assert "```python" not in page()
        assert "CoreSample" not in page()


class TestEntryLayout:
    @pytest.mark.parametrize(
        "name",
        [*QUANTITY_FIELDS, "PartialDateField", "ConceptField", "MultiConceptField"],
    )
    def test_each_entry_gives_its_facts_in_the_standard_order(self, name):
        labels = list(entry(name))

        assert labels == [label for label in LABELS if label in labels]
        assert labels[0] == "Signature"


class TestQuantityFields:
    @pytest.mark.parametrize("name", QUANTITY_FIELDS)
    def test_each_entry_matches_its_class(self, name):
        cls = getattr(fields, name)
        facts = entry(name)

        assert codes(facts["Signature"])[0] == plain_signature(cls, name)
        assert getattr(models, name) is cls
        assert f"`fairdm.db.models.{name}`" in facts["What it does"]
        assert codes(facts["Form field"]) == [dotted(cls.form_field_class)]
        field = (
            cls("meter", max_digits=5, decimal_places=2)
            if "Decimal" in name
            else (cls("meter"))
        )
        assert codes(facts["Stores"])[-1] == field.get_internal_type()

    def test_the_example_reads_a_depth_back_in_metres(self, db, sample):
        depth = examples.store_depth(sample)

        assert depth.units == ureg.meter
        assert depth.magnitude == pytest.approx(1.2)
        assert "# 1.2 meter" in inspect.getsource(examples.store_depth)

    def test_an_unknown_base_unit_or_a_choice_of_another_dimension_fails(self):
        with pytest.raises(UndefinedUnitError):
            models.QuantityField("furlongs per fortnightly")
        with pytest.raises(DimensionalityError):
            models.QuantityField("meter", unit_choices=["second"])

    def test_the_base_unit_is_the_first_choice(self):
        depth = examples.CoreDepth._meta.get_field("depth")
        units = [str(unit) for unit in depth.formfield().units]

        assert units[0] == "meter"
        assert set(units) == {"meter", "centimeter", "foot"}

    def test_validators_compare_the_number(self, db, sample):
        sample.depth = -1
        with pytest.raises(ValidationError):
            sample.full_clean()

    def test_the_declared_examples_have_the_units_the_page_shows(self):
        field = examples.MedianGrainSize._meta.get_field("value")

        assert (field.max_digits, field.decimal_places) == (10, 2)
        assert str(field.base_units) == "micrometer"
        assert type(GrainSizeMeasurement._meta.get_field("value")) is (
            models.DecimalQuantityField
        )
        for model, name, unit in (
            (examples.StorageTime, "storage_time", "day"),
            (examples.DepositAge, "age", "year"),
            (examples.GrainCount, "grains_counted", "dimensionless"),
        ):
            assert str(model._meta.get_field(name).base_units) == unit

    def test_decimal_places_outside_max_digits_raise_value_error(self):
        with pytest.raises(ValueError, match=r"."):
            models.DecimalQuantityField("meter", max_digits=2, decimal_places=3)
        with pytest.raises(ValueError, match=r"."):
            models.DecimalQuantityField("meter", max_digits=0, decimal_places=0)

    def test_an_integer_quantity_stops_where_the_page_says(self):
        assert connection.ops.integer_field_range("IntegerField")[1] == 2_147_483_647
        assert "2,147,483,647" in entry("BigIntegerQuantityField")["What it does"]


class TestPartialDateField:
    def test_the_entry_matches_the_class(self):
        facts = entry("PartialDateField")
        form_field = models.PartialDateField().formfield()

        assert codes(facts["Signature"])[0] == plain_signature(
            fields.PartialDateField, "PartialDateField"
        )
        assert models.PartialDateField is fields.PartialDateField
        assert codes(facts["Form field"])[0] == dotted(type(form_field))
        assert "yyyy-mm-dd" in str(form_field.widget.attrs)
        assert form_field.clean("-1987-06-") == "1987-06"
        assert models.PartialDateField().max_length == 10

    @pytest.mark.django_db
    def test_the_example_stores_only_what_was_entered(self):
        year_only, month_known, full_date = (
            SedimentSampleFactory(undated=True) for _ in range(3)
        )

        later = examples.date_samples(year_only, month_known, full_date)

        stored = SedimentSample.objects.order_by("pk").values_list(
            "collected_on", flat=True
        )
        assert [str(value) for value in stored] == ["1987", "1987-06", "1987-06-14"]
        assert set(later) == {month_known, full_date}

    @pytest.mark.django_db
    def test_a_date_object_is_refused(self, sample):
        sample.collected_on = datetime.date(1987, 6, 14)

        with pytest.raises(ValidationError):
            sample.full_clean()


@pytest.mark.django_db
class TestConceptField:
    def test_the_entry_matches_the_class(self):
        facts = entry("ConceptField")
        texture = SedimentSample._meta.get_field("texture")

        assert codes(facts["Signature"])[0] == plain_signature(
            ConceptField, "ConceptField"
        )
        on_delete = texture.remote_field.on_delete
        assert getattr(on_delete, "action", on_delete) is django_models.PROTECT
        assert texture.remote_field.field_name == "uri"
        assert texture.related_model is Record
        assert texture.column == "texture_id"

    def test_a_slug_for_a_vocabulary_raises_type_error(self):
        with pytest.raises(TypeError):
            ConceptField(vocabulary="sediment-texture")

    def test_the_example_reads_the_label_and_the_address(self, sample):
        label, address = examples.describe_texture(sample)

        assert label == "Clay"
        assert address == f"{SEDIMENT_TEXTURE}/clay"

    def test_full_clean_refuses_a_concept_the_field_does_not_admit(self, sample):
        sample.texture_id = "https://w3id.org/fairdm/vocabularies/sample-status/stored"

        with pytest.raises(ValidationError):
            sample.full_clean()


@pytest.mark.django_db
class TestMultiConceptField:
    def test_the_entry_matches_the_class(self):
        facts = entry("MultiConceptField")

        assert codes(facts["Signature"])[0] == plain_signature(
            MultiConceptField, "MultiConceptField"
        )
        textures = examples.Textures._meta.get_field("textures")
        assert textures.vocabulary_uris() == (SEDIMENT_TEXTURE,)

    def test_keywords_and_roles_are_this_field(self):
        assert isinstance(Sample._meta.get_field("keywords"), MultiConceptField)
        assert isinstance(Contribution._meta.get_field("roles"), MultiConceptField)

    def test_the_example_adds_two_keywords(self, sample):
        assert sorted(examples.add_keywords(sample)) == ["Clay", "Silt"]
        assert sorted(sample.get_keywords_uris()) == [
            f"{SEDIMENT_TEXTURE}/clay",
            f"{SEDIMENT_TEXTURE}/silt",
        ]

    def test_a_concept_the_field_does_not_admit_is_refused(self, sample):
        contribution = Crediting(sample.dataset).add(PersonFactory())
        clay = Record.objects.get(uri=f"{SEDIMENT_TEXTURE}/clay")

        with pytest.raises(ValidationError):
            contribution.roles.add(clay)
