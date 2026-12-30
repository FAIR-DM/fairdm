"""The import and export guide's claims about files and metadata formats hold."""

import io

import pytest
from django.core.files.base import ContentFile
from django.test import Client
from openpyxl import load_workbook
from rest_framework.test import APIClient
from sediments.factories import SedimentSampleFactory
from sediments.models import SedimentSample

from fairdm.contrib.formats.registry import MetadataFormat, formats
from fairdm.contrib.import_export.definitions import (
    ImportDefinition,
    get_definition,
    import_definitions,
    register,
)
from fairdm.contrib.import_export.exports import EXPORT_FORMATS, TableExport
from fairdm.contrib.import_export.matching import HeadingMatcher
from fairdm.contrib.import_export.models import ImportJob
from fairdm.contrib.import_export.reader import FileProblem, FileReader
from fairdm.contrib.import_export.runner import ImportRun
from fairdm.contrib.import_export.undo import ImportUndo
from fairdm.contributors.choices import ContributionLevel
from fairdm.contributors.services.crediting import Crediting
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.plugins import reverse
from fairdm.utils.choices import Visibility

FILE = (
    b"Local ID,Name,Core number,Depth,Collected on\n"
    b"C-1,Core one,C-1,1.5,2024-05\n"
    b"C-2,Core two,C-2,2.5,2024\n"
)


@pytest.fixture
def dataset():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)


def unpublished(dataset):
    """Hold the data back: a dataset takes files only before it is published."""
    type(dataset).all_objects.filter(pk=dataset.pk).update(published=False)
    dataset.published = False
    return dataset


@pytest.fixture(autouse=True)
def media(settings, tmp_path):
    settings.MEDIA_ROOT = str(tmp_path)


def upload(dataset, raw=FILE, name="sedimentsample", **options):
    """What the upload page does: read the file, match its columns, store the job."""
    schema = get_definition(name).table_schema()
    headings, rows = FileReader.parse(raw, "csv")[:2]
    job = ImportJob(
        dataset=dataset,
        definition_name=name,
        filename="cores.csv",
        file_format="csv",
        file_size=len(raw),
        mode=options.get("mode", "both"),
        empty_cells=options.get("empty", "keep"),
        headers=headings,
        column_map=HeadingMatcher(schema).match_columns(headings),
        row_count=len(rows),
        status=ImportJob.Status.CHECKING,
    )
    job.file.save("cores.csv", ContentFile(raw), save=False)
    job.save()
    return job


def on_team(record, level):
    person = PersonFactory()
    crediting = Crediting(record)
    contribution = crediting.add(person)
    crediting.update(contribution, roles=[], level=level)
    return person


@pytest.mark.django_db
def test_every_registered_type_has_a_definition_named_after_its_model():
    names = [definition.name for definition in import_definitions.all()]

    assert "sedimentsample" in names
    assert "grainsizemeasurement" in names
    assert get_definition("sedimentsample").kind == "sample"
    assert get_definition("grainsizemeasurement").kind == "measurement"
    assert get_definition("sedimentsample").formats[:2] == ("csv", "tsv")


@pytest.mark.django_db
def test_the_addon_adds_a_definition_with_a_shorter_list_of_formats():
    added = get_definition("core-sheets")

    assert added.model is SedimentSample
    assert added.formats == ("csv", "xlsx")
    assert added.table_schema().headings == (
        get_definition("sedimentsample").table_schema().headings
    )
    assert import_definitions.all("sample")[-1] is added


@pytest.mark.django_db
def test_a_definition_name_may_not_be_used_twice_and_its_type_must_be_registered():
    with pytest.raises(ValueError) as taken:
        register(ImportDefinition("core-sheets", SedimentSample, ("csv",)))
    with pytest.raises(ValueError) as unregistered:
        register(ImportDefinition("loans", ImportJob, ("csv",)))

    assert str(taken.value) == "An import definition named 'core-sheets' exists."
    assert str(unregistered.value) == "ImportJob is not registered."


@pytest.mark.django_db
def test_the_table_schema_lists_the_columns_of_a_file_in_order():
    schema = get_definition("sedimentsample").table_schema()

    assert schema.headings == [
        "portal_id",
        "local_id",
        "name",
        "core_number",
        "depth",
        "collected_on",
        "texture",
        "status",
        "latitude",
        "longitude",
        "location_elevation",
        "location_uncertainty",
    ]
    assert [column.name for column in schema.required] == ["name", "core_number"]
    kinds = {column.name: (column.kind, column.role) for column in schema.columns}
    assert kinds["portal_id"] == ("id", "key")
    assert kinds["local_id"] == ("text", "match")
    assert kinds["depth"] == ("quantity", "field")
    assert kinds["collected_on"] == ("partial_date", "field")
    assert kinds["texture"] == ("concept", "field")
    assert kinds["latitude"] == ("latitude", "field")


