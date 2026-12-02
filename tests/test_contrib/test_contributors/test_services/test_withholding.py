"""Tests for withholding a person's name and personal details."""

import json
from types import SimpleNamespace

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from fairdm.contrib.contributors.exceptions import ClaimingError
from fairdm.contrib.contributors.models import (
    Contribution,
    ContributorIdentifier,
    Person,
    WithheldProfile,
)
from fairdm.contrib.contributors.services.claiming import join_profile
from fairdm.contrib.contributors.services.matching import find_duplicate_candidates
from fairdm.contrib.contributors.services.merge import merge_persons
from fairdm.contrib.contributors.services.withholding import (
    WITHHELD_NAME,
    Withholding,
    WithholdingRefused,
)
from fairdm.contrib.contributors.tasks import (
    detect_duplicate_contributors,
    sync_contributor_identifier,
)
from fairdm.contrib.contributors.utils.transforms import (
    contributor_to_csljson,
    contributor_to_datacite,
)
from fairdm.core.vocabularies import CONTRIBUTOR_ROLES, IDENTIFIER_TYPES
from fairdm.factories import DatasetFactory, PersonFactory
from fairdm.utils.choices import Visibility

PLACEHOLDER = str(WITHHELD_NAME)
ORCID_VALUE = "0000-0001-2345-6789"
FIRST_NAME = "Zelda"
LAST_NAME = "Quillfeather"
SECRETS = (
    FIRST_NAME,
    LAST_NAME,
    "Ngata",
    "Quillhaven",
    "quillfeather.example.org",
    ORCID_VALUE,
)
"""Each value a withheld profile must never give out, whichever reader asks."""

CITATION_FORMATS = ("text", "bibtex", "ris")


@pytest.fixture
def decider(db):
    """The community manager who withholds."""
    return PersonFactory(is_active=True, is_claimed=True)


@pytest.fixture
def subject(db):
    """An unclaimed profile with a name, other names, biography, links and an iD."""
    person = PersonFactory(
        first_name=FIRST_NAME,
        last_name=LAST_NAME,
        name=f"{FIRST_NAME} {LAST_NAME}",
        alternative_names=["Z. Quillfeather-Ngata"],
        profile="Studies rift basalts around Quillhaven.",
        links=["https://quillfeather.example.org/me"],
        synced_data={"person": {"name": {"family-name": {"value": LAST_NAME}}}},
        is_claimed=False,
    )
    person.image.name = "contributors/quillfeather.webp"
    person.save()
    ContributorIdentifier.objects.create(
        related=person, type_id=f"{IDENTIFIER_TYPES}/orcid", value=ORCID_VALUE
    )
    return person


@pytest.fixture
def credited(subject):
    """A public dataset that lists the profile in its citation."""
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    dataset.add_contributor(subject, with_roles=[f"{CONTRIBUTOR_ROLES}/creator"])
    return dataset


@pytest.mark.django_db
class TestWithhold:
    def test_the_person_shows_the_placeholder_and_keeps_nothing_else(
        self, subject, decider
    ):
        Withholding(subject).withhold(by=decider)

        subject.refresh_from_db()
        assert subject.name == PLACEHOLDER
        assert subject.first_name == ""
        assert subject.last_name == ""
        assert not subject.alternative_names
        assert not subject.profile
        assert not subject.links
        assert not subject.image
        assert not subject.synced_data
        assert not ContributorIdentifier.objects.filter(related=subject).exists()

    def test_the_details_are_kept_with_who_decided(self, subject, decider):
        Withholding(subject).withhold(by=decider)

        kept = WithheldProfile.objects.get(person=subject)
        assert kept.withheld_by == decider
        assert kept.details["name"] == f"{FIRST_NAME} {LAST_NAME}"
        assert kept.details["first_name"] == FIRST_NAME
        assert kept.details["last_name"] == LAST_NAME
        assert kept.details["alternative_names"] == ["Z. Quillfeather-Ngata"]
        assert kept.details["profile"] == "Studies rift basalts around Quillhaven."
        assert kept.details["links"] == ["https://quillfeather.example.org/me"]
        assert kept.details["image"] == "contributors/quillfeather.webp"
        assert kept.details["synced_data"]
        assert [i["value"] for i in kept.details["identifiers"]] == [ORCID_VALUE]

    def test_the_credits_are_kept(self, subject, credited, decider):
        before = list(Contribution.objects.filter(contributor=subject))

        Withholding(subject).withhold(by=decider)

        assert list(Contribution.objects.filter(contributor=subject)) == before

    @pytest.mark.parametrize("state", ["claimed", "signed-in"])
    def test_a_profile_somebody_can_sign_in_to_is_refused_and_unchanged(
        self, subject, decider, state
    ):
        from django.utils import timezone

        if state == "claimed":
            subject.is_claimed = True
        else:
            subject.last_login = timezone.now()
        subject.save()

        with pytest.raises(WithholdingRefused):
            Withholding(subject).withhold(by=decider)

        subject.refresh_from_db()
        assert subject.name == f"{FIRST_NAME} {LAST_NAME}"
        assert not WithheldProfile.objects.filter(person=subject).exists()
        assert ContributorIdentifier.objects.filter(related=subject).exists()

    def test_a_withheld_profile_is_refused_and_its_details_are_not_overwritten(
        self, subject, decider
    ):
        Withholding(subject).withhold(by=decider)

        with pytest.raises(WithholdingRefused):
            Withholding(subject).withhold(by=decider)

        kept = WithheldProfile.objects.get(person=subject)
        assert kept.details["name"] == f"{FIRST_NAME} {LAST_NAME}"


