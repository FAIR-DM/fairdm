"""The locations guide's claims about places, lookups and files hold."""

import pytest
from django.contrib.gis.geos import Point, Polygon
from django.contrib.gis.measure import D
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import IntegrityError, transaction
from loans.models import Loan
from sediments.factories import GrainSizeMeasurementFactory, SedimentSampleFactory
from sediments.models import SedimentSample

from fairdm.contrib.import_export.definitions import get_definition
from fairdm.contrib.import_export.exports import TableExport
from fairdm.contrib.import_export.matching import HeadingMatcher
from fairdm.contrib.import_export.models import ImportJob
from fairdm.contrib.import_export.reader import FileReader
from fairdm.contrib.import_export.runner import ImportRun
from fairdm.contributors.models import Organization
from fairdm.core.measurement.models import Measurement
from fairdm.core.sample.models import Sample
from fairdm.factories import (
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.location.coverage import spatial_coverage
from fairdm.location.forms import LocationField
from fairdm.utils.choices import Visibility

KARLSRUHE = Point(8.4037, 49.0069, srid=4326)


@pytest.fixture
def dataset():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)


def unpublished(dataset):
    """Hold the data back: a dataset takes files only before it is published."""
    type(dataset).all_objects.filter(pk=dataset.pk).update(published=False)
    dataset.published = False
    return dataset


@pytest.fixture
def cores(dataset):
    """Three cores: one at Karlsruhe, one at Zurich and one with no place."""
    return {
        "karlsruhe": SedimentSampleFactory(
            dataset=dataset,
            core_number="C-14",
            location=Point(8.4115, 49.0094, srid=4326),
            location_elevation=112.5,
            location_uncertainty=25,
        ),
        "zurich": SedimentSampleFactory(
            dataset=dataset,
            core_number="C-15",
            location=Point(8.5417, 47.3769, srid=4326),
        ),
        "nowhere": SedimentSampleFactory(dataset=dataset, core_number="C-16"),
    }


def names(queryset):
    return {sample.core_number for sample in queryset}


@pytest.mark.django_db
def test_a_record_holds_its_place_as_a_point_an_elevation_and_an_uncertainty(cores):
    sample = Sample.all_objects.get(pk=cores["karlsruhe"].pk)

    assert sample.location.srid == 4326
    assert sample.location.x == 8.4115
    assert sample.location.y == 49.0094
    assert sample.location_elevation == 112.5
    assert sample.location_uncertainty == 25
    assert cores["nowhere"].location is None


@pytest.mark.django_db
def test_the_database_refuses_an_elevation_without_a_point_and_a_negative_uncertainty(
    dataset,
):
    with pytest.raises(IntegrityError), transaction.atomic():
        SedimentSampleFactory(dataset=dataset, location=None, location_elevation=3)
    with pytest.raises(IntegrityError), transaction.atomic():
        SedimentSampleFactory(
            dataset=dataset, location=KARLSRUHE, location_uncertainty=-1
        )


@pytest.mark.django_db
def test_samples_inside_an_area(cores):
    assert names(Sample.all_objects.inside((8.0, 47.0, 9.0, 48.0))) == {"C-15"}
    assert names(Sample.all_objects.inside((8.0, 48.0, 9.0, 50.0))) == {"C-14"}
    triangle = Polygon(((0, 40), (20, 40), (10, 60), (0, 40)), srid=4326)
    assert names(Sample.all_objects.inside(triangle)) == {"C-14", "C-15"}


@pytest.mark.django_db
def test_samples_within_a_distance_of_a_point(cores):
    assert names(Sample.all_objects.within_distance(KARLSRUHE, D(km=5))) == {"C-14"}
    assert names(Sample.all_objects.within_distance(KARLSRUHE, 5_000)) == {"C-14"}
    assert names(Sample.all_objects.within_distance(KARLSRUHE, D(km=200))) == {
        "C-14",
        "C-15",
    }


@pytest.mark.django_db
def test_samples_nearest_a_point_come_with_a_distance_and_unplaced_ones_last(cores):
    found = list(Sample.all_objects.nearest(KARLSRUHE))

    assert [sample.core_number for sample in found] == ["C-14", "C-15", "C-16"]
    assert round(found[0].distance.m) == 635
    assert found[1].distance.km > 100
    assert found[2].distance is None


@pytest.mark.django_db
def test_a_lookup_combines_with_visibility_and_with_other_filters(cores, dataset):
    hidden_project = ProjectFactory(visibility=Visibility.PRIVATE)
    hidden = SedimentSampleFactory(
        dataset=DatasetFactory(project=hidden_project, visibility=Visibility.PRIVATE),
        core_number="C-99",
        location=Point(8.40, 49.00, srid=4326),
    )
    box = (8.0, 48.0, 9.0, 50.0)

    assert names(Sample.all_objects.visible_to(None).inside(box)) == {"C-14"}
    assert names(Sample.all_objects.inside(box).visible_to(None)) == {"C-14"}
    assert names(Sample.all_objects.inside(box)) == {"C-14", "C-99"}
    assert hidden.pk in Sample.all_objects.inside(box).values_list("pk", flat=True)


