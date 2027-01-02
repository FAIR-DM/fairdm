"""Tests for the steps' frame, the name step, finishing later and the index."""

import io
import json
from pathlib import Path

import pytest
from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount, SocialApp
from bs4 import BeautifulSoup
from django.contrib.messages import get_messages
from django.contrib.sites.models import Site
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.template.loader import render_to_string
from django.test import RequestFactory
from django.urls import reverse
from django.utils import timezone
from django_cotton import render_component
from PIL import Image
from waffle.testutils import override_switch

from fairdm.contrib.onboarding import invitations, picker, views
from fairdm.contrib.onboarding.models import Invitation, Onboarding
from fairdm.contrib.onboarding.steps import STEPS
from fairdm.contributors.models import (
    Affiliation,
    ContributorIdentifier,
    Organization,
    Person,
)
from fairdm.contributors.services import registries
from fairdm.contributors.services.registries import (
    Orcid,
    RegistryUnavailable,
    Ror,
    SearchLimitReached,
)
from fairdm.core.vocabularies import (
    ISNI,
    ORCID,
    PERSON_IDENTIFIER_TYPES,
    RESEARCHER_ID,
    ROR,
)
from fairdm.factories import (
    AffiliationFactory,
    ContributorIdentifierFactory,
    OrganizationFactory,
    PersonFactory,
)

pytestmark = pytest.mark.django_db

NAME_URL = "onboarding:name"
ABOUT_URL = "onboarding:about"
CONFIRM_URL = "onboarding:confirm"
AFFILIATIONS_URL = "onboarding:affiliations"
IDENTIFIERS_URL = "onboarding:identifiers"
PROFILES_URL = "onboarding:profiles"
IDENTITY_URL = "onboarding:identity"
GFZ = "04z8jg394"
ORCID_ID = "0000-0002-1825-0097"
RECORDED_ROR = (
    Path(__file__).parents[2] / "test_contributors" / "recorded" / "ror-record.json"
)
HTMX = {"HX-Request": "true"}


@pytest.fixture
def nameless(client):
    """A signed-in person with no name."""
    person = PersonFactory(first_name="", last_name="", name="")
    person.name = ""
    person.save(update_fields=["name"])
    client.force_login(person)
    return person


@pytest.fixture
def named(client, onboarding):
    """A signed-in person who has a name and has saved the name step."""
    onboarding.mark("name")
    client.force_login(onboarding.person)
    return onboarding


def name_post(**changes):
    """Return valid name step data with `changes` applied."""
    data = {
        "given_name": "Lena",
        "family_name": "Hoffmann",
        "public_name": "",
        "others-TOTAL_FORMS": "0",
        "others-INITIAL_FORMS": "0",
    }
    data.update(changes)
    return data


class TestNameStepOpens:
    """Opening the name step."""

    def test_it_starts_a_record_and_offers_sign_out_without_a_name(
        self, client, nameless
    ):
        response = client.get(reverse(NAME_URL))

        assert response.status_code == 200
        assert Onboarding.objects.filter(person=nameless).exists()
        assert response.context["can_finish_later"] is False
        assert response.context["can_sign_out"] is True

    def test_a_named_person_is_offered_finish_later(self, client, named):
        response = client.get(reverse(NAME_URL))

        assert response.context["can_finish_later"] is True
        assert response.context["can_sign_out"] is False

    def test_a_person_with_a_name_who_has_not_saved_the_step_is_offered_sign_out(
        self, client, onboarding
    ):
        client.force_login(onboarding.person)

        response = client.get(reverse(NAME_URL))

        assert response.context["can_finish_later"] is False
        assert response.context["can_sign_out"] is True

    def test_a_person_who_confirmed_is_offered_the_portal_instead(self, client, named):
        named.completed = named.started
        named.save(update_fields=["completed"])

        response = client.get(reverse(NAME_URL))

        assert response.status_code == 200
        assert response.context["can_finish_later"] is False
        assert response.context["completed"] is True

    def test_no_step_after_the_name_opens_without_a_name(self, client, nameless):
        response = client.get(reverse(NAME_URL))

        run = response.context["run"]
        assert [step["can_open"] for step in run if step["state"] != "current"] == [
            False,
            False,
            False,
            False,
            False,
        ]

    def test_the_first_step_has_no_back_address(self, client, nameless):
        response = client.get(reverse(NAME_URL))

        assert response.context["back_url"] is None
        assert (response.context["number"], response.context["total"]) == (1, 6)

    def test_the_form_is_filled_with_what_is_stored(self, client, named):
        person = named.person
        person.first_name, person.last_name = "Lena", "Hoffmann"
        person.alternative_names = ["Lena Meyer"]
        person.save()

        response = client.get(reverse(NAME_URL))

        assert response.context["form"].initial["given_name"] == "Lena"
        other = response.context["others"].forms[0]
        assert other.initial == {"given_name": "Lena", "family_name": "Meyer"}


class TestNameStepSaves:
    """Posting the name step."""

    def test_it_stores_the_names_and_goes_on(self, client, nameless):
        response = client.post(
            reverse(NAME_URL),
            name_post(
                **{
                    "others-TOTAL_FORMS": "1",
                    "others-0-given_name": "Lena",
                    "others-0-family_name": "Meyer",
                }
            ),
        )

        nameless.refresh_from_db()
        assert (nameless.first_name, nameless.last_name) == ("Lena", "Hoffmann")
        assert nameless.name == "Lena Hoffmann"
        assert nameless.alternative_names == ["Lena Meyer"]
        assert nameless.onboarding.done == ["name"]
        assert response.status_code == 302
        assert response.url == reverse(AFFILIATIONS_URL)

    def test_a_public_name_is_kept_when_given(self, client, nameless):
        client.post(reverse(NAME_URL), name_post(public_name="Dr L. Hoffmann"))

        nameless.refresh_from_db()
        assert nameless.name == "Dr L. Hoffmann"
        assert nameless.last_name == "Hoffmann"

    def test_a_single_name_is_stored_as_the_given_name(self, client, nameless):
        client.post(reverse(NAME_URL), name_post(given_name="Plato", single_name="on"))

        nameless.refresh_from_db()
        assert (nameless.first_name, nameless.last_name) == ("Plato", "")
        assert nameless.name == "Plato"
        assert nameless.onboarding.single_name is True

    def test_eleven_other_names_are_refused_and_nothing_is_stored(
        self, client, nameless
    ):
        rows = {"others-TOTAL_FORMS": "11"}
        for number in range(11):
            rows[f"others-{number}-given_name"] = "Lena"
            rows[f"others-{number}-family_name"] = f"Meyer{number}"

        response = client.post(reverse(NAME_URL), name_post(**rows))

        nameless.refresh_from_db()
        assert response.status_code == 200
        assert response.context["others"].non_form_errors()
        assert response.context["others"].forms[10].data["others-10-family_name"] == (
            "Meyer10"
        )
        assert (nameless.name, nameless.alternative_names) == ("", [])
        assert "name" not in nameless.onboarding.done

    def test_a_removed_row_is_not_stored(self, client, nameless):
        client.post(
            reverse(NAME_URL),
            name_post(
                **{
                    "others-TOTAL_FORMS": "2",
                    "others-0-given_name": "Lena",
                    "others-0-family_name": "Meyer",
                    "others-1-given_name": "Gone",
                    "others-1-family_name": "Name",
                    "others-1-DELETE": "on",
                }
            ),
        )

        nameless.refresh_from_db()
        assert nameless.alternative_names == ["Lena Meyer"]

    def test_a_refused_form_is_shown_again_and_stores_nothing(self, client, nameless):
        response = client.post(
            reverse(NAME_URL), name_post(given_name="", public_name="Kept")
        )

        assert response.status_code == 200
        assert response.context["form"].data["public_name"] == "Kept"
        assert "given_name" in response.context["form"].errors
        assert "others" in response.context
        nameless.refresh_from_db()
        assert nameless.name == ""
        assert nameless.onboarding.done == []


class TestFinishLater:
    """Leaving the steps to pick them up again."""

    def test_a_named_person_goes_home_with_a_message(self, client, named):
        response = client.post(reverse("onboarding:later"))

        assert response.status_code == 302
        assert response.url == reverse("home")
        assert [m.level_tag for m in get_messages(response.wsgi_request)] == ["info"]

    def test_a_person_with_no_name_goes_back_to_the_name_step(self, client, nameless):
        response = client.post(reverse("onboarding:later"))

        assert response.url == reverse(NAME_URL)

    def test_a_get_is_refused(self, client, named):
        response = client.get(reverse("onboarding:later"))

        assert response.status_code == 405


class TestStepsIndex:
    """Where /welcome/ sends a person."""

    def test_a_person_who_confirmed_goes_to_the_dashboard(self, client, named):
        named.completed = named.started
        named.save(update_fields=["completed"])

        response = client.get(reverse("onboarding:index"))

        assert response.url == reverse("home")

    def test_a_person_part_way_goes_to_the_first_step_not_done(self, client, nameless):
        response = client.get(reverse("onboarding:index"))

        assert response.url == reverse(NAME_URL)


class TestSignedOut:
    """Every address of the steps needs a signed-in person."""

    @pytest.mark.parametrize(
        "url_name", ["onboarding:index", NAME_URL, "onboarding:later"]
    )
    def test_a_visitor_is_sent_to_sign_in(self, client, url_name):
        response = client.get(reverse(url_name))

        assert response.status_code == 302
        assert reverse("account_login") in response.url


class TestNameStepFields:
    """What the name page's fields carry for the person."""

    def test_each_field_has_a_label_and_no_label_says_optional(self, client, nameless):
        response = client.get(reverse(NAME_URL))
        form = response.context["form"]

        for name, field in form.fields.items():
            assert field.label, name
            assert "optional" not in str(field.label).lower(), name

    def test_no_required_marker_is_drawn_on_any_name(self, client, nameless):
        labels = {
            label["for"]: label.get_text()
            for label in page(client, reverse(NAME_URL)).find_all(
                "label", attrs={"for": True}
            )
        }

        assert not [text for text in labels.values() if "*" in text]
        assert not [text for text in labels.values() if "optional" in text.lower()]

    def test_an_error_is_tied_to_its_field(self, client, nameless):
        response = client.post(reverse(NAME_URL), name_post(given_name=""))
        html = response.content.decode()

        assert 'aria-invalid="true"' in html
        assert "id_given_name_error" in html


def png(name="me.png"):
    """Return a small square PNG upload."""
    buffer = io.BytesIO()
    Image.new("RGB", (32, 32), "teal").save(buffer, "PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")


def about_post(**changes):
    """Return valid about step data with `changes` applied."""
    data = {
        "profile": "I study lakes.",
        "links-TOTAL_FORMS": "2",
        "links-INITIAL_FORMS": "0",
        "links-0-url": "example.org/lab",
        "links-1-url": "https://example.org/me",
    }
    data.update(changes)
    return data


class TestAboutStepOpens:
    """Opening the about step."""

    def test_a_named_person_can_open_it_and_back_goes_to_the_step_before(
        self, client, named
    ):
        response = client.get(reverse(ABOUT_URL))

        assert response.status_code == 200
        assert response.context["back_url"] == reverse(PROFILES_URL)
        assert (response.context["number"], response.context["total"]) == (5, 6)

    def test_the_run_offers_about_to_a_named_person(self, named):
        run = named.run_of_steps("name")

        assert [step["can_open"] for step in run] == [True] * 6

    def test_a_person_without_a_name_is_sent_to_the_name_step(self, client, nameless):
        response = client.get(reverse(ABOUT_URL))

        assert response.status_code == 302
        assert response.url == reverse(NAME_URL)
        assert [s["can_open"] for s in nameless.onboarding.run_of_steps("name")][
            1
        ] is False

    def test_the_form_and_links_are_filled_with_what_is_stored(self, client, named):
        person = named.person
        person.profile = "Lakes."
        person.links = ["https://example.org/a", "http://example.org/b"]
        person.save()

        response = client.get(reverse(ABOUT_URL))

        assert response.context["form"].instance.profile == "Lakes."
        links = response.context["links"]
        assert [f.initial["url"] for f in links.forms] == [
            "example.org/a",
            "http://example.org/b",
        ]
        assert links.max_num == 3