@pytest.mark.django_db
class TestRestore:
    def test_the_details_come_back_and_the_record_is_gone(self, subject, decider):
        Withholding(subject).withhold(by=decider)

        Withholding(subject).restore()

        subject.refresh_from_db()
        assert subject.name == f"{FIRST_NAME} {LAST_NAME}"
        assert subject.first_name == FIRST_NAME
        assert subject.last_name == LAST_NAME
        assert subject.alternative_names == ["Z. Quillfeather-Ngata"]
        assert subject.profile == "Studies rift basalts around Quillhaven."
        assert subject.links == ["https://quillfeather.example.org/me"]
        assert subject.image.name == "contributors/quillfeather.webp"
        assert subject.synced_data
        assert list(
            ContributorIdentifier.objects.filter(related=subject).values_list(
                "value", flat=True
            )
        ) == [ORCID_VALUE]
        assert not WithheldProfile.objects.filter(person=subject).exists()

    def test_restoring_is_refused_when_another_profile_holds_an_identifier(
        self, subject, decider
    ):
        Withholding(subject).withhold(by=decider)
        other = PersonFactory()
        ContributorIdentifier.objects.create(
            related=other, type_id=f"{IDENTIFIER_TYPES}/orcid", value=ORCID_VALUE
        )

        with pytest.raises(WithholdingRefused):
            Withholding(subject).restore()

        subject.refresh_from_db()
        assert subject.name == PLACEHOLDER
        assert WithheldProfile.objects.filter(person=subject).exists()
        assert ContributorIdentifier.objects.get(value=ORCID_VALUE).related_id == (
            other.pk
        )

    def test_restoring_a_profile_that_is_not_withheld_is_refused(self, subject):
        with pytest.raises(WithholdingRefused):
            Withholding(subject).restore()


@pytest.mark.django_db
class TestWithheldProfileIsNotJoinedOrMerged:
    def test_joining_is_refused_and_the_details_are_kept(self, subject, decider):
        Withholding(subject).withhold(by=decider)
        account = PersonFactory(is_claimed=True)

        with pytest.raises(ClaimingError):
            join_profile(account, subject, method="admin-merge")

        account.refresh_from_db()
        assert Person.objects.filter(pk=subject.pk).exists()
        assert WithheldProfile.objects.filter(person=subject).exists()
        assert PLACEHOLDER not in (account.alternative_names or [])

    def test_merging_it_away_is_refused_and_the_details_are_kept(
        self, subject, decider
    ):
        Withholding(subject).withhold(by=decider)
        keep = PersonFactory()

        with pytest.raises(ClaimingError):
            merge_persons(keep, subject)

        assert Person.objects.filter(pk=subject.pk).exists()
        assert WithheldProfile.objects.filter(person=subject).exists()

    def test_merging_into_it_is_refused(self, subject, decider):
        Withholding(subject).withhold(by=decider)
        discard = PersonFactory()

        with pytest.raises(ClaimingError):
            merge_persons(subject, discard)

        assert Person.objects.filter(pk=discard.pk).exists()


@pytest.mark.django_db
class TestDuplicateDetection:
    def test_withheld_profiles_are_not_candidates_for_each_other(self, decider):
        first = PersonFactory(name="Ada Twin", first_name="", last_name="")
        second = PersonFactory(name="Ada Twin", first_name="", last_name="")
        assert [c["person"] for c in find_duplicate_candidates(first)] == [second]
        assert detect_duplicate_contributors()["groups_found"] == 1

        Withholding(first).withhold(by=decider)
        Withholding(second).withhold(by=decider)

        assert find_duplicate_candidates(first) == []
        assert detect_duplicate_contributors()["groups_found"] == 0


