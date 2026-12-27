"""The Sample reference page holds: ``reference/sample.md``.

Every value the page quotes is checked against FairDM's sample model, and every
example the page includes from ``reference/sample.py`` runs.
"""

import importlib
import inspect
import re
from pathlib import Path

import pytest
from django.contrib.contenttypes.fields import GenericRelation
from django.contrib.gis.db.models import PointField
from django.core.exceptions import FieldError, ValidationError
from django.db import IntegrityError, models, transaction
from django.urls import reverse
from reference import sample as examples
from sediments.factories import SedimentSampleFactory
from sediments.models import SedimentSample

from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.core import identifiers
from fairdm.core.sample.config import BaseSampleConfiguration
from fairdm.core.sample.models import (
    Sample,
    SampleDate,
    SampleDescription,
    SampleIdentifier,
    SampleRelation,
)
from fairdm.core.vocabularies import (
    CONTRIBUTOR_ROLES,
    DATE_TYPES,
    DESCRIPTION_TYPES,
    IDENTIFIER_TYPES,
    IGSN,
    SAMPLE_STATUS,
)
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.utils.choices import Visibility

EXAMPLE = Path(__file__).resolve().parents[1]
PAGE = EXAMPLE.parent / "reference" / "sample.md"
INCLUDE = re.compile(r"```\{literalinclude\} (\S+)\n(.*?)```", re.S)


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
def dataset():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)


@pytest.fixture
def core(dataset):
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


@pytest.fixture
def slice_(core):
    piece = SedimentSampleFactory(dataset=core.dataset, core_number="C-14")
    examples.record_slice(core, piece)
    return piece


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

    def test_the_page_includes_its_reference_module_and_pastes_no_python(self):
        paths = {path.name for path, _ in includes()}

        assert {"sample.py", "config.py"} <= paths
        assert "```python" not in page()


