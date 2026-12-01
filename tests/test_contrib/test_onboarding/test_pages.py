"""Tests for what the pages of the steps draw: the frame, the forms and the summary."""

import pytest
from bs4 import BeautifulSoup
from django.urls import reverse

from fairdm.contrib.onboarding.models import Onboarding
from fairdm.factories import PersonFactory

pytestmark = pytest.mark.django_db

NAME_URL = reverse("onboarding:name")
ABOUT_URL = reverse("onboarding:about")
CONFIRM_URL = reverse("onboarding:confirm")


def page(client, url):
    """Open ``url`` and return the page parsed."""
    response = client.get(url)
    assert response.status_code == 200
    return BeautifulSoup(response.content.decode(), "html.parser")


def hrefs(node):
    """Return the address of every link inside ``node``."""
    return [a["href"] for a in node.find_all("a", href=True)]


@pytest.fixture
def named(client, onboarding):
    """A signed-in person who has a name and has saved the name step."""
    onboarding.mark("name")
    client.force_login(onboarding.person)
    return onboarding


@pytest.fixture
def nameless(client):
    """A signed-in person with no name."""
    person = PersonFactory(first_name="", last_name="", name="")
    person.name = ""
    person.save(update_fields=["name"])
    client.force_login(person)
    return person


class TestFrameBar:
    """The bar above the card offers one way out."""

    def test_a_named_person_has_a_form_that_finishes_later(self, client, named):
        bar = page(client, NAME_URL).select_one("header.ob-bar")

        assert [form["action"] for form in bar.select("form")] == [
            reverse("onboarding:later")
        ]
        assert bar.select_one("form input[name=csrfmiddlewaretoken]") is not None

    def test_a_person_with_no_name_has_a_form_that_signs_out(self, client, nameless):
        bar = page(client, NAME_URL).select_one("header.ob-bar")

        assert [form["action"] for form in bar.select("form")] == [
            reverse("account_logout")
        ]
        assert bar.select_one("form input[name=csrfmiddlewaretoken]") is not None

    def test_a_person_who_confirmed_has_a_link_to_the_portal(self, client, named):
        named.completed = named.started
        named.save(update_fields=["completed"])

        bar = page(client, NAME_URL).select_one("header.ob-bar")

        assert bar.select("form") == []
        assert hrefs(bar).count(reverse("home")) == 2

    def test_the_logo_leads_home(self, client, nameless):
        bar = page(client, NAME_URL).select_one("header.ob-bar")

        assert hrefs(bar) == [reverse("home")]

    def test_the_onboarding_styles_are_linked(self, client, nameless):
        sheets = [
            link["href"]
            for link in page(client, NAME_URL).select("link[rel=stylesheet]")
        ]

        assert any(href.endswith("onboarding/onboarding.css") for href in sheets)


class TestFrameRun:
    """The run of steps, and the bar that stands for it on a narrow screen."""

    def test_a_named_person_can_open_the_steps_from_the_run(self, client, named):
        run = page(client, NAME_URL).select_one("nav.ob-steps-wide")

        assert ABOUT_URL in hrefs(run)

    def test_a_person_with_no_name_has_no_link_to_a_later_step(self, client, nameless):
        run = page(client, NAME_URL).select_one("nav.ob-steps-wide")

        assert run is not None
        assert hrefs(run) == []

    def test_the_narrow_bar_counts_the_steps(self, client, nameless):
        bar = page(client, NAME_URL).select_one(".ob-steps-narrow progress")

        assert (bar["value"], bar["max"]) == ("1", "3")


