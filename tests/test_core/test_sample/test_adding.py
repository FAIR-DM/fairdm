"""Tests for the pages that add a sample to a dataset from the portal.

Each page is requested through the test client against the demo portal's registered sample
types, so a registered type is what is tested.
"""

import pytest
from django.conf import settings
from django.contrib.messages import SUCCESS, get_messages
from django.shortcuts import resolve_url
from django.test import Client
from django.urls import reverse

from demo.models import RockSample
from fairdm.contributors.choices import ContributionLevel
from fairdm.core.sample.models import Sample
from fairdm.factories import DatasetFactory
from fairdm.registry import registry
from fairdm.utils.choices import Visibility

# What the demo rock sample's form needs for a valid sample.
ROCK = {"name": "Basalt", "rock_type": "basalt", "collection_date": "2024-05-01"}


def browser_as(person=None):
    """Return a test client signed in as a person, or a visitor's client."""
    client = Client()
    if person is not None:
        client.force_login(person)
    return client


def choose_url(dataset):
    """Return the address of the page that asks which type of sample to add."""
    return reverse("dataset:add-sample", kwargs={"uuid": dataset.uuid})


def add_url(dataset, slug="rocksample"):
    """Return the address of the page that adds a sample of one type."""
    return reverse(
        "dataset:add-sample-type", kwargs={"uuid": dataset.uuid, "type": slug}
    )


@pytest.fixture
def open_dataset(db):
    """Return a public dataset that is not published."""
    return DatasetFactory(visibility=Visibility.PUBLIC, published=False)


@pytest.fixture
def editor(person_at, open_dataset):
    """Return a person who may change the dataset."""
    return person_at(open_dataset, ContributionLevel.EDIT)


@pytest.mark.django_db
class TestAddSample:
    def test_a_valid_sample_is_saved_in_the_dataset_and_its_page_opens(
        self, editor, open_dataset
    ):
        client = browser_as(editor)

        response = client.post(add_url(open_dataset), ROCK)

        sample = RockSample.all_objects.get(name="Basalt")
        assert sample.dataset == open_dataset
        assert response.status_code == 302
        assert response.url == sample.get_absolute_url()
        assert [m.level for m in get_messages(response.wsgi_request)] == [SUCCESS]

    def test_the_form_offers_the_types_fields_and_no_choice_of_dataset(
        self, editor, open_dataset
    ):
        response = browser_as(editor).get(add_url(open_dataset))

        fields = response.context["form"].fields
        assert response.status_code == 200
        assert {"name", "rock_type"} <= set(fields)
        assert "dataset" not in fields

    def test_a_refused_value_saves_nothing_and_keeps_what_else_was_entered(
        self, editor, open_dataset
    ):
        response = browser_as(editor).post(
            add_url(open_dataset),
            {**ROCK, "rock_type": "", "mineral_content": "quartz"},
        )

        form = response.context["form"]
        assert response.status_code == 200
        assert form.has_error("rock_type", code="required")
        assert form["mineral_content"].value() == "quartz"
        assert not Sample.all_objects.filter(dataset=open_dataset).exists()

    def test_a_type_the_portal_does_not_register_is_not_found(
        self, editor, open_dataset
    ):
        assert (
            browser_as(editor).get(add_url(open_dataset, "nosuchtype")).status_code
            == 404
        )
        assert (
            browser_as(editor).get(add_url(open_dataset, "sample")).status_code == 404
        )


@pytest.mark.django_db
class TestWhoMayAdd:
    @pytest.mark.parametrize("page", [choose_url, add_url])
    def test_a_reader_is_refused_and_nothing_is_saved(
        self, person_at, open_dataset, page
    ):
        reader = person_at(open_dataset, ContributionLevel.VIEW)
        client = browser_as(reader)

        assert client.get(page(open_dataset)).status_code == 403
        response = client.post(add_url(open_dataset), ROCK)

        assert response.status_code == 403
        assert not Sample.all_objects.filter(dataset=open_dataset).exists()

    def test_a_visitor_is_sent_to_sign_in(self, open_dataset):
        response = browser_as().get(add_url(open_dataset))

        assert response.status_code == 302
        assert response.url.startswith(resolve_url(settings.LOGIN_URL))

    def test_a_person_who_may_not_see_the_dataset_gets_not_found(self, person_at):
        hidden = DatasetFactory(visibility=Visibility.PRIVATE)

        assert browser_as(person_at()).get(add_url(hidden)).status_code == 404

    def test_a_published_dataset_takes_no_new_sample_even_from_its_editor(
        self, person_at
    ):
        published = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        client = browser_as(person_at(published, ContributionLevel.EDIT))

        assert client.get(add_url(published)).status_code == 403
        response = client.post(add_url(published), ROCK)

        assert response.status_code == 403
        assert not Sample.all_objects.filter(dataset=published).exists()


@pytest.mark.django_db
class TestChooseSampleType:
    def test_more_than_one_registered_type_asks_which_to_add(
        self, editor, open_dataset
    ):
        response = browser_as(editor).get(choose_url(open_dataset))

        offered = {entry["url"] for entry in response.context["types"]}
        expected = {
            add_url(open_dataset, registry.get_for_model(model).get_slug())
            for model in registry.samples
        }
        assert response.status_code == 200
        assert len(expected) > 1
        assert offered == expected

    def test_a_single_registered_type_goes_straight_to_its_form(
        self, editor, open_dataset, monkeypatch
    ):
        monkeypatch.setattr(type(registry), "samples", [RockSample])

        response = browser_as(editor).get(choose_url(open_dataset))

        assert response.status_code == 302
        assert response.url == add_url(open_dataset)

    def test_no_registered_type_is_not_found(self, editor, open_dataset, monkeypatch):
        monkeypatch.setattr(type(registry), "samples", [])

        assert browser_as(editor).get(choose_url(open_dataset)).status_code == 404


@pytest.mark.django_db
class TestAddSampleOffer:
    @pytest.mark.parametrize(
        "page",
        [
            lambda dataset: dataset.get_absolute_url(),
            lambda dataset: reverse("dataset:samples", kwargs={"uuid": dataset.uuid}),
        ],
        ids=["dataset page", "samples tab"],
    )
    def test_only_someone_who_may_change_the_dataset_is_offered_it(
        self, person_at, open_dataset, editor, page
    ):
        reader = person_at(open_dataset, ContributionLevel.VIEW)
        link = choose_url(open_dataset)

        def offered(person):
            html = browser_as(person).get(page(open_dataset)).content.decode()
            return f'href="{link}"' in html

        assert offered(editor)
        assert not offered(reader)
        assert not offered(None)

    def test_a_published_dataset_is_not_offered_it(self, person_at):
        published = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        editor = person_at(published, ContributionLevel.EDIT)

        html = browser_as(editor).get(published.get_absolute_url()).content.decode()

        assert f'href="{choose_url(published)}"' not in html
