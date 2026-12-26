"""The reference pages for projects, datasets, locations, import, export, the table schema and
the metadata writers quote what the code does."""

import io

import pytest
from django.contrib.gis.geos import MultiPolygon, Point, Polygon
from django.contrib.gis.measure import D
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.urls import reverse as django_reverse
from rest_framework.test import APIClient
from sediments.factories import SedimentSampleFactory
from sediments.models import SedimentSample

from fairdm.contrib.contributors.models import Organization
from fairdm.contrib.formats.writers import datacite
from fairdm.contrib.import_export import exports, tasks, widgets
from fairdm.contrib.import_export.definitions import (
    ImportDefinitions,
    get_definition,
    import_definitions,
)
from fairdm.contrib.import_export.forms import ImportOptionsForm, UploadForm
from fairdm.contrib.import_export.matching import HeadingMatcher
from fairdm.contrib.import_export.models import ImportJob, ImportRow
from fairdm.contrib.import_export.reader import FileProblem, FileReader
from fairdm.contrib.import_export.runner import ImportRun
from fairdm.contrib.import_export.schema import KIND_LABELS, Column, TableSchema
from fairdm.contrib.import_export.undo import ImportUndo
from fairdm.core.choices import ProjectStatus
from fairdm.core.dataset.models import (
    DATACITE_RELATIONSHIP_TYPES,
    Dataset,
    DatasetDate,
    DatasetDescription,
    DatasetIdentifier,
    DatasetLiteratureRelation,
    DatasetManager,
    DatasetQuerySet,
    get_default_license_pk,
)
from fairdm.core.project.models import (
    Project,
    ProjectDate,
    ProjectDescription,
    ProjectIdentifier,
    ProjectQuerySet,
    PublicDatasetsProtect,
)
from fairdm.core.project.validators import (
    FUNDER_IDENTIFIER_TYPES,
    FUNDING_REFERENCE_KEYS,
    validate_funding,
)
from fairdm.core.sample.models import Sample
from fairdm.core.vocabularies import PROJECT_END, PROJECT_START
from fairdm.factories import DatasetFactory, OrganizationFactory, ProjectFactory
from fairdm.registry import registry
from fairdm.utils.choices import Visibility
from fairdm.utils.location import forms as location_forms
from fairdm.utils.location import managers as location_managers
from fairdm.utils.location import resources as location_resources
from fairdm.utils.location.coverage import Coverage
from fairdm.utils.location.db import geography_index, location_constraints
from fairdm.utils.location.managers import Spatial


def ident(concept):
    return concept.uri.rsplit("/", 1)[-1]


def types_of(model):
    return [ident(concept) for concept in model.get_type_concepts()]


# Projects ---------------------------------------------------------------------------------


@pytest.mark.django_db
def test_a_new_project_has_the_defaults_the_page_gives():
    project = Project.objects.create(name="Alpine lake sediments")

    assert project.uuid.startswith("p")
    assert project.visibility == Visibility.PRIVATE
    assert project.status == ProjectStatus.CONCEPT
    assert project.funding is None
    assert project.owner is None
    assert project.created_by is None
    assert not project.open_to_everyone
    assert not project.is_active
    assert project.status_badge_variant == "neutral"
    assert project.get_absolute_url() == f"/projects/{project.uuid}/"


def test_the_project_fields_are_the_ones_the_page_lists():
    own = {
        f.name
        for f in Project._meta.get_fields()
        if getattr(f, "concrete", False) or f.name == "contributors"
    }
    own -= {"id", "image", "name", "keywords", "tags", "options", "added", "modified"}

    assert own == {"uuid", "visibility", "funding", "status", "created_by", "owner"} | {
        "contributors"
    }
    assert Project._meta.get_field("created_by").remote_field.related_name == (
        "created_projects"
    )
    assert (
        Project._meta.get_field("owner").remote_field.related_name == "owned_projects"
    )
    assert Project._meta.get_field("created_by").editable is False
    assert Project._meta.default_related_name == "projects"
    assert Project._meta.ordering == ["-modified"]
    assert [index.name for index in Project._meta.indexes] == [
        "project_modified_idx",
        "project_visibility_idx",
        "project_status_idx",
        "project_name_trgm_idx",
        "project_uuid_trgm_idx",
    ]
    assert {codename for codename, _ in Project._meta.permissions} == {
        "add_contributor",
        "modify_contributor",
        "modify_metadata",
        "change_project_metadata",
        "change_project_settings",
    }


def test_the_status_choices_and_badge_colours():
    assert [(m.name, m.value) for m in ProjectStatus] == [
        ("CONCEPT", 0),
        ("PLANNING", 1),
        ("IN_PROGRESS", 2),
        ("COMPLETE", 3),
        ("SEARCHING_FOR_COLLABORATORS", 4),
    ]
    assert Project.STATUS_BADGE_VARIANTS == {
        ProjectStatus.CONCEPT: "neutral",
        ProjectStatus.PLANNING: "info",
        ProjectStatus.IN_PROGRESS: "success",
        ProjectStatus.COMPLETE: "neutral",
        ProjectStatus.SEARCHING_FOR_COLLABORATORS: "accent",
    }
    assert Project(status=ProjectStatus.IN_PROGRESS).is_active
    assert Project.STATUS_CHOICES is ProjectStatus
    assert Project.VISIBILITY is Visibility


