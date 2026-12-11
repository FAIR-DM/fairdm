"""Tests for the setting-up record and the rules the manager holds."""

from datetime import timedelta

import pytest
from allauth.account.signals import user_signed_up
from allauth.socialaccount.models import SocialAccount
from django.utils import timezone

from fairdm.contrib.contributors.models import Person
from fairdm.contrib.contributors.services.identifying import Identifying
from fairdm.contrib.onboarding import models
from fairdm.contrib.onboarding.models import Invitation, Onboarding, ProfileClaim
from fairdm.contrib.onboarding.steps import STEPS, Step
from fairdm.factories import (
    InvitationFactory,
    OnboardingFactory,
    PersonFactory,
    ProfileClaimFactory,
)

pytestmark = pytest.mark.django_db


class TestOnboardingMark:
    """Recording steps as done or skipped."""

    def test_a_skipped_step_is_also_done(self, onboarding):
        onboarding.mark("name")
        onboarding.mark("about", skipped=True)

        onboarding.refresh_from_db()
        assert onboarding.done == ["name", "about"]
        assert onboarding.skipped == ["about"]

    def test_marking_a_skipped_step_done_clears_it_from_skipped(self, onboarding):
        onboarding.mark("about", skipped=True)
        onboarding.mark("about")

        onboarding.refresh_from_db()
        assert onboarding.done == ["about"]
        assert onboarding.skipped == []

    def test_one_record_per_person(self, onboarding):
        assert Onboarding.objects.start(onboarding.person) == onboarding
        assert Onboarding.objects.filter(person=onboarding.person).count() == 1


class TestOnboardingIndependent:
    def test_a_new_record_has_not_answered_independent(self, onboarding):
        assert onboarding.independent is False


class TestOnboardingHasName:
    """A person has a name once the name is not empty and the name step is saved."""

    def test_true_with_a_name_and_the_name_step_done(self, onboarding):
        onboarding.mark("name")

        assert onboarding.has_name is True

    def test_false_when_the_name_step_is_not_done(self, onboarding):
        assert onboarding.has_name is False

    def test_false_when_the_public_name_is_empty(self, onboarding):
        onboarding.mark("name")
        onboarding.person.name = ""

        assert onboarding.has_name is False


class TestOnboardingRunOfSteps:
    """The run of steps shown beside each step."""

    def test_the_current_step_is_current_and_a_done_step_is_done(self, onboarding):
        assert onboarding.run_of_steps("name")[0]["state"] == "current"

        onboarding.mark("name")
        step = onboarding.run_of_steps("name")[0]

        assert step["state"] == "current"
        assert onboarding.run_of_steps(None)[0]["state"] == "done"

    def test_each_step_carries_its_number_and_address(self, onboarding):
        step = onboarding.run_of_steps("name")[0]

        assert step["number"] == 1
        assert step["url_name"] == "onboarding:name"

    def test_the_name_step_always_opens(self, onboarding):
        assert onboarding.run_of_steps("name")[0]["can_open"] is True


class TestOnboardingManagerIsHeld:
    """Who is held at the name step."""

    def test_an_account_with_an_empty_name_is_held(self):
        person = PersonFactory()
        Person.objects.filter(pk=person.pk).update(name="")
        person.refresh_from_db()

        assert Onboarding.objects.is_held(person) is True

    def test_a_named_account_with_no_record_is_not_held(self):
        assert Onboarding.objects.is_held(PersonFactory()) is False

    def test_a_started_account_without_the_name_step_is_held(self, onboarding):
        assert Onboarding.objects.is_held(onboarding.person) is True

    def test_a_started_account_with_the_name_step_done_is_not_held(self, onboarding):
        onboarding.mark("name")

        assert Onboarding.objects.is_held(onboarding.person) is False

    def test_a_superuser_is_never_held(self):
        person = PersonFactory(is_superuser=True)
        Person.objects.filter(pk=person.pk).update(name="")
        person.refresh_from_db()

        assert Onboarding.objects.is_held(person) is False

    def test_a_confirmed_account_is_not_held(self, onboarding):
        onboarding.completed = timezone.now()
        onboarding.save()

        assert Onboarding.objects.is_held(onboarding.person) is False


