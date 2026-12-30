"""The examples on the template tags, REST API, import, table, block and plugin pages
run."""

import copy
import re
from pathlib import Path

import pytest
from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.core.files.base import ContentFile
from django.template import Context, Template
from django.template.loader import get_template
from django.test import RequestFactory, override_settings
from loans.plugins import Loans
from reference import (
    overview_plugins,
    plugins,
    records_import,
    rest_api,
    table_schema,
)
from sediments.factories import (
    GrainSizeMeasurementFactory,
    SedimentSampleFactory,
)
from sediments.models import SedimentSample

from fairdm.contrib.import_export.definitions import import_definitions
from fairdm.contrib.import_export.matching import HeadingMatcher
from fairdm.contrib.import_export.models import ImportJob
from fairdm.contrib.import_export.reader import FileReader
from fairdm.contrib.import_export.runner import ImportRun
from fairdm.contributors.services.crediting import Crediting
from fairdm.core.sample.models import Sample
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.plugins import registry as registry_of_plugins
from fairdm.registry import registry
from fairdm.utils.choices import Visibility

EXAMPLE = Path(__file__).resolve().parents[1]
TAGS = EXAMPLE / "reference" / "templates" / "reference" / "tags.html"
LIBRARIES = "{% load fairdm plugin_tags contributor_tags %}"


def snippets(path):
    """The examples of a template file, by the name on their marker line."""
    parts = re.split(r"^\{# example: ([\w-]+) #\}\n", path.read_text(), flags=re.M)
    return {
        name: body.strip() for name, body in zip(parts[1::2], parts[2::2], strict=True)
    }


def render(example, show="", **context):
    """Render an example, then ``show``.

    ``show`` prints a variable the example keeps with ``as``.
    """
    source = LIBRARIES + snippets(TAGS)[example] + show
    return Template(source).render(Context(context)).strip()


class TestTemplateTagExamples:
    def test_every_example_has_a_marker_and_a_body(self):
        found = snippets(TAGS)

        assert len(found) == 24
        assert all(found.values())

    def test_is_active_marks_the_current_section(self):
        request = RequestFactory().get("/datasets/1/")

        out = render("is-active", request=request)

        assert '<li class="active">Datasets</li>' in out

    def test_unit_writes_powers_as_superscripts(self):
        assert render("unit") == "g/cm³"

    def test_display_url_drops_the_scheme_and_www(self):
        record = type("Record", (), {"url": "https://www.example.org/data"})()

        assert render("display-url", object=record) == "example.org/data"

    def test_notation_of_nothing_is_empty(self):
        class Described:
            type = None

        assert render("notation", description=Described()) == ""

    @pytest.mark.django_db
    def test_the_field_tags_read_a_sample(self):
        sample = SedimentSampleFactory(core_number="C-14")

        assert render("get-field", object=sample) == "core number"
        assert render("get-field-and-value", object=sample) == "core number: C-14"
        pairs = render("get-fields", object=sample, field_names=["core_number"])
        assert "core number: C-14" in pairs

    @pytest.mark.django_db
    def test_get_related_field_walks_the_path(self):
        sample = SedimentSampleFactory()

        out = render("get-related-field", "{{ found.1 }}", sample=sample)

        assert out == "name"

    @pytest.mark.django_db
    def test_registry_and_permalink_tags_render(self):
        sample = SedimentSampleFactory()
        request = RequestFactory().get("/")

        info = render(
            "get-registry-info", "{% if info %}registered{% endif %}", object=sample
        )
        link = render("permalink", "{{ link }}", sample=sample, request=request)

        assert info == "registered"
        assert link.startswith("http://testserver/")

    def test_safe_markdown_renders_html(self):
        project = type("P", (), {"description": "**bold**"})()

        assert "<strong>bold</strong>" in render("safe-markdown", project=project)

    def test_avatar_falls_back_to_the_icon(self):
        assert "<svg" in render("avatar-url", person=None)

    @pytest.mark.django_db
    def test_profile_and_menu_tags(self):
        person = PersonFactory()
        request = RequestFactory().get("/")
        request.user = person
        request.resolver_match = None

        assert render("on-own-profile", "{{ on_profile }}", request=request) == "False"
        assert render("on-menu-page", "{{ on_menu }}", request=request) == "True"

    @pytest.mark.django_db
    def test_plugin_tags(self):
        sample = SedimentSampleFactory()
        request = RequestFactory().get("/")
        request.user = AnonymousUser()

        assert str(sample.uuid) in render("plugin-url", object=sample)
        held = render("holds-level", "{{ can_edit }}", object=sample, request=request)
        assert held == "False"

    @pytest.mark.django_db
    def test_contributor_tags(self):
        dataset = DatasetFactory()
        ada = PersonFactory(name="Ada Lovelace", first_name="Ada", last_name="Lovelace")
        credit = Crediting(dataset).add(ada)

        assert render("as-contributor", contribution=credit) == "Ada Lovelace"
        assert render("as-contributors", dataset=dataset) == "Ada Lovelace"
        assert render("contributor-name", person=ada) == "Lovelace, Ada"
        assert "Ada Lovelace" not in render("by-role", dataset=dataset)
        assert render("has-role", contribution=credit) == ""
        out = render("split-contributors", "{{ split.total }}", dataset=dataset)
        assert out == "1"