def test_the_funding_keys_and_error_codes():
    assert {
        "funderName",
        "funderIdentifier",
        "funderIdentifierType",
        "awardNumber",
        "awardTitle",
        "awardURI",
    } == FUNDING_REFERENCE_KEYS
    assert FUNDER_IDENTIFIER_TYPES == (
        "ISNI",
        "GRID",
        "Crossref Funder ID",
        "ROR",
        "Other",
    )
    validate_funding([{"funderName": "Swiss National Science Foundation"}])

    def code(value):
        with pytest.raises(ValidationError) as error:
            validate_funding(value)
        return error.value.code

    assert code({"funderName": "x"}) == "funding_not_list"
    assert code(["x"]) == "funding_not_list"
    assert code([{"funderName": "SNSF", "grant": "1"}]) == "funding_unknown_key"
    assert code([{"awardNumber": "1"}]) == "funding_missing_funder_name"
    assert code([{"funderName": ""}]) == "funding_missing_funder_name"
    assert code([{"funderName": "SNSF", "awardNumber": 1}]) == "funding_invalid_type"
    assert (
        code([{"funderName": "SNSF", "funderIdentifierType": "VIAF"}])
        == "funding_invalid_identifier_type"
    )


@pytest.mark.django_db
def test_the_project_vocabulary_collections():
    assert types_of(ProjectDescription) == [
        "abstract",
        "introduction",
        "background",
        "objectives",
        "expected-output",
        "conclusions",
        "other",
    ]
    assert types_of(ProjectDate) == ["start", "end"]
    assert types_of(ProjectIdentifier) == ["doi", "grant-number", "proposal-id"]
    assert ProjectDate.START_TYPE == PROJECT_START
    assert ProjectDate.END_TYPE == PROJECT_END
    assert [
        m.__name__ for m in (ProjectDescription, ProjectDate, ProjectIdentifier)
    ] == [
        "ProjectDescription",
        "ProjectDate",
        "ProjectIdentifier",
    ]
    for model in (ProjectDescription, ProjectDate, ProjectIdentifier):
        assert model._meta.get_field("related").remote_field.model is Project
        assert model._meta.default_related_name in {
            "descriptions",
            "dates",
            "identifiers",
        }


@pytest.mark.django_db
def test_the_project_roles_are_the_ones_the_page_lists():
    from fairdm.core.vocabularies import collection_members

    roles = [ident(c) for c in collection_members(Project.CONTRIBUTOR_ROLES)]
    assert roles == [
        "creator",
        "project-leader",
        "project-member",
        "project-manager",
        "contact-person",
        "other",
    ]


@pytest.mark.django_db
def test_the_project_queryset_methods():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    DatasetFactory(project=project, visibility=Visibility.PUBLIC)
    DatasetFactory(project=project, visibility=Visibility.PRIVATE)
    private = ProjectFactory(visibility=Visibility.PRIVATE)

    assert isinstance(Project.objects.all(), ProjectQuerySet)
    assert set(Project.objects.get_visible()) == {project}
    assert private in Project.objects.all()
    card = Project.objects.with_list_data().get(pk=project.pk)
    assert card.dataset_count == 1
    Project.objects.with_contributors().count()
    Project.objects.with_metadata().count()
    assert Project.objects.with_level(None, 10).count() == 0


@pytest.mark.django_db
def test_a_project_with_a_public_dataset_cannot_be_deleted():
    project = ProjectFactory()
    DatasetFactory(project=project, visibility=Visibility.PUBLIC)

    with pytest.raises(PublicDatasetsProtect) as error:
        project.delete()

    assert str(error.value) == (
        "Cannot delete project: 1 public dataset must be made private or deleted first."
    )
    assert error.value.datasets.count() == 1


@pytest.mark.django_db
def test_a_project_with_only_private_datasets_is_deleted_with_them():
    project = ProjectFactory()
    dataset = DatasetFactory(project=project, visibility=Visibility.PRIVATE)
    project.delete()

    assert not Dataset.all_objects.filter(pk=dataset.pk).exists()


# Datasets ---------------------------------------------------------------------------------


@pytest.mark.django_db
def test_a_new_dataset_has_the_defaults_the_page_gives():
    dataset = Dataset.all_objects.create(name="Grain size of Lake Brienz")

    assert dataset.uuid.startswith("d")
    assert dataset.visibility == Visibility.PRIVATE
    assert dataset.published is False
    assert dataset.project is None
    assert dataset.reference is None
    assert dataset.get_absolute_url() == f"/datasets/{dataset.uuid}/"
    assert not dataset.open_to_everyone
    assert not dataset.data_is_public
    assert dataset.has_data is False