class TestOnboardingManagerStatusFor:
    """What is left to do, for the home page."""

    def test_none_for_a_person_who_never_started(self):
        assert Onboarding.objects.status_for(PersonFactory()) is None

    def test_none_for_a_person_who_confirmed_and_has_nothing_left(self, onboarding):
        Identifying(onboarding.person).link_orcid(
            SocialAccount.objects.create(
                user=onboarding.person, provider="orcid", uid="0000-0002-1825-0097"
            )
        )
        onboarding.completed = timezone.now()
        onboarding.independent = True
        onboarding.save()

        assert Onboarding.objects.status_for(onboarding.person) is None

    def test_a_person_who_confirmed_is_still_offered_what_they_have_not_added(
        self, onboarding
    ):
        onboarding.mark("name")
        onboarding.completed = timezone.now()
        onboarding.save()

        status = Onboarding.objects.status_for(onboarding.person)

        assert [part["url_name"] for part in status["parts"]] == [
            "onboarding:identifiers",
            "onboarding:affiliations",
        ]
        assert (status["done"], status["total"]) == (2, 4)

    def test_a_person_with_no_name_has_the_name_and_confirming_left(self, onboarding):
        status = Onboarding.objects.status_for(onboarding.person)

        assert [part["url_name"] for part in status["parts"]] == [
            "onboarding:name",
            "onboarding:identifiers",
            "onboarding:affiliations",
            "onboarding:confirm",
        ]
        assert (status["done"], status["total"]) == (0, 4)

    def test_once_the_name_is_done_only_confirming_is_left(self, onboarding):
        onboarding.mark("name")

        status = Onboarding.objects.status_for(onboarding.person)

        assert [part["url_name"] for part in status["parts"]] == [
            "onboarding:identifiers",
            "onboarding:affiliations",
            "onboarding:confirm",
        ]
        assert (status["done"], status["total"]) == (1, 4)

    def test_a_skipped_citable_step_is_still_listed_as_left(
        self, onboarding, monkeypatch
    ):
        extra = Step(
            key="where", label="Where", url_name="onboarding:about", citable=True
        )
        monkeypatch.setattr(models, "STEPS", (*STEPS, extra))
        onboarding.mark("name")
        onboarding.mark("where", skipped=True)

        status = Onboarding.objects.status_for(onboarding.person)

        assert [part["url_name"] for part in status["parts"]] == [
            "onboarding:identifiers",
            "onboarding:affiliations",
            "onboarding:about",
            "onboarding:confirm",
        ]
        assert (status["done"], status["total"]) == (1, 5)


class TestOnboardingManagerStatusForWaitingClaims:
    """A profile the person said is theirs, waiting for a community manager."""

    def test_the_count_of_waiting_claims_comes_with_what_is_left(self, onboarding):
        onboarding.mark("name")
        ProfileClaimFactory(claimant=onboarding.person)
        ProfileClaimFactory(
            claimant=onboarding.person, status=ProfileClaim.Status.DECLINED
        )
        ProfileClaimFactory()

        status = Onboarding.objects.status_for(onboarding.person)

        assert status["waiting"] == 1
        assert (status["done"], status["total"]) == (1, 4)

    def test_a_person_who_confirmed_still_has_the_waiting_claim_to_show(
        self, onboarding
    ):
        Identifying(onboarding.person).link_orcid(
            SocialAccount.objects.create(
                user=onboarding.person, provider="orcid", uid="0000-0002-1825-0097"
            )
        )
        onboarding.completed = timezone.now()
        onboarding.independent = True
        onboarding.save()
        ProfileClaimFactory(claimant=onboarding.person)

        status = Onboarding.objects.status_for(onboarding.person)

        assert status["parts"] == []
        assert status["waiting"] == 1

    def test_every_part_left_comes_with_the_reason_to_do_it(self, onboarding):
        parts = Onboarding.objects.status_for(onboarding.person)["parts"]

        assert all(part["why"] for part in parts)