class TestAboutStepSaves:
    """Posting the about step."""

    def test_it_stores_the_image_biography_and_links_and_goes_on(
        self, client, named, settings, tmp_path
    ):
        settings.MEDIA_ROOT = tmp_path

        response = client.post(reverse(ABOUT_URL), about_post(image=png()))

        person = named.person
        person.refresh_from_db()
        assert person.image
        assert person.profile == "I study lakes."
        assert person.links == ["https://example.org/lab", "https://example.org/me"]
        assert "about" in person.onboarding.done
        assert "about" not in person.onboarding.skipped
        assert response.status_code == 302
        assert response.url == reverse(CONFIRM_URL)

    def test_a_removed_or_empty_row_is_not_stored(self, client, named):
        data = about_post(
            **{"links-TOTAL_FORMS": "3", "links-2-url": "", "links-0-DELETE": "on"}
        )

        client.post(reverse(ABOUT_URL), data)

        named.person.refresh_from_db()
        assert named.person.links == ["https://example.org/me"]

    def test_a_refused_form_is_shown_again_and_stores_nothing(self, client, named):
        data = about_post(**{"links-0-url": "http://example.org"})

        response = client.post(reverse(ABOUT_URL), data)

        assert response.status_code == 200
        assert response.context["form"].data["profile"] == "I study lakes."
        assert response.context["links"].forms[0].data["links-0-url"] == (
            "http://example.org"
        )
        person = named.person
        stored = person.profile
        person.refresh_from_db()
        assert (person.profile, person.links) == (stored, [])
        assert "about" not in person.onboarding.done

    def test_a_fourth_link_is_refused(self, client, named):
        data = about_post(**{"links-TOTAL_FORMS": "4"})
        data.update({"links-2-url": "https://a.org", "links-3-url": "https://b.org"})

        response = client.post(reverse(ABOUT_URL), data)

        assert response.status_code == 200
        named.person.refresh_from_db()
        assert named.person.links == []

    def test_more_than_three_stored_links_are_all_kept(self, client, named):
        stored = [f"https://example.org/{i}" for i in range(5)]
        person = named.person
        person.links = stored
        person.save()
        data = {"profile": "", "links-TOTAL_FORMS": "5", "links-INITIAL_FORMS": "5"}
        data.update({f"links-{i}-url": url for i, url in enumerate(stored)})

        response = client.post(reverse(ABOUT_URL), data)

        person.refresh_from_db()
        assert response.status_code == 302
        assert person.links == stored


class TestAboutStepSkip:
    """Skipping the about step."""

    def test_skip_stores_nothing_marks_the_step_skipped_and_goes_on(
        self, client, named
    ):
        response = client.post(reverse(ABOUT_URL), about_post(action="skip"))

        person = named.person
        stored = person.profile
        person.refresh_from_db()
        assert (person.profile, person.links) == (stored, [])
        assert "about" in person.onboarding.done
        assert "about" in person.onboarding.skipped
        assert response.status_code == 302
        assert response.url == reverse(CONFIRM_URL)

    def test_a_get_never_skips(self, client, named):
        client.get(reverse(ABOUT_URL), {"action": "skip"})

        stored = Onboarding.objects.get(pk=named.pk)
        assert "about" not in stored.done
        assert "about" not in stored.skipped


class TestSkipFollowsTheStep:
    """Skip is offered, and taken, only on a step whose flag lets it be skipped."""

    @pytest.fixture
    def about_not_skippable(self, monkeypatch):
        from dataclasses import replace

        from fairdm.contrib.onboarding import views

        steps = tuple(
            replace(step, skippable=False) if step.key == "about" else step
            for step in views.STEPS
        )
        monkeypatch.setattr(views, "STEPS", steps)

    def test_a_skippable_step_offers_skip(self, client, named):
        page = BeautifulSoup(client.get(reverse(ABOUT_URL)).content, "html.parser")

        assert page.select_one('button[name="action"][value="skip"]') is not None
        assert "can be skipped" in page.select_one(".ob-eyebrow").get_text()

    def test_a_step_that_cannot_be_skipped_offers_no_skip_and_refuses_one(
        self, client, named, about_not_skippable
    ):
        page = BeautifulSoup(client.get(reverse(ABOUT_URL)).content, "html.parser")
        client.post(reverse(ABOUT_URL), about_post(action="skip"))

        assert page.select_one('button[name="action"][value="skip"]') is None
        assert "can be skipped" not in page.select_one(".ob-eyebrow").get_text()
        assert "about" not in Onboarding.objects.get(pk=named.pk).skipped


class TestAboutStepFields:
    """What the about page's fields carry for the person."""

    def test_each_field_has_a_label_and_no_label_says_optional(self, client, named):
        response = client.get(reverse(ABOUT_URL))
        form = response.context["form"]

        for name, field in form.fields.items():
            assert field.label, name
            assert "optional" not in str(field.label).lower(), name

    def test_a_link_error_is_tied_to_its_field(self, client, named):
        data = about_post(**{"links-0-url": "http://example.org"})
        html = client.post(reverse(ABOUT_URL), data).content.decode()

        assert 'aria-invalid="true"' in html


class TestConfirmStepOpens:
    """Opening the confirm step."""

    def test_it_shows_the_public_name_other_names_biography_and_links(
        self, client, named
    ):
        person = named.person
        person.alternative_names = ["L. Hoffmann", "Lena H."]
        person.profile = "I study lakes."
        person.links = ["https://example.org/lab"]
        person.save(update_fields=["alternative_names", "profile", "links"])

        response = client.get(reverse(CONFIRM_URL))

        assert response.status_code == 200
        html = response.content.decode()
        for value in (person.name, "L. Hoffmann, Lena H.", "I study lakes."):
            assert value in html
        assert "https://example.org/lab" in html

    def test_each_empty_value_shows_a_dash_and_never_none(self, client, named):
        person = named.person
        person.alternative_names = []
        person.profile = ""
        person.links = []
        person.save(update_fields=["alternative_names", "profile", "links"])

        html = client.get(reverse(CONFIRM_URL)).content.decode()

        assert html.count("\u2014") >= 2
        assert "None" not in html

    def test_each_part_has_a_change_link_that_returns_here(self, client, named):
        html = client.get(reverse(CONFIRM_URL)).content.decode()

        assert f"{reverse(NAME_URL)}?next=confirm" in html
        assert f"{reverse(ABOUT_URL)}?next=confirm" in html

    def test_it_counts_as_the_last_of_the_steps(self, client, named):
        response = client.get(reverse(CONFIRM_URL))

        assert (response.context["number"], response.context["total"]) == (6, 6)
        assert response.context["back_url"] == reverse(ABOUT_URL)

    def test_a_get_records_nothing(self, client, named):
        client.get(reverse(CONFIRM_URL))

        named.refresh_from_db()
        assert named.completed is None


class TestConfirmStepConfirms:
    """Posting the confirm step."""

    def test_it_records_completed_adds_a_message_and_goes_to_the_dashboard(
        self, client, named
    ):
        person = named.person
        before = (person.is_active, person.is_claimed, person.name, person.profile)

        response = client.post(reverse(CONFIRM_URL))

        named.refresh_from_db()
        person.refresh_from_db()
        assert named.completed is not None
        assert response.status_code == 302
        assert response.url == reverse("home")
        assert len(list(get_messages(response.wsgi_request))) == 1
        assert before == (
            person.is_active,
            person.is_claimed,
            person.name,
            person.profile,
        )

    def test_a_person_with_no_name_is_sent_to_the_name_step_and_not_completed(
        self, client, nameless
    ):
        response = client.post(reverse(CONFIRM_URL))

        assert response.url == reverse(NAME_URL)
        assert Onboarding.objects.get(person=nameless).completed is None

    def test_confirming_again_goes_to_the_dashboard(self, client, named):
        client.post(reverse(CONFIRM_URL))
        response = client.post(reverse(CONFIRM_URL))

        assert response.url == reverse("home")

    def test_a_step_opens_after_confirming_with_a_way_back_to_the_portal(
        self, client, named
    ):
        client.post(reverse(CONFIRM_URL))

        response = client.get(reverse(ABOUT_URL))

        assert response.status_code == 200
        assert response.context["completed"] is True
        assert response.context["can_finish_later"] is False


class TestStepsGoOnToConfirm:
    """The confirm step is what comes after the last step."""

    def test_the_about_step_goes_on_to_confirm(self, client, named):
        response = client.post(reverse(ABOUT_URL), about_post())

        assert response.url == reverse(CONFIRM_URL)

    def test_the_index_sends_a_person_with_every_step_done_to_confirm(
        self, client, named
    ):
        named.mark("affiliations")
        named.mark("identifiers")
        named.mark("profiles")
        named.mark("about")

        response = client.get(reverse("onboarding:index"))

        assert response.url == reverse(CONFIRM_URL)

    def test_the_run_lists_confirm_as_the_sixth_step(self, named):
        run = named.run_of_steps("confirm")

        assert [step["url_name"] for step in run][-1] == CONFIRM_URL
        assert run[-1]["state"] == "current"
        assert len(run) == 6

    def test_confirming_is_listed_once_in_what_is_left(self, named):
        status = Onboarding.objects.status_for(named.person)

        urls = [part["url_name"] for part in status["parts"]]
        assert urls == [IDENTIFIERS_URL, AFFILIATIONS_URL, CONFIRM_URL]
        assert (status["done"], status["total"]) == (1, 4)


class TestChangeAndReturn:
    """A step opened from the confirm step returns to it."""

    def test_saving_the_name_step_returns_to_confirm(self, client, named):
        response = client.post(f"{reverse(NAME_URL)}?next=confirm", name_post())

        assert response.url == reverse(CONFIRM_URL)

    def test_saving_the_about_step_returns_to_confirm(self, client, named):
        response = client.post(f"{reverse(ABOUT_URL)}?next=confirm", about_post())

        assert response.url == reverse(CONFIRM_URL)

    def test_skipping_the_about_step_returns_to_confirm(self, client, named):
        response = client.post(
            f"{reverse(ABOUT_URL)}?next=confirm", about_post(action="skip")
        )

        assert response.url == reverse(CONFIRM_URL)

    def test_the_form_keeps_the_query_through_a_refused_post(self, client, named):
        url = f"{reverse(NAME_URL)}?next=confirm"

        response = client.post(url, name_post(given_name=""))

        assert response.status_code == 200
        assert 'action="?next=confirm"' in response.content.decode()

    def test_the_form_has_no_query_without_it(self, client, named):
        html = client.get(reverse(NAME_URL)).content.decode()

        assert "next=confirm" not in html

    @pytest.mark.parametrize("value", ["anything-else", "https://elsewhere"])
    def test_any_other_value_is_ignored(self, client, named, value):
        response = client.post(
            reverse(NAME_URL), name_post(), QUERY_STRING=f"next={value}"
        )

        assert response.url == reverse(AFFILIATIONS_URL)


def page(client, url):
    """Open ``url`` and return the page parsed."""
    response = client.get(url)
    assert response.status_code == 200
    return BeautifulSoup(response.content.decode(), "html.parser")


def hrefs(node):
    """Return the address of every link inside ``node``."""
    return [a["href"] for a in node.find_all("a", href=True)]


class TestFrameBar:
    """The bar above the card offers one way out."""

    def test_a_named_person_has_a_form_that_finishes_later(self, client, named):
        bar = page(client, reverse(NAME_URL)).select_one("header.ob-bar")

        assert [form["action"] for form in bar.select("form")] == [
            reverse("onboarding:later")
        ]
        assert bar.select_one("form input[name=csrfmiddlewaretoken]") is not None

    def test_a_person_with_no_name_has_a_form_that_signs_out(self, client, nameless):
        bar = page(client, reverse(NAME_URL)).select_one("header.ob-bar")

        assert [form["action"] for form in bar.select("form")] == [
            reverse("account_logout")
        ]
        assert bar.select_one("form input[name=csrfmiddlewaretoken]") is not None

    def test_a_person_who_confirmed_has_a_link_to_the_portal(self, client, named):
        named.completed = named.started
        named.save(update_fields=["completed"])

        bar = page(client, reverse(NAME_URL)).select_one("header.ob-bar")

        assert bar.select("form") == []
        assert hrefs(bar).count(reverse("home")) == 2

    def test_the_logo_leads_home(self, client, nameless):
        bar = page(client, reverse(NAME_URL)).select_one("header.ob-bar")

        assert hrefs(bar) == [reverse("home")]

    def test_the_onboarding_styles_are_linked(self, client, nameless):
        sheets = [
            link["href"]
            for link in page(client, reverse(NAME_URL)).select("link[rel=stylesheet]")
        ]

        assert any(href.endswith("onboarding/onboarding.css") for href in sheets)


class TestFrameRun:
    """The run of steps, and the bar that stands for it on a narrow screen."""

    def test_a_named_person_can_open_the_steps_from_the_run(self, client, named):
        run = page(client, reverse(NAME_URL)).select_one("nav.ob-steps-wide")

        assert reverse(ABOUT_URL) in hrefs(run)

    def test_a_person_with_no_name_has_no_link_to_a_later_step(self, client, nameless):
        run = page(client, reverse(NAME_URL)).select_one("nav.ob-steps-wide")

        assert run is not None
        assert hrefs(run) == []

    def test_the_narrow_bar_counts_the_steps(self, client, nameless):
        bar = page(client, reverse(NAME_URL)).select_one(".ob-steps-narrow progress")

        assert (bar["value"], bar["max"]) == ("1", "6")