def test_the_dataset_fields_are_the_ones_the_page_lists():
    own = {
        f.name
        for f in Dataset._meta.get_fields()
        if getattr(f, "concrete", False)
        or f.name in ("contributors", "related_literature")
    }
    own -= {"id", "image", "name", "keywords", "tags", "options", "added", "modified"}

    assert own == {
        "uuid",
        "visibility",
        "published",
        "contributors",
        "created_by",
        "project",
        "reference",
        "related_literature",
        "license",
    }
    assert Dataset._meta.get_field("project").remote_field.related_name == "datasets"
    assert Dataset._meta.get_field("created_by").remote_field.related_name == (
        "created_datasets"
    )
    assert Dataset._meta.get_field("related_literature").remote_field.through is (
        DatasetLiteratureRelation
    )
    assert Dataset._meta.get_field("visibility").db_index
    assert Dataset._meta.get_field("published").db_index
    assert Dataset._meta.get_field("license").default is get_default_license_pk
    assert Dataset._meta.default_related_name == "datasets"
    assert [index.name for index in Dataset._meta.indexes] == [
        "dataset_modified_idx",
        "dataset_name_trgm_idx",
        "dataset_uuid_trgm_idx",
    ]
    assert {codename for codename, _ in Dataset._meta.permissions} == {
        "add_contributor",
        "modify_contributor",
        "modify_metadata",
        "import_data",
        "can_publish",
        "change_dataset_metadata",
        "change_dataset_settings",
    }


@pytest.mark.django_db
def test_the_default_licence_follows_the_setting(settings):
    from licensing.models import License

    by, _ = License.objects.get_or_create(
        name="CC BY 4.0", defaults={"canonical_url": "https://example.org/by"}
    )
    other, _ = License.objects.get_or_create(
        name="CC0 1.0", defaults={"canonical_url": "https://example.org/cc0"}
    )
    assert get_default_license_pk() == by.pk
    settings.FAIRDM_DEFAULT_LICENSE = "CC0 1.0"
    assert get_default_license_pk() == other.pk
    settings.FAIRDM_DEFAULT_LICENSE = "No such licence"
    assert get_default_license_pk() is None


@pytest.mark.django_db
def test_the_dataset_managers_and_queryset_methods():
    project = ProjectFactory(visibility=Visibility.PRIVATE)
    hidden = DatasetFactory(project=project, visibility=Visibility.PUBLIC)
    public = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    private = DatasetFactory(visibility=Visibility.PRIVATE)

    assert isinstance(Dataset.objects, DatasetManager)
    assert isinstance(Dataset.all_objects.all(), DatasetQuerySet)
    assert Dataset._default_manager is Dataset.objects
    assert not Dataset.objects.filter(pk=private.pk).exists()
    assert Dataset.all_objects.filter(pk=private.pk).exists()
    assert set(Dataset.all_objects.get_visible()) == {public}
    assert set(Dataset.all_objects.outside_private_projects()) == {public, private}
    assert set(Dataset.all_objects.visible_to(None)) == {public}
    assert set(Dataset.all_objects.published()) == {public}
    assert not hidden.open_to_everyone
    assert public.open_to_everyone and public.data_is_public
    Dataset.all_objects.with_related().count()
    Dataset.all_objects.with_contributors().count()
    Dataset.all_objects.with_metadata().count()
    card = Dataset.all_objects.with_list_data().get(pk=public.pk)
    assert (card.sample_count, card.measurement_count) == (0, 0)


@pytest.mark.django_db
def test_a_dataset_has_data_once_a_sample_hangs_beneath_it():
    dataset = DatasetFactory()
    assert dataset.has_data is False
    SedimentSampleFactory(dataset=dataset)
    assert Dataset.all_objects.get(pk=dataset.pk).has_data is True


@pytest.mark.django_db
def test_the_dataset_vocabulary_collections():
    assert types_of(DatasetDescription) == [
        "abstract",
        "methods",
        "series-information",
        "technical-info",
        "other",
    ]
    assert types_of(DatasetDate) == [
        "available",
        "collection-start",
        "collection-end",
        "submitted",
        "published",
        "withdrawn",
    ]
    assert types_of(DatasetIdentifier) == ["doi"]
    assert DatasetDate.START_TYPE.endswith("/collection-start")
    assert DatasetDate.END_TYPE.endswith("/collection-end")


@pytest.mark.django_db
def test_the_dataset_roles_are_the_ones_the_page_lists():
    from fairdm.core.vocabularies import collection_members

    roles = [ident(c) for c in collection_members(Dataset.CONTRIBUTOR_ROLES)]
    assert roles == [
        "creator",
        "contact-person",
        "data-collector",
        "data-curator",
        "data-manager",
        "editor",
        "producer",
        "related-person",
        "researcher",
        "project-leader",
        "project-manager",
        "project-member",
        "supervisor",
        "work-package-leader",
        "rights-holder",
        "other",
    ]


def test_the_literature_relation_has_thirty_four_types_and_is_unique():
    values = [value for value, _ in DATACITE_RELATIONSHIP_TYPES]
    assert len(values) == 34
    assert {"IsCitedBy", "Cites", "IsDocumentedBy"} <= set(values)
    meta = DatasetLiteratureRelation._meta
    assert meta.unique_together == (
        ("dataset", "literature_item", "relationship_type"),
    )
    assert meta.get_field("dataset").remote_field.related_name == "literature_relations"
    assert (
        meta.get_field("literature_item").remote_field.related_name
        == "dataset_relations"
    )
    assert meta.get_field("relationship_type").max_length == 50
    relation = DatasetLiteratureRelation(relationship_type="IsDocumentedBy")
    assert relation.get_relationship_type_display() == "Is Documented By"


@pytest.mark.django_db
def test_a_second_description_of_a_type_is_refused():
    dataset = DatasetFactory()
    concept = DatasetDescription.get_type_concepts()[0]
    DatasetDescription.objects.create(related=dataset, type=concept, value="One")

    with pytest.raises(ValidationError):
        DatasetDescription(related=dataset, type=concept, value="Two").clean()


