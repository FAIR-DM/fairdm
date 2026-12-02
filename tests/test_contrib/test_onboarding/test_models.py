"""Tests for the setting-up record and the rules the manager holds."""

import pytest
from allauth.account.signals import user_signed_up
from django.utils import timezone

from fairdm.contrib.contributors.models import Person
from fairdm.contrib.onboarding import models
from fairdm.contrib.onboarding.models import Onboarding
from fairdm.contrib.onboarding.steps import STEPS, Step
from fairdm.factories import OnboardingFactory, PersonFactory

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

    def test_none_for_a_person_who_confirmed(self, onboarding):
        onboarding.completed = timezone.now()
        onboarding.save()

        assert Onboarding.objects.status_for(onboarding.person) is None

    def test_a_person_with_no_name_has_the_name_and_confirming_left(self, onboarding):
        status = Onboarding.objects.status_for(onboarding.person)

        assert [part["url_name"] for part in status["parts"]] == [
            "onboarding:name",
            "onboarding:affiliations",
            "onboarding:identifiers",
            "onboarding:confirm",
        ]
        assert (status["done"], status["total"]) == (0, 4)

    def test_once_the_name_is_done_only_confirming_is_left(self, onboarding):
        onboarding.mark("name")

        status = Onboarding.objects.status_for(onboarding.person)

        assert [part["url_name"] for part in status["parts"]] == [
            "onboarding:affiliations",
            "onboarding:identifiers",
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
            "onboarding:affiliations",
            "onboarding:identifiers",
            "onboarding:about",
            "onboarding:confirm",
        ]
        assert (status["done"], status["total"]) == (1, 5)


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
