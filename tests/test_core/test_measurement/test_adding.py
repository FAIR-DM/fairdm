"""Tests for the pages that add a measurement from a dataset or a sample.

Each page is requested through the test client against the demo portal's registered
measurement types, so a registered type is what is tested.
"""

import pytest
from django.conf import settings
from django.contrib.messages import SUCCESS, get_messages
from django.shortcuts import resolve_url
from django.test import Client
from django.urls import reverse

from demo.factories import RockSampleFactory
from demo.models import XRFMeasurement
from fairdm.contributors.choices import ContributionLevel
from fairdm.core.dataset.models import Dataset
from fairdm.core.measurement.models import Measurement
from fairdm.factories import DatasetFactory
from fairdm.registry import registry
from fairdm.utils.choices import Visibility

# What the demo XRF form needs for a valid measurement.
XRF = {"name": "Si reading", "element": "Si", "concentration_ppm": "12.50"}


def browser_as(person=None):
    """Return a test client signed in as a person, or a visitor's client."""
    client = Client()
    if person is not None:
        client.force_login(person)
    return client


def namespace(record):
    """Return the address namespace of a dataset or of a sample of any type."""
    return "dataset" if isinstance(record, Dataset) else "sample"


def choose_url(record):
    """Return the address of the page that asks which type of measurement to add."""
    return reverse(f"{namespace(record)}:add-measurement", kwargs={"uuid": record.uuid})


def add_url(record, slug="xrfmeasurement"):
    """Return the address of the page that adds a measurement of one type."""
    return reverse(
        f"{namespace(record)}:add-measurement-type",
        kwargs={"uuid": record.uuid, "type": slug},
    )


@pytest.fixture
def open_dataset(db):
    """Return a public dataset that is not published."""
    return DatasetFactory(visibility=Visibility.PUBLIC, published=False)


@pytest.fixture
def sample(open_dataset):
    """Return a sample in the open dataset."""
    return RockSampleFactory(dataset=open_dataset)


@pytest.fixture
def editor(person_at, open_dataset):
    """Return a person who may change the dataset."""
    return person_at(open_dataset, ContributionLevel.EDIT)


@pytest.mark.django_db
class TestAddFromADataset:
    def test_a_valid_measurement_is_saved_in_the_dataset_and_its_page_opens(
        self, editor, open_dataset, sample
    ):
        response = browser_as(editor).post(
            add_url(open_dataset), {**XRF, "sample": sample.pk}
        )

        measurement = XRFMeasurement.all_objects.get()
        assert measurement.dataset == open_dataset
        assert measurement.sample == sample
        assert response.status_code == 302
        assert response.url == measurement.get_absolute_url()
        assert [m.level for m in get_messages(response.wsgi_request)] == [SUCCESS]

    def test_the_dataset_is_fixed_and_a_posted_one_is_ignored(
        self, editor, open_dataset, sample
    ):
        other = DatasetFactory(visibility=Visibility.PUBLIC, published=False)
        client = browser_as(editor)

        form = client.get(add_url(open_dataset)).context["form"]
        client.post(
            add_url(open_dataset),
            {**XRF, "sample": sample.pk, "dataset": other.pk},
        )

        assert form.fields["dataset"].disabled
        assert form["dataset"].value() == open_dataset.pk
        assert XRFMeasurement.all_objects.get().dataset == open_dataset

    def test_a_sample_from_another_dataset_that_the_person_may_see_is_accepted(
        self, editor, open_dataset
    ):
        elsewhere = RockSampleFactory(
            dataset=DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        )

        browser_as(editor).post(add_url(open_dataset), {**XRF, "sample": elsewhere.pk})

        measurement = XRFMeasurement.all_objects.get()
        assert measurement.sample == elsewhere
        assert measurement.dataset == open_dataset

    def test_a_refused_value_saves_nothing_and_the_field_says_why(
        self, editor, open_dataset, sample
    ):
        response = browser_as(editor).post(
            add_url(open_dataset),
            {**XRF, "concentration_ppm": "lots", "sample": sample.pk},
        )

        form = response.context["form"]
        assert response.status_code == 200
        assert form.errors["concentration_ppm"]
        assert form["element"].value() == "Si"
        assert not Measurement.all_objects.exists()

    def test_a_type_the_portal_does_not_register_is_not_found(
        self, editor, open_dataset
    ):
        for slug in ("nosuchtype", "measurement"):
            response = browser_as(editor).get(add_url(open_dataset, slug))
            assert response.status_code == 404


