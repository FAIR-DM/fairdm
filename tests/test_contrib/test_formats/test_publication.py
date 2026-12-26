"""What a dataset lacks for a publisher's metadata schema (FS-016 US-6)."""

import pytest
from django.contrib.auth.models import AnonymousUser
from django.contrib.sites.models import Site
from django.core.exceptions import ImproperlyConfigured
from django.test import RequestFactory
from django.urls import reverse
from partial_dates import PartialDate

from demo.factories import RockSampleFactory
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.formats.publication import (
    DATACITE_SCHEMA,
    PublisherSchema,
    Requirement,
    publisher_schemas,
    what_is_missing,
)
from fairdm.core.dataset.models import Dataset
from fairdm.core.dataset.plugins import Overview
from fairdm.core.vocabularies import CONTRIBUTOR_ROLES, DATE_TYPES, DESCRIPTION_TYPES
from fairdm.factories import (
    ContributionFactory,
    DatasetDateFactory,
    DatasetDescriptionFactory,
    DatasetFactory,
    PersonFactory,
    UserFactory,
)
from fairdm.utils.choices import Visibility

pytestmark = pytest.mark.django_db


def a_request():
    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    request.site = Site.objects.get_current()
    return request


def a_complete_dataset():
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    DatasetDescriptionFactory(
        related=dataset, type_id=f"{DESCRIPTION_TYPES}/abstract", value="Cores."
    )
    DatasetDescriptionFactory(
        related=dataset, type_id=f"{DESCRIPTION_TYPES}/methods", value="Drilled."
    )
    DatasetDateFactory(
        related=dataset,
        type_id=f"{DATE_TYPES}/collection-start",
        value=PartialDate.fromisoformat("2024-01-01"),
    )
    dataset.add_contributor(
        PersonFactory(is_active=True),
        with_roles=[
            f"{CONTRIBUTOR_ROLES}/creator",
            f"{CONTRIBUTOR_ROLES}/contact-person",
        ],
    )
    RockSampleFactory(dataset=dataset)
    return dataset


def elements(dataset, schema=DATACITE_SCHEMA):
    return [m.element for m in what_is_missing(dataset, schema, a_request())]


class TestWhatIsMissing:
    def test_a_dataset_that_lacks_nothing_reports_nothing(self):
        assert what_is_missing(a_complete_dataset(), "datacite", a_request()) == []

    def test_a_bare_dataset_reports_each_missing_element_against_itself(self):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)

        missing = what_is_missing(dataset, "datacite", a_request())

        assert {m.element for m in missing} == {
            "creators",
            "abstract",
            "methods",
            "contact",
            "collected",
        }
        assert all(m.dataset == dataset for m in missing)
        assert all(m.name for m in missing)

    @pytest.mark.parametrize(
        ("kept_out", "element"),
        [
            (f"{DESCRIPTION_TYPES}/abstract", "abstract"),
            (f"{DESCRIPTION_TYPES}/methods", "methods"),
        ],
    )
    def test_a_missing_description_is_the_only_thing_reported(self, kept_out, element):
        dataset = a_complete_dataset()
        dataset.descriptions.filter(type_id=kept_out).delete()

        assert elements(dataset) == [element]

    def test_a_dataset_with_no_licence_lacks_rights(self):
        dataset = a_complete_dataset()
        dataset.license = None
        dataset.save()

        assert elements(dataset) == ["rights"]

    def test_a_dataset_with_no_contact_lacks_a_contact(self):
        dataset = a_complete_dataset()
        dataset.contributors.all().delete()
        dataset.add_contributor(
            PersonFactory(is_active=True), with_roles=[f"{CONTRIBUTOR_ROLES}/creator"]
        )

        assert elements(dataset) == ["contact"]

    def test_a_dataset_with_no_collection_period_lacks_a_collected_date(self):
        dataset = a_complete_dataset()
        dataset.dates.all().delete()

        assert elements(dataset) == ["collected"]

    def test_a_schema_is_found_by_its_key(self):
        assert publisher_schemas.get("datacite") is DATACITE_SCHEMA

    def test_an_unknown_schema_is_refused_with_the_known_keys(self):
        with pytest.raises(ValueError, match="datacite"):
            what_is_missing(DatasetFactory(), "nobody", a_request())


