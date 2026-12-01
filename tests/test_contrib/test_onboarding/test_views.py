"""Tests for the steps' frame, the name step, finishing later and the index."""

import pytest
from django.contrib.messages import get_messages
from django.urls import reverse

from fairdm.contrib.onboarding.models import Onboarding
from fairdm.factories import OnboardingFactory, PersonFactory

pytestmark = pytest.mark.django_db

NAME_URL = "onboarding:name"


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
        assert [step["can_open"] for step in run if step["state"] != "current"] == []

    def test_the_first_step_has_no_back_address(self, client, nameless):
        response = client.get(reverse(NAME_URL))

        assert response.context["back_url"] is None
        assert (response.context["number"], response.context["total"]) == (1, 1)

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
        assert response.url == reverse("home")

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

    def test_an_error_is_tied_to_its_field(self, client, nameless):
        response = client.post(reverse(NAME_URL), name_post(given_name=""))
        html = response.content.decode()

        assert 'aria-invalid="true"' in html
        assert 'aria-describedby="error_1_id_given_name"' in html or (
            "id_given_name" in html and "aria-describedby" in html
        )