# Locations --------------------------------------------------------------------------------


KARLSRUHE = Point(8.4037, 49.0069, srid=4326)


@pytest.fixture
def dataset():
    return DatasetFactory(
        project=ProjectFactory(visibility=Visibility.PUBLIC),
        visibility=Visibility.PUBLIC,
        published=True,
    )


def test_the_location_fields_have_the_defaults_the_page_gives():
    location = SedimentSample._meta.get_field("location")
    assert (location.srid, location.null, location.blank) == (4326, True, True)
    for name in ("location_elevation", "location_uncertainty"):
        field = SedimentSample._meta.get_field(name)
        assert field.get_internal_type() == "FloatField"
        assert field.null and field.blank
    assert {f.name for f in Organization._meta.get_fields()} >= {"location"}
    assert not hasattr(Organization, "location_elevation")


@pytest.mark.django_db
def test_an_organization_reads_lat_and_lon():
    organization = OrganizationFactory(location=None)
    assert (organization.lat, organization.lon) == (None, None)
    organization.location = Point(8.4115, 49.0094, srid=4326)
    assert (organization.lat, organization.lon) == (49.0094, 8.4115)


def test_the_constraints_and_the_index_names():
    names = [constraint.name for constraint in location_constraints()]
    assert names == [
        "%(app_label)s_%(class)s_uncertainty_not_negative",
        "%(app_label)s_%(class)s_extras_need_location",
    ]
    assert (
        geography_index("station_location_geog_idx").name == "station_location_geog_idx"
    )
    assert "sample_location_geog_idx" in [i.name for i in Sample._meta.indexes]


@pytest.mark.django_db
def test_the_database_refuses_what_the_page_says(dataset):
    with pytest.raises(IntegrityError), transaction.atomic():
        SedimentSampleFactory(dataset=dataset, location=None, location_uncertainty=2)
    with pytest.raises(IntegrityError), transaction.atomic():
        SedimentSampleFactory(
            dataset=dataset, location=KARLSRUHE, location_uncertainty=-1
        )


@pytest.mark.django_db
def test_the_lookups_of_a_located_queryset(dataset):
    near = SedimentSampleFactory(
        dataset=dataset, core_number="C-14", location=Point(8.4115, 49.0094, srid=4326)
    )
    SedimentSampleFactory(dataset=dataset, core_number="C-16")
    organization = OrganizationFactory(location=Point(8.4, 49.0, srid=4326))

    assert [
        core.core_number
        for core in SedimentSample.objects.within_distance(KARLSRUHE, D(km=5))
    ] == ["C-14"]
    nearest = SedimentSample.objects.nearest(KARLSRUHE)
    assert round(nearest.first().distance.m) == 635
    assert list(nearest)[-1].distance is None
    assert near.pk in SedimentSample.objects.inside((8.0, 48.0, 9.0, 50.0)).values_list(
        "pk", flat=True
    )
    assert organization in Organization.objects.inside((8.0, 48.0, 9.0, 50.0))


def test_a_box_across_the_antimeridian_is_two_polygons():
    assert isinstance(Spatial.polygon((170, -20, -170, -10)), MultiPolygon)
    assert isinstance(Spatial.polygon((8, 47, 9, 48)), Polygon)
    assert Spatial.polygon(Polygon.from_bbox((8, 47, 9, 48))).srid == 4326
    assert Spatial.point(Point(1, 2)).srid == 4326
    assert Spatial.distance(500) == D(m=500)
    assert Spatial.distance(D(km=1)) == D(km=1)
    assert location_managers.WGS84 == 4326


@pytest.mark.django_db
def test_a_measurement_finds_its_place_for_a_viewer(dataset):
    from sediments.factories import GrainSizeMeasurementFactory

    from fairdm.core.measurement.models import EffectiveLocation, Measurement

    sample = SedimentSampleFactory(
        dataset=dataset, location=Point(8.4115, 49.0094, srid=4326)
    )
    measurement = GrainSizeMeasurementFactory(dataset=dataset, sample=sample)

    found = Measurement.objects.get(pk=measurement.pk).effective_location_for(None)
    assert isinstance(found, EffectiveLocation)
    assert (found.source, found.point.y) == ("sample", 49.0094)
    assert EffectiveLocation._fields == ("point", "elevation", "uncertainty", "source")
    annotated = Measurement.objects.with_effective_location(None).get(pk=measurement.pk)
    assert annotated.effective_location.y == 49.0094
    assert Measurement.objects.inside((8.0, 48.0, 9.0, 50.0), user=None).count() == 1
    assert Measurement.objects.within_distance(KARLSRUHE, 5000, user=None).count() == 1
    assert (
        Measurement.objects.nearest(KARLSRUHE, user=None).first().distance is not None
    )
    assert Coverage._fields == ("west", "south", "east", "north")