@pytest.mark.django_db
def test_a_measurement_file_names_its_sample():
    schema = get_definition("grainsizemeasurement").table_schema()

    assert schema.headings[:4] == ["portal_id", "local_id", "name", "sample"]
    assert schema.get("sample_name").role == "export"


@pytest.mark.django_db
def test_the_schema_is_published_as_a_frictionless_table_schema():
    schema = get_definition("sedimentsample").table_schema().as_frictionless()
    core = next(field for field in schema["fields"] if field["name"] == "core_number")

    assert core == {
        "name": "core_number",
        "title": "Core number",
        "type": "string",
        "description": "The number printed on the core tube.",
        "constraints": {"required": True, "maxLength": 50},
    }
    answer = Client().get("/table-schemas/sedimentsample/")
    assert answer.status_code == 200
    assert (
        answer["Content-Disposition"]
        == 'attachment; filename="sedimentsample-table-schema.json"'
    )
    assert Client().get("/table-schemas/nothing/").status_code == 404


def test_a_file_that_cannot_be_read_is_refused_with_a_reason():
    with pytest.raises(FileProblem) as refused:
        FileReader.parse(b'{"a": 1}', "json")

    assert refused.value.code == "format"
    assert FileReader.FORMATS == ("csv", "tsv", "xlsx", "ods")
    assert FileReader.MAX_BYTES == 20 * 1024 * 1024
    assert FileReader.MAX_ROWS == 50_000


@pytest.mark.django_db
def test_the_check_reads_every_row_and_writes_nothing(dataset):
    unpublished(dataset)
    job = upload(dataset)

    ImportRun(job).check()

    job.refresh_from_db()
    assert job.status == "checked"
    assert job.summary == {"new": 2}
    assert [(row.number, row.outcome) for row in job.rows.all()] == [
        (1, "new"),
        (2, "new"),
    ]
    assert SedimentSample.all_objects.count() == 0


@pytest.mark.django_db
def test_the_import_writes_the_checked_rows_and_an_undo_puts_them_back(dataset):
    unpublished(dataset)
    job = upload(dataset)
    run = ImportRun(job)
    run.check()
    person = PersonFactory()

    job.status = ImportJob.Status.IMPORTING
    job.save()
    run.perform(person)

    job.refresh_from_db()
    assert job.status == "imported"
    stored = SedimentSample.all_objects.get(core_number="C-1")
    assert (stored.name, stored.local_id, stored.dataset) == (
        "Core one",
        "C-1",
        dataset,
    )
    assert not job.file

    job.status = ImportJob.Status.UNDOING
    job.save()
    ImportUndo(job).undo(person)

    job.refresh_from_db()
    assert job.status == "undone"
    assert SedimentSample.all_objects.count() == 0


@pytest.mark.django_db
def test_a_second_file_updates_the_records_the_first_made(dataset):
    unpublished(dataset)
    first = upload(dataset)
    ImportRun(first).check()
    first.status = ImportJob.Status.IMPORTING
    first.save()
    ImportRun(first).perform(PersonFactory())

    second = upload(
        dataset, b"Local ID,Core number\nC-1,C-1\nC-2,C-22\n", mode="update"
    )
    ImportRun(second).check()

    second.refresh_from_db()
    assert second.summary == {"unchanged": 1, "update": 1}
    assert [row.outcome for row in second.rows.all()] == ["unchanged", "update"]


@pytest.mark.django_db
def test_a_file_with_a_problem_imports_nothing(dataset):
    unpublished(dataset)
    job = upload(dataset, b"Name,Core number,Depth\nCore one,,1,5\nCore two,C-2,1.5\n")

    ImportRun(job).check()

    job.refresh_from_db()
    assert job.status == "problems"
    assert job.summary == {"new": 1, "problem": 1}
    problem = job.rows.get(number=1)
    assert problem.problems == [
        {
            "column": "core_number",
            "message": "A Core number is needed here, and this cell is empty.",
        }
    ]
    assert SedimentSample.all_objects.count() == 0


@pytest.mark.django_db
def test_only_people_who_may_import_open_the_import_pages(dataset):
    unpublished(dataset)
    address = reverse(dataset, "import", type="sedimentsample")

    assert address == f"/datasets/{dataset.uuid}/import/sedimentsample/"
    assert reverse(dataset, "imports") == f"/datasets/{dataset.uuid}/imports/"
    editor, stranger = Client(), Client()
    editor.force_login(on_team(dataset, ContributionLevel.EDIT))
    stranger.force_login(PersonFactory())
    assert editor.get(address).status_code == 200
    assert stranger.get(address).status_code == 404


