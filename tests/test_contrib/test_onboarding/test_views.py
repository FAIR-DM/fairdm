"""Tests for the steps' frame, the name step, finishing later and the index."""

import io

import pytest
from bs4 import BeautifulSoup
from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image

from fairdm.contrib.onboarding.models import Onboarding
from fairdm.factories import PersonFactory

pytestmark = pytest.mark.django_db

NAME_URL = "onboarding:name"
ABOUT_URL = "onboarding:about"
CONFIRM_URL = "onboarding:confirm"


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
        ]

    def test_the_first_step_has_no_back_address(self, client, nameless):
        response = client.get(reverse(NAME_URL))

        assert response.context["back_url"] is None
        assert (response.context["number"], response.context["total"]) == (1, 3)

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
        assert response.url == reverse(ABOUT_URL)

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
        assert [m.level_tag for m in get_messages(response.wsgi_request)] == ["success"]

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

    def test_the_required_marker_is_drawn_on_the_given_name_only(
        self, client, nameless
    ):
        labels = {
            label["for"]: label.get_text()
            for label in page(client, reverse(NAME_URL)).find_all(
                "label", attrs={"for": True}
            )
        }

        assert "*" in labels["id_given_name"]
        assert "*" not in labels["id_public_name"]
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

    def test_a_named_person_can_open_it_and_back_goes_to_the_name_step(
        self, client, named
    ):
        response = client.get(reverse(ABOUT_URL))

        assert response.status_code == 200
        assert response.context["back_url"] == reverse(NAME_URL)
        assert (response.context["number"], response.context["total"]) == (2, 3)

    def test_the_run_offers_about_to_a_named_person(self, named):
        run = named.run_of_steps("name")

        assert [step["can_open"] for step in run] == [True, True, True]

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
            "",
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

        assert (response.context["number"], response.context["total"]) == (3, 3)
        assert response.context["back_url"] == reverse(ABOUT_URL)

    def test_a_get_records_nothing(self, client, named):
        client.get(reverse(CONFIRM_URL))

        named.refresh_from_db()
        assert named.completed is None

    def test_a_person_without_a_name_is_sent_to_the_name_step(self, client, nameless):
        response = client.get(reverse(CONFIRM_URL))

        assert response.url == reverse(NAME_URL)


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
        named.mark("about")

        response = client.get(reverse("onboarding:index"))

        assert response.url == reverse(CONFIRM_URL)

    def test_the_run_lists_confirm_as_the_third_step(self, named):
        run = named.run_of_steps("confirm")

        assert [step["url_name"] for step in run][-1] == CONFIRM_URL
        assert run[-1]["state"] == "current"
        assert len(run) == 3

    def test_confirming_is_listed_once_in_what_is_left(self, named):
        status = Onboarding.objects.status_for(named.person)

        urls = [part["url_name"] for part in status["parts"]]
        assert urls == [CONFIRM_URL]
        assert (status["done"], status["total"]) == (1, 2)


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

        assert response.url == reverse(ABOUT_URL)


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

        assert (bar["value"], bar["max"]) == ("1", "3")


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

        assert hrefs(form) == [reverse(NAME_URL)]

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

        about = page(client, reverse(CONFIRM_URL)).select("dl.ob-summary > div")[2]

        assert "—" not in about.select_one("dd").get_text()
        assert "https://example.org/lab" in about.select_one("dd").get_text()


class TestConfirmingTwice:
    """Confirming again keeps the time of the first confirmation."""

    def test_the_time_is_not_overwritten(self, client, named):
        client.post(reverse(CONFIRM_URL))
        first = Onboarding.objects.get(pk=named.pk).completed

        client.post(reverse(CONFIRM_URL))

        assert Onboarding.objects.get(pk=named.pk).completed == first