@pytest.mark.django_db
def test_loans_of_the_samples_near_a_site(cores):
    near = Loan.objects.create(
        sample=cores["karlsruhe"], borrower=PersonFactory(), purpose="Pollen"
    )
    Loan.objects.create(
        sample=cores["zurich"], borrower=PersonFactory(), purpose="Isotopes"
    )
    nearby = Sample.all_objects.visible_to(None).within_distance(KARLSRUHE, D(km=5))

    assert list(Loan.objects.filter(sample__in=nearby.values("pk"))) == [near]


@pytest.mark.django_db
def test_a_measurement_borrows_its_samples_place_only_for_someone_who_may_open_it(
    cores, dataset
):
    open_measurement = GrainSizeMeasurementFactory(
        sample=cores["karlsruhe"], dataset=dataset
    )
    private = SedimentSampleFactory(
        dataset=DatasetFactory(
            project=ProjectFactory(visibility=Visibility.PRIVATE),
            visibility=Visibility.PRIVATE,
        ),
        location=Point(8.40, 49.00, srid=4326),
    )
    secret = GrainSizeMeasurementFactory(sample=private, dataset=private.dataset)
    own = GrainSizeMeasurementFactory(
        sample=cores["zurich"],
        dataset=dataset,
        location=Point(7.0, 46.0, srid=4326),
    )

    found = open_measurement.effective_location_for(None)
    assert found.source == "sample"
    assert (found.point.x, found.point.y) == (8.4115, 49.0094)
    assert found.elevation == 112.5
    assert secret.effective_location_for(None) is None
    assert own.effective_location_for(None).source == "own"

    box = (8.0, 48.0, 9.0, 50.0)
    assert [m.pk for m in Measurement.all_objects.inside(box, user=None)] == [
        open_measurement.pk
    ]
    annotated = Measurement.all_objects.with_effective_location(None).get(
        pk=open_measurement.pk
    )
    assert annotated.effective_location.y == 49.0094
    assert (
        Measurement.all_objects.with_effective_location(None)
        .get(pk=secret.pk)
        .effective_location
        is None
    )


@pytest.mark.django_db
def test_a_dataset_has_the_smallest_box_that_holds_its_places(cores, dataset):
    box = dataset.spatial_coverage(None)

    assert (box.west, box.south, box.east, box.north) == (
        8.4115,
        47.3769,
        8.5417,
        49.0094,
    )
    assert spatial_coverage((SedimentSample.all_objects.none(), "location")) is None


def test_the_location_input_reads_decimal_degrees():
    location = LocationField().clean(["49.0094", "8.4115", "112", "5"])

    assert location.point.srid == 4326
    assert (location.point.y, location.point.x) == (49.0094, 8.4115)
    assert (location.elevation, location.uncertainty) == (112.0, 5.0)
    assert LocationField().clean(["", "", "", ""]) is None


@pytest.mark.parametrize(
    ("inputs", "code"),
    [
        (["49.0", "", "", ""], "incomplete"),
        (["", "", "12", ""], "no_point"),
    ],
)
def test_the_location_input_refuses_what_cannot_be_a_place(inputs, code):
    with pytest.raises(ValidationError) as refused:
        LocationField().clean(inputs)

    assert refused.value.code == code


@pytest.mark.django_db
def test_an_organization_has_a_point_and_is_found_like_a_sample():
    base = OrganizationFactory(name="Karlsruhe Institute")
    base.location = Point(8.4115, 49.0094, srid=4326)
    base.save()

    assert (base.lon, base.lat) == (8.4115, 49.0094)
    assert Organization.objects.inside((8.0, 48.0, 9.0, 50.0)).filter(pk=base.pk)
    assert OrganizationFactory().lat is None


def run_import(dataset, raw):
    schema = get_definition("sedimentsample").table_schema()
    headings, rows = FileReader.parse(raw, "csv")[:2]
    job = ImportJob(
        dataset=dataset,
        definition_name="sedimentsample",
        filename="places.csv",
        file_format="csv",
        file_size=len(raw),
        mode="both",
        empty_cells="keep",
        headers=headings,
        column_map=HeadingMatcher(schema).match_columns(headings),
        row_count=len(rows),
        status=ImportJob.Status.CHECKING,
    )
    job.file.save("places.csv", ContentFile(raw), save=False)
    job.save()
    run = ImportRun(job)
    run.check()
    job.refresh_from_db()
    return job, run


