"""Tests for the hold that keeps an account at the name step."""

import pytest
from django.urls import reverse

from fairdm.contrib.onboarding.models import Onboarding
from fairdm.factories import PersonFactory

pytestmark = pytest.mark.django_db

PAGE = {"HTTP_ACCEPT": "text/html,application/xhtml+xml"}


def nameless_person(**extra):
    """Return an account whose public name is empty."""
    person = PersonFactory(first_name="", last_name="", name="", **extra)
    person.name = ""
    person.save(update_fields=["name"])
    return person


def is_held_at_name(response):
    """Whether a response sends the person to the name step."""
    return response.status_code == 302 and response.url == reverse("onboarding:name")


@pytest.fixture
def held(client):
    """A signed-in account with no name."""
    person = nameless_person()
    client.force_login(person)
    return person


class TestOnboardingMiddlewareHold:
    """A page load by an account that is held goes to the name step."""

    def test_a_nameless_account_is_sent_to_the_name_step_and_gets_a_record(
        self, client, held
    ):
        response = client.get(reverse("home"), **PAGE)

        assert is_held_at_name(response)
        assert Onboarding.objects.filter(person=held).exists()

    def test_a_named_account_that_has_not_saved_the_name_step_is_held_until_it_has(
        self, client, onboarding
    ):
        client.force_login(onboarding.person)
        assert is_held_at_name(client.get(reverse("home"), **PAGE))

        onboarding.mark("name")

        assert not is_held_at_name(client.get(reverse("home"), **PAGE))

    def test_a_named_account_with_no_record_is_left_alone_and_gets_none(self, client):
        person = PersonFactory()
        client.force_login(person)

        response = client.get(reverse("home"), **PAGE)

        assert not is_held_at_name(response)
        assert not Onboarding.objects.filter(person=person).exists()

    def test_a_confirmed_account_is_left_alone(self, client, onboarding):
        onboarding.mark("name")
        Onboarding.objects.filter(pk=onboarding.pk).update(completed=onboarding.started)
        client.force_login(onboarding.person)

        assert not is_held_at_name(client.get(reverse("home"), **PAGE))

    def test_a_superuser_with_no_name_is_left_alone(self, client):
        person = nameless_person(is_superuser=True, is_staff=True)
        client.force_login(person)

        assert not is_held_at_name(client.get(reverse("home"), **PAGE))

    def test_a_visitor_who_is_not_signed_in_is_left_alone(self, client):
        assert not is_held_at_name(client.get(reverse("home"), **PAGE))


class TestOnboardingMiddlewareRequests:
    """Only a page load is held, never a post or a request for something else."""

    def test_other_requests_by_a_held_account_are_not_redirected(self, client, held):
        requests = {
            "post": lambda: client.post(reverse("home"), **PAGE),
            "htmx": lambda: client.get(
                reverse("home"), headers={"HX-Request": "true"}, **PAGE
            ),
            "event stream": lambda: client.get(
                reverse("home"), HTTP_ACCEPT="text/event-stream"
            ),
            "json": lambda: client.get(reverse("home"), HTTP_ACCEPT="application/json"),
        }

        held_at_name = [
            kind for kind, send in requests.items() if is_held_at_name(send())
        ]

        assert held_at_name == []


class TestOnboardingMiddlewareExceptions:
    """The steps and the pages a person with no name needs stay open."""

    def test_pages_a_held_account_may_open_are_not_redirected(self, client, held):
        addresses = [
            reverse(name)
            for name in (
                "onboarding:name",
                "account_logout",
                "account_email",
                "set_language",
                "javascript-catalog",
                "api:api-root",
                "mvp_compliance:agree",
                "hijack:release",
                "orcid_login",
                "mfa_index",
            )
        ]
        addresses += [
            reverse("account_confirm_email", args=["not-a-key"]),
            reverse("mvp_compliance:document", args=["privacy-policy"]),
            reverse("admin:index"),
            "/static/css/site.css",
            "/media/avatar.png",
        ]

        redirected = [
            address
            for address in addresses
            if is_held_at_name(client.get(address, **PAGE))
        ]

        assert redirected == []

    def test_an_address_that_does_not_resolve_is_not_redirected(self, client, held):
        response = client.get("/no/such/page/", **PAGE)

        assert not is_held_at_name(response)


class TestOnboardingMiddlewareClosedPages:
    """The pages of the onboarding app that are not steps wait for the name step."""

    def test_the_pages_beyond_the_steps_send_a_held_account_to_the_name_step(
        self, client, held
    ):
        addresses = [
            reverse("onboarding:organization-manage"),
            reverse("onboarding:review-requests"),
        ]

        kept_out = [
            address
            for address in addresses
            if is_held_at_name(client.get(address, **PAGE))
        ]

        assert kept_out == addresses