@pytest.mark.django_db
class TestAddFromASample:
    def test_the_sample_and_its_dataset_are_chosen(self, editor, sample):
        response = browser_as(editor).get(add_url(sample))

        form = response.context["form"]
        assert response.status_code == 200
        assert form["sample"].value() == sample.pk
        assert form["dataset"].value() == sample.dataset_id

    def test_a_valid_measurement_is_saved_in_the_chosen_dataset(
        self, editor, open_dataset, sample
    ):
        response = browser_as(editor).post(
            add_url(sample),
            {**XRF, "sample": sample.pk, "dataset": open_dataset.pk},
        )

        measurement = XRFMeasurement.all_objects.get()
        assert (measurement.sample, measurement.dataset) == (sample, open_dataset)
        assert response.url == measurement.get_absolute_url()

    def test_the_sample_datasets_is_left_unchosen_when_the_person_may_not_add_to_it(
        self, person_at
    ):
        released = RockSampleFactory(
            dataset=DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        )
        mine = DatasetFactory(visibility=Visibility.PUBLIC, published=False)
        person = person_at(mine, ContributionLevel.EDIT)

        form = browser_as(person).get(add_url(released)).context["form"]

        assert form["sample"].value() == released.pk
        assert form["dataset"].value() is None

    def test_a_dataset_the_person_may_not_add_to_is_refused(self, editor, sample):
        published = DatasetFactory(visibility=Visibility.PUBLIC, published=True)

        response = browser_as(editor).post(
            add_url(sample),
            {**XRF, "sample": sample.pk, "dataset": published.pk},
        )

        assert response.status_code == 200
        assert response.context["form"].errors["dataset"]
        assert not Measurement.all_objects.exists()

    def test_a_person_who_may_add_to_no_dataset_is_refused(self, person_at, sample):
        reader = person_at(sample.dataset, ContributionLevel.VIEW)
        client = browser_as(reader)

        assert client.get(add_url(sample)).status_code == 403
        response = client.post(add_url(sample), {**XRF, "sample": sample.pk})

        assert response.status_code == 403
        assert not Measurement.all_objects.exists()

    def test_a_visitor_is_sent_to_sign_in(self, db):
        released = RockSampleFactory(
            dataset=DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        )

        response = browser_as().get(add_url(released))

        assert response.status_code == 302
        assert response.url.startswith(resolve_url(settings.LOGIN_URL))

    def test_a_person_who_may_not_see_the_sample_gets_not_found(self, person_at):
        hidden = RockSampleFactory(
            dataset=DatasetFactory(visibility=Visibility.PRIVATE)
        )
        mine = DatasetFactory(visibility=Visibility.PUBLIC, published=False)

        person = person_at(mine, ContributionLevel.EDIT)

        assert browser_as(person).get(add_url(hidden)).status_code == 404


@pytest.mark.django_db
class TestWhoMayAddToADataset:
    @pytest.mark.parametrize("page", [choose_url, add_url])
    def test_a_reader_is_refused_and_nothing_is_saved(
        self, person_at, open_dataset, sample, page
    ):
        reader = person_at(open_dataset, ContributionLevel.VIEW)
        client = browser_as(reader)

        assert client.get(page(open_dataset)).status_code == 403
        response = client.post(add_url(open_dataset), {**XRF, "sample": sample.pk})

        assert response.status_code == 403
        assert not Measurement.all_objects.exists()

    def test_a_visitor_is_sent_to_sign_in(self, open_dataset):
        response = browser_as().get(add_url(open_dataset))

        assert response.status_code == 302
        assert response.url.startswith(resolve_url(settings.LOGIN_URL))

    def test_a_person_who_may_not_see_the_dataset_gets_not_found(self, person_at):
        hidden = DatasetFactory(visibility=Visibility.PRIVATE)

        assert browser_as(person_at()).get(add_url(hidden)).status_code == 404

    def test_a_published_dataset_takes_no_new_measurement_even_from_its_editor(
        self, person_at
    ):
        published = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        sample = RockSampleFactory(dataset=published)
        client = browser_as(person_at(published, ContributionLevel.EDIT))

        assert client.get(add_url(published)).status_code == 403
        response = client.post(add_url(published), {**XRF, "sample": sample.pk})

        assert response.status_code == 403
        assert not Measurement.all_objects.exists()


@pytest.mark.django_db
class TestChooseMeasurementType:
    @pytest.mark.parametrize("start", ["dataset", "sample"])
    def test_more_than_one_registered_type_asks_which_to_add(
        self, editor, open_dataset, sample, start
    ):
        record = open_dataset if start == "dataset" else sample

        response = browser_as(editor).get(choose_url(record))

        offered = {entry["url"] for entry in response.context["types"]}
        expected = {
            add_url(record, registry.get_for_model(model).get_slug())
            for model in registry.measurements
        }
        assert response.status_code == 200
        assert len(expected) > 1
        assert offered == expected

    def test_a_single_registered_type_goes_straight_to_its_form(
        self, editor, open_dataset, monkeypatch
    ):
        monkeypatch.setattr(type(registry), "measurements", [XRFMeasurement])

        response = browser_as(editor).get(choose_url(open_dataset))

        assert response.status_code == 302
        assert response.url == add_url(open_dataset)

    def test_no_registered_type_is_not_found(self, editor, open_dataset, monkeypatch):
        monkeypatch.setattr(type(registry), "measurements", [])

        assert browser_as(editor).get(choose_url(open_dataset)).status_code == 404


@pytest.mark.django_db
class TestAddMeasurementOffer:
    @pytest.mark.parametrize(
        "page",
        [
            lambda dataset, sample: reverse(
                "dataset:measurements", kwargs={"uuid": dataset.uuid}
            ),
            lambda dataset, sample: sample.get_absolute_url(),
        ],
        ids=["measurements tab", "sample page"],
    )
    def test_only_someone_who_may_add_is_offered_it(
        self, person_at, open_dataset, sample, editor, page
    ):
        reader = person_at(open_dataset, ContributionLevel.VIEW)
        links = (choose_url(open_dataset), choose_url(sample))

        def offered(person):
            html = browser_as(person).get(page(open_dataset, sample)).content.decode()
            return any(f'href="{link}"' in html for link in links)

        assert offered(editor)
        assert not offered(reader)
        assert not offered(None)

    def test_a_published_dataset_is_not_offered_it(self, person_at):
        published = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        editor = person_at(published, ContributionLevel.EDIT)
        url = reverse("dataset:measurements", kwargs={"uuid": published.uuid})

        html = browser_as(editor).get(url).content.decode()

        assert f'href="{choose_url(published)}"' not in html

    def test_no_registered_type_offers_nothing(self, editor, open_dataset, monkeypatch):
        monkeypatch.setattr(type(registry), "measurements", [])
        url = reverse("dataset:measurements", kwargs={"uuid": open_dataset.uuid})

        html = browser_as(editor).get(url).content.decode()

        assert f'href="{choose_url(open_dataset)}"' not in html