class TestOnboardingFactory:
    """The factory builds a started record for a named person."""

    def test_builds_a_record_that_has_started(self):
        record = OnboardingFactory()

        assert record.person.name
        assert record.completed is None


class TestRouteOfJoining:
    """Recording how a person joined when they sign up."""

    def test_an_email_sign_up_records_the_email_route(self):
        person = PersonFactory()

        user_signed_up.send(sender=Person, request=None, user=person)

        assert person.onboarding.route == Onboarding.Route.EMAIL

    def test_an_orcid_sign_up_records_the_orcid_route(self):
        person = PersonFactory()

        user_signed_up.send(
            sender=Person, request=None, user=person, sociallogin=object()
        )

        assert person.onboarding.route == Onboarding.Route.ORCID


class TestClaimAndInvitationFactories:
    """The two factories build rows the models accept."""

    def test_a_claim_is_valid_and_waits(self, profile_claim):
        profile_claim.full_clean()

        assert profile_claim.status == ProfileClaim.Status.PENDING
        assert profile_claim.profile is not None

    def test_an_invitation_is_valid_and_unanswered(self, invitation):
        invitation.full_clean()

        assert invitation.answer == ""
        assert invitation.reviewed is False


class TestProfileClaimWaiting:
    """``ProfileClaim.objects.waiting()`` lists the claims nobody has decided."""

    def test_a_pending_claim_is_waiting(self, profile_claim):
        assert list(ProfileClaim.objects.waiting()) == [profile_claim]

    @pytest.mark.parametrize(
        "status", [ProfileClaim.Status.APPROVED, ProfileClaim.Status.DECLINED]
    )
    def test_a_decided_claim_is_not_waiting(self, status):
        ProfileClaimFactory(status=status)

        assert not ProfileClaim.objects.waiting().exists()

    def test_the_newest_comes_first(self):
        newer = ProfileClaimFactory()
        older = ProfileClaimFactory()
        ProfileClaim.objects.filter(pk=older.pk).update(
            created=timezone.now() - timedelta(days=2)
        )

        assert list(ProfileClaim.objects.waiting()) == [newer, older]

    def test_the_people_are_fetched_with_the_claims(
        self, profile_claim, django_assert_num_queries
    ):
        claims = list(ProfileClaim.objects.waiting())

        with django_assert_num_queries(0):
            assert claims[0].claimant.name
            assert claims[0].profile.name


class TestInvitationWaiting:
    """``Invitation.objects.waiting()`` lists answers nobody has reviewed."""

    @pytest.mark.parametrize(
        "answer", [Invitation.Answer.NOT_ME, Invitation.Answer.OBJECTED]
    )
    def test_an_answer_that_needs_a_look_is_waiting(self, answer):
        waiting = InvitationFactory(answer=answer)

        assert list(Invitation.objects.waiting()) == [waiting]

    @pytest.mark.parametrize("answer", [Invitation.Answer.JOINED, ""])
    def test_an_answer_that_set_up_an_account_or_none_is_not_waiting(self, answer):
        InvitationFactory(answer=answer)

        assert not Invitation.objects.waiting().exists()

    def test_a_reviewed_answer_is_not_waiting(self):
        InvitationFactory(answer=Invitation.Answer.OBJECTED, reviewed=True)

        assert not Invitation.objects.waiting().exists()

    def test_the_newest_comes_first(self):
        newer = InvitationFactory(answer=Invitation.Answer.NOT_ME)
        older = InvitationFactory(answer=Invitation.Answer.NOT_ME)
        Invitation.objects.filter(pk=older.pk).update(
            created=timezone.now() - timedelta(days=2)
        )

        assert list(Invitation.objects.waiting()) == [newer, older]

    def test_the_people_are_fetched_with_the_answers(self, django_assert_num_queries):
        InvitationFactory(answer=Invitation.Answer.NOT_ME)
        answers = list(Invitation.objects.waiting())

        with django_assert_num_queries(0):
            assert answers[0].profile.name
            assert answers[0].invited_by