class TestRegisteringASchema:
    def test_an_addon_can_register_its_own_schema(self):
        needs_url = PublisherSchema(
            key="needs-url",
            name="Needs a URL",
            format_key="datacite",
            requirements=(
                Requirement(
                    "url", "A landing page", lambda data: bool(data.get("url"))
                ),
                Requirement("doi", "A DOI", lambda data: False),
            ),
        )
        publisher_schemas.register(needs_url)
        try:
            missing = what_is_missing(DatasetFactory(), "needs-url", a_request())
        finally:
            del publisher_schemas.by_key["needs-url"]

        assert [m.element for m in missing] == ["doi"]

    def test_two_schemas_cannot_share_a_key(self):
        with pytest.raises(ImproperlyConfigured, match="datacite"):
            publisher_schemas.register(DATACITE_SCHEMA)

    def test_a_schema_must_read_a_json_format(self):
        schema = PublisherSchema(
            key="xml", name="XML", format_key="datacite-xml", requirements=()
        )

        with pytest.raises(ImproperlyConfigured, match="datacite-xml"):
            publisher_schemas.register(schema)


CHECKLIST_ITEMS = {
    "creators": "At least one creator is credited",
    "abstract": "An abstract describes the data",
    "methods": "The methods are described",
    "contact": "Someone is named as the contact",
    "rights": "A licence is chosen",
    "collected": "The collection period is recorded",
}


def checklist_gaps(dataset):
    """The required items the team's "Ready to publish?" checklist shows as missing."""
    manager = UserFactory()
    ContributionFactory(
        content_object=dataset, contributor=manager, level=ContributionLevel.EDIT
    )
    request = RequestFactory().get(
        reverse("dataset:overview", kwargs={"uuid": dataset.uuid})
    )
    request.user = manager
    request.site = Site.objects.get_current()
    view = Overview()
    view.setup(request, uuid=dataset.uuid)
    view.base_object = Dataset.all_objects.get(pk=dataset.pk)
    items = view.get_context_data()["readiness"]["items"]
    return {
        key
        for key, label in CHECKLIST_ITEMS.items()
        if any(i["label"] == label and not i["done"] for i in items)
    }


class TestAgreementWithTheReadyToPublishChecklist:
    """What an addon is told is missing is what the dataset's team is told."""

    @pytest.mark.parametrize("element", ["abstract", "methods", "collected", "rights"])
    def test_both_name_the_same_gap(self, element):
        dataset = a_complete_dataset()
        dataset.visibility = Visibility.PRIVATE
        dataset.published = False
        dataset.save()
        match element:
            case "abstract" | "methods":
                dataset.descriptions.filter(
                    type_id=f"{DESCRIPTION_TYPES}/{element}"
                ).delete()
            case "collected":
                dataset.dates.all().delete()
            case "rights":
                dataset.license = None
                dataset.save()

        assert checklist_gaps(dataset) == set(elements(dataset)) == {element}

    @pytest.mark.parametrize("role", ["creator", "contact-person"])
    def test_both_name_a_missing_credit(self, role):
        dataset = a_complete_dataset()
        dataset.visibility = Visibility.PRIVATE
        dataset.published = False
        dataset.save()
        dataset.contributors.all().delete()
        kept = "contact-person" if role == "creator" else "creator"
        dataset.add_contributor(
            PersonFactory(is_active=True), with_roles=[f"{CONTRIBUTOR_ROLES}/{kept}"]
        )
        gap = {"creator": "creators", "contact-person": "contact"}[role]

        assert checklist_gaps(dataset) == set(elements(dataset)) == {gap}