class TestNamePage:
    """What the name page draws around its fields."""

    def test_the_form_carries_its_fields_other_names_and_token(self, client, nameless):
        form = page(client, reverse(NAME_URL)).select_one("form#name-form")

        assert form.select_one("input[name=given_name]") is not None
        assert form.select_one("input[name=others-TOTAL_FORMS]") is not None
        assert form.select_one("input[name=csrfmiddlewaretoken]") is not None

    def test_the_form_hands_what_is_stored_to_the_preview(self, client, named):
        named.person.first_name = "Lena"
        named.person.save(update_fields=["first_name"])

        form = page(client, reverse(NAME_URL)).select_one("form#name-form")

        assert form["x-data"].startswith("obName('Lena'")

    def test_the_form_posts_to_itself_unless_it_returns_to_confirm(self, client, named):
        assert (
            not page(client, reverse(NAME_URL))
            .select_one("form#name-form")
            .has_attr("action")
        )
        returning = page(client, f"{reverse(NAME_URL)}?next=confirm")

        assert returning.select_one("form#name-form")["action"] == "?next=confirm"


class TestAboutPage:
    """What the about page draws around its fields."""

    def test_the_form_takes_a_file_and_carries_its_fields_links_and_token(
        self, client, named
    ):
        form = page(client, reverse(ABOUT_URL)).select_one("form#about-form")

        assert form["enctype"] == "multipart/form-data"
        assert form.select_one("textarea[name=profile]") is not None
        assert form.select_one("input[name=links-TOTAL_FORMS]") is not None
        assert form.select_one("input[name=csrfmiddlewaretoken]") is not None

    def test_skipping_is_a_submit_that_sends_the_skip_action(self, client, named):
        form = page(client, reverse(ABOUT_URL)).select_one("form#about-form")

        skip = form.select_one("button[type=submit][name=action]")

        assert skip["value"] == "skip"
        assert skip.has_attr("formnovalidate")

    def test_back_leads_to_the_name_step(self, client, named):
        form = page(client, reverse(ABOUT_URL)).select_one("form#about-form")

        assert hrefs(form) == [reverse(PROFILES_URL)]

    def test_the_form_posts_to_itself_unless_it_returns_to_confirm(self, client, named):
        assert (
            not page(client, reverse(ABOUT_URL))
            .select_one("form#about-form")
            .has_attr("action")
        )
        returning = page(client, f"{reverse(ABOUT_URL)}?next=confirm")

        assert returning.select_one("form#about-form")["action"] == "?next=confirm"


class TestConfirmPage:
    """What the confirm page draws."""

    def test_each_part_changes_through_its_own_link(self, client, named):
        summary = page(client, reverse(CONFIRM_URL)).select_one("dl.ob-summary")

        assert hrefs(summary) == [
            f"{reverse(NAME_URL)}?next=confirm",
            f"{reverse(NAME_URL)}?next=confirm",
            f"{reverse(AFFILIATIONS_URL)}?next=confirm",
            f"{reverse(IDENTIFIERS_URL)}?next=confirm",
            f"{reverse(IDENTIFIERS_URL)}?next=confirm",
            f"{reverse(ABOUT_URL)}?next=confirm",
        ]

    def test_the_form_confirms_with_a_token_and_back_leads_to_about(
        self, client, named
    ):
        form = page(client, reverse(CONFIRM_URL)).select_one("form.ob-actions")

        assert form["method"] == "post"
        assert form.select_one("input[name=csrfmiddlewaretoken]") is not None
        assert hrefs(form) == [reverse(ABOUT_URL)]

    def test_a_person_who_confirmed_can_save_again_but_not_confirm(self, client, named):
        before = page(client, reverse(CONFIRM_URL)).select_one("form.ob-actions button")
        named.completed = named.started
        named.save(update_fields=["completed"])

        after = page(client, reverse(CONFIRM_URL)).select_one("form.ob-actions button")

        assert before.get_text(strip=True) != after.get_text(strip=True)

    def test_the_biography_shows_a_dash_only_when_links_are_empty_too(
        self, client, named
    ):
        person = named.person
        person.profile = ""
        person.links = ["https://example.org/lab"]
        person.save(update_fields=["profile", "links"])

        about = page(client, reverse(CONFIRM_URL)).select("dl.ob-summary > div")[5]

        assert "—" not in about.select_one("dd").get_text()
        assert "https://example.org/lab" in about.select_one("dd").get_text()


class TestConfirmingTwice:
    """Confirming again keeps the time of the first confirmation."""

    def test_the_time_is_not_overwritten(self, client, named):
        client.post(reverse(CONFIRM_URL))
        first = Onboarding.objects.get(pk=named.pk).completed

        client.post(reverse(CONFIRM_URL))

        assert Onboarding.objects.get(pk=named.pk).completed == first


@pytest.fixture
def ror_says(monkeypatch):
    """Make ROR answer a request for a record with the recorded one, or fail."""

    def say(outcome="recorded"):
        def data(self, identifier):
            if outcome == "unavailable":
                raise RegistryUnavailable("down")
            if self.identifier_in(identifier) is None or outcome is None:
                return None
            return json.loads(RECORDED_ROR.read_text())

        monkeypatch.setattr(Ror, "data", data)

    say()
    return say


def date_parts(**dates):
    """Return the posted parts of partial dates given as ISO text, by field name."""
    data = {}
    for name, value in dates.items():
        year, month, day = [*value.split("-"), "", ""][:3]
        data |= {f"{name}_year": year, f"{name}_month": month, f"{name}_day": day}
    return data


def add_post(**changes):
    """Return valid data for adding an organization by its portal ID, with changes."""
    dates = {name: changes.pop(name, "") for name in ("start", "end")}
    return {"action": "add", "department": "", **changes, **date_parts(**dates)}


def add(client, **changes):
    """Post the add action as htmx does, and return the response."""
    return client.post(reverse(AFFILIATIONS_URL), add_post(**changes), headers=HTMX)


def affiliation_to(person, organization):
    return Affiliation.objects.get(person=person, organization=organization)


class TestAffiliationsStepOpens:
    def test_it_is_the_second_step_and_draws_the_picker_open(self, client, named):
        response = client.get(reverse(AFFILIATIONS_URL))

        assert response.status_code == 200
        assert (response.context["number"], response.context["total"]) == (2, 6)
        soup = BeautifulSoup(response.content, "html.parser")
        assert soup.select_one("[data-contrib-affiliation-step] input[name=aq]")
        assert soup.select_one("#contrib-affiliation-results")

    def test_back_leads_to_the_name_step_and_about_follows(self, client, named):
        response = client.get(reverse(AFFILIATIONS_URL))

        assert response.context["back_url"] == reverse(NAME_URL)
        assert response.context["view"].next_url() == reverse(IDENTIFIERS_URL)

    def test_a_person_without_a_name_is_sent_to_the_name_step(self, client, nameless):
        response = client.get(reverse(AFFILIATIONS_URL))

        assert response.status_code == 302
        assert response.url == reverse(NAME_URL)

    def test_a_visitor_is_sent_to_sign_in(self, client, db):
        response = client.get(reverse(AFFILIATIONS_URL))

        assert response.status_code == 302
        assert "login" in response.url

    def test_the_stages_return_the_pickers_parts_without_the_frame(self, client, named):
        organization = OrganizationFactory(name="Zebra Lab")
        url = reverse(AFFILIATIONS_URL) + "?x=1"

        results = client.get(url, {"x": "1", "stage": "results", "aq": "Zebra"})
        search = client.get(url, {"x": "1", "stage": "search"})

        assert str(organization.uuid) in results.content.decode()
        assert b"<html" not in results.content
        soup = BeautifulSoup(search.content, "html.parser")
        assert soup.select_one("input[name=aq][hx-get]")
        assert b"<html" not in search.content

    def test_the_search_asks_for_the_results_of_this_step(self, client, named):
        response = client.get(reverse(AFFILIATIONS_URL), {"stage": "search"})

        soup = BeautifulSoup(response.content, "html.parser")
        asked = soup.select_one("input[name=aq]")["hx-get"]
        assert asked.startswith(reverse(AFFILIATIONS_URL))
        assert asked.endswith("&stage=results")


class TestAffiliationsStepDetails:
    def details(self, client, **picked):
        return client.get(reverse(AFFILIATIONS_URL), {"stage": "details", **picked})

    def soup(self, response):
        return BeautifulSoup(response.content, "html.parser")

    def test_a_portal_organization_is_carried_by_its_uuid(self, client, named):
        organization = OrganizationFactory()

        response = self.details(client, org=organization.uuid)

        soup = self.soup(response)
        assert soup.select_one(f"input[name=org][value='{organization.uuid}']")
        assert "type" not in response.context["form"].fields

    def test_an_unknown_organization_is_not_found(self, client, named):
        assert self.details(client, org="not-a-uuid").status_code == 404
        assert self.details(client, org="missing").status_code == 404

    def test_a_ror_pick_is_fetched_and_carried_by_its_id(self, client, named, ror_says):
        response = self.details(client, ror=GFZ)

        soup = self.soup(response)
        assert soup.select_one("input[name=ror]")["value"].endswith(GFZ)
        assert "type" not in response.context["form"].fields

    @pytest.mark.parametrize("outcome", ["unavailable", None])
    def test_a_ror_pick_that_cannot_be_fetched_asks_to_try_again(
        self, client, named, ror_says, outcome
    ):
        ror_says(outcome)

        response = self.details(client, ror=GFZ)

        assert response.status_code == 200
        assert response.context["retry"] is True
        assert self.soup(response).select_one("[data-retry]")

    def test_a_ror_pick_past_the_search_limit_asks_to_try_again(
        self, client, named, ror_says, monkeypatch
    ):
        def refuse(user):
            raise SearchLimitReached("too often")

        monkeypatch.setattr(views, "count_search", refuse)

        response = self.details(client, ror=GFZ)

        assert response.context["retry"] is True

    def test_a_malformed_ror_id_is_never_asked_for(self, client, named, monkeypatch):
        def refuse(*args, **kwargs):
            raise AssertionError("ROR was asked")

        monkeypatch.setattr(registries, "ask", refuse)

        response = self.details(client, ror="not a ror id")

        assert response.context["retry"] is True

    def test_a_name_asks_for_the_type_and_city(self, client, named):
        response = self.details(client, org_name="Open Lab")

        soup = self.soup(response)
        assert soup.select_one("input[name=org_name][value='Open Lab']")
        assert {"type", "city"} <= set(response.context["form"].fields)
        assert response.context["form"]["type"].value() == "other"

    def test_the_details_of_an_orcid_pick_start_the_form(self, client, named, ror_says):
        response = self.details(
            client, ror=GFZ, start="2019-05", end="2021", department="Geology"
        )

        form = response.context["form"]
        assert form["start"].value() == "2019-05"
        assert form["end"].value() == "2021"
        assert form["department"].value() == "Geology"

    def test_a_first_affiliation_is_not_asked_whether_it_is_primary(
        self, client, named
    ):
        organization = OrganizationFactory()
        assert (
            "main"
            not in self.details(client, org=organization.uuid).context["form"].fields
        )

        AffiliationFactory(person=named.person, organization=OrganizationFactory())

        assert (
            "main" in self.details(client, org=organization.uuid).context["form"].fields
        )


class TestAffiliationsStepKeepsTheWayBack:
    def test_the_details_form_posts_to_the_step_with_its_query(self, client, named):
        organization = OrganizationFactory()

        response = client.get(
            reverse(AFFILIATIONS_URL),
            {"stage": "details", "org": organization.uuid, "next": "confirm"},
        )

        posted = BeautifulSoup(response.content, "html.parser").select_one(
            "form#ob-affiliation-add"
        )["hx-post"]
        assert posted == f"{reverse(AFFILIATIONS_URL)}?next=confirm"

    def test_adding_through_the_details_form_returns_to_the_step_with_the_query(
        self, client, named
    ):
        organization = OrganizationFactory()
        details = client.get(
            reverse(AFFILIATIONS_URL),
            {"stage": "details", "org": organization.uuid, "next": "confirm"},
        )
        posted = BeautifulSoup(details.content, "html.parser").select_one(
            "form#ob-affiliation-add"
        )["hx-post"]

        response = client.post(posted, add_post(org=organization.uuid), headers=HTMX)

        assert response["HX-Redirect"] == f"{reverse(AFFILIATIONS_URL)}?next=confirm"


