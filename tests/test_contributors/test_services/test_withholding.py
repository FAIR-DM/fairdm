"""Tests for withholding a person's name and personal details."""

import json
from types import SimpleNamespace

import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from fairdm.contributors.exceptions import ClaimingError
from fairdm.contributors.models import (
    Contribution,
    ContributorIdentifier,
    Person,
    WithheldProfile,
)
from fairdm.contributors.services.claiming import join_profile
from fairdm.contributors.services.matching import find_duplicate_candidates
from fairdm.contributors.services.merge import merge_persons
from fairdm.contributors.services.withholding import (
    WITHHELD_NAME,
    Withholding,
    WithholdingRefused,
)
from fairdm.contributors.tasks import sync_contributor_identifier
from fairdm.contributors.utils.transforms import (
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


@pytest.fixture
def stored_photo(subject, settings, tmp_path):
    """Give the profile a photo that exists on disk, and return its storage and name."""
    from django.core.files.base import ContentFile
    from django.core.files.storage import default_storage

    settings.MEDIA_ROOT = tmp_path
    from io import BytesIO

    from PIL import Image

    picture = BytesIO()
    Image.new("RGB", (80, 80), "red").save(picture, format="PNG")
    name = default_storage.save(
        "contributors/zelda.png", ContentFile(picture.getvalue())
    )
    subject.image.name = name
    subject.save()
    return default_storage, name


@pytest.fixture
def affiliated(subject):
    """Put the profile in two organizations, one of them primary."""
    from fairdm.factories import AffiliationFactory, OrganizationFactory

    home = OrganizationFactory(name="Quillhaven Institute")
    other = OrganizationFactory(name="Basalt Society")
    AffiliationFactory(
        person=subject,
        organization=home,
        is_primary=True,
        start_date="2020-05",
        department="Rift lab",
    )
    AffiliationFactory(person=subject, organization=other, is_primary=False)
    return home, other


@pytest.mark.django_db
class TestWithholdingPersonalDetails:
    def test_the_photo_file_is_deleted_from_storage_once_the_change_is_saved(
        self, subject, decider, stored_photo, django_capture_on_commit_callbacks
    ):
        storage, name = stored_photo
        assert storage.exists(name)

        with django_capture_on_commit_callbacks(execute=False) as callbacks:
            Withholding(subject).withhold(by=decider)
        assert storage.exists(name)
        for callback in callbacks:
            callback()

        assert not storage.exists(name)

    def test_the_thumbnails_of_the_photo_are_deleted_too(
        self, subject, decider, stored_photo, django_capture_on_commit_callbacks
    ):
        from easy_thumbnails.files import get_thumbnailer

        storage = stored_photo[0]
        subject.refresh_from_db()
        thumb = get_thumbnailer(subject.image).get_thumbnail({"size": (20, 20)}).name
        assert storage.exists(thumb)

        with django_capture_on_commit_callbacks(execute=True):
            Withholding(subject).withhold(by=decider)

        assert not storage.exists(thumb)

    def test_the_affiliations_are_hidden_from_every_reader(
        self, subject, decider, affiliated
    ):
        Withholding(subject).withhold(by=decider)

        assert not subject.affiliations.exists()
        assert subject.primary_affiliation() is None

    def test_restoring_brings_the_affiliations_back_as_they_were(
        self, subject, decider, affiliated
    ):
        home, other = affiliated
        Withholding(subject).withhold(by=decider)

        Withholding(subject).restore()

        primary = subject.affiliations.get(is_primary=True)
        assert primary.organization == home
        assert str(primary.start_date) == "2020-05"
        assert primary.department == "Rift lab"
        assert subject.affiliations.filter(organization=other).exists()


@pytest.mark.django_db
class TestRestoreAfterAnOrganizationIsDeleted:
    def test_an_affiliation_to_a_deleted_organization_is_left_out(
        self, subject, decider, affiliated
    ):
        home, other = affiliated
        Withholding(subject).withhold(by=decider)
        home.delete()

        Withholding(subject).restore()

        assert list(subject.affiliations.values_list("organization", flat=True)) == [
            other.pk
        ]


@pytest.mark.django_db
class TestErase:
    def test_the_kept_details_and_the_email_are_removed_for_good(
        self, subject, decider, affiliated, stored_photo
    ):
        subject.email = "zelda@quillfeather.example.org"
        subject.save()
        Withholding(subject).withhold(by=decider)

        Withholding(subject).erase()

        subject.refresh_from_db()
        assert subject.name == PLACEHOLDER
        assert subject.email is None
        assert WithheldProfile.objects.get(person=subject).details == {}

    def test_the_address_is_removed_from_invitations_and_sign_in_addresses(
        self, subject, decider
    ):
        from allauth.account.models import EmailAddress

        from fairdm.contrib.onboarding.models import Invitation

        subject.email = "zelda@quillfeather.example.org"
        subject.save()
        Invitation.objects.create(
            profile=subject, email=subject.email, invited_by=decider
        )
        EmailAddress.objects.create(user=subject, email=subject.email)
        Withholding(subject).withhold(by=decider)

        Withholding(subject).erase()

        assert not Invitation.objects.filter(profile=subject).exclude(email="").exists()
        assert not EmailAddress.objects.filter(user=subject).exists()

    def test_an_erased_name_cannot_be_restored(self, subject, decider):
        Withholding(subject).withhold(by=decider)
        Withholding(subject).erase()

        with pytest.raises(WithholdingRefused):
            Withholding(subject).restore()

        subject.refresh_from_db()
        assert subject.name == PLACEHOLDER

    def test_a_profile_that_is_not_withheld_is_refused(self, subject):
        with pytest.raises(WithholdingRefused):
            Withholding(subject).erase()

    def test_a_withheld_photo_that_still_exists_is_deleted(
        self, subject, decider, stored_photo, django_capture_on_commit_callbacks
    ):
        storage, name = stored_photo
        WithheldProfile.objects.create(
            person=subject, withheld_by=decider, details={"image": name}
        )

        with django_capture_on_commit_callbacks(execute=True):
            Withholding(subject).erase()

        assert not storage.exists(name)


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

        Withholding(first).withhold(by=decider)
        Withholding(second).withhold(by=decider)

        assert find_duplicate_candidates(first) == []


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
            "fairdm.contributors.services.registries.fetch_record",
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
            "fairdm.contributors.services.registries.fetch_record",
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


@pytest.fixture
def care_giver(db):
    """A Community Manager."""
    from django.contrib.auth.models import Group

    from fairdm.portal_roles import PortalRoles

    PortalRoles.reconcile()
    manager = PersonFactory(is_active=True, is_claimed=True)
    manager.groups.add(Group.objects.get(name=PortalRoles.COMMUNITY_MANAGER.name))
    return manager


def withheld_profile(person):
    """Give a person the placeholder name and kept details of a withheld profile."""
    return WithheldProfile.objects.create(
        person=person, details={"name": "Kept Name", "identifiers": []}
    )


@pytest.mark.django_db
class TestEraseAction:
    def erase(self, client, *kept, **extra):
        return client.post(
            reverse("admin:contributors_withheldprofile_changelist"),
            {
                "action": "erase_details",
                "_selected_action": [k.pk for k in kept],
                **extra,
            },
            follow=True,
        )

    def withheld(self, subject, decider):
        Withholding(subject).withhold(by=decider)
        return WithheldProfile.objects.get(person=subject)

    def test_nothing_is_erased_until_it_is_confirmed(
        self, admin_client, subject, decider
    ):
        kept = self.withheld(subject, decider)

        response = self.erase(admin_client, kept)

        assert response.status_code == 200
        kept.refresh_from_db()
        assert kept.details

    def test_a_superuser_who_confirms_erases_the_kept_details_and_it_is_logged(
        self, admin_client, subject, decider
    ):
        from django.contrib.admin.models import LogEntry

        kept = self.withheld(subject, decider)

        self.erase(admin_client, kept, confirm_erase="yes")

        kept.refresh_from_db()
        assert kept.details == {}
        assert LogEntry.objects.filter(object_id=str(kept.pk)).exists()

    def test_a_community_manager_opens_the_screen_and_erases_for_an_ordinary_member(
        self, client, care_giver, subject, decider
    ):
        client.force_login(care_giver)
        kept = self.withheld(subject, decider)

        screen = client.get(reverse("admin:contributors_withheldprofile_changelist"))
        self.erase(client, kept, confirm_erase="yes")

        assert screen.status_code == 200
        kept.refresh_from_db()
        assert kept.details == {}

    def test_the_erase_is_recorded_with_who_erased_whom(
        self, client, care_giver, subject, decider
    ):
        from actstream.models import Action

        from fairdm.contributors.signals import AccountCare

        client.force_login(care_giver)
        kept = self.withheld(subject, decider)

        self.erase(client, kept, confirm_erase="yes")

        recorded = Action.objects.get(verb=AccountCare.ERASED)
        assert recorded.actor == care_giver
        assert recorded.target == subject

    @pytest.mark.parametrize("who", ["superuser", "role holder", "themselves"])
    def test_a_community_manager_is_refused_on_who_account_care_refuses_and_it_is_said(
        self, client, care_giver, decider, who
    ):
        from django.contrib.auth.models import Group

        from fairdm.portal_roles import PortalRoles

        if who == "themselves":
            person = care_giver
        else:
            person = PersonFactory(is_active=True, is_claimed=False)
            if who == "superuser":
                person.is_superuser = True
                person.save()
            else:
                person.groups.add(Group.objects.get(name=PortalRoles.DATA_CURATOR.name))
        kept = withheld_profile(person)
        client.force_login(care_giver)

        response = self.erase(client, kept, confirm_erase="yes")

        kept.refresh_from_db()
        assert kept.details
        assert person.name in " ".join(str(m) for m in response.context["messages"])

    def test_the_people_a_community_manager_may_help_are_erased_and_the_others_named(
        self, client, care_giver, subject, decider
    ):
        client.force_login(care_giver)
        ordinary = self.withheld(subject, decider)
        refused = withheld_profile(care_giver)

        self.erase(client, ordinary, refused, confirm_erase="yes")

        ordinary.refresh_from_db()
        refused.refresh_from_db()
        assert ordinary.details == {}
        assert refused.details

    def test_a_record_that_cannot_be_written_undoes_the_erase(
        self, client, care_giver, subject, decider
    ):
        from fairdm.contributors.signals import account_care_done

        def fail(sender, **kwargs):
            raise RuntimeError("history is down")

        client.force_login(care_giver)
        kept = self.withheld(subject, decider)
        subject.email = "zelda@quillfeather.example.org"
        subject.save()
        account_care_done.connect(fail, dispatch_uid="test-erase-fails")
        try:
            self.erase(client, kept, confirm_erase="yes")
        finally:
            account_care_done.disconnect(dispatch_uid="test-erase-fails")

        kept.refresh_from_db()
        subject.refresh_from_db()
        assert kept.details
        assert subject.email == "zelda@quillfeather.example.org"

    def test_somebody_who_does_not_look_after_accounts_cannot_erase(
        self, client, subject, decider
    ):
        from django.contrib.auth.models import Permission

        staff = PersonFactory(is_staff=True, is_active=True)
        staff.user_permissions.add(
            Permission.objects.get(codename="view_withheldprofile")
        )
        client.force_login(staff)
        kept = self.withheld(subject, decider)

        self.erase(client, kept, confirm_erase="yes")

        kept.refresh_from_db()
        assert kept.details
