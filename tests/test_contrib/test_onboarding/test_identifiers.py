"""Tests for the personal identifiers step, its ORCID panel and the parts that list it."""

import pytest
from allauth.socialaccount.models import SocialAccount, SocialApp
from bs4 import BeautifulSoup
from django.contrib.sites.models import Site
from django.template.loader import render_to_string
from django.test import RequestFactory
from django.urls import reverse
from django.utils import timezone
from django_cotton import render_component

from fairdm.contrib.onboarding.models import Onboarding
from fairdm.contrib.onboarding.steps import STEPS
from fairdm.core.vocabularies import ORCID
from fairdm.factories import ContributorIdentifierFactory

pytestmark = pytest.mark.django_db

IDENTIFIERS_URL = "onboarding:identifiers"
AFFILIATIONS_URL = "onboarding:affiliations"
ABOUT_URL = "onboarding:about"
CONFIRM_URL = "onboarding:confirm"
ORCID_ID = "0000-0002-1825-0097"


@pytest.fixture
def named(client, onboarding):
    """A signed-in person who has a name and has saved the name step."""
    onboarding.mark("name")
    client.force_login(onboarding.person)
    return onboarding


@pytest.fixture
def orcid_app(db):
    """An ORCID application registered for the current site."""
    app = SocialApp.objects.create(
        provider="orcid", name="ORCID", client_id="id", secret="secret"
    )
    app.sites.add(Site.objects.get_current())
    return app


@pytest.fixture
def linked(named):
    """The signed-in person, with an ORCID iD linked by signing in."""
    person = named.person
    SocialAccount.objects.create(user=person, provider="orcid", uid=ORCID_ID)
    ContributorIdentifierFactory(related=person, type=ORCID, value=ORCID_ID)
    return named


def page(client, url_name=IDENTIFIERS_URL, query=""):
    """Return the response of a step and its parsed page."""
    response = client.get(reverse(url_name) + query)
    return response, BeautifulSoup(response.content, "html.parser")


class TestSteps:
    """Where the step sits in the run."""

    def test_the_step_is_citable_skippable_and_between_affiliations_and_about(self):
        keys = [step.key for step in STEPS]
        step = STEPS[keys.index("identifiers")]

        assert keys[keys.index("identifiers") - 1] == "affiliations"
        assert keys[keys.index("identifiers") + 1] == "about"
        assert (step.citable, step.skippable, step.required) == (True, True, False)
        assert step.url_name == IDENTIFIERS_URL


class TestStatusFor:
    """The home list keeps the ORCID part for as long as no iD is linked."""

    def urls(self, person):
        status = Onboarding.objects.status_for(person)
        return [part["url_name"] for part in status["parts"]]

    def test_it_is_listed_while_the_step_is_not_done(self, named):
        assert IDENTIFIERS_URL in self.urls(named.person)

    def test_it_is_still_listed_once_the_step_is_done_or_skipped(self, named):
        named.mark("identifiers")
        assert IDENTIFIERS_URL in self.urls(named.person)

        named.mark("identifiers", skipped=True)
        assert IDENTIFIERS_URL in self.urls(named.person)

    def test_it_is_not_listed_once_an_iD_is_linked(self, linked):
        assert IDENTIFIERS_URL not in self.urls(linked.person)

    def test_a_linked_account_without_the_iD_on_the_profile_is_still_listed(
        self, named
    ):
        SocialAccount.objects.create(user=named.person, provider="orcid", uid=ORCID_ID)

        assert IDENTIFIERS_URL in self.urls(named.person)

    def test_the_part_is_one_of_the_citable_total(self, named):
        status = Onboarding.objects.status_for(named.person)

        assert status["total"] == sum(step.citable for step in STEPS) + 1
        assert len(status["parts"]) == status["total"] - status["done"]