class TestAffiliationsStepAddsAPortalOrganization:
    def test_the_first_affiliation_is_a_primary_member_and_goes_back_to_the_step(
        self, client, named
    ):
        organization = OrganizationFactory()

        response = add(
            client,
            org=organization.uuid,
            department="Geochemistry",
            start="2019",
            end="",
        )

        assert response.status_code == 200
        assert response.content == b""
        assert response["HX-Redirect"] == reverse(AFFILIATIONS_URL)
        affiliation = affiliation_to(named.person, organization)
        assert affiliation.type == Affiliation.MembershipType.MEMBER
        assert affiliation.is_primary is True
        assert affiliation.department == "Geochemistry"
        assert str(affiliation.start_date) == "2019"
        assert len(get_messages(response.wsgi_request)) == 1

    def test_an_organization_with_managers_holds_it_pending(self, client, named):
        organization = OrganizationFactory()
        AffiliationFactory(
            organization=organization, type=Affiliation.MembershipType.OWNER
        )

        add(client, org=organization.uuid)

        affiliation = affiliation_to(named.person, organization)
        assert affiliation.type == Affiliation.MembershipType.PENDING

    def test_a_later_affiliation_is_not_primary_unless_asked(self, client, named):
        first = AffiliationFactory(person=named.person, is_primary=True)
        second, third = OrganizationFactory(), OrganizationFactory()

        add(client, org=second.uuid)
        add(client, org=third.uuid, main="on")

        assert affiliation_to(named.person, second).is_primary is False
        assert affiliation_to(named.person, third).is_primary is True
        first.refresh_from_db()
        assert first.is_primary is False

    def test_an_organization_the_person_already_has_is_refused_in_place(
        self, client, named
    ):
        organization = OrganizationFactory()
        AffiliationFactory(person=named.person, organization=organization)

        response = add(client, org=organization.uuid, department="Again")

        assert response.status_code == 200
        assert "HX-Redirect" not in response
        assert response.context["form"].non_field_errors()
        assert named.person.affiliations.count() == 1

    def test_an_unknown_organization_is_not_found(self, client, named):
        response = add(client, org="not-a-uuid")

        assert response.status_code == 404


class TestAffiliationsStepAddsAnOrcidEntryWithoutRor:
    @pytest.fixture
    def orcid_holds(self, named, monkeypatch):
        """Give the person an ORCID iD whose record lists one entry with no ROR ID."""
        ContributorIdentifierFactory(
            related=named.person, type=ORCID, value="0000-0002-1825-0097"
        )

        def hold(name, **dates):
            entry = {"name": name, "ror": "", "current": True, "start": "", "end": ""}
            entry |= {"department": "", **dates}
            monkeypatch.setattr(Orcid, "affiliations", lambda self, orcid_id: [entry])

        return hold

    def row_url(self, client):
        results = client.get(reverse(AFFILIATIONS_URL), {"x": "1", "stage": "results"})
        soup = BeautifulSoup(results.content, "html.parser")
        return soup.select_one("[data-contrib-orcid-affiliation]")["hx-get"]

    def test_the_group_is_headed_by_the_label_the_step_gives_it(
        self, client, named, orcid_holds
    ):
        orcid_holds("Open Lab")

        response = client.get(reverse(AFFILIATIONS_URL), {"x": "1", "stage": "results"})

        soup = BeautifulSoup(response.content, "html.parser")
        row = soup.select_one("[data-contrib-orcid-affiliation]")
        group = row.find_parent("ul")
        assert group["aria-label"] == response.context["orcid_label"]

    def test_adding_it_makes_no_organization_when_the_portal_holds_the_name(
        self, client, named, orcid_holds
    ):
        held = OrganizationFactory(name="Alfred Wegener Institute")
        orcid_holds("Alfred Wegener Institute", start="2018", end="2020")
        before = Organization.objects.count()
        details = client.get(self.row_url(client))
        picked = BeautifulSoup(details.content, "html.parser").select_one(
            "input[name=org]"
        )["value"]

        response = add(client, org=picked, start="2018", end="2020")

        assert response["HX-Redirect"] == reverse(AFFILIATIONS_URL)
        assert Organization.objects.count() == before
        assert str(affiliation_to(named.person, held).end_date) == "2020"


class TestAffiliationsStepSaysWhenRorCannotBeSearched:
    def results(self, client):
        response = client.get(
            reverse(AFFILIATIONS_URL), {"x": "1", "stage": "results", "aq": "bremen"}
        )
        return BeautifulSoup(response.content, "html.parser")

    def test_a_failed_search_is_marked_and_a_search_that_worked_is_not(
        self, client, named, monkeypatch
    ):
        monkeypatch.setattr(picker, "count_search", lambda user: None)
        monkeypatch.setattr(
            Ror, "search", lambda self, term: {"results": [], "more": False}
        )
        assert not self.results(client).select("[data-ror-unavailable]")

        def refuse(user):
            raise SearchLimitReached("too often")

        monkeypatch.setattr(picker, "count_search", refuse)

        assert len(self.results(client).select("[data-ror-unavailable]")) == 1


class TestAffiliationsStepAddsFromRor:
    def test_the_record_is_fetched_and_the_person_is_not_its_owner(
        self, client, named, ror_says
    ):
        response = add(client, ror=GFZ, department="Section 4.3")

        assert response["HX-Redirect"] == reverse(AFFILIATIONS_URL)
        organization = Organization.objects.get(identifiers__value__endswith=GFZ)
        affiliation = affiliation_to(named.person, organization)
        assert affiliation.type == Affiliation.MembershipType.MEMBER
        assert affiliation.department == "Section 4.3"
        assert not organization.affiliations.owners().exists()

    def test_the_organization_the_portal_holds_under_the_id_is_used(
        self, client, named, ror_says
    ):
        held = OrganizationFactory()
        ContributorIdentifierFactory(
            related=held, type=ROR, value=f"https://ror.org/{GFZ}"
        )

        add(client, ror=GFZ)

        assert affiliation_to(named.person, held)
        assert (
            Organization.objects.filter(identifiers__value__endswith=GFZ).count() == 1
        )

    @pytest.mark.parametrize("outcome", ["unavailable", None])
    def test_a_record_that_cannot_be_fetched_adds_nothing(
        self, client, named, ror_says, outcome
    ):
        ror_says(outcome)
        before = Organization.objects.count()

        response = add(client, ror=GFZ)

        assert response.status_code == 200
        assert response.context["retry"] is True
        assert "HX-Redirect" not in response
        assert Organization.objects.count() == before
        assert not named.person.affiliations.exists()

    def test_a_malformed_id_adds_nothing(self, client, named, ror_says):
        response = add(client, ror="https://evil.example/x")

        assert response.context["retry"] is True
        assert not named.person.affiliations.exists()


class TestAffiliationsStepAddsByName:
    def named_org(self, **changes):
        return {
            "org_name": "Open Lab",
            "type": "nonprofit",
            "city": "Potsdam",
            **changes,
        }

    def test_the_person_owns_the_new_organization(self, client, named):
        response = add(client, **self.named_org(department="Data", start="2018"))

        assert response["HX-Redirect"] == reverse(AFFILIATIONS_URL)
        organization = Organization.objects.get(name="Open Lab")
        assert (organization.type, organization.city) == ("nonprofit", "Potsdam")
        affiliation = affiliation_to(named.person, organization)
        assert affiliation.type == Affiliation.MembershipType.OWNER
        assert affiliation.is_primary is True
        assert (affiliation.department, str(affiliation.start_date)) == ("Data", "2018")

    def test_an_ended_affiliation_to_a_new_organization_is_refused_on_until(
        self, client, named
    ):
        response = add(client, **self.named_org(start="2018", end="2020"))

        assert response.status_code == 200
        assert "end" in response.context["form"].errors
        assert not Organization.objects.filter(name="Open Lab").exists()
        assert not named.person.affiliations.exists()

    def test_no_name_is_a_bad_request(self, client, named):
        response = add(client, org_name="  ")

        assert response.status_code == 400
        assert not named.person.affiliations.exists()

    def test_a_name_too_long_for_an_organization_is_refused_in_place(
        self, client, named
    ):
        longest = Organization._meta.get_field("name").max_length

        response = add(client, **self.named_org(org_name="x" * (longest + 1)))

        assert response.status_code == 200
        assert response.context["form"].non_field_errors()
        assert not Organization.objects.filter(name__startswith="xxx").exists()
        assert not named.person.affiliations.exists()

    def test_a_kind_that_is_not_one_is_refused_in_place(self, client, named):
        response = add(client, **self.named_org(type="spaceship"))

        assert response.status_code == 200
        assert "type" in response.context["form"].errors
        assert not Organization.objects.filter(name="Open Lab").exists()


class TestAffiliationsStepRefusesTheForm:
    @pytest.fixture
    def organization(self):
        return OrganizationFactory()

    def test_a_future_date_is_refused_with_what_was_entered_kept(
        self, client, named, organization
    ):
        future = str(timezone.localdate().year + 1)

        response = add(
            client, org=organization.uuid, department="Geology", start=future
        )

        assert response.status_code == 200
        assert "HX-Redirect" not in response
        form = response.context["form"]
        assert "start" in form.errors
        assert form["department"].value() == "Geology"
        soup = BeautifulSoup(response.content, "html.parser")
        assert soup.select_one(f"input[name=org][value='{organization.uuid}']")
        assert not named.person.affiliations.exists()

    def test_until_before_since_is_refused_on_until(self, client, named, organization):
        response = add(client, org=organization.uuid, start="2020-06", end="2019")

        assert response.status_code == 200
        assert list(response.context["form"].errors) == ["end"]
        assert not named.person.affiliations.exists()

    def test_until_in_the_same_year_as_a_since_to_the_month_is_accepted(
        self, client, named, organization
    ):
        response = add(client, org=organization.uuid, start="2020-06", end="2020")

        assert response["HX-Redirect"] == reverse(AFFILIATIONS_URL)
        affiliation = affiliation_to(named.person, organization)
        assert (str(affiliation.start_date), str(affiliation.end_date)) == (
            "2020-06",
            "2020",
        )
        assert affiliation.is_primary is False


class TestAffiliationsStepContinues:
    def test_continue_with_an_affiliation_marks_the_step_done_and_goes_to_the_next(
        self, client, named
    ):
        AffiliationFactory(person=named.person)

        response = client.post(reverse(AFFILIATIONS_URL), {"action": "continue"})

        assert response.status_code == 302
        assert response.url == reverse(IDENTIFIERS_URL)
        named.refresh_from_db()
        assert "affiliations" in named.done

    def test_continue_with_no_affiliation_and_no_answer_shows_the_page_again(
        self, client, named
    ):
        response = client.post(reverse(AFFILIATIONS_URL), {"action": "continue"})

        assert response.status_code == 400
        assert response.context["error"]
        assert response.templates[0].name == "onboarding/welcome/affiliations.html"
        named.refresh_from_db()
        assert "affiliations" not in named.done

    def test_a_pending_affiliation_counts_for_continue(self, client, named):
        AffiliationFactory(person=named.person, type=Affiliation.MembershipType.PENDING)

        response = client.post(reverse(AFFILIATIONS_URL), {"action": "continue"})

        assert response.status_code == 302

    def test_continue_with_an_affiliation_clears_independent(self, client, named):
        named.independent = True
        named.save()
        AffiliationFactory(person=named.person)

        client.post(reverse(AFFILIATIONS_URL), {"action": "continue"})

        named.refresh_from_db()
        assert named.independent is False

    def test_continue_keeps_the_way_back_to_the_confirm_step(self, client, named):
        AffiliationFactory(person=named.person)

        response = client.post(
            reverse(AFFILIATIONS_URL) + "?next=confirm", {"action": "continue"}
        )

        assert response.url == reverse(CONFIRM_URL)

    def test_independent_sets_the_answer_marks_the_step_and_goes_on(
        self, client, named
    ):
        response = client.post(reverse(AFFILIATIONS_URL), {"action": "independent"})

        assert response.status_code == 302
        assert response.url == reverse(IDENTIFIERS_URL)
        named.refresh_from_db()
        assert named.independent is True
        assert "affiliations" in named.done

    def test_the_independent_button_is_offered_only_with_no_affiliation(
        self, client, named
    ):
        def offers_independent():
            html = client.get(reverse(AFFILIATIONS_URL)).content.decode()
            soup = BeautifulSoup(html, "html.parser")
            return bool(soup.select('button[name="action"][value="independent"]'))

        assert offers_independent() is True

        AffiliationFactory(person=named.person)

        assert offers_independent() is False

    def test_adding_an_organization_clears_independent(self, client, named):
        named.independent = True
        named.save()

        add(client, org=OrganizationFactory().uuid)

        named.refresh_from_db()
        assert named.independent is False

    def test_an_unknown_action_changes_nothing(self, client, named):
        response = client.post(reverse(AFFILIATIONS_URL), {"action": "explode"})

        assert response.status_code == 302
        named.refresh_from_db()
        assert "affiliations" not in named.done

    def test_a_person_without_a_name_cannot_add(self, client, nameless):
        organization = OrganizationFactory()

        response = add(client, org=organization.uuid)

        assert response.url == reverse(NAME_URL)
        assert not nameless.affiliations.exists()