def test_the_location_input_names_what_is_missing():
    from django import forms

    field = location_forms.LocationField()
    for values, code, message in (
        (["49", "", "", ""], "incomplete", "Enter both coordinates, or neither."),
        (
            ["", "", "3", ""],
            "no_point",
            "Enter the coordinates the elevation and uncertainty belong to.",
        ),
    ):
        with pytest.raises(forms.ValidationError) as error:
            field.clean(values)
        assert error.value.code == code
        assert error.value.messages == [message]
    assert field.clean(["", "", "", ""]) is None
    point = location_forms.LocationField(full=False)
    assert len(point.fields) == 2
    assert (
        location_forms.LocationWidget.template_name == "location/widgets/location.html"
    )
    assert location_forms.Location._fields == ("point", "elevation", "uncertainty")
    assert location_forms.Location(KARLSRUHE).elevation is None


def test_the_location_columns_replace_location_in_a_resource():
    assert location_resources.LOCATION_COLUMNS == (
        "latitude",
        "longitude",
        "location_elevation",
        "location_uncertainty",
    )
    assert list(location_resources.location_fields()) == list(
        location_resources.LOCATION_COLUMNS
    )
    from fairdm.contrib.import_export.resources import RecordResource

    assert issubclass(RecordResource, location_resources.LocatedResourceMixin)
    widget = location_resources.MeasureWidget()
    assert widget.render(None) == ""
    with pytest.raises(ValueError):
        widget.clean("nan")


# Import -----------------------------------------------------------------------------------


def test_the_reader_limits_and_formats():
    assert FileReader.FORMATS == ("csv", "tsv", "xlsx", "ods")
    assert FileReader.MAX_BYTES == 20 * 1024 * 1024
    assert FileReader.MAX_ROWS == 50_000
    assert FileReader.MAX_COLUMNS == 1024
    assert FileReader.MAX_UNCOMPRESSED == 200 * 1024 * 1024
    assert FileReader.MAX_UNCOMPRESSED_ODS == 24 * 1024 * 1024
    assert FileReader.MAX_REPEAT == 1024
    assert FileReader.ENCODINGS == ("utf-8-sig", "cp1252", "latin-1")
    assert UploadForm.MAX_BYTES == FileReader.MAX_BYTES
    assert FileReader.file_format("Cores.XLSX") == "xlsx"


def test_the_reader_parses_a_file_and_refuses_the_rest():
    headings, rows, lines = FileReader.parse(b"name,core_number\nCore 14,C-14\n", "csv")
    assert (headings, rows) == (["name", "core_number"], [["Core 14", "C-14"]])
    assert lines == [2]
    assert FileReader.parse("name\nZürich\n".encode("cp1252"), "csv")[1] == [["Zürich"]]

    def code(raw, fmt="csv"):
        with pytest.raises(FileProblem) as error:
            FileReader.parse(raw, fmt)
        return error.value.code

    assert code(b"") == "empty"
    assert code(b"name\n") == "no_rows"
    assert code(b"name\n" + b"x\n" * 50_001) == "too_many_rows"
    assert code(b"{}", "json") == "format"


@pytest.mark.django_db
def test_the_matcher_normalises_and_matches():
    assert HeadingMatcher.normalise("Rock type") == HeadingMatcher.normalise(
        "ROCK-TYPE"
    )
    assert HeadingMatcher.normalise("Rock type") == "rocktype"
    matcher = HeadingMatcher(get_definition("sedimentsample").table_schema())
    assert matcher.match("Local ID").name == "local_id"
    assert matcher.match("Sample ID").name == "local_id"
    assert matcher.match("nonsense heading") is None
    assert matcher.match_columns(["Name", "name", "nothing"]) == {
        "Name": "name",
        "name": "",
        "nothing": "",
    }


def test_the_job_choices_and_the_row_outcomes():
    assert {s.value for s in ImportJob.Status} == {
        "matching",
        "checking",
        "checked",
        "nothing",
        "problems",
        "importing",
        "imported",
        "undoing",
        "failed",
        "undone",
        "discarded",
    }
    assert {m.value for m in ImportJob.Mode} == {"both", "add", "update"}
    assert {e.value for e in ImportJob.Empty} == {"keep", "clear"}
    assert {o.value for o in ImportRow.Outcome} == {
        "new",
        "update",
        "unchanged",
        "skipped",
        "problem",
    }
    job = ImportJob()
    assert (job.mode, job.empty_cells, job.status) == ("both", "keep", "matching")
    for status, running, finished in (
        ("checking", True, False),
        ("importing", True, False),
        ("undoing", True, False),
        ("imported", False, True),
        ("undone", False, True),
        ("discarded", False, True),
        ("failed", False, True),
        ("checked", False, False),
    ):
        job.status = status
        assert (job.is_running, job.is_finished) == (running, finished)
    job.summary = {"new": 2, "update": 3}
    assert job.writes == 5
    assert (
        ImportJob._meta.get_field("dataset").remote_field.related_name == "import_jobs"
    )
    assert ImportRow._meta.get_field("job").remote_field.related_name == "rows"
    from fairdm.contrib.import_export.models import import_file_path

    path = import_file_path(None, "My Cores.CSV")
    assert path.startswith("imports/") and path.endswith(".csv")
    assert len(path) == len("imports/") + 32 + len(".csv")