class TestEntries:
    @pytest.mark.parametrize(("dotted", "signature"), entries())
    def test_each_entry_gives_the_signature_of_the_method_it_links_to(
        self, dotted, signature
    ):
        name = dotted.rsplit(".", 1)[1]

        assert plain_signature(resolve(dotted), name) == signature

    def test_the_polymorphic_filters_take_the_types_as_positional_arguments(self):
        text = page()
        queryset = Sample.objects.all()
        for name in ("instance_of", "not_instance_of"):
            signature = plain_signature(getattr(queryset, name), name)
            assert f"- **Signature**: `{signature}`" in text

    def test_every_method_and_queryset_method_has_an_entry(self):
        listed = {dotted.rsplit(".", 1)[1] for dotted, _ in entries()}

        assert {
            "get_all_relationships",
            "get_related_samples",
            "get_children",
            "get_parents",
            "get_absolute_url",
            "with_related",
            "with_metadata",
            "with_keywords",
            "by_relationship",
            "get_descendants",
            "get_ancestors",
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
    def test_a_bare_sample_cannot_be_saved_or_validated(self, dataset):
        sample = Sample(name="bare", dataset=dataset)

        with pytest.raises(ValidationError):
            sample.save()
        with pytest.raises(ValidationError):
            sample.full_clean()


class TestFields:
    def test_the_table_gives_each_field_its_type_and_default(self):
        rows = {codes(row[0])[0]: row for row in table("## Fields")}
        field = Sample._meta.get_field

        assert field("uuid").prefix == "s"
        assert not field("uuid").editable
        assert field("uuid").unique
        assert "prefix `s`" in rows["uuid"][2]
        assert field("dataset").remote_field.related_name == "samples"
        on_delete = field("dataset").remote_field.on_delete
        assert getattr(on_delete, "action", on_delete) is models.CASCADE
        assert field("dataset").related_model._meta.label == "dataset.Dataset"
        assert field("local_id").max_length == 255
        assert field("local_id").null
        assert "255 characters" in rows["local_id"][1]
        assert field("status").vocabulary_uris() == (SAMPLE_STATUS,)
        assert field("status").default == f"{SAMPLE_STATUS}/unknown"
        assert isinstance(field("location"), PointField)
        assert field("location").srid == 4326
        assert "SRID 4326" in rows["location"][1]
        for name in ("location_elevation", "location_uncertainty"):
            assert isinstance(field(name), models.FloatField)
            assert field(name).default is models.NOT_PROVIDED
        assert isinstance(field("contributors"), GenericRelation)
        assert field("contributors").related_model._meta.label == (
            "contributors.Contribution"
        )
        related = field("related")
        assert related.remote_field.through is SampleRelation
        assert not related.remote_field.symmetrical
        assert related.remote_field.related_name == "related_from"

    def test_the_table_has_the_columns_of_a_model_field_table(self):
        header = section("## Fields").split("\n| ", 1)[1].split("\n", 1)[0]

        assert header == "Field | Type | Default | What it holds |"

    @pytest.mark.django_db
    def test_the_location_constraints_refuse_what_the_page_says(self, dataset):
        for values in (
            {"location_elevation": 10.0},
            {"location_uncertainty": 5.0},
        ):
            with pytest.raises(IntegrityError), transaction.atomic():
                SedimentSampleFactory(dataset=dataset, **values)
        with pytest.raises(IntegrityError), transaction.atomic():
            SedimentSampleFactory(
                dataset=dataset,
                location=examples.Point(8.4, 49.0, srid=4326),
                location_uncertainty=-1.0,
            )

    @pytest.mark.django_db
    def test_the_example_creates_a_sample_its_dataset_lists(self, dataset):
        sample = examples.create_sample(dataset)

        assert sample.uuid.startswith("s")
        assert list(dataset.samples.all()) == [sample]
        assert type(dataset.samples.get()) is SedimentSample


class TestNamesATypeCannotReuse:
    def listed(self, label):
        line = next(
            line
            for line in section("### Names a type cannot reuse").splitlines()
            if line.startswith(f"- {label}:")
        )
        return codes(line)

    def test_the_fields_are_the_fields_a_sample_inherits(self):
        fields = [
            field.name
            for field in Sample._meta.get_fields()
            if not field.auto_created or field.concrete
        ]

        assert sorted(self.listed("Fields")) == sorted(fields)

    def test_the_reverse_accessors_are_the_ones_on_every_sample(self):
        reverse_names = {
            field.get_accessor_name()
            for field in Sample._meta.get_fields()
            if field.auto_created and not field.concrete
            if not (field.one_to_one and field.parent_link)
            if field.related_model._meta.app_label in {"sample", "measurement"}
        }

        assert set(self.listed("Reverse accessors")) == reverse_names

    def test_django_refuses_a_type_with_the_message_the_page_quotes(self):
        quoted = re.search(r"```text\n(.*?)\n```", section("## Fields"), re.S)

        with pytest.raises(FieldError) as raised:
            type(
                "SedimentSample",
                (Sample,),
                {
                    "__module__": __name__,
                    "name": models.CharField(max_length=10),
                    "Meta": type("Meta", (), {"app_label": "reference_clash"}),
                },
            )

        message = f"django.core.exceptions.FieldError: {raised.value}"
        assert message == " ".join(quoted.group(1).splitlines())


@pytest.mark.django_db
class TestStatus:
    def test_the_table_lists_each_status_and_its_label(self):
        from controlled_vocabularies.models import Record

        statuses = {
            record.uri.rsplit("/", 1)[1]: record.display_label()
            for record in Record.objects.filter(
                scheme__uri=SAMPLE_STATUS, type=Record.Type.CONCEPT
            )
        }
        rows = {codes(row[0])[0]: row[1] for row in table("## Status")}

        assert rows == statuses

    def test_the_vocabulary_address_is_the_one_quoted(self):
        assert f"`{SAMPLE_STATUS}`" in section("## Status")

    def test_the_example_stores_a_sample_and_reads_its_label(self, core):
        assert examples.mark_stored(core) == "Stored"
        assert core.status_id == f"{SAMPLE_STATUS}/stored"

    def test_a_sample_moves_out_of_destroyed(self, core):
        core.status_id = f"{SAMPLE_STATUS}/destroyed"
        core.save()
        core.status_id = f"{SAMPLE_STATUS}/available"
        core.full_clean()
        core.save()

        assert core.get_status_label() == "Available"


class TestClassAttributes:
    def test_each_attribute_names_the_sample_collection(self):
        assert f"{CONTRIBUTOR_ROLES}/sample" == Sample.CONTRIBUTOR_ROLES
        assert f"{DATE_TYPES}/sample" == Sample.DATE_TYPES
        assert f"{DESCRIPTION_TYPES}/sample" == Sample.DESCRIPTION_TYPES
        assert f"{IDENTIFIER_TYPES}/sample" == Sample.IDENTIFIER_TYPES
        assert SedimentSample.type_of is Sample
        names = [codes(row[0])[0] for row in table("## Class attributes")]
        assert names == [
            "CONTRIBUTOR_ROLES",
            "DATE_TYPES",
            "DESCRIPTION_TYPES",
            "IDENTIFIER_TYPES",
            "type_of",
        ]

    def test_the_example_returns_the_address_its_comment_gives(self):
        source = inspect.getsource(examples.sample_description_types)
        quoted = re.search(r'# "(.*)"', source).group(1)

        assert examples.sample_description_types() == quoted
        assert quoted == "https://w3id.org/fairdm/vocabularies/description-types/sample"


@pytest.mark.django_db
class TestDescriptionsDatesAndIdentifiers:
    def collection(self, address):
        from controlled_vocabularies.models import Record

        members = Record.objects.get(uri=address).member_uris()
        return [uri.rsplit("/", 1)[1] for uri in members]

    def test_the_types_are_those_of_each_collection_in_its_order(self):
        rows = {codes(row[0])[0]: codes(row[1]) for row in table(self.heading)}

        assert rows["SampleDescription"] == self.collection(Sample.DESCRIPTION_TYPES)
        assert rows["SampleDate"] == self.collection(Sample.DATE_TYPES)
        assert rows["SampleIdentifier"] == self.collection(f"{IDENTIFIER_TYPES}/sample")

    heading = "## Descriptions, dates and identifiers"

    def test_the_roles_are_those_of_the_sample_collection(self):
        line = next(
            line
            for line in section(self.heading).splitlines()
            if line.startswith("The roles a person")
        )

        assert codes(line) == self.collection(Sample.CONTRIBUTOR_ROLES)

    def test_the_values_have_the_limits_the_table_gives(self):
        description = SampleDescription._meta.get_field("value")
        identifier = SampleIdentifier._meta.get_field("value")

        assert [v.limit_value for v in description.validators] == [20000]
        assert identifier.max_length == 255
        assert type(SampleDate._meta.get_field("value")).__name__ == (
            "PartialDateField"
        )
        assert "20,000 characters" in section(self.heading)

    def test_the_display_prefixes_are_the_ones_removed(self):
        line = next(
            line
            for line in section(self.heading).splitlines()
            if line.startswith("When an identifier")
        )

        assert tuple(codes(line)[:8]) == identifiers.DISPLAY_PREFIXES
        identifiers.validate_identifier(IGSN, "10273/ABC")
        identifiers.validate_identifier(IGSN, "10.1234/abc")
        with pytest.raises(ValidationError):
            identifiers.validate_identifier(IGSN, "10.123/abc")

    def test_the_example_validates_and_saves_a_description(self, core):
        assert examples.describe_collection(core) == 1

    def test_a_sample_has_one_row_of_each_type(self, core):
        examples.describe_collection(core)

        with pytest.raises(IntegrityError), transaction.atomic():
            SampleDescription.objects.create(
                related=core,
                type_id=f"{DESCRIPTION_TYPES}/sample-collection",
                value="Again.",
            )

    def test_full_clean_refuses_a_type_outside_the_collection_but_create_does_not(
        self, core
    ):
        outside = f"{DESCRIPTION_TYPES}/abstract"
        row = SampleDescription(related=core, type_id=outside, value="An abstract.")

        with pytest.raises(ValidationError):
            row.full_clean()
        SampleDescription.objects.create(related=core, type_id=outside, value="x")


@pytest.mark.django_db
class TestSampleRelation:
    def test_the_fields_are_those_the_table_gives(self):
        field = SampleRelation._meta.get_field
        names = [codes(row[0])[0] for row in table("## SampleRelation")]

        assert names == ["type", "source", "target"]
        assert field("type").max_length == 255
        assert [value for value, _ in field("type").choices] == ["child_of"]
        assert field("source").remote_field.related_name == "related_samples"
        assert field("target").remote_field.related_name == "related_to"
        assert SampleRelation._meta.unique_together == (("source", "target", "type"),)
        names = {field.name for field in SampleRelation._meta.get_fields()}
        assert not {"added", "modified"} & names

    def test_save_refuses_a_self_link_and_a_reverse_link(self, core, slice_):
        with pytest.raises(ValidationError):
            SampleRelation.objects.create(source=core, target=core, type="child_of")
        with pytest.raises(ValidationError):
            SampleRelation.objects.create(source=core, target=slice_, type="child_of")

    def test_the_example_links_a_slice_to_its_core(self, core, slice_):
        link = SampleRelation.objects.get()

        assert (link.source, link.target, link.type) == (slice_, core, "child_of")


@pytest.mark.django_db
class TestMethods:
    def test_each_example_returns_what_its_comment_says(self, core, slice_):
        child = SedimentSampleFactory(dataset=core.dataset)
        examples.record_slice(slice_, child)

        assert list(examples.links_of(core)) == [SampleRelation.objects.first()]
        assert list(examples.slices_of(core)) == [slice_]
        assert list(examples.children_of(core)) == [slice_]
        assert list(examples.parents_of(slice_)) == [core]
        assert list(examples.direct_children_of(core)) == [slice_]
        assert set(examples.ancestors_of(child)) == {slice_, core}
        assert examples.overview_address(core) == reverse(
            "sample:overview", kwargs={"uuid": core.uuid}
        )


@pytest.mark.django_db
class TestQueryset:
    def test_the_loading_methods_return_every_sample(self, core):
        for example in (
            examples.samples_with_credits,
            examples.samples_with_metadata,
            examples.samples_with_keywords,
        ):
            assert list(example()) == [core]

    def test_the_relationship_methods_follow_the_links(self, core, slice_):
        child = SedimentSampleFactory(dataset=core.dataset)
        examples.record_slice(slice_, child)

        assert list(examples.slices_cut_from(core)) == [slice_]
        assert set(examples.everything_cut_from(core)) == {slice_, child}
        assert set(examples.everything_above(child)) == {slice_, core}

    def test_the_place_methods_find_the_sample_near_the_lab(self, dataset):
        near = examples.create_sample(dataset)
        far = SedimentSampleFactory(
            dataset=dataset, location=examples.Point(13.4, 52.5, srid=4326)
        )

        assert list(examples.samples_around_karlsruhe()) == [near]
        assert list(examples.samples_near_the_lab()) == [near]
        ordered = list(examples.samples_by_distance())
        assert ordered[:2] == [near, far]
        assert ordered[0].distance.m < 5_000

    def test_the_access_methods_follow_the_sample_s_own_dataset(self, core):
        private = DatasetFactory()
        hidden = SedimentSampleFactory(dataset=private)
        person = PersonFactory()
        contribution = Crediting(private).add(person)
        Crediting(private).update(contribution, roles=[], level=ContributionLevel.EDIT)

        assert list(examples.published_samples()) == [core]
        assert list(examples.listed_samples()) == [core]
        assert set(examples.samples_for(person)) == {core, hidden}
        assert list(examples.samples_user_edits(person)) == [hidden]
        assert list(examples.samples_user_may_edit(person)) == [hidden]

    def test_the_type_filters_split_the_samples_by_type(self, core):
        assert list(examples.sediment_samples_among_all()) == [core]
        assert list(examples.other_samples_among_all()) == []


class TestMetaAndBaseConfiguration:
    def test_the_meta_table_gives_the_model_s_options(self):
        rows = {codes(row[0])[0]: row[1] for row in table("## Meta")}
        permissions = [codename for codename, _ in Sample._meta.permissions]

        assert rows["ordering"] == f"`{Sample._meta.ordering}`".replace("'", '"')
        assert codes(rows["default_related_name"]) == ["samples"]
        assert Sample._meta.default_related_name == "samples"
        assert codes(rows["permissions"]) == permissions

    def test_the_base_configuration_sets_only_fields(self):
        rows = {codes(row[0])[0]: row[1] for row in table("## Base configuration")}

        assert codes(rows["fields"]) == list(BaseSampleConfiguration.fields)
        assert "fields" in vars(BaseSampleConfiguration)
        own = {
            name
            for name in vars(BaseSampleConfiguration)
            if not name.startswith("_") and name != "fields"
        }
        assert not own