def action_values(response):
    """Return the values of the actions the page offers, in page order."""
    soup = BeautifulSoup(response.content, "html.parser")
    return [
        button["value"]
        for button in soup.select("button[form=ob-affiliation-actions][name=action]")
    ]


def act(client, action, affiliation, query=""):
    """Post one of the list's actions on an affiliation."""
    return client.post(
        reverse(AFFILIATIONS_URL) + query, {"action": f"{action}:{affiliation.pk}"}
    )


class TestAffiliationsStepLists:
    def test_the_rows_are_primary_first_then_current_then_ended_by_name(
        self, client, named
    ):
        person = named.person
        ended = AffiliationFactory(
            person=person,
            organization=OrganizationFactory(name="Aaa ended"),
            end_date="2021",
        )
        other = AffiliationFactory(
            person=person, organization=OrganizationFactory(name="Zzz current")
        )
        pending = AffiliationFactory(
            person=person,
            organization=OrganizationFactory(name="Bbb pending"),
            type=Affiliation.MembershipType.PENDING,
        )
        primary = AffiliationFactory(
            person=person,
            organization=OrganizationFactory(name="Mmm primary"),
            is_primary=True,
        )

        response = client.get(reverse(AFFILIATIONS_URL))

        rows = [a.pk for a in response.context["affiliations"]]
        assert rows == [primary.pk, pending.pk, other.pk, ended.pk]

    def test_the_list_holds_only_the_persons_own(self, client, named):
        AffiliationFactory()
        mine = AffiliationFactory(person=named.person)

        response = client.get(reverse(AFFILIATIONS_URL))

        assert [a.pk for a in response.context["affiliations"]] == [mine.pk]

    def test_a_current_affiliation_that_is_not_primary_offers_all_three(
        self, client, named
    ):
        AffiliationFactory(person=named.person, is_primary=True)
        other = AffiliationFactory(person=named.person)

        response = client.get(reverse(AFFILIATIONS_URL))

        assert f"primary:{other.pk}" in action_values(response)
        assert f"ended:{other.pk}" in action_values(response)
        assert f"remove:{other.pk}" in action_values(response)

    def test_the_primary_offers_end_and_remove_but_not_make_primary(
        self, client, named
    ):
        primary = AffiliationFactory(person=named.person, is_primary=True)

        response = client.get(reverse(AFFILIATIONS_URL))

        assert action_values(response) == [
            f"ended:{primary.pk}",
            f"remove:{primary.pk}",
        ]

    def test_an_ended_affiliation_offers_only_remove(self, client, named):
        ended = AffiliationFactory(person=named.person, end_date="2021")

        response = client.get(reverse(AFFILIATIONS_URL))

        assert action_values(response) == [f"remove:{ended.pk}"]

    def test_the_primary_is_marked_and_no_other_row_is(self, client, named):
        AffiliationFactory(person=named.person, is_primary=True)
        AffiliationFactory(person=named.person)

        response = client.get(reverse(AFFILIATIONS_URL))

        soup = BeautifulSoup(response.content, "html.parser")
        assert len(soup.select("[data-primary-affiliation]")) == 1

    def test_the_section_leads_the_search_with_add_another_only_with_rows(
        self, client, named
    ):
        empty = client.get(reverse(AFFILIATIONS_URL))
        AffiliationFactory(person=named.person)
        listed = client.get(reverse(AFFILIATIONS_URL))

        assert not BeautifulSoup(empty.content, "html.parser").select(
            "#ob-affiliation-actions"
        )
        assert BeautifulSoup(listed.content, "html.parser").select(
            "#ob-affiliation-actions"
        )


class TestAffiliationsStepActions:
    def test_make_primary_moves_the_mark_and_keeps_the_way_back(self, client, named):
        old = AffiliationFactory(person=named.person, is_primary=True)
        new = AffiliationFactory(person=named.person)

        response = act(client, "primary", new, "?next=confirm")

        assert response.status_code == 302
        assert response.url == reverse(AFFILIATIONS_URL) + "?next=confirm"
        old.refresh_from_db()
        new.refresh_from_db()
        assert (old.is_primary, new.is_primary) == (False, True)

    def test_end_records_the_current_year_and_leaves_none_primary(self, client, named):
        primary = AffiliationFactory(person=named.person, is_primary=True)
        other = AffiliationFactory(person=named.person)

        act(client, "ended", primary)

        primary.refresh_from_db()
        other.refresh_from_db()
        assert primary.end_date.year == timezone.now().year
        assert primary.is_primary is False
        assert other.is_primary is False

    def test_remove_deletes_the_affiliation_and_keeps_the_organization(
        self, client, named
    ):
        affiliation = AffiliationFactory(person=named.person)

        act(client, "remove", affiliation)

        assert not Affiliation.objects.filter(pk=affiliation.pk).exists()
        assert Organization.objects.filter(pk=affiliation.organization.pk).exists()

    @pytest.mark.parametrize("action", ["ended", "remove"])
    def test_an_owner_is_refused_with_a_message_and_nothing_changes(
        self, client, named, action
    ):
        owner = AffiliationFactory(
            person=named.person, type=Affiliation.MembershipType.OWNER
        )

        response = act(client, action, owner)

        assert response.status_code == 302
        owner.refresh_from_db()
        assert owner.end_date is None
        assert [m.level_tag for m in get_messages(response.wsgi_request)] == ["error"]

    def test_an_ended_affiliation_cannot_be_made_primary(self, client, named):
        ended = AffiliationFactory(person=named.person, end_date="2021")

        response = act(client, "primary", ended)

        ended.refresh_from_db()
        assert ended.is_primary is False
        assert [m.level_tag for m in get_messages(response.wsgi_request)] == ["error"]

    @pytest.mark.parametrize("action", ["primary", "ended", "remove"])
    def test_another_persons_affiliation_is_not_found_and_unchanged(
        self, client, named, action
    ):
        theirs = AffiliationFactory()

        response = act(client, action, theirs)

        assert response.status_code == 404
        theirs.refresh_from_db()
        assert (theirs.end_date, theirs.is_primary) == (None, False)


class TestReturnToTheEditingPage:
    """A step opened from the editing page returns to it."""

    def test_continuing_with_next_profile_goes_to_the_editing_page(self, client, named):
        AffiliationFactory(person=named.person)

        response = client.post(
            reverse(AFFILIATIONS_URL) + "?next=profile", {"action": "continue"}
        )

        assert response.url == named.person.get_update_url()

    def test_the_independent_answer_with_next_profile_goes_to_the_editing_page(
        self, client, named
    ):
        response = client.post(
            reverse(AFFILIATIONS_URL) + "?next=profile", {"action": "independent"}
        )

        assert response.url == named.person.get_update_url()

    def test_a_person_who_finished_setting_up_goes_to_the_editing_page(
        self, client, named
    ):
        named.completed = named.started
        named.save(update_fields=["completed"])
        AffiliationFactory(person=named.person)

        response = client.post(reverse(AFFILIATIONS_URL), {"action": "continue"})

        assert response.url == named.person.get_update_url()

    def test_the_form_and_back_keep_the_query(self, client, named):
        response = client.get(reverse(AFFILIATIONS_URL) + "?next=profile")

        assert response.context["back_url"] == f"{reverse(NAME_URL)}?next=profile"
        assert 'action="?next=profile"' in response.content.decode()

    def test_the_form_has_no_profile_query_without_it(self, client, named):
        html = client.get(reverse(AFFILIATIONS_URL)).content.decode()

        assert "next=profile" not in html


class TestConfirmPageOrganizations:
    """The where you work line of the confirm page."""

    def row(self, client):
        return page(client, reverse(CONFIRM_URL)).select("dl.ob-summary > div")[2]

    def test_each_current_organization_is_listed_and_the_primary_is_marked(
        self, client, named
    ):
        main = AffiliationFactory(person=named.person, is_primary=True)
        other = AffiliationFactory(person=named.person, is_primary=False)

        row = self.row(client)

        listed = [li.get_text() for li in row.select("dd [data-organization]")]
        assert len(listed) == 2
        assert main.organization.name in listed[0]
        assert other.organization.name in listed[1]
        assert len(row.select("[data-primary]")) == 1
        assert main.organization.name in row.select_one("[data-primary]").parent.text

    def test_the_primary_is_not_marked_when_it_is_the_only_one(self, client, named):
        AffiliationFactory(person=named.person, is_primary=True)

        row = self.row(client)

        assert len(row.select("dd [data-organization]")) == 1
        assert not row.select("[data-primary]")

    def test_an_ended_affiliation_is_not_listed(self, client, named):
        ended = AffiliationFactory(person=named.person, end_date="2020")

        row = self.row(client)

        assert ended.organization.name not in row.get_text()

    def test_a_dash_stands_for_no_organization(self, client, named):
        row = self.row(client)

        assert row.select_one("dd").get_text(strip=True) == "—"

    def test_independent_is_marked_and_none_is_not(self, client, named):
        assert not self.row(client).select("[data-independent]")

        named.independent = True
        named.save(update_fields=["independent"])

        assert len(self.row(client).select("dd [data-independent]")) == 1

    def test_the_change_link_returns_to_the_confirm_step(self, client, named):
        assert hrefs(self.row(client)) == [f"{reverse(AFFILIATIONS_URL)}?next=confirm"]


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


def step_page(client, url_name=IDENTIFIERS_URL, query=""):
    """Return the response of a step and its parsed page."""
    response = client.get(reverse(url_name) + query)
    return response, BeautifulSoup(response.content, "html.parser")


class TestSteps:
    """Where the step sits in the run."""

    def test_the_step_is_citable_skippable_and_before_is_this_you(self):
        keys = [step.key for step in STEPS]
        step = STEPS[keys.index("identifiers")]

        assert keys[keys.index("identifiers") - 1] == "affiliations"
        assert keys[keys.index("identifiers") + 1] == "profiles"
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

    def test_a_person_with_no_iD_who_did_affiliations_has_two_of_four_done(
        self, named
    ):
        named.mark("affiliations")

        status = Onboarding.objects.status_for(named.person)

        assert self.urls(named.person) == [IDENTIFIERS_URL, CONFIRM_URL]
        assert (status["done"], status["total"]) == (2, 4)


class TestStepOpens:
    """Opening the step."""

    def test_a_named_person_opens_it_and_back_goes_to_affiliations(self, client, named):
        response, _soup = step_page(client)

        assert response.status_code == 200
        assert response.context["back_url"] == reverse(AFFILIATIONS_URL)
        assert (response.context["number"], response.context["total"]) == (3, 6)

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
        step_page(client)

        named.refresh_from_db()
        assert "identifiers" not in named.done

    def test_the_context_has_no_iD_before_linking(self, client, named):
        response, _soup = step_page(client)

        assert response.context["orcid"] is None
        assert response.context["orcid_account"] is None

    def test_the_context_has_the_iD_and_its_account_once_linked(self, client, linked):
        response, _soup = step_page(client)

        assert response.context["orcid"] == ORCID_ID
        assert response.context["orcid_account"].uid == ORCID_ID

    def test_the_step_offers_back_skip_and_continue(self, client, named):
        _response, soup = step_page(client)

        assert soup.select_one(f'a[href="{reverse(AFFILIATIONS_URL)}"].btn')
        assert soup.select_one('button[name="action"][value="skip"]')
        assert soup.select_one(
            'button[type="submit"]:not([name="action"][value="skip"])'
        )


class TestStepRecords:
    """Skipping and continuing."""

    def test_skipping_records_it_as_skipped_and_goes_to_is_this_you(
        self, client, named
    ):
        response = client.post(reverse(IDENTIFIERS_URL), {"action": "skip"})

        named.refresh_from_db()
        assert "identifiers" in named.done
        assert "identifiers" in named.skipped
        assert response.url == reverse(PROFILES_URL)

    def test_continuing_records_it_as_done_and_goes_to_is_this_you(
        self, client, named
    ):
        response = client.post(reverse(IDENTIFIERS_URL), {"action": "continue"})

        named.refresh_from_db()
        assert "identifiers" in named.done
        assert "identifiers" not in named.skipped
        assert response.url == reverse(PROFILES_URL)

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
        assert len(run) == 6