class TestRestApiExamples:
    def test_a_record_address_is_built_from_its_type_and_identifier(self):
        address = rest_api.record_address()

        assert address == ("/api/v1/samples/sediment-samples/smgvQVKcvohr7ManTzLJL8J/")

    @pytest.mark.django_db
    def test_who_may_see_counts_what_anyone_may_read(self):
        sample = SedimentSampleFactory(
            dataset=DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        )
        request = RequestFactory().get("/")
        request.user = AnonymousUser()

        assert rest_api.who_may_see(request, None, sample) == (True, 1)

    @pytest.mark.django_db
    def test_a_published_dataset_refuses_to_become_private(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)

        assert rest_api.refuse_private(dataset) == [
            "A published dataset stays public: other people may cite it. "
            "Only a granted takedown request can withdraw it."
        ]


@pytest.fixture
def config():
    return registry.get_for_model(SedimentSample)


@pytest.fixture
def schema(config):
    return config.get_table_schema()


@pytest.mark.django_db
class TestTableSchemaExamples:
    def test_the_first_headings_are_the_identifiers(self):
        assert table_schema.schema_headings() == ["portal_id", "local_id", "name"]

    def test_a_schema_finds_a_column_and_describes_itself(self, schema):
        column, name, groups = table_schema.schema_methods(schema)

        assert column.name == "local_id"
        assert name == "sedimentsample"
        assert groups == ["ids", "own", "shared"]

    def test_a_column_reports_how_it_is_read(self, schema):
        found = table_schema.column_members(schema)

        assert found["type"] == "number"
        assert found["widget"] == "QuantityCellWidget"
        assert found["importable"] is True

    def test_the_builder_functions_read_one_field(self, config):
        found = table_schema.builder_functions(config)

        assert found["kind"] == "quantity"
        assert found["required"] is False
        assert found["columns"] > 5

    def test_a_widget_writes_the_cell_of_a_record(self, schema):
        sample = SedimentSampleFactory(core_number="C-14")

        found = table_schema.widget_functions(schema, sample)

        assert found == ("TextCellWidget", "C-14")

    def test_the_boolean_widget_reads_a_german_yes(self, schema):
        assert table_schema.clean_yes(schema) is True

    def test_the_definition_of_the_sediment_samples(self):
        assert table_schema.definition_methods() == ("sample", "sedimentsample")

    def test_the_registry_lists_every_sample_definition(self):
        formats, names = table_schema.registry_methods()

        assert "csv" in formats
        assert "sedimentsample" in names

    def test_the_column_guide_draws_a_table_for_each_group(self, schema):
        templates = copy.deepcopy(settings.TEMPLATES)
        templates[0]["DIRS"] = [
            EXAMPLE / "reference" / "templates",
            *templates[0]["DIRS"],
        ]
        with override_settings(TEMPLATES=templates):
            html = get_template("reference/table_schema.html").render(
                {"schema": schema}
            )

        assert "local_id" in html
        assert "core_number" in html


FILE = (
    b"Local ID,Name,Core number,Depth,Collected on\n"
    b"C-1,Core one,C-1,1.5,2024-05\n"
    b"C-2,Core two,C-2,2.5,2024\n"
)


@pytest.fixture
def dataset():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC)


@pytest.fixture
def media(settings, tmp_path):
    settings.MEDIA_ROOT = str(tmp_path)


@pytest.fixture
def upload(dataset, schema, media):
    """A stored job whose columns are matched and whose status is ``checking``."""
    headings, rows = FileReader.parse(FILE, "csv")[:2]
    job = ImportJob(
        dataset=dataset,
        definition_name="sedimentsample",
        filename="cores.csv",
        file_format="csv",
        file_size=len(FILE),
        headers=headings,
        column_map=HeadingMatcher(schema).match_columns(headings),
        row_count=len(rows),
        status=ImportJob.Status.CHECKING,
    )
    job.file.save("cores.csv", ContentFile(FILE), save=False)
    job.save()
    return job