def test_the_task_limits_and_the_undo_constants():
    for limits in (tasks.CHECK_LIMITS, tasks.IMPORT_LIMITS, tasks.UNDO_LIMITS):
        assert limits == {"soft_time_limit": 2400, "time_limit": 2700}
    assert tasks.STALE_DAYS == 30
    assert set(tasks.STALE_STATUSES) == {
        ImportJob.Status.MATCHING,
        ImportJob.Status.CHECKING,
        ImportJob.Status.CHECKED,
        ImportJob.Status.NOTHING,
        ImportJob.Status.PROBLEMS,
    }
    assert (ImportUndo.CHUNK, ImportUndo.LIMIT) == (500, 20)
    assert set(ImportUndo.REASONS) == {"deleted", "measurements", "changed"}
    assert (ImportRun.CHUNK, ImportRun.FRESH_CHUNK) == (1000, 500)
    assert (ImportRun.PROGRESS_EVERY, ImportRun.PROGRESS_SECONDS) == (10, 3600)
    assert ImportRun.UNTRACKED == ("modified",)


def test_the_import_pages_have_the_names_and_addresses_the_page_gives():
    expected = {
        "import": ("datasets/x/import/sedimentsample/", {"type": "sedimentsample"}),
        "import-template": (
            "datasets/x/import/sedimentsample/template.csv/",
            {"type": "sedimentsample", "fmt": "csv"},
        ),
        "imports": ("datasets/x/imports/", {}),
        "imports-columns": ("datasets/x/imports/7/columns/", {"job": 7}),
        "imports-job": ("datasets/x/imports/7/", {"job": 7}),
        "imports-status": ("datasets/x/imports/7/status/", {"job": 7}),
        "imports-problems": ("datasets/x/imports/7/problems.xlsx/", {"job": 7}),
    }
    for name, (address, kwargs) in expected.items():
        assert django_reverse(
            f"dataset:{name}", kwargs={"uuid": "x", **kwargs}
        ).endswith(address)


def test_the_options_form_asks_two_questions():
    form = ImportOptionsForm()
    assert list(form.fields) == ["mode", "empty"]
    assert form.chosen("add", "clear") == ("add", "clear")
    assert ImportOptionsForm(brief=True).fields["mode"].widget.descriptions is None


def test_the_definitions_name_every_registered_type():
    definition = get_definition("sedimentsample")
    assert (definition.kind, definition.model) == ("sample", SedimentSample)
    assert get_definition("grainsizemeasurement").kind == "measurement"
    assert get_definition("nothing") is None
    assert isinstance(import_definitions, ImportDefinitions)
    assert "csv" in ImportDefinitions.format_names()
    assert set(definition.formats) >= {"csv", "xlsx"}
    with pytest.raises(ValueError):
        import_definitions.register(definition)


# Export -----------------------------------------------------------------------------------


def test_the_export_formats_in_menu_order():
    assert [
        (f.key, f.label, f.content_type, f.extension) for f in exports.EXPORT_FORMATS
    ] == [
        ("csv", "CSV", "text/csv; charset=utf-8", "csv"),
        (
            "xlsx",
            "Excel",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "xlsx",
        ),
        (
            "ods",
            "OpenDocument",
            "application/vnd.oasis.opendocument.spreadsheet",
            "ods",
        ),
        ("tsv", "TSV", "text/tab-separated-values; charset=utf-8", "tsv"),
        ("json", "JSON", "application/json", "json"),
    ]
    assert exports.format_for("json").extension == "json"
    assert exports.format_for("pdf") is None
    assert exports.BYTE_ORDER_MARK == "﻿"
    assert exports.SHEET_NAME_LIMIT == 31
    assert exports.SAMPLE_COLUMNS == ("sample_name", "sample")
    assert (exports.MIN_VALIDATED_ROWS, exports.SPARE_VALIDATED_ROWS) == (5000, 1000)


@pytest.mark.django_db
def test_an_export_is_written_in_primary_key_order_with_a_byte_order_mark(dataset):
    first = SedimentSampleFactory(dataset=dataset, name="Core A")
    second = SedimentSampleFactory(dataset=dataset, name="Core B")
    schema = get_definition("sedimentsample").table_schema()
    export = exports.TableExport(schema)

    csv = export.response(
        SedimentSample.objects.filter(dataset=dataset).order_by("-pk"),
        "csv",
        "Core 14 samples",
    )
    assert csv["Content-Type"] == "text/csv; charset=utf-8"
    assert "core-14-samples.csv" in csv["Content-Disposition"]
    text = csv.content.decode("utf-8")
    assert text.startswith("﻿")
    assert text.index(first.uuid) < text.index(second.uuid)
    with pytest.raises(ValueError):
        export.response(SedimentSample.objects.none(), "pdf", "x")


@pytest.mark.django_db
def test_the_workbook_has_three_sheets_and_stores_text_as_text():
    from openpyxl import load_workbook

    schema = get_definition("sedimentsample").table_schema()
    book = load_workbook(
        io.BytesIO(
            exports.TableExport(schema).workbook([["=1+1"] * len(schema.columns)])
        )
    )
    assert len(book.sheetnames) == 3
    assert book.sheetnames[1:] == ["Column guide", "Allowed values"]
    assert book.worksheets[0]["A2"].value == "=1+1"
    assert book.worksheets[0]["A2"].data_type == "s"
    taken = set()
    export = exports.TableExport(schema)
    assert export.sheet_title("A/B:C", taken) == "ABC"
    assert export.sheet_title("abc", taken) == "abc (2)"
    assert len(export.sheet_title("x" * 40, set())) == 31


def test_the_records_table_mixes_in_the_export():
    from fairdm.contrib.collections.views import DataTableView
    from fairdm.contrib.import_export.mixins import RecordExportMixin

    assert DataTableView.__mro__[1] is RecordExportMixin


