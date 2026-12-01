"""Tests for the name form and the other names formset."""

import pytest

from fairdm.contrib.onboarding.forms import NameForm, OtherNameFormSet
from fairdm.factories import PersonFactory

pytestmark = pytest.mark.django_db


def name_data(**changes):
    """Return valid name form data with `changes` applied."""
    data = {"given_name": "Lena", "family_name": "Hoffmann", "public_name": ""}
    data.update(changes)
    return data


class TestNameFormRequiredParts:
    """What the name step asks for."""

    def test_given_and_family_name_are_kept(self):
        form = NameForm(name_data())

        assert form.is_valid()
        assert form.cleaned_data["given_name"] == "Lena"
        assert form.cleaned_data["family_name"] == "Hoffmann"

    def test_a_single_name_needs_no_family_name(self):
        form = NameForm(name_data(family_name="Plato", single_name="on"))

        assert form.is_valid()
        assert form.cleaned_data["family_name"] == ""

    def test_a_single_name_clears_a_typed_family_name(self):
        form = NameForm(name_data(single_name="on"))

        assert form.is_valid()
        assert form.cleaned_data["family_name"] == ""

    @pytest.mark.parametrize(
        ("changes", "field"),
        [
            ({"given_name": ""}, "given_name"),
            ({"family_name": ""}, "family_name"),
        ],
    )
    def test_a_missing_part_is_refused_on_its_field(self, changes, field):
        form = NameForm(name_data(**changes))

        assert not form.is_valid()
        assert list(form.errors) == [field]


class TestNameFormInitial:
    """What the form shows for a person who has a name stored."""

    def test_public_name_is_empty_when_it_is_the_two_names_joined(self):
        person = PersonFactory(first_name="Lena", last_name="Hoffmann")
        person.name = "Lena Hoffmann"

        form = NameForm(person=person)

        assert form.initial["public_name"] == ""
        assert form.initial["given_name"] == "Lena"

    def test_public_name_is_the_stored_name_when_it_differs(self):
        person = PersonFactory(first_name="Lena", last_name="Hoffmann", name="Dr L. H.")

        form = NameForm(person=person)

        assert form.initial["public_name"] == "Dr L. H."

    def test_a_single_name_is_compared_with_the_given_name_alone(self):
        person = PersonFactory(first_name="Plato", last_name="", name="Plato")

        form = NameForm(person=person, single_name=True)

        assert form.initial["public_name"] == ""
        assert form.initial["single_name"] is True


class TestOtherNameFormSet:
    """The other names a person has published under."""

    def test_stored_names_are_split_at_the_last_space(self):
        formset = OtherNameFormSet.for_names(["Lena Marie Hoffmann", "Madonna"])

        assert [form.initial for form in formset.forms] == [
            {"given_name": "Lena Marie", "family_name": "Hoffmann"},
            {"given_name": "", "family_name": "Madonna"},
        ]

    def test_joined_gives_the_stored_string_back(self):
        names = ["Lena Marie Hoffmann", "Madonna"]
        formset = OtherNameFormSet.for_names(names)

        assert [form.joined() for form in formset.forms] == names

    def test_names_leaves_out_removed_and_empty_rows(self):
        data = {
            "others-TOTAL_FORMS": "3",
            "others-INITIAL_FORMS": "0",
            "others-0-given_name": "Lena",
            "others-0-family_name": "Meyer",
            "others-1-given_name": "Gone",
            "others-1-family_name": "Name",
            "others-1-DELETE": "on",
            "others-2-given_name": "",
            "others-2-family_name": "",
        }
        formset = OtherNameFormSet(data, prefix="others")

        assert formset.is_valid()
        assert formset.names() == ["Lena Meyer"]