class TestOrcidPanel:
    """What the panel draws in each state, found by element and attribute."""

    def test_linked_it_shows_the_iD_as_a_link_to_orcid_and_no_sign_in(
        self, client, linked, orcid_app
    ):
        _response, soup = step_page(client)

        link = soup.select_one(f'a[href="https://orcid.org/{ORCID_ID}"]')
        assert link is not None
        assert soup.select_one("#orcid [data-orcid-linked]") is not None
        assert soup.select_one('#orcid form[action*="orcid"]') is None
        assert soup.select_one('a[href="https://orcid.org/register"]') is None

    def test_linked_in_the_step_it_has_no_unlink_link_or_date(
        self, client, linked, orcid_app
    ):
        _response, soup = step_page(client)

        assert soup.select_one("#orcid [data-orcid-unlink]") is None
        assert soup.select_one("#orcid [data-orcid-date]") is None

    def test_not_linked_it_posts_a_connect_sign_in_to_orcid_with_the_csrf_token(
        self, client, named, orcid_app
    ):
        _response, soup = step_page(client)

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
        response, soup = step_page(client)

        assert response.context["orcid_available"] is False
        assert soup.select_one("#orcid form") is None
        assert soup.select_one("#orcid [data-orcid-unavailable]") is not None

    def test_with_an_application_the_context_says_it_is_available(
        self, client, named, orcid_app
    ):
        response, _soup = step_page(client)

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
        response, soup = step_page(client, CONFIRM_URL)

        row = soup.select_one("[data-orcid-row]")
        assert response.context["orcid"] is None
        assert row.select_one("[data-orcid-linked]") is None
        assert row.select_one("a.ob-change")["href"] == (
            f"{reverse(IDENTIFIERS_URL)}?next=confirm"
        )

    def test_linked_the_row_shows_the_iD_as_the_orcid_link(self, client, linked):
        response, soup = step_page(client, CONFIRM_URL)

        row = soup.select_one("[data-orcid-row]")
        assert response.context["orcid"] == ORCID_ID
        assert row.select_one(f'a[href="https://orcid.org/{ORCID_ID}"]') is not None

    def test_the_row_follows_where_you_work(self, client, named):
        _response, soup = step_page(client, CONFIRM_URL)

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


def rows_post(*rows, **changes):
    """Return the identifier step's data for `rows`, each a (type, value) pair."""
    data = {"ids-TOTAL_FORMS": str(len(rows)), "ids-INITIAL_FORMS": "0"}
    for index, (type_, value) in enumerate(rows):
        data[f"ids-{index}-type"] = type_
        data[f"ids-{index}-value"] = value
    data.update(changes)
    return data


def held_by(person):
    """Return what the person holds of the offered types as a dict."""
    return {
        row.type_id: row.value
        for row in ContributorIdentifier.objects.filter(
            related=person, type_id__in=[RESEARCHER_ID, ISNI]
        )
    }


class TestIdentifiersStepSaves:
    """Posting valid rows to the identifiers step."""

    def test_two_valid_rows_are_saved_on_the_profile_and_the_step_goes_on(
        self, client, named
    ):
        response = client.post(
            reverse(IDENTIFIERS_URL),
            rows_post((RESEARCHER_ID, "a-1234-2008"), (ISNI, "0000 0001 2345 6789")),
        )

        assert response.status_code == 302
        assert held_by(named.person) == {
            RESEARCHER_ID: "A-1234-2008",
            ISNI: "0000000123456789",
        }
        named.refresh_from_db()
        assert "identifiers" in named.done
        assert "identifiers" not in named.skipped

    def test_an_empty_row_is_ignored_and_the_step_is_still_done(self, client, named):
        response = client.post(reverse(IDENTIFIERS_URL), rows_post(("", "")))

        assert response.status_code == 302
        assert held_by(named.person) == {}
        named.refresh_from_db()
        assert "identifiers" in named.done

    def test_a_removed_row_is_deleted_from_the_profile(self, client, named):
        ContributorIdentifierFactory(
            related=named.person, type=RESEARCHER_ID, value="A-1234-2008"
        )

        client.post(
            reverse(IDENTIFIERS_URL),
            rows_post(
                (RESEARCHER_ID, "A-1234-2008"),
                **{"ids-INITIAL_FORMS": "1", "ids-0-DELETE": "on"},
            ),
        )

        assert held_by(named.person) == {}

    def test_an_identifier_of_another_type_is_untouched(self, client, named):
        ContributorIdentifierFactory(related=named.person, type=ORCID, value=ORCID_ID)

        client.post(reverse(IDENTIFIERS_URL), rows_post((RESEARCHER_ID, "A-1234-2008")))

        assert ContributorIdentifier.objects.filter(
            related=named.person, type_id=ORCID, value=ORCID_ID
        ).exists()

    def test_a_person_cannot_change_another_persons_identifiers(self, client, named):
        other = PersonFactory()
        ContributorIdentifierFactory(
            related=other, type=RESEARCHER_ID, value="B-1234-2008"
        )

        client.post(
            reverse(IDENTIFIERS_URL),
            rows_post((RESEARCHER_ID, "A-1234-2008"), related=str(other.pk)),
        )

        assert held_by(other) == {RESEARCHER_ID: "B-1234-2008"}
        assert held_by(named.person) == {RESEARCHER_ID: "A-1234-2008"}


class TestIdentifiersStepRefuses:
    """Posting rows the step refuses shows the page again and saves nothing."""

    @pytest.fixture
    def held_elsewhere(self, db):
        """Values a person and an organization hold."""
        ContributorIdentifierFactory(
            related=PersonFactory(), type=RESEARCHER_ID, value="C-1234-2008"
        )
        ContributorIdentifierFactory(
            related=OrganizationFactory(), type=ISNI, value="0000000123456789"
        )

    @pytest.mark.parametrize(
        "rows",
        [
            [(RESEARCHER_ID, "not an id")],
            [(RESEARCHER_ID, "c-1234-2008")],
            [(ISNI, "0000 0001 2345 6789")],
            [(RESEARCHER_ID, "A-1234-2008"), (RESEARCHER_ID, "B-1234-2008")],
            [(RESEARCHER_ID, "")],
            [("", "A-1234-2008")],
        ],
        ids=[
            "bad-format",
            "held-by-a-person",
            "held-by-an-organization-with-spaces",
            "second-row-of-one-type",
            "type-without-value",
            "value-without-type",
        ],
    )
    def test_the_page_is_shown_again_with_what_was_typed_and_nothing_is_saved(
        self, client, named, held_elsewhere, rows
    ):
        response = client.post(reverse(IDENTIFIERS_URL), rows_post(*rows))
        soup = BeautifulSoup(response.content, "html.parser")

        assert response.status_code == 200
        assert held_by(named.person) == {}
        named.refresh_from_db()
        assert "identifiers" not in named.done
        ids = response.context["ids"]
        assert ids.is_bound
        assert not ids.is_valid()
        typed = soup.select_one('[name="ids-0-value"]')
        assert typed is not None
        assert typed.get("value", "") == rows[0][1]
        assert any(form.errors for form in ids.forms)

    def test_a_save_that_is_refused_is_shown_on_the_page(
        self, client, named, monkeypatch
    ):
        def refuse(self, rows):
            raise ValidationError("Another profile holds one of these.")

        monkeypatch.setattr(
            "fairdm.contributors.services.identifying.Identifying."
            "save_other_identifiers",
            refuse,
        )

        response = client.post(
            reverse(IDENTIFIERS_URL), rows_post((RESEARCHER_ID, "A-1234-2008"))
        )
        soup = BeautifulSoup(response.content, "html.parser")

        assert response.status_code == 200
        assert held_by(named.person) == {}
        named.refresh_from_db()
        assert "identifiers" not in named.done
        assert response.context["refused"]
        assert soup.select_one("form#identifiers [data-refused]") is not None


class TestIdentifiersStepCapsTheRows:
    def test_fifty_posted_rows_are_refused_without_building_fifty_forms(
        self, client, named
    ):
        rows = [(RESEARCHER_ID, f"A-{number:04d}-2008") for number in range(50)]

        response = client.post(reverse(IDENTIFIERS_URL), rows_post(*rows))

        ids = response.context["ids"]
        assert len(ids.forms) <= len(PERSON_IDENTIFIER_TYPES) + 1
        assert not ids.is_valid()
        assert held_by(named.person) == {}


class TestIdentifiersStepSkips:
    """Skipping the identifiers step."""

    def test_skip_saves_nothing_from_the_rows_and_marks_the_step_skipped(
        self, client, named
    ):
        response = client.post(
            reverse(IDENTIFIERS_URL),
            rows_post((RESEARCHER_ID, "A-1234-2008"), action="skip"),
        )

        assert response.status_code == 302
        assert held_by(named.person) == {}
        named.refresh_from_db()
        assert "identifiers" in named.skipped


class TestIdentifiersPage:
    """The rows on the identifiers step's page."""

    def test_the_form_holds_the_rows_the_buttons_and_the_token(self, client, named):
        response, soup = step_page(client)

        form = soup.select_one("form#identifiers")
        assert form is not None
        assert form["method"].lower() == "post"
        assert form.select_one('input[name="csrfmiddlewaretoken"]') is not None
        assert form.select_one('[name="ids-0-type"]') is not None
        assert form.select_one('[name="ids-0-value"]') is not None
        assert form.select_one('button[name="action"][value="skip"]').has_attr(
            "formnovalidate"
        )
        assert response.context["ids"].is_bound is False

    def test_the_rows_hold_what_is_stored(self, client, named):
        ContributorIdentifierFactory(
            related=named.person, type=ISNI, value="0000000123456789"
        )

        response, _soup = step_page(client)

        rows = response.context["ids"].initial
        assert rows == [{"type": ISNI, "value": "0000000123456789"}]

    def test_the_form_posts_to_itself_unless_it_returns_to_confirm(self, client, named):
        _response, soup = step_page(client, query="?next=confirm")

        assert soup.select_one("form#identifiers")["action"] == "?next=confirm"

    def test_with_both_types_held_the_rows_stop_the_add_button_at_two(
        self, client, named
    ):
        ContributorIdentifierFactory(
            related=named.person, type=RESEARCHER_ID, value="A-1234-2008"
        )
        ContributorIdentifierFactory(
            related=named.person, type=ISNI, value="0000000123456789"
        )

        response, soup = step_page(client)

        ids = response.context["ids"]
        assert len(ids.forms) == 2
        assert ids.max_num == 2
        assert ids.management_form["TOTAL_FORMS"].value() == 2
        counters = soup.select_one('form#identifiers [x-data^="mvpFormset"]')
        assert counters["x-data"] == "mvpFormset(2, 2)"

    def test_a_post_of_a_third_row_is_refused(self, client, named):
        response = client.post(
            reverse(IDENTIFIERS_URL),
            rows_post(
                (RESEARCHER_ID, "A-1234-2008"),
                (ISNI, "0000000123456789"),
                (ISNI, "0000000123456789"),
            ),
        )

        assert response.status_code == 200
        assert held_by(named.person) == {}


class TestConfirmStepIdentifiers:
    """The other identifiers on the confirm step."""

    def test_it_lists_each_identifier_with_its_type_in_order(self, client, named):
        ContributorIdentifierFactory(
            related=named.person, type=ISNI, value="0000000123456789"
        )
        ContributorIdentifierFactory(
            related=named.person, type=RESEARCHER_ID, value="A-1234-2008"
        )

        _response, soup = step_page(client, CONFIRM_URL)

        row = soup.select_one("[data-identifiers-row]")
        shown = [
            item.get_text(" ", strip=True) for item in row.select("[data-identifier]")
        ]
        assert shown == [
            "ISNI 0000 0001 2345 6789",
            "ResearcherID A-1234-2008",
        ]

    def test_with_none_it_shows_a_dash_and_no_identifier(self, client, named):
        _response, soup = step_page(client, CONFIRM_URL)

        row = soup.select_one("[data-identifiers-row]")
        assert row.select_one("[data-identifier]") is None
        assert row.select_one("dd").get_text(strip=True) == "—"

    def test_the_row_follows_the_orcid_row_and_changes_through_the_step(
        self, client, named
    ):
        _response, soup = step_page(client, CONFIRM_URL)

        rows = soup.select("dl.ob-summary > div")
        flagged = [i for i, r in enumerate(rows) if r.has_attr("data-identifiers-row")]
        assert flagged == [4]
        assert rows[4].select_one("a.ob-change")["href"] == (
            f"{reverse(IDENTIFIERS_URL)}?next=confirm"
        )