@pytest.mark.django_db
class TestSyncRunningDuringWithholding:
    def test_a_sync_that_loaded_the_person_first_does_not_write_it_back(
        self, subject, decider, recorded, monkeypatch
    ):
        identifier = ContributorIdentifier.objects.get(related=subject)

        def fetch_while_withholding(address, headers=None):
            Withholding(subject).withhold(by=decider)
            return recorded("orcid-record")

        monkeypatch.setattr(
            "fairdm.contrib.contributors.services.registries.fetch_record",
            fetch_while_withholding,
        )

        result = sync_contributor_identifier(identifier.pk)

        assert result is False
        subject.refresh_from_db()
        assert subject.name == PLACEHOLDER
        assert subject.first_name == ""
        assert not subject.synced_data
        assert not subject.profile

    def test_a_sync_that_finds_the_person_withheld_after_the_lock_writes_nothing(
        self, subject, decider, recorded, monkeypatch
    ):
        identifier = ContributorIdentifier.objects.get(related=subject)
        monkeypatch.setattr(
            "fairdm.contrib.contributors.services.registries.fetch_record",
            lambda address, headers=None: recorded("orcid-record"),
        )
        WithheldProfile.objects.create(person=subject, withheld_by=decider)
        before = subject.synced_data

        result = sync_contributor_identifier(identifier.pk)

        assert result is False
        subject.refresh_from_db()
        assert subject.synced_data == before


def record_page(client, world):
    return client.get(reverse("dataset:overview", kwargs={"uuid": world.uuid}))


def profile_page(client, world):
    return client.get(
        reverse("contributor:overview", kwargs={"uuid": world.person.uuid})
    )


def people_list(client, world):
    return client.get(reverse("people-list"))


def search(client, world):
    """Search for the name and give back what the results say, not the echoed query."""
    response = client.get(reverse("mvp-search-panel"), {"q": LAST_NAME})
    said = " ".join(
        f"{r.title} {r.url} {r.where} {r.passage}"
        for group in response.context["groups"]
        for r in group.results
    )
    return SimpleNamespace(status_code=response.status_code, content=said.encode())


def citation(key):
    def read(client, world):
        return client.get(
            reverse(
                "dataset:overview-citation",
                kwargs={"uuid": world.uuid, "format": key},
            )
        )

    return read


def person_api(client, world):
    return APIClient().get(
        reverse("api:person-detail", kwargs={"uuid": world.person.uuid})
    )


def dataset_api(client, world):
    return APIClient().get(reverse("api:dataset-detail", kwargs={"uuid": world.uuid}))


READERS = {
    "record page": record_page,
    "profile page": profile_page,
    "people list": people_list,
    "search": search,
    **{f"citation as {key}": citation(key) for key in CITATION_FORMATS},
    "person in the API": person_api,
    "dataset in the API": dataset_api,
}


@pytest.fixture
def world(subject, credited, decider):
    """The credited dataset, with the profile on it and the person who withholds."""
    credited.person = subject
    credited.decider = decider
    return credited


@pytest.mark.django_db
class TestEveryReaderOfAPerson:
    @pytest.mark.parametrize("reader", list(READERS))
    def test_the_values_are_given_before_and_never_after(self, client, world, reader):
        read = READERS[reader]
        before = read(client, world)
        assert before.status_code == 200
        assert LAST_NAME in before.content.decode()

        Withholding(world.person).withhold(by=world.decider)

        after = read(client, world).content.decode()
        for value in SECRETS:
            assert value not in after

    @pytest.mark.parametrize(
        "reader", ["record page", "citation as text", "dataset in the API"]
    )
    def test_the_credit_shows_the_placeholder(self, client, world, reader):
        Withholding(world.person).withhold(by=world.decider)

        assert PLACEHOLDER in READERS[reader](client, world).content.decode()

    @pytest.mark.parametrize(
        "transform", [contributor_to_datacite, contributor_to_csljson]
    )
    def test_the_transforms_give_the_placeholder_alone(self, world, transform):
        person = Person.objects.get(pk=world.person.pk)
        assert LAST_NAME in json.dumps(transform(person), default=str)

        Withholding(person).withhold(by=world.decider)
        person.refresh_from_db()

        written = json.dumps(transform(person), default=str)
        for value in SECRETS:
            assert value not in written

    @pytest.mark.parametrize(
        "transform", [contributor_to_datacite, contributor_to_csljson]
    )
    def test_the_transforms_name_the_placeholder(self, world, transform):
        person = Person.objects.get(pk=world.person.pk)
        Withholding(person).withhold(by=world.decider)
        person.refresh_from_db()

        assert PLACEHOLDER in json.dumps(transform(person), default=str)


@pytest.mark.django_db
class TestWithheldProfileAdmin:
    def test_it_only_lists_and_never_shows_the_details(
        self, admin_client, subject, decider
    ):
        from django.contrib import admin
        from django.test import RequestFactory

        Withholding(subject).withhold(by=decider)
        model_admin = admin.site._registry[WithheldProfile]
        request = RequestFactory().get("/")

        assert model_admin.has_add_permission(request) is False
        assert model_admin.has_change_permission(request) is False
        assert model_admin.has_delete_permission(request) is False
        assert "details" not in model_admin.get_fields(request)
        assert "details" not in model_admin.get_list_display(request)

        kept = WithheldProfile.objects.get(person=subject)
        for page in (
            reverse("admin:contributors_withheldprofile_changelist"),
            reverse("admin:contributors_withheldprofile_change", args=[kept.pk]),
        ):
            response = admin_client.get(page)
            assert response.status_code == 200
            for value in SECRETS:
                assert value not in response.content.decode()
