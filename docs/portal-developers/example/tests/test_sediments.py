import pytest
from sediments.factories import GrainSizeMeasurementFactory, SedimentSampleFactory

from fairdm.factories import DatasetFactory, ProjectFactory
from fairdm.utils.choices import Visibility


@pytest.mark.django_db
def test_a_measurement_is_made_on_a_sample_of_its_own_dataset():
    measurement = GrainSizeMeasurementFactory()

    assert measurement.sample.dataset == measurement.dataset


@pytest.mark.django_db
def test_an_undated_sample_has_no_collection_date():
    assert SedimentSampleFactory(undated=True).collected_on is None


@pytest.mark.django_db
def test_the_api_lists_the_samples_of_a_published_dataset(client):
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    SedimentSampleFactory(dataset=dataset, core_number="C-14")
    SedimentSampleFactory(core_number="C-15")  # in a private dataset

    response = client.get("/api/v1/samples/sediment-samples/")

    assert [row["core_number"] for row in response.json()["results"]] == ["C-14"]