class TestIdentifiersStepWithoutRows:
    """A post that carries none of the rows."""

    def test_it_saves_nothing_and_leaves_what_is_held_and_goes_on(self, client, named):
        ContributorIdentifierFactory(
            related=named.person, type=RESEARCHER_ID, value="A-1234-2008"
        )

        response = client.post(reverse(IDENTIFIERS_URL), {"action": "continue"})

        assert response.status_code == 302
        assert held_by(named.person) == {RESEARCHER_ID: "A-1234-2008"}
        named.refresh_from_db()
        assert "identifiers" in named.done


class IdentityPage:
    """Signs in a person with a password for the Your identity tests."""

    @pytest.fixture
    def person(self, client):
        """A signed-in person with a password."""
        person = PersonFactory()
        person.set_password("a-long-passphrase-1")
        person.save()
        client.force_login(person)
        return person


def open_identity(client):
    """Return the response of the page and its parsed markup."""
    response = client.get(reverse(IDENTITY_URL))
    return response, BeautifulSoup(response.content, "html.parser")


def confirm(person, address, *, verified=True, primary=False):
    """Give the person an email address."""
    return EmailAddress.objects.create(
        user=person, email=address, verified=verified, primary=primary
    )


class TestIdentityPageOpens(IdentityPage):
    def test_a_signed_out_visitor_is_sent_to_sign_in(self, client):
        response = client.get(reverse(IDENTITY_URL))

        assert response.status_code == 302
        assert "login" in response.url

    def test_it_sits_at_the_identity_address_of_the_account_center(self):
        assert reverse(IDENTITY_URL) == "/account-center/identity/"

    def test_a_person_opens_it_with_the_formset_and_the_context(self, client, person):
        response, soup = open_identity(client)

        assert response.status_code == 200
        assert response.context["has_password"] is True
        assert response.context["ids"].prefix == "ids"
        assert soup.select_one("form#identifiers") is not None


class TestIdentityOrcidPanel(IdentityPage):
    def test_not_linked_it_offers_to_sign_in_to_orcid(self, client, person, orcid_app):
        response, soup = open_identity(client)

        assert response.context["orcid"] is None
        assert soup.select_one("#orcid form[data-orcid-sign-in]") is not None
        assert soup.select_one("#orcid [data-orcid-linked]") is None

    def test_linked_it_shows_the_iD(self, client, person, orcid_app):
        SocialAccount.objects.create(user=person, provider="orcid", uid=ORCID_ID)
        ContributorIdentifierFactory(related=person, type=ORCID, value=ORCID_ID)

        response, soup = open_identity(client)

        assert response.context["orcid"] == ORCID_ID
        assert soup.select_one("#orcid [data-orcid-linked]") is not None
        assert soup.select_one(f'#orcid a[href="https://orcid.org/{ORCID_ID}"]')

    def test_without_an_orcid_application_it_says_it_is_unavailable(
        self, client, person
    ):
        response, soup = open_identity(client)

        assert response.context["orcid_available"] is False
        assert soup.select_one("#orcid [data-orcid-unavailable]") is not None


class TestWaysToSignIn(IdentityPage):
    def test_with_a_password_it_leads_to_change_it(self, client, person):
        soup = open_identity(client)[1]

        link = soup.select_one(
            f'#sign-in a[href="{reverse("account_change_password")}"]'
        )
        assert link is not None
        assert (
            soup.select_one(f'#sign-in a[href="{reverse("account_set_password")}"]')
            is None
        )

    def test_without_a_password_it_leads_to_set_one(self, client, person):
        person.set_unusable_password()
        person.save()
        client.force_login(person)

        response, soup = open_identity(client)

        assert response.context["has_password"] is False
        assert soup.select_one(f'#sign-in a[href="{reverse("account_set_password")}"]')
        assert (
            soup.select_one(f'#sign-in a[href="{reverse("account_change_password")}"]')
            is None
        )

    def test_another_linked_account_is_listed_with_a_link_to_the_connections_page(
        self, client, person, orcid_app
    ):
        SocialAccount.objects.create(user=person, provider="orcid", uid=ORCID_ID)
        other = SocialAccount.objects.create(user=person, provider="github", uid="42")
        SocialAccount.objects.create(user=PersonFactory(), provider="github", uid="43")

        response, soup = open_identity(client)

        assert list(response.context["other_accounts"]) == [other]
        connections = reverse("socialaccount_connections")
        assert soup.select_one(f'#sign-in li a[href="{connections}"]') is not None


class TestEmailAddresses(IdentityPage):
    def test_the_primary_address_comes_first_with_its_state(self, client, person):
        confirm(person, "b@example.net", verified=False)
        confirm(person, "a@example.net", verified=True, primary=True)

        response, soup = open_identity(client)

        rows = response.context["email_rows"]
        assert [row["email"].email for row in rows] == [
            "a@example.net",
            "b@example.net",
        ]
        assert [row["email"].primary for row in rows] == [True, False]
        assert [row["email"].verified for row in rows] == [True, False]
        assert len(soup.select("#emails li")) == 2
        assert soup.select_one(f'#emails a[href="{reverse("account_email")}"]')

    def test_an_address_at_a_current_organization_shows_it(self, client, person):
        organization = OrganizationFactory(synced_data={"domains": ["example.org"]})
        elsewhere = OrganizationFactory(synced_data={"domains": ["other.org"]})
        AffiliationFactory(person=person, organization=organization)
        AffiliationFactory(person=person, organization=elsewhere)
        confirm(person, "me@mail.example.org", primary=True)

        response, soup = open_identity(client)

        (row,) = response.context["email_rows"]
        assert row["orgs"] == [organization]
        assert soup.select_one(f'#emails [data-organization="{organization.pk}"]')
        assert soup.select_one(f'#emails [data-organization="{elsewhere.pk}"]') is None

    def test_an_unconfirmed_address_shows_no_organization(self, client, person):
        organization = OrganizationFactory(synced_data={"domains": ["example.org"]})
        AffiliationFactory(person=person, organization=organization)
        confirm(person, "me@example.org", verified=False, primary=True)

        response, soup = open_identity(client)

        (row,) = response.context["email_rows"]
        assert row["orgs"] == []
        shown = soup.select_one(f'#emails [data-organization="{organization.pk}"]')
        assert shown is None

    def test_an_ended_affiliation_shows_nothing(self, client, person):
        organization = OrganizationFactory(synced_data={"domains": ["example.org"]})
        AffiliationFactory(
            person=person, organization=organization, end_date="2020-01-01"
        )
        confirm(person, "me@example.org", primary=True)

        response, _soup = open_identity(client)

        assert response.context["email_rows"][0]["orgs"] == []

    def test_two_addresses_and_one_organization_read_the_domains_once(
        self, client, person, monkeypatch
    ):
        organization = OrganizationFactory(synced_data={"domains": ["example.org"]})
        AffiliationFactory(person=person, organization=organization)
        confirm(person, "a@example.org", primary=True)
        confirm(person, "b@example.org")
        reads = []
        real = Organization.domains

        def counted(self):
            reads.append(self.pk)
            return real(self)

        monkeypatch.setattr(Organization, "domains", counted)

        client.get(reverse(IDENTITY_URL))

        assert reads == [organization.pk]


class TestIdentifierRowsSave(IdentityPage):
    def test_valid_rows_are_saved_with_a_message_and_a_redirect_to_the_rows(
        self, client, person
    ):
        response = client.post(
            reverse(IDENTITY_URL), rows_post((RESEARCHER_ID, "A-1234-2008"))
        )

        assert response.status_code == 302
        assert response.url == reverse(IDENTITY_URL) + "#identifiers"
        assert held_by(person) == {RESEARCHER_ID: "A-1234-2008"}
        assert [m.level_tag for m in get_messages(response.wsgi_request)] == ["success"]

    def test_refused_rows_show_the_page_again_with_what_was_typed(self, client, person):
        other = PersonFactory()
        ContributorIdentifierFactory(
            related=other, type_id=RESEARCHER_ID, value="A-1234-2008"
        )

        response = client.post(
            reverse(IDENTITY_URL), rows_post((RESEARCHER_ID, "A-1234-2008"))
        )
        soup = BeautifulSoup(response.content, "html.parser")

        assert response.status_code == 200
        assert held_by(person) == {}
        assert response.context["ids"].is_bound
        assert not response.context["ids"].is_valid()
        typed = soup.select_one('[name="ids-0-value"]')
        assert typed.get("value") == "A-1234-2008"

    def test_a_save_that_is_refused_shows_the_reason(self, client, person, monkeypatch):
        def refuse(self, rows):
            raise ValidationError("Another profile holds one of these.")

        monkeypatch.setattr(
            "fairdm.contributors.services.identifying.Identifying."
            "save_other_identifiers",
            refuse,
        )

        response = client.post(
            reverse(IDENTITY_URL), rows_post((RESEARCHER_ID, "A-1234-2008"))
        )
        soup = BeautifulSoup(response.content, "html.parser")

        assert response.status_code == 200
        assert held_by(person) == {}
        assert soup.select_one("form#identifiers [data-refused]") is not None

    def test_it_acts_only_on_the_signed_in_person(self, client, person):
        other = PersonFactory()

        client.post(
            reverse(IDENTITY_URL),
            rows_post((ISNI, "0000000121032683"), person=str(other.pk)),
        )

        assert held_by(person) == {ISNI: "0000000121032683"}
        assert held_by(other) == {}

    def test_a_signed_out_post_saves_nothing(self, client, db):
        response = client.post(
            reverse(IDENTITY_URL), rows_post((ISNI, "0000000121032683"))
        )

        assert response.status_code == 302
        assert ContributorIdentifier.objects.filter(type_id=ISNI).count() == 0


class TestIdentityMenuEntry(IdentityPage):
    def test_the_account_center_page_links_to_it(self, client, person):
        response = client.get(reverse("account-center"))
        soup = BeautifulSoup(response.content, "html.parser")

        assert soup.select_one(f'a[href="{reverse(IDENTITY_URL)}"]') is not None


def credited_profile(first_name, last_name, email=None):
    """Return an unclaimed profile credited on one project."""
    from fairdm.contributors.models import Contribution, Person
    from fairdm.factories import ProjectFactory

    profile = Person.objects.create_unclaimed(
        first_name=first_name, last_name=last_name
    )
    if email:
        Person.objects.filter(pk=profile.pk).update(email=email)
    Contribution.add_to(profile, ProjectFactory())
    return profile


class TestProfilesStepOpens:
    """Opening the is this you step."""

    def test_it_is_the_fourth_step_and_back_goes_to_identifiers(self, client, named):
        response = client.get(reverse(PROFILES_URL))

        assert response.status_code == 200
        assert response.context["back_url"] == reverse(IDENTIFIERS_URL)
        assert (response.context["number"], response.context["total"]) == (4, 6)

    def test_it_offers_a_matching_profile_as_a_card(self, client, named):
        profile = credited_profile("Lena", "Hoffmann")
        named.person.first_name, named.person.last_name = "Lena", "Hoffman"
        named.person.name = "Lena Hoffman"
        named.person.save()

        response = client.get(reverse(PROFILES_URL))

        assert [c.profile for c in response.context["candidates"]] == [profile]
        choices = dict(response.context["form"].fields["profiles"].choices)
        assert str(profile.pk) in choices

    def test_it_says_so_when_nothing_matches(self, client, named):
        response = client.get(reverse(PROFILES_URL))

        assert response.context["candidates"] == []
        assert response.status_code == 200