@pytest.mark.django_db
class TestRecordsImportExamples:
    def test_a_small_file_is_read_into_headings_and_rows(self):
        headings, rows = records_import.parse_file()

        assert headings == ["name", "core_number"]
        assert rows == [["Core 14", "C-14"]]

    def test_a_job_reports_its_type_and_state(self, upload):
        found = records_import.job_properties(upload)

        assert found["type"] == "sediment samples"
        assert found["model"] == "SedimentSample"
        assert found["running"] is True
        assert found["finished"] is False
        assert found["writes"] == 0
        assert found["address"].endswith(f"/imports/{upload.pk}/")

    def test_the_options_form_returns_the_choices_it_is_given(self):
        assert records_import.options_form() == ("add", "keep")

    def test_the_reader_methods(self):
        found = records_import.reader_methods()

        assert found == {"format": "csv", "blank": True, "text": "Sedimentprobe für"}

    def test_the_matcher_finds_a_column_for_each_heading(self, schema):
        found = records_import.matcher_methods(schema)

        assert found["normal"] == "corenumber"
        assert found["column"] == "core_number"
        assert found["columns"] == {
            "Name": "name",
            "Core number": "core_number",
            "Nonesuch": "",
        }

    def test_a_resource_starts_a_record_in_the_dataset(self, dataset):
        assert records_import.resource_methods(dataset) == ("add", "clear", True)

    def test_a_run_checks_a_file_and_writes_nothing(self, upload):
        status, summary = records_import.run_members(upload)[:2]

        assert status == "checked"
        assert summary == {"new": 2}
        assert SedimentSample.all_objects.count() == 0

    def test_an_undo_is_described_before_it_runs(self, upload):
        run = ImportRun(upload)
        run.check()
        upload.status = ImportJob.Status.IMPORTING
        upload.save()
        run.perform(PersonFactory())
        record = SedimentSample.all_objects.get(core_number="C-1")

        length, conflicts = records_import.undo_methods(upload, record)

        assert length == 64
        assert conflicts["entries"] == []

    def test_the_stale_task_discards_nothing_new(self):
        assert records_import.task_functions() == (0, 30)

    def test_the_page_addresses_of_a_dataset(self, dataset):
        start, listing = records_import.page_addresses(dataset)

        assert start == f"/datasets/{dataset.uuid}/import/sedimentsample/"
        assert listing == f"/datasets/{dataset.uuid}/imports/"

    def test_the_page_functions_answer_for_a_person(self, dataset):
        request = RequestFactory().get("/")
        request.user = AnonymousUser()
        definition = import_definitions.get("sedimentsample")

        allowed, address, chooser = records_import.page_functions(
            request, dataset, definition
        )

        assert allowed is False
        assert address.startswith(f"/datasets/{dataset.uuid}/")
        assert chooser["groups"][0]["kind"] == "sample"


@pytest.mark.django_db
class TestPluginExamples:
    def test_a_plugin_declares_its_name_segment_and_check(self):
        sample = SedimentSampleFactory.build()
        analysis = plugins.analysis_plugin()

        assert analysis.get_name() == "grain-size-analysis"
        assert analysis.get_url_path() == "analysis"
        assert analysis.permission == "sediments.view_sedimentsample"
        assert analysis.check(RequestFactory().get("/"), sample) is True
        assert analysis.check(RequestFactory().get("/"), PersonFactory.build()) is False

    def test_the_loans_plugin_names_itself_and_its_extra_pages(self):
        name, segment, extra = plugins.plugin_methods(Loans)

        assert (name, segment) == ("loans", "loans")
        assert [page.__name__ for page in extra] == ["LoanRequest", "LoanDecision"]

    def test_the_request_page_sits_under_the_plugin(self):
        sample = SedimentSampleFactory()

        address = plugins.request_address(sample)

        assert address == f"/samples/{sample.uuid}/loans/request/"

    def test_the_registry_reads_the_addressing_of_a_type(self):
        route, lookup, count = plugins.registry_methods(Sample)

        assert route == "<str:uuid>"
        assert lookup == {"uuid": "uuid"}
        assert count >= 1

    def test_a_record_type_declares_its_own_addressing(self):
        try:
            plugins.declare_station(SedimentSample)

            assert registry_of_plugins.get_addressing(SedimentSample) == (
                "<str:code>",
                {"code": "code"},
            )
        finally:
            registry_of_plugins.declare_addressing(
                SedimentSample, route="<str:uuid>", lookup={"uuid": "uuid"}
            )

    def test_a_visitor_is_not_on_the_team_and_cannot_open_the_page(self):
        sample = SedimentSampleFactory()
        request = RequestFactory().get("/")
        request.user = AnonymousUser()

        assert plugins.access_functions(request, sample, Loans) == (False, False)

    def test_the_notes_plugin_hides_private_records(self):
        notes = plugins.notes_plugin()

        assert notes.__mro__[1].__name__ == "PrivateRecordNotFoundMixin"
        assert notes.get_name() == "dataset-notes"

    def test_the_samples_tab_lists_fifty_rows_to_a_page(self):
        assert plugins.records_tab() == ("samples", 50, "Samples")