class TestNamePage:
    """What the name page draws around its fields."""

    def test_the_form_carries_its_fields_other_names_and_token(self, client, nameless):
        form = page(client, NAME_URL).select_one("form#name-form")

        assert form.select_one("input[name=given_name]") is not None
        assert form.select_one("input[name=others-TOTAL_FORMS]") is not None
        assert form.select_one("input[name=csrfmiddlewaretoken]") is not None

    def test_the_form_hands_what_is_stored_to_the_preview(self, client, named):
        named.person.first_name = "Lena"
        named.person.save(update_fields=["first_name"])

        form = page(client, NAME_URL).select_one("form#name-form")

        assert form["x-data"].startswith("obName('Lena'")

    def test_the_form_posts_to_itself_unless_it_returns_to_confirm(self, client, named):
        assert (
            not page(client, NAME_URL).select_one("form#name-form").has_attr("action")
        )
        returning = page(client, f"{NAME_URL}?next=confirm")

        assert returning.select_one("form#name-form")["action"] == "?next=confirm"


class TestAboutPage:
    """What the about page draws around its fields."""

    def test_the_form_takes_a_file_and_carries_its_fields_links_and_token(
        self, client, named
    ):
        form = page(client, ABOUT_URL).select_one("form#about-form")

        assert form["enctype"] == "multipart/form-data"
        assert form.select_one("textarea[name=profile]") is not None
        assert form.select_one("input[name=links-TOTAL_FORMS]") is not None
        assert form.select_one("input[name=csrfmiddlewaretoken]") is not None

    def test_skipping_is_a_submit_that_sends_the_skip_action(self, client, named):
        form = page(client, ABOUT_URL).select_one("form#about-form")

        skip = form.select_one("button[type=submit][name=action]")

        assert skip["value"] == "skip"
        assert skip.has_attr("formnovalidate")

    def test_back_leads_to_the_name_step(self, client, named):
        form = page(client, ABOUT_URL).select_one("form#about-form")

        assert hrefs(form) == [NAME_URL]

    def test_the_form_posts_to_itself_unless_it_returns_to_confirm(self, client, named):
        assert (
            not page(client, ABOUT_URL).select_one("form#about-form").has_attr("action")
        )
        returning = page(client, f"{ABOUT_URL}?next=confirm")

        assert returning.select_one("form#about-form")["action"] == "?next=confirm"


class TestConfirmPage:
    """What the confirm page draws."""

    def test_each_part_changes_through_its_own_link(self, client, named):
        summary = page(client, CONFIRM_URL).select_one("dl.ob-summary")

        assert hrefs(summary) == [
            f"{NAME_URL}?next=confirm",
            f"{NAME_URL}?next=confirm",
            f"{ABOUT_URL}?next=confirm",
        ]

    def test_the_form_confirms_with_a_token_and_back_leads_to_about(
        self, client, named
    ):
        form = page(client, CONFIRM_URL).select_one("form.ob-actions")

        assert form["method"] == "post"
        assert form.select_one("input[name=csrfmiddlewaretoken]") is not None
        assert hrefs(form) == [ABOUT_URL]

    def test_a_person_who_confirmed_can_save_again_but_not_confirm(self, client, named):
        before = page(client, CONFIRM_URL).select_one("form.ob-actions button")
        named.completed = named.started
        named.save(update_fields=["completed"])

        after = page(client, CONFIRM_URL).select_one("form.ob-actions button")

        assert before.get_text(strip=True) != after.get_text(strip=True)

    def test_the_biography_shows_a_dash_only_when_links_are_empty_too(
        self, client, named
    ):
        person = named.person
        person.profile = ""
        person.links = ["https://example.org/lab"]
        person.save(update_fields=["profile", "links"])

        about = page(client, CONFIRM_URL).select("dl.ob-summary > div")[2]

        assert "—" not in about.select_one("dd").get_text()
        assert "https://example.org/lab" in about.select_one("dd").get_text()


class TestConfirmingTwice:
    """Confirming again keeps the time of the first confirmation."""

    def test_the_time_is_not_overwritten(self, client, named):
        client.post(CONFIRM_URL)
        first = Onboarding.objects.get(pk=named.pk).completed

        client.post(CONFIRM_URL)

        assert Onboarding.objects.get(pk=named.pk).completed == first