class TestStepOpens:
    """Opening the step."""

    def test_a_named_person_opens_it_and_back_goes_to_affiliations(self, client, named):
        response, _soup = page(client)

        assert response.status_code == 200
        assert response.context["back_url"] == reverse(AFFILIATIONS_URL)
        assert (response.context["number"], response.context["total"]) == (3, 5)

    def test_a_person_without_a_name_is_sent_to_the_name_step(self, client, onboarding):
        client.force_login(onboarding.person)
        onboarding.person.name = ""
        onboarding.person.save(update_fields=["name"])
        Onboarding.objects.filter(pk=onboarding.pk).update(done=[])

        response = client.get(reverse(IDENTIFIERS_URL))

        assert response.status_code == 302
        assert response.url == reverse("onboarding:name")

    def test_a_signed_out_visitor_is_sent_to_sign_in(self, client):
        response = client.get(reverse(IDENTIFIERS_URL))

        assert response.status_code == 302
        assert "login" in response.url

    def test_a_get_records_nothing(self, client, named):
        page(client)

        named.refresh_from_db()
        assert "identifiers" not in named.done

    def test_the_context_has_no_iD_before_linking(self, client, named):
        response, _soup = page(client)

        assert response.context["orcid"] is None
        assert response.context["orcid_account"] is None

    def test_the_context_has_the_iD_and_its_account_once_linked(self, client, linked):
        response, _soup = page(client)

        assert response.context["orcid"] == ORCID_ID
        assert response.context["orcid_account"].uid == ORCID_ID

    def test_the_step_offers_back_skip_and_continue(self, client, named):
        _response, soup = page(client)

        assert soup.select_one(f'a[href="{reverse(AFFILIATIONS_URL)}"].btn')
        assert soup.select_one('button[name="action"][value="skip"]')
        assert soup.select_one(
            'button[type="submit"]:not([name="action"][value="skip"])'
        )


class TestStepRecords:
    """Skipping and continuing."""

    def test_skipping_records_it_as_skipped_and_goes_on_to_about(self, client, named):
        response = client.post(reverse(IDENTIFIERS_URL), {"action": "skip"})

        named.refresh_from_db()
        assert "identifiers" in named.done
        assert "identifiers" in named.skipped
        assert response.url == reverse(ABOUT_URL)

    def test_continuing_records_it_as_done_and_goes_on_to_about(self, client, named):
        response = client.post(reverse(IDENTIFIERS_URL), {"action": "continue"})

        named.refresh_from_db()
        assert "identifiers" in named.done
        assert "identifiers" not in named.skipped
        assert response.url == reverse(ABOUT_URL)

    def test_continuing_with_no_action_is_done(self, client, named):
        client.post(reverse(IDENTIFIERS_URL), {})

        named.refresh_from_db()
        assert "identifiers" in named.done

    def test_a_person_who_finished_setting_up_goes_to_their_editing_page(
        self, client, named
    ):
        named.completed = timezone.now()
        named.save(update_fields=["completed"])

        response = client.post(reverse(IDENTIFIERS_URL), {"action": "continue"})

        assert response.url == named.person.get_update_url()

    def test_a_step_opened_from_confirm_returns_there(self, client, named):
        response = client.post(
            f"{reverse(IDENTIFIERS_URL)}?next=confirm", {"action": "continue"}
        )

        assert response.url == reverse(CONFIRM_URL)

    def test_the_run_and_the_index_count_the_step(self, named):
        named.mark("affiliations")

        run = named.run_of_steps("identifiers")

        assert [step["url_name"] for step in run].index(IDENTIFIERS_URL) == 2
        assert len(run) == 5