@pytest.fixture
def anonymous():
    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    return request


@pytest.fixture
def published():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)


@pytest.mark.django_db
class TestOverviewPluginExamples:
    def test_the_people_panel_names_six_credits_and_draws_ten_faces(self):
        assert overview_plugins.panel_sizes() == (6, 10)

    def test_the_people_methods_count_the_credits_of_a_sample(
        self, published, anonymous
    ):
        sample = SedimentSampleFactory(dataset=published)
        Crediting(sample).add(PersonFactory())

        found = overview_plugins.people_methods(sample, anonymous)

        assert found == (1, 1, [])

    def test_a_citation_names_its_creators_in_citation_style(self):
        authors, text = overview_plugins.citation_methods()

        assert authors == "Keller, A. & Oliveira, T."
        assert text == (
            "Keller, A. & Oliveira, T. (2026). Core C-14. Lake Constance Portal. "
            "https://doi.org/10.1234/c14"
        )

    def test_a_citation_file_has_its_own_address(self, published):
        sample = SedimentSampleFactory(dataset=published)

        address = overview_plugins.citation_address(sample)

        assert address == f"/samples/{sample.uuid}/cite/bibtex/"

    def test_a_sediment_sample_is_drawn_from_its_own_template_first(self, published):
        sample = SedimentSampleFactory(dataset=published)

        assert overview_plugins.template_names(sample) == [
            "sediments/sedimentsample_overview.html",
            "sample/sample_overview.html",
        ]

    def test_a_project_without_dates_has_no_progress(self, anonymous):
        project = ProjectFactory(visibility=Visibility.PUBLIC)

        shown, progress = overview_plugins.project_overview(project, anonymous)

        assert shown == 5
        assert progress["percent"] is None

    def test_a_published_dataset_says_so(self, published, anonymous):
        access, released = overview_plugins.dataset_overview(published, anonymous)

        assert access == {"state": "published", "label": "Published"}
        assert released is None

    def test_a_sample_lists_thirty_measurements_and_reports_its_status(
        self, published, anonymous
    ):
        sample = SedimentSampleFactory(dataset=published)

        shown, status = overview_plugins.sample_overview(sample, anonymous)

        assert shown == 30
        assert status.endswith("/sample-status/unknown")

    def test_a_measurement_is_titled_by_its_name(self, published, anonymous):
        sample = SedimentSampleFactory(dataset=published)
        measurement = GrainSizeMeasurementFactory(sample=sample, dataset=published)

        shown, title = overview_plugins.measurement_overview(measurement, anonymous)

        assert shown == 12
        assert title == measurement.name

    def test_the_contributor_cards_show_eighteen_faces_and_five_records(self):
        assert overview_plugins.contributor_overview() == (18, 5, 10)

    def test_the_overview_helpers_write_citation_style(self):
        person = PersonFactory(first_name="Anna", last_name="Keller")

        found = overview_plugins.overview_helpers([person])

        assert found == (
            "Keller, A.",
            "XRF measurements",
            "48.80° N to 49.20° N, 7.80° E to 8.70° E",
        )

    def test_the_citation_helpers_write_names_and_file_stems(self):
        found = overview_plugins.citation_helpers()

        assert found == ("Müller", "costs \\$5", "core-c-14")

    def test_the_profile_helpers_share_out_slots(self):
        slots, host = overview_plugins.profile_helpers()

        assert slots == {"shown": ["a", "b"], "more": 2, "total": 4}
        assert host == "example.org"

    def test_the_visible_samples_are_those_in_a_published_dataset(
        self, published, anonymous
    ):
        sample = SedimentSampleFactory(dataset=published)
        SedimentSampleFactory()

        found = list(overview_plugins.visible_samples(anonymous))

        assert found == [sample]


class TestOverviewBlockExamples:
    def test_the_loans_template_fills_the_manage_block_beside_edit(self):
        source = EXAMPLE / "loans" / "templates" / "loans" / "sample_overview.html"
        text = source.read_text()

        blocks = re.findall(r"{% block ([\w.]+) %}", text)

        assert blocks == ["overview.manage"]
        assert "{{ block.super }}" in text