# Table schema -----------------------------------------------------------------------------


@pytest.mark.django_db
def test_the_table_schema_of_a_type():
    schema = registry.get_for_model(SedimentSample).get_table_schema()

    assert isinstance(schema, TableSchema)
    assert schema.headings[:3] == ["portal_id", "local_id", "name"]
    assert schema.headings[-4:] == list(location_resources.LOCATION_COLUMNS)
    assert schema.headings[-5] == "status"
    assert (schema.kind, schema.slug) == ("sample", "sedimentsample")
    assert schema.get("portal_id").role == "key"
    assert schema.get("local_id").role == "match"
    assert schema.get("nope") is None
    assert [group[0] for group in schema.groups()] == [
        "ids",
        "own",
        "shared",
    ]
    assert schema.get("latitude").group == "shared"
    assert schema.get("portal_id").group == "ids"
    assert "portal_id" not in [c.name for c in schema.required]

    measurement = get_definition("grainsizemeasurement").table_schema()
    assert measurement.headings[:5] == [
        "portal_id",
        "local_id",
        "name",
        "sample",
        "sample_name",
    ]
    assert measurement.get("sample").required
    assert measurement.get("sample_name").role == "export"
    assert "sample_name" not in [c.name for c in measurement.importable]


def test_the_kinds_and_their_widgets():
    assert set(KIND_LABELS) == {
        "id",
        "text",
        "integer",
        "number",
        "boolean",
        "date",
        "datetime",
        "time",
        "partial_date",
        "concept",
        "choice",
        "sample",
        "quantity",
        "latitude",
        "longitude",
    }
    assert {
        "text": widgets.TextCellWidget,
        "id": widgets.TextCellWidget,
        "integer": widgets.NumberCellWidget,
        "number": widgets.NumberCellWidget,
        "latitude": widgets.NumberCellWidget,
        "longitude": widgets.NumberCellWidget,
        "boolean": widgets.BooleanCellWidget,
        "date": widgets.DateCellWidget,
        "datetime": widgets.DateCellWidget,
        "time": widgets.DateCellWidget,
        "partial_date": widgets.PartialDateCellWidget,
        "choice": widgets.ChoiceCellWidget,
        "concept": widgets.ConceptCellWidget,
        "quantity": widgets.QuantityCellWidget,
    } == widgets.WIDGETS
    from fairdm.contrib.import_export.schema import FRICTIONLESS_TYPES

    assert {kind: FRICTIONLESS_TYPES[kind] for kind in KIND_LABELS} == {
        "id": "string",
        "text": "string",
        "integer": "integer",
        "number": "number",
        "boolean": "boolean",
        "date": "date",
        "datetime": "datetime",
        "time": "time",
        "partial_date": "string",
        "concept": "string",
        "choice": "string",
        "sample": "string",
        "quantity": "number",
        "latitude": "number",
        "longitude": "number",
    }
    column = Column(name="x", label="X", kind="sample")
    assert isinstance(column.widget(), widgets.SampleCellWidget)
    assert (
        type(Column(name="x", label="X", kind="nothing").widget())
        is widgets.TextCellWidget
    )


def test_the_cell_forms_the_page_gives():
    def column(kind, **extra):
        return Column(name="x", label="X", kind=kind, **extra)

    from datetime import date, time

    dates = widgets.DateCellWidget(column("date"))
    assert dates.clean("30.06.2024") == date(2024, 6, 30)
    assert dates.render(date(2024, 6, 30)) == "2024-06-30"
    times = widgets.DateCellWidget(column("time"))
    assert times.clean("14:05") == time(14, 5)
    assert times.render(time(14, 5, 42)) == "14:05:42"
    booleans = widgets.BooleanCellWidget(column("boolean"))
    assert [booleans.clean(value) for value in ("ja", "✓", "x", "nein", "0")] == [
        True,
        True,
        True,
        False,
        False,
    ]
    assert [booleans.render(True), booleans.render(False)] == ["yes", "no"]
    partial = widgets.PartialDateCellWidget(column("partial_date"))
    assert partial.render(partial.clean("2024-06")) == "2024-06"
    numbers = widgets.NumberCellWidget(column("number"))
    with pytest.raises(ValueError) as error:
        numbers.clean("12,5")
    assert "comma" in str(error.value)
    assert numbers.clean("") is None
    assert {"yes", "y", "true", "t", "1", "ja", "x", "✓"} <= widgets.TRUE
    assert {"no", "n", "false", "f", "0", "nein"} <= widgets.FALSE


@pytest.mark.django_db
def test_the_table_schema_address(client):
    assert django_reverse("table_schema", kwargs={"name": "sedimentsample"}) == (
        "/table-schemas/sedimentsample/"
    )
    response = client.get("/table-schemas/sedimentsample/")
    document = response.json()

    assert (
        response["Content-Disposition"]
        == 'attachment; filename="sedimentsample-table-schema.json"'
    )
    assert document["name"] == "sedimentsample"
    assert document["missingValues"] == [""]
    assert "primaryKey" not in document
    portal_id = document["fields"][0]
    assert portal_id["name"] == "portal_id"
    assert portal_id["constraints"] == {"unique": True}
    unique = [
        f["name"] for f in document["fields"] if f.get("constraints", {}).get("unique")
    ]
    assert unique == ["portal_id"]
    assert client.get("/table-schemas/nothing/").status_code == 404
    flags = [f for f in document["fields"] if f.get("readOnImport") is False]
    assert flags == []
    measurement = client.get("/table-schemas/grainsizemeasurement/").json()
    assert [
        f["name"] for f in measurement["fields"] if f.get("readOnImport") is False
    ] == ["sample_name"]