class TestOrcidPanel:
    """What the panel draws in each state, found by element and attribute."""

    def test_linked_it_shows_the_iD_as_a_link_to_orcid_and_no_sign_in(
        self, client, linked, orcid_app
    ):
        _response, soup = page(client)

        link = soup.select_one(f'a[href="https://orcid.org/{ORCID_ID}"]')
        assert link is not None
        assert soup.select_one("#orcid [data-orcid-linked]") is not None
        assert soup.select_one('#orcid form[action*="orcid"]') is None
        assert soup.select_one('a[href="https://orcid.org/register"]') is None

    def test_linked_in_the_step_it_has_no_unlink_link_or_date(
        self, client, linked, orcid_app
    ):
        _response, soup = page(client)

        assert soup.select_one("#orcid [data-orcid-unlink]") is None
        assert soup.select_one("#orcid [data-orcid-date]") is None

    def test_not_linked_it_posts_a_connect_sign_in_to_orcid_with_the_csrf_token(
        self, client, named, orcid_app
    ):
        _response, soup = page(client)

        form = soup.select_one("#orcid form[data-orcid-sign-in]")
        assert form is not None
        assert form["method"].lower() == "post"
        assert form["action"] == reverse("orcid_login")
        assert form.select_one('input[name="csrfmiddlewaretoken"]') is not None
        assert form.select_one('input[name="process"]')["value"] == "connect"
        assert form.select_one('input[name="next"]')["value"] == reverse(
            IDENTIFIERS_URL
        )
        assert soup.select_one("#orcid [data-orcid-linked]") is None
        assert soup.select_one('a[href="https://orcid.org/register"]') is not None

    def test_without_an_application_there_is_no_sign_in_form(self, client, named):
        response, soup = page(client)

        assert response.context["orcid_available"] is False
        assert soup.select_one("#orcid form") is None
        assert soup.select_one("#orcid [data-orcid-unavailable]") is not None

    def test_with_an_application_the_context_says_it_is_available(
        self, client, named, orcid_app
    ):
        response, _soup = page(client)

        assert response.context["orcid_available"] is True

    def test_the_card_draws_the_date_and_an_unlink_link_to_the_connections_page(
        self, client, linked
    ):
        html = render_component(
            RequestFactory().get("/"),
            "onboarding.orcid-panel",
            context={
                "orcid": ORCID_ID,
                "orcid_account": linked.person.socialaccount_set.get(),
                "orcid_available": True,
            },
            card=True,
        )
        soup = BeautifulSoup(html, "html.parser")

        assert soup.select_one("[data-orcid-date]") is not None
        unlink = soup.select_one("[data-orcid-unlink]")
        assert unlink["href"] == reverse("socialaccount_connections")


class TestConfirmStep:
    """The ORCID row of the confirm step."""

    def test_not_linked_the_row_links_to_the_step_and_has_no_iD(self, client, named):
        response, soup = page(client, CONFIRM_URL)

        row = soup.select_one("[data-orcid-row]")
        assert response.context["orcid"] is None
        assert row.select_one("[data-orcid-linked]") is None
        assert row.select_one("a.ob-change")["href"] == (
            f"{reverse(IDENTIFIERS_URL)}?next=confirm"
        )

    def test_linked_the_row_shows_the_iD_as_the_orcid_link(self, client, linked):
        response, soup = page(client, CONFIRM_URL)

        row = soup.select_one("[data-orcid-row]")
        assert response.context["orcid"] == ORCID_ID
        assert row.select_one(f'a[href="https://orcid.org/{ORCID_ID}"]') is not None

    def test_the_row_follows_where_you_work(self, client, named):
        _response, soup = page(client, CONFIRM_URL)

        rows = soup.select("dl.ob-summary > div")
        flagged = [i for i, row in enumerate(rows) if row.has_attr("data-orcid-row")]
        assert flagged == [3]


class TestHomeList:
    """The dashboard's list of what is left."""

    def test_the_orcid_part_links_to_the_step_while_no_iD_is_linked(self, named):
        status = Onboarding.objects.status_for(named.person)

        part = [p for p in status["parts"] if p["url_name"] == IDENTIFIERS_URL]
        assert len(part) == 1

    def test_the_panel_draws_the_part_with_a_line_on_why(self, client, named):
        html = render_to_string(
            "cotton/dashboard/setting_up.html",
            {"setting_up": Onboarding.objects.status_for(named.person)},
        )
        soup = BeautifulSoup(html, "html.parser")

        link = soup.select_one(f'a[href="{reverse(IDENTIFIERS_URL)}"]')
        assert link is not None
        assert link.find_next_sibling("p", class_="dash-setup__why") is not None
