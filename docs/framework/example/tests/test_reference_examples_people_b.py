"""The examples on the organization request, withheld profile and profile helpers
reference pages run and give the values the pages quote."""

import pytest
from django.db import IntegrityError
from reference import organization_request, profile_helpers, withheld_profile

from fairdm.contributors.models import (
    ContributorIdentifier,
    OrganizationRequest,
    Person,
    WithheldProfile,
)
from fairdm.core.vocabularies import ORCID
from fairdm.factories import OrganizationFactory, PersonFactory


@pytest.fixture
def ada():
    return PersonFactory(name="Ada Lovelace", is_claimed=True)


@pytest.fixture
def gfz():
    return OrganizationFactory(name="GFZ Helmholtz Centre")


@pytest.fixture
def manager():
    return PersonFactory(name="Grace Hopper", is_claimed=True)


@pytest.mark.django_db
class TestOrganizationRequestExamples:
    def test_a_request_waits_for_its_decision(self, ada, gfz):
        request = organization_request.ask_to_manage(ada, gfz)

        assert request.status == "pending"
        assert request.evidence_detail == ""
        assert str(request) == f"{ada} - {gfz}"

    def test_the_pending_requests_of_a_person(self, ada, gfz):
        request = organization_request.ask_to_manage(ada, gfz)

        assert list(organization_request.pending_requests(ada)) == [request]

    def test_the_choices_read_as_the_page_says(self):
        assert organization_request.read_the_choices() == (
            "pending",
            "The owner of the email domain",
        )

    def test_a_second_pending_request_for_the_same_pair_is_refused(self, ada, gfz):
        organization_request.ask_to_manage(ada, gfz)

        assert organization_request.ask_twice(ada, gfz) == "refused"

    def test_a_decided_request_does_not_block_a_new_one(self, ada, gfz):
        request = organization_request.ask_to_manage(ada, gfz)
        request.status = OrganizationRequest.Status.DECLINED
        request.save()

        assert organization_request.ask_twice(ada, gfz) == "created"

    def test_the_error_is_an_integrity_error(self, ada, gfz):
        organization_request.ask_to_manage(ada, gfz)

        with pytest.raises(IntegrityError):
            OrganizationRequest.objects.create(
                person=ada,
                organization=gfz,
                evidence="word",
                goes_to="managers",
            )

    def test_the_manager_lists_the_requests_for_one_decider_oldest_first(
        self, ada, gfz, manager
    ):
        first = organization_request.ask_to_manage(ada, gfz)
        second = organization_request.ask_to_manage(manager, gfz)
        OrganizationRequest.objects.create(
            person=PersonFactory(),
            organization=gfz,
            evidence="word",
            goes_to="community",
        )

        assert list(organization_request.waiting_for_managers()) == [first, second]


@pytest.mark.django_db
class TestWithheldProfileExamples:
    @pytest.fixture
    def ghost(self):
        return Person.objects.create_unclaimed("Ada", "Lovelace")

    def test_a_withheld_name_reads_as_the_placeholder(self, manager):
        assert withheld_profile.withhold_a_name(manager) == "Name withheld"

    def test_the_kept_details_name_the_person_and_who_decided(self, manager):
        withheld_profile.withhold_a_name(manager)
        decided_by, name = withheld_profile.read_the_kept_details()

        assert decided_by == manager
        assert name == "Ada Lovelace"

    def test_withholding_keeps_the_details_and_leaves_the_placeholder(
        self, ghost, manager
    ):
        assert withheld_profile.withhold(ghost, manager) == (
            "Ada Lovelace",
            "Name withheld",
        )
        assert WithheldProfile.objects.get(person=ghost).withheld_by == manager

    def test_the_details_hold_the_keys_the_page_lists(self, ghost, manager):
        ContributorIdentifier.objects.create(
            related=ghost, type_id=ORCID, value="0000-0002-1825-0097"
        )
        withheld_profile.withhold(ghost, manager)
        details = WithheldProfile.objects.get(person=ghost).details

        assert sorted(details) == [
            "affiliations",
            "alternative_names",
            "first_name",
            "identifiers",
            "image",
            "last_name",
            "links",
            "name",
            "profile",
            "synced_data",
        ]
        assert details["identifiers"] == [
            {"type": ORCID, "value": "0000-0002-1825-0097"}
        ]
        assert details["image"] == ""

    def test_restoring_gives_the_name_back(self, ghost, manager):
        withheld_profile.withhold(ghost, manager)

        assert withheld_profile.restore(ghost) == "Ada Lovelace"
        assert not WithheldProfile.objects.filter(person=ghost).exists()

    def test_a_profile_somebody_can_sign_in_to_is_refused(self, ada):
        assert withheld_profile.refused(ada) == (
            "Somebody can sign in to this profile, so its name cannot be withheld."
        )
        assert not WithheldProfile.objects.filter(person=ada).exists()

    def test_the_placeholder_name(self):
        assert withheld_profile.placeholder_name() == "Name withheld"


class TestProfileHelpersExamples:
    def test_a_link_is_named_by_its_host(self):
        assert profile_helpers.link_host() == ("github.com", "mailto:ada")

    def test_each_language_code_is_named(self):
        assert profile_helpers.language_names() == ["English", "German", "xx"]

    def test_counts_are_ranked_with_their_share_of_the_largest(self):
        assert profile_helpers.ranked_shares() == [
            {"label": "Collector", "count": 4, "percent": 100},
            {"label": "Preparer", "count": 2, "percent": 50},
        ]

    def test_a_reserved_slot_holds_the_more_entry(self):
        reserved, plain = profile_helpers.fill_slots()

        assert reserved == {"shown": list(range(9)), "more": 3, "total": 12}
        assert plain == {"shown": list(range(10)), "more": 2, "total": 12}

    def test_the_active_loans_come_first_each_group_newest_first(self):
        assert profile_helpers.active_then_recent() == ["C-14", "C-12", "C-13"]

    def test_a_checklist_is_summed_up(self):
        result = profile_helpers.checklist()

        assert result["done"] == 1
        assert result["total"] == 2
        assert result["ready"] is False
        assert [item["label"] for item in result["items"]] == ["Photo", "Biography"]