@pytest.mark.django_db
def test_a_file_places_samples_in_four_columns_and_an_export_writes_them_back(
    dataset, settings, tmp_path
):
    unpublished(dataset)
    settings.MEDIA_ROOT = str(tmp_path)
    raw = (
        b"Name,Core number,Latitude,Longitude,Location elevation,Location uncertainty\n"
        b"Core 14,C-14,49.0094,8.4115,112.5,25\n"
        b"Core 15,C-15,,,,\n"
    )

    job, run = run_import(dataset, raw)
    job.status = ImportJob.Status.IMPORTING
    job.save()
    run.perform(PersonFactory())

    placed = SedimentSample.all_objects.get(core_number="C-14")
    assert (placed.location.x, placed.location.y) == (8.4115, 49.0094)
    assert (placed.location_elevation, placed.location_uncertainty) == (112.5, 25)
    assert SedimentSample.all_objects.get(core_number="C-15").location is None

    schema = get_definition("sedimentsample").table_schema()
    assert schema.headings[-4:] == [
        "latitude",
        "longitude",
        "location_elevation",
        "location_uncertainty",
    ]
    response = TableExport(schema).response(
        SedimentSample.all_objects.filter(dataset=dataset), "csv", "cores"
    )
    lines = response.content.decode("utf-8-sig").splitlines()
    assert lines[0].endswith(
        "latitude,longitude,location_elevation,location_uncertainty"
    )
    assert lines[1].endswith(",49.0094,8.4115,112.5,25")
    assert lines[2].endswith(",,,,")


@pytest.mark.django_db
def test_a_row_with_one_coordinate_is_a_problem_and_nothing_is_imported(
    dataset, settings, tmp_path
):
    unpublished(dataset)
    settings.MEDIA_ROOT = str(tmp_path)
    raw = b"Name,Core number,Latitude\nCore 14,C-14,49.0094\n"

    job = run_import(dataset, raw)[0]

    row = job.rows.get()
    assert job.status == "problems"
    assert row.outcome == "problem"
    assert row.problems == [
        {"column": "location", "message": "Enter both coordinates, or neither."}
    ]


@pytest.mark.django_db
def test_the_api_returns_a_geojson_point_and_ignores_a_place_sent_to_it(cores):
    from rest_framework.test import APIClient

    from fairdm.contributors.choices import ContributionLevel
    from fairdm.contributors.services.crediting import Crediting

    sample = cores["karlsruhe"]
    editor = PersonFactory()
    crediting = Crediting(sample)
    crediting.update(crediting.add(editor), roles=[], level=ContributionLevel.EDIT)
    client = APIClient()
    client.force_authenticate(editor)
    address = f"/api/v1/samples/sediment-samples/{sample.uuid}/"

    read = client.get(address).json()
    client.patch(
        address,
        {
            "location": {"type": "Point", "coordinates": [1, 2]},
            "location_uncertainty": 1,
        },
        format="json",
    )

    assert read["location"] == {
        "type": "Point",
        "coordinates": [8.4115, 49.0094, 112.5],
    }
    assert read["location_uncertainty"] == 25.0
    assert client.get(address).json()["location"] == read["location"]
    unplaced = (
        APIClient()
        .get(f"/api/v1/samples/sediment-samples/{cores['nowhere'].uuid}/")
        .json()
    )
    assert unplaced["location"] is None
    assert unplaced["location_uncertainty"] is None


@pytest.mark.django_db
def test_a_box_across_the_180th_meridian_has_its_west_beyond_its_east(dataset):
    SedimentSampleFactory(dataset=dataset, location=Point(176, -17, srid=4326))
    SedimentSampleFactory(dataset=dataset, location=Point(-176, -18, srid=4326))

    box = dataset.spatial_coverage(None)

    assert (box.west, box.south, box.east, box.north) == (176, -18, -176, -17)


def test_the_sample_forms_carry_the_location_input():
    from fairdm.core.measurement.forms import MeasurementFormMixin
    from fairdm.core.sample.forms import SampleFormMixin
    from fairdm.location.forms import LocationFormMixin

    assert issubclass(SampleFormMixin, LocationFormMixin)
    assert issubclass(MeasurementFormMixin, LocationFormMixin)


def test_the_input_names_what_is_missing():
    with pytest.raises(ValidationError) as refused:
        LocationField().clean(["49.0", "", "", ""])

    assert refused.value.messages == ["Enter both coordinates, or neither."]


@pytest.mark.django_db
def test_a_sample_is_created_with_a_point_an_elevation_and_an_uncertainty(dataset):
    SedimentSample.all_objects.create(
        name="Core 14",
        core_number="C-14",
        dataset=dataset,
        location=Point(8.4115, 49.0094, srid=4326),
        location_elevation=112.5,
        location_uncertainty=25,
    )

    assert Sample.all_objects.inside((8.4115, 49.0094, 9.0, 50.0)).count() == 1


@pytest.mark.django_db
def test_a_datasets_datacite_record_carries_its_box(cores, dataset):
    from rest_framework.test import APIClient

    record = (
        APIClient()
        .get(f"/api/v1/datasets/{dataset.uuid}/", {"format": "datacite"})
        .json()
    )

    assert record["geoLocations"] == [
        {
            "geoLocationBox": {
                "westBoundLongitude": 8.4115,
                "eastBoundLongitude": 8.5417,
                "southBoundLatitude": 47.3769,
                "northBoundLatitude": 49.0094,
            }
        }
    ]