class TestProfilesStepJoins:
    """Selecting profiles and continuing."""

    @pytest.fixture
    def confirmed_email(self, named):
        EmailAddress.objects.create(
            user=named.person, email="lena@example.org", verified=True, primary=True
        )
        return "lena@example.org"

    def test_a_profile_matched_by_a_confirmed_email_joins_at_once(
        self, client, named, confirmed_email
    ):
        from fairdm.contrib.onboarding.models import ProfileClaim
        from fairdm.contributors.models import Contribution, Person

        profile = credited_profile("Someone", "Else", email=confirmed_email)
        pk = profile.pk

        response = client.post(reverse(PROFILES_URL), {"profiles": [str(pk)]})

        assert response.url == reverse(ABOUT_URL)
        assert not Person.objects.filter(pk=pk).exists()
        assert Contribution.objects.filter(contributor=named.person).count() == 1
        claim = ProfileClaim.objects.get(claimant=named.person)
        assert (claim.status, claim.evidence) == ("approved", "email")
        named.refresh_from_db()
        assert "profiles" in named.done
        assert "profiles" not in named.skipped

    def test_a_profile_matched_only_by_name_waits_for_a_community_manager(
        self, client, named
    ):
        from fairdm.contrib.onboarding.models import ProfileClaim
        from fairdm.contributors.models import Person

        profile = credited_profile(named.person.first_name, named.person.last_name)

        client.post(
            reverse(PROFILES_URL),
            {"profiles": [str(profile.pk)], "note": "We worked together."},
        )

        profile.refresh_from_db()
        assert profile.is_claimed is False
        assert Person.objects.filter(pk=profile.pk).exists()
        claim = ProfileClaim.objects.get(claimant=named.person)
        assert (claim.status, claim.evidence, claim.note, claim.profile) == (
            "pending",
            "name",
            "We worked together.",
            profile,
        )

    def test_joining_one_profile_says_one_profile_joined(
        self, client, named, confirmed_email
    ):
        profile = credited_profile("Someone", "Else", email=confirmed_email)

        response = client.post(reverse(PROFILES_URL), {"profiles": [str(profile.pk)]})

        messages = [
            (m.level_tag, m.message) for m in get_messages(response.wsgi_request)
        ]
        assert messages == [
            ("success", "1 profile joined to yours. Its credits are now yours.")
        ]

    def test_joining_several_profiles_says_how_many_joined(
        self, client, named, confirmed_email
    ):
        EmailAddress.objects.create(
            user=named.person, email="lena@example.com", verified=True
        )
        pks = [
            str(credited_profile("Someone", name, email=email).pk)
            for name, email in (
                ("Else", confirmed_email),
                ("Other", "lena@example.com"),
            )
        ]

        response = client.post(reverse(PROFILES_URL), {"profiles": pks})

        messages = [
            (m.level_tag, m.message) for m in get_messages(response.wsgi_request)
        ]
        assert messages == [
            ("success", "2 profiles joined to yours. Their credits are now yours.")
        ]

    def test_asking_for_one_profile_says_a_manager_will_check_that_profile(
        self, client, named
    ):
        profile = credited_profile(named.person.first_name, named.person.last_name)

        response = client.post(reverse(PROFILES_URL), {"profiles": [str(profile.pk)]})

        messages = [
            (m.level_tag, m.message) for m in get_messages(response.wsgi_request)
        ]
        assert messages == [
            (
                "info",
                "A community manager will check that profile and tell you by email.",
            )
        ]

    def test_asking_for_several_profiles_says_a_manager_will_check_these_profiles(
        self, client, named
    ):
        pks = [
            str(credited_profile(named.person.first_name, named.person.last_name).pk)
            for _ in range(2)
        ]

        response = client.post(reverse(PROFILES_URL), {"profiles": pks})

        messages = [
            (m.level_tag, m.message) for m in get_messages(response.wsgi_request)
        ]
        assert messages == [
            (
                "info",
                "A community manager will check these profiles and tell you by email.",
            )
        ]

    def test_a_profile_that_is_not_selected_records_nothing_and_is_offered_again(
        self, client, named
    ):
        from fairdm.contrib.onboarding.models import ProfileClaim

        profile = credited_profile(named.person.first_name, named.person.last_name)

        client.post(reverse(PROFILES_URL), {})
        response = client.get(reverse(PROFILES_URL))

        assert not ProfileClaim.objects.exists()
        assert [c.profile for c in response.context["candidates"]] == [profile]

    def test_a_profile_already_asked_for_is_not_offered_again(self, client, named):
        profile = credited_profile(named.person.first_name, named.person.last_name)
        client.post(reverse(PROFILES_URL), {"profiles": [str(profile.pk)]})

        response = client.get(reverse(PROFILES_URL))

        assert response.context["candidates"] == []
        assert [c.profile_name for c in response.context["pending"]] == [profile.name]

    def test_a_profile_that_is_not_offered_cannot_be_posted(self, client, named):
        from fairdm.contributors.models import Person

        stranger = credited_profile("Zed", "Quux")

        response = client.post(reverse(PROFILES_URL), {"profiles": [str(stranger.pk)]})

        assert response.status_code == 200
        assert Person.objects.filter(pk=stranger.pk).exists()
        named.refresh_from_db()
        assert "profiles" not in named.done

    def test_a_skip_post_does_not_skip_the_step(self, client, named):
        from fairdm.contrib.onboarding.models import ProfileClaim

        profile = credited_profile(named.person.first_name, named.person.last_name)

        client.post(
            reverse(PROFILES_URL),
            {"action": "skip", "profiles": [str(profile.pk)]},
        )

        named.refresh_from_db()
        assert "profiles" not in named.skipped
        assert ProfileClaim.objects.filter(claimant=named.person).count() == 1

    def test_a_person_who_finished_setting_up_goes_to_their_editing_page(
        self, client, named
    ):
        named.completed = timezone.now()
        named.save(update_fields=["completed"])

        response = client.post(reverse(PROFILES_URL), {})

        assert response.url == named.person.get_update_url()


class TestInvitationPage:
    """The page an invitation's link opens, and its answers."""

    @pytest.fixture
    def invitation(self, db):
        profile = credited_profile("Lena", "Hoffmann", email="lena@example.com")
        return Invitation.objects.create(
            profile=profile, email="lena@example.com", invited_by=PersonFactory()
        )

    def url(self, invitation):
        return reverse("onboarding:invitation", kwargs={"token": invitation.token})

    def test_anyone_with_the_link_sees_the_credits_without_signing_in(
        self, client, invitation
    ):
        response = client.get(self.url(invitation))

        assert response.status_code == 200
        credits = response.context["credits"]
        assert len(credits["rows"]) + credits["hidden"] == 1

    def test_setting_up_an_account_opens_sign_up_with_the_address_confirmed(
        self, client, invitation
    ):
        response = client.post(self.url(invitation), {"answer": "join"})

        assert response.url.startswith(reverse("account_signup"))
        assert "email=lena%40example.com" in response.url
        assert client.session["account_verified_email"] == "lena@example.com"

    def test_saying_it_is_not_them_is_recorded(self, client, invitation):
        response = client.post(self.url(invitation), {"answer": "not-me"})

        invitation.refresh_from_db()
        assert invitation.answer == Invitation.Answer.NOT_ME
        assert response.url == reverse(
            "onboarding:invitation-answered", kwargs={"token": invitation.token}
        )

    def test_asking_not_to_be_listed_records_the_reason_and_note(
        self, client, invitation
    ):
        client.post(
            self.url(invitation),
            {"answer": "object", "objection": "no-name", "note": "Please remove me."},
        )

        invitation.refresh_from_db()
        assert invitation.answer == Invitation.Answer.OBJECTED
        assert invitation.objection == "no-name"
        assert invitation.note == "Please remove me."

    def test_asking_not_to_be_listed_without_a_reason_records_nothing(
        self, client, invitation
    ):
        response = client.post(self.url(invitation), {"answer": "object"})

        invitation.refresh_from_db()
        assert response.status_code == 200
        assert invitation.answer == ""

    def test_the_page_never_names_the_whole_address(self, client, invitation):
        response = client.get(self.url(invitation))

        assert "lena@example.com" not in response.content.decode()
        assert response["Referrer-Policy"] == "same-origin"

    def test_an_answered_invitation_shows_nothing_and_cannot_be_answered_again(
        self, client, invitation
    ):
        invitations.answer(invitation, Invitation.Answer.JOINED)

        page = client.get(self.url(invitation))
        client.post(self.url(invitation), {"answer": "not-me"})

        invitation.refresh_from_db()
        assert "credits" not in page.context
        assert invitation.answer == Invitation.Answer.JOINED

    def test_an_invitation_answered_not_me_is_shown_again_with_its_answer(
        self, client, invitation
    ):
        invitations.answer(invitation, Invitation.Answer.NOT_ME)

        page = client.get(self.url(invitation))

        assert page.context["invitation"].answer == Invitation.Answer.NOT_ME
        assert "credits" in page.context

    def test_an_answer_nobody_reviewed_can_be_changed(self, client, invitation):
        invitations.answer(invitation, Invitation.Answer.NOT_ME)

        client.post(
            self.url(invitation), {"answer": "object", "objection": "no-name"}
        )

        invitation.refresh_from_db()
        assert invitation.answer == Invitation.Answer.OBJECTED

    def test_a_reviewed_answer_closes_the_invitation(self, client, invitation):
        invitations.answer(invitation, Invitation.Answer.NOT_ME)
        Invitation.objects.filter(pk=invitation.pk).update(reviewed=True)

        page = client.get(self.url(invitation))

        assert "credits" not in page.context

    def test_a_profile_that_has_since_been_claimed_cannot_be_set_up_again(
        self, client, invitation
    ):
        Person.objects.filter(pk=invitation.profile.pk).update(is_claimed=True)

        response = client.post(self.url(invitation), {"answer": "join"})

        assert response.status_code == 200
        assert "account_verified_email" not in client.session

    def test_the_thank_you_page_names_the_address_the_reply_goes_to(
        self, client, invitation
    ):
        invitations.answer(invitation, Invitation.Answer.OBJECTED, "no-name")

        response = client.get(
            reverse(
                "onboarding:invitation-answered", kwargs={"token": invitation.token}
            )
        )

        assert response.context["email"] == "l…@example.com"
        assert "lena@example.com" not in response.content.decode()

    def test_a_reviewed_answer_closes_the_thank_you_page(self, client, invitation):
        invitations.answer(invitation, Invitation.Answer.NOT_ME)
        Invitation.objects.filter(pk=invitation.pk).update(reviewed=True)

        response = client.get(
            reverse(
                "onboarding:invitation-answered", kwargs={"token": invitation.token}
            )
        )

        assert "invitation" not in response.context
        assert "l…@example.com" not in response.content.decode()

    def test_the_thank_you_page_sends_an_unanswered_invitation_to_the_invitation(
        self, client, invitation
    ):
        response = client.get(
            reverse(
                "onboarding:invitation-answered", kwargs={"token": invitation.token}
            )
        )

        assert response.status_code == 302
        assert response.url == self.url(invitation)

    def test_the_thank_you_page_opens(self, client, invitation):
        invitations.answer(invitation, Invitation.Answer.NOT_ME)

        response = client.get(
            reverse(
                "onboarding:invitation-answered", kwargs={"token": invitation.token}
            )
        )

        assert response.status_code == 200


class TestSigningUpFromAnInvitation:
    """The whole path: the link, allauth's sign-up, the profile claimed."""

    def test_signing_up_claims_the_profile_without_a_code_and_records_the_answer(
        self, client, db, settings
    ):
        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        profile = credited_profile("Lena", "Hoffmann", email="lena@example.com")
        invitation = Invitation.objects.create(
            profile=profile, email="lena@example.com"
        )
        client.post(
            reverse("onboarding:invitation", kwargs={"token": invitation.token}),
            {"answer": "join"},
        )

        with override_switch("allow_signup", active=True):
            client.post(
                reverse("account_signup"),
                {
                    "email": "lena@example.com",
                    "password1": "a-new-Passw0rd!",
                    "password2": "a-new-Passw0rd!",
                    "first_name": "Lena",
                    "last_name": "Hoffmann",
                },
            )

        profile.refresh_from_db()
        invitation.refresh_from_db()
        assert profile.is_claimed is True
        assert profile.contributions.count() == 1
        assert invitation.answer == Invitation.Answer.JOINED


class TestInvitationSignUpIsBoundToTheInvitedAddress:
    """The verified address an invitation stashes takes over only its own profile."""

    def test_changing_the_email_on_the_form_takes_over_no_other_profile(
        self, client, db, settings
    ):
        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        mine = credited_profile("Mine", "Invited", email="mine@example.com")
        other = credited_profile("Other", "Person", email="other@example.com")
        invitation = Invitation.objects.create(profile=mine, email="mine@example.com")
        client.post(
            reverse("onboarding:invitation", kwargs={"token": invitation.token}),
            {"answer": "join"},
        )

        with override_switch("allow_signup", active=True):
            client.post(
                reverse("account_signup"),
                {
                    "email": "other@example.com",
                    "password1": "a-new-Passw0rd!",
                    "password2": "a-new-Passw0rd!",
                    "first_name": "Attacker",
                    "last_name": "Name",
                },
            )

        other.refresh_from_db()
        assert other.is_claimed is False
        assert not other.has_usable_password()


class TestStepsOpenForAPersonWithNoName:
    """The is this you and confirm steps are shown before the name is saved."""

    @pytest.mark.parametrize("url_name", [PROFILES_URL, CONFIRM_URL])
    def test_the_step_is_shown(self, client, nameless, url_name):
        assert client.get(reverse(url_name)).status_code == 200

    @pytest.mark.parametrize("url_name", [PROFILES_URL, CONFIRM_URL])
    def test_saving_the_step_goes_to_the_name_step(self, client, nameless, url_name):
        response = client.post(reverse(url_name))

        assert response.url == reverse(NAME_URL)
        assert nameless.onboarding.completed is None