@pytest.mark.django_db
def test_an_export_writes_the_schemas_columns_in_every_format(dataset):
    SedimentSampleFactory(dataset=dataset, core_number="C-1", name="Core one")
    schema = get_definition("sedimentsample").table_schema()
    rows = SedimentSample.all_objects.filter(dataset=dataset)

    assert [f.key for f in EXPORT_FORMATS] == ["csv", "xlsx", "ods", "tsv", "json"]
    csv = TableExport(schema).response(rows, "csv", "Sediment samples")
    assert csv["Content-Disposition"] == 'attachment; filename="sediment-samples.csv"'
    assert csv.content.startswith(b"\xef\xbb\xbfportal_id,local_id,name")
    assert csv.content.decode("utf-8-sig").splitlines()[0] == ",".join(schema.headings)
    book = load_workbook(
        io.BytesIO(TableExport(schema).response(rows, "xlsx", "x").content)
    )
    assert len(book.sheetnames) == 3
    assert book.worksheets[0].max_row == 2
    empty = load_workbook(io.BytesIO(TableExport(schema).workbook()))
    assert empty.worksheets[0].max_row == 1
    with pytest.raises(ValueError) as unknown:
        TableExport(schema).response(rows, "pdf", "x")
    assert str(unknown.value) == "Unknown export format: 'pdf'"


@pytest.mark.django_db
def test_a_records_table_answers_export_with_a_file(dataset):
    SedimentSampleFactory(dataset=dataset, core_number="C-1")
    client = Client()
    client.force_login(on_team(dataset, ContributionLevel.VIEW))
    address = reverse(dataset, "samples", type="sedimentsample")

    answer = client.get(address, {"export": "csv", "scope": "all"})

    assert answer.status_code == 200
    assert answer["Content-Type"].startswith("text/csv")
    assert client.get(address, {"export": "pdf"}).status_code == 404


def test_the_formats_a_portal_ships_with():
    shipped = {key: format.kinds for key, format in formats.by_key.items()}

    assert list(shipped)[:7] == [
        "json",
        "jsonld",
        "datacite",
        "datacite-xml",
        "text",
        "bibtex",
        "ris",
    ]
    assert shipped["datacite-xml"] == ("project", "dataset", "sample", "measurement")
    assert formats.get("jsonld").media_type == "application/ld+json"
    assert formats.get("jsonld").profile == "https://schema.org/"
    assert formats.by_media_type("application/x-bibtex").key == "bibtex"


def test_a_second_format_with_a_taken_key_stops_the_portal():
    from django.core.exceptions import ImproperlyConfigured

    again = MetadataFormat(
        key="ris",
        name="Another",
        media_type="application/x-another",
        extension="x",
        summary="",
        family="citation",
        kinds=("sample",),
    )
    with pytest.raises(ImproperlyConfigured) as refused:
        formats.register(again)

    assert str(refused.value) == (
        "The metadata formats 'RIS' and 'Another' both have the key 'ris'. "
        "Give one of them another."
    )


@pytest.mark.django_db
def test_a_sample_is_written_as_json_ld_and_datacite(dataset):
    sample = SedimentSampleFactory(dataset=dataset, core_number="C-1")
    client = APIClient()
    address = f"/api/v1/samples/sediment-samples/{sample.uuid}/"

    jsonld = client.get(address, {"format": "jsonld"})
    datacite = client.get(address, {"format": "datacite"})
    project = client.get(f"/api/v1/projects/{dataset.project.uuid}/", {"format": "ris"})

    assert jsonld["Content-Type"].startswith("application/ld+json")
    assert jsonld.json()["@type"] == "Thing"
    assert jsonld.json()["additionalType"] == "Sediment sample"
    assert jsonld.json()["isPartOf"]["@type"] == "Dataset"
    assert datacite.json()["creators"] == [{"name": "(:unav)"}]
    assert datacite.json()["types"]["resourceTypeGeneral"] == "PhysicalObject"
    assert datacite.json()["types"]["resourceType"] == "Sediment sample"
    assert project.status_code == 200
    assert (
        client.get(address, {"format": "datacite", "download": "1"})[
            "Content-Disposition"
        ]
        == f'attachment; filename="{sample.name.lower()}.json"'
    )


@pytest.mark.django_db
def test_a_format_a_kind_lacks_is_406_and_an_unknown_key_404(dataset):
    client = APIClient()
    person = PersonFactory()
    address = f"/api/v1/people/{person.uuid}/"

    refused = client.get(address, {"format": "datacite-xml"})

    assert refused.status_code == 406
    assert refused.json() == {"detail": "A person has no datacite-xml format."}
    assert client.get(address, {"format": "datacite"}).status_code == 200
    assert client.get(address, {"format": "nothing"}).status_code == 404
    assert client.get("/api/v1/people/", {"format": "datacite"}).status_code == 404


def test_the_background_tasks_and_the_days_an_unfinished_import_is_kept():
    from fairdm.contrib.import_export import tasks

    assert tasks.STALE_DAYS == 30
    assert {tasks.check_job.name, tasks.import_job.name, tasks.undo_job.name} == {
        "fairdm.contrib.import_export.tasks.check_job",
        "fairdm.contrib.import_export.tasks.import_job",
        "fairdm.contrib.import_export.tasks.undo_job",
    }