# Metadata writers -------------------------------------------------------------------------


@pytest.mark.django_db
def test_the_datacite_record_of_a_dataset(dataset):
    SedimentSampleFactory(dataset=dataset, location=Point(8.4115, 49.0094, srid=4326))
    record = (
        APIClient()
        .get(f"/api/v1/datasets/{dataset.uuid}/", {"format": "datacite"})
        .json()
    )

    assert {
        "identifiers",
        "creators",
        "titles",
        "publisher",
        "publicationYear",
        "types",
        "url",
        "schemaVersion",
    } <= set(record)
    assert record["schemaVersion"] == datacite.SCHEMA_VERSION
    assert record["types"]["resourceTypeGeneral"] == "Dataset"
    assert record["formats"] == ["csv"]
    assert record["version"] == "1.0"
    assert record["identifiers"][0]["identifierType"] == "URL"
    assert record["creators"] == [{"name": "(:unav)"}]
    assert "geoLocationBox" in record["geoLocations"][0]
    assert any(
        related["relationType"] == "IsVariantFormOf"
        for related in record["relatedIdentifiers"]
    )


@pytest.mark.django_db
def test_the_datacite_xml_of_a_dataset_and_the_resource_types(dataset):
    sample = SedimentSampleFactory(
        dataset=dataset, location=Point(8.4115, 49.0094, srid=4326)
    )
    xml = APIClient().get(
        f"/api/v1/datasets/{dataset.uuid}/", {"format": "datacite-xml"}
    )

    assert xml["Content-Type"].startswith("application/vnd.datacite.datacite+xml")
    assert datacite.XML_SCHEMA_LOCATION in xml.content.decode()
    assert datacite.RESOURCE_TYPES == {
        "project": "Project",
        "dataset": "Dataset",
        "sample": "PhysicalObject",
        "measurement": "Dataset",
    }
    record = (
        APIClient()
        .get(f"/api/v1/samples/sediment-samples/{sample.uuid}/", {"format": "datacite"})
        .json()
    )
    assert record["types"]["resourceTypeGeneral"] == "PhysicalObject"
    assert record["geoLocations"] == [
        {"geoLocationPoint": {"pointLongitude": 8.4115, "pointLatitude": 49.0094}}
    ]
    assert "version" not in record


def test_the_datacite_constants():
    assert datacite.UNAVAILABLE == "(:unav)"
    assert datacite.SCHEMA_VERSION == "http://datacite.org/schema/kernel-4"
    assert (
        datacite.XML_SCHEMA_LOCATION
        == "https://schema.datacite.org/meta/kernel-4.7/metadata.xsd"
    )
    assert datacite.DOI_PREFIXES == ("https://doi.org/", "http://doi.org/", "doi:")
    assert len(datacite.CONTRIBUTOR_TYPES) == 22
    assert "Other" in datacite.CONTRIBUTOR_TYPES
    assert datacite.DataCite.bare_doi("https://doi.org/10.1234/x") == "10.1234/x"
    assert datacite.DataCite.bare_doi("doi:10.1234/x") == "10.1234/x"
    assert datacite.DataCite.bare_doi(None) == ""


def test_the_shipped_formats_the_pages_name():
    from fairdm.contrib.formats.registry import formats
    from fairdm.contrib.formats.writers import jsonld

    assert (
        formats.get("datacite").media_type == "application/vnd.datacite.datacite+json"
    )
    assert formats.get("datacite-xml").extension == "xml"
    assert formats.get("datacite").writer is datacite.write_json
    assert formats.get("datacite-xml").writer is datacite.write_xml
    assert formats.get("jsonld").media_type == "application/ld+json"
    assert formats.get("jsonld").profile == "https://schema.org/"
    assert formats.get("jsonld").writer is jsonld.write
    assert jsonld.CONTEXT == "https://schema.org/"


@pytest.mark.django_db
def test_the_jsonld_of_each_kind(dataset):
    sample = SedimentSampleFactory(
        dataset=dataset, location=Point(8.4115, 49.0094, srid=4326)
    )
    client = APIClient()

    described = client.get(
        f"/api/v1/datasets/{dataset.uuid}/", {"format": "jsonld"}
    ).json()
    assert described["@type"] == "Dataset"
    assert described["@id"] == described["url"]
    assert "email" not in str(described)

    thing = client.get(
        f"/api/v1/samples/sediment-samples/{sample.uuid}/", {"format": "jsonld"}
    ).json()
    assert thing["@type"] == "Thing"
    assert thing["spatialCoverage"]["geo"] == {
        "@type": "GeoCoordinates",
        "latitude": 49.0094,
        "longitude": 8.4115,
    }
    assert thing["isPartOf"]["@id"] == described["@id"]

    project = client.get(
        f"/api/v1/projects/{dataset.project.uuid}/", {"format": "jsonld"}
    ).json()
    assert project["@type"] == "ResearchProject"
