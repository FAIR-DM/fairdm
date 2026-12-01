"""Tests for the name form and the other names formset."""

import pytest
from django.utils import timezone

from fairdm.contrib.onboarding.forms import (
    AboutForm,
    AffiliationDetailsForm,
    LinkForm,
    NameForm,
    OtherNameFormSet,
    link_formset_class,
)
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


def link_data(urls, initial=0, prefix="links"):
    """Return posted link rows for `urls`, with `initial` rows said to be stored."""
    data = {
        f"{prefix}-TOTAL_FORMS": str(len(urls)),
        f"{prefix}-INITIAL_FORMS": str(initial),
    }
    data.update({f"{prefix}-{i}-url": url for i, url in enumerate(urls)})
    return data


class TestLinkForm:
    """One link a person adds to their profile."""

    def test_a_bare_address_is_stored_with_https_in_front(self):
        form = LinkForm({"url": "example.org/lab"})

        assert form.is_valid()
        assert form.cleaned_data["url"] == "https://example.org/lab"

    def test_a_typed_https_is_not_doubled(self):
        form = LinkForm({"url": "https://example.org"})

        assert form.is_valid()
        assert form.cleaned_data["url"] == "https://example.org"

    @pytest.mark.parametrize("value", ["http://example.org", "not an address"])
    def test_an_insecure_or_invalid_address_is_refused_on_the_link(self, value):
        form = LinkForm({"url": value})

        assert not form.is_valid()
        assert "url" in form.errors

    def test_an_empty_link_is_accepted(self):
        assert LinkForm({"url": ""}).is_valid()

    def test_the_initial_value_drops_a_leading_https(self):
        form = LinkForm(initial={"url": "https://example.org/lab"})

        assert form["url"].value() == "example.org/lab"

    def test_a_stored_http_link_shows_in_full_and_is_refused_unchanged(self):
        form = LinkForm(initial={"url": "http://example.org/lab"})
        assert form["url"].value() == "http://example.org/lab"

        bound = LinkForm({"url": "http://example.org/lab"})

        assert not bound.is_valid()
        assert "https" in str(bound.errors["url"])


class TestLinkFormSet:
    """How many link rows the formset offers."""

    def test_no_stored_link_allows_three_and_opens_with_one_empty_row(self):
        formset = link_formset_class(0)(prefix="links", initial=[])

        assert formset.max_num == 3
        assert len(formset.forms) == 1

    def test_three_stored_links_leave_no_extra_row(self):
        initial = [{"url": f"https://example.org/{i}"} for i in range(3)]

        formset = link_formset_class(3)(prefix="links", initial=initial)

        assert len(formset.forms) == 3

    def test_a_fourth_row_posted_past_three_stored_is_refused(self):
        urls = [f"https://example.org/{i}" for i in range(4)]

        formset = link_formset_class(3)(link_data(urls, initial=3), prefix="links")

        assert not formset.is_valid()

    def test_five_stored_links_are_all_kept_and_a_sixth_is_refused(self):
        initial = [{"url": f"https://example.org/{i}"} for i in range(5)]
        assert len(link_formset_class(5)(prefix="links", initial=initial).forms) == 5

        five = [f"https://example.org/{i}" for i in range(5)]
        assert link_formset_class(5)(
            link_data(five, initial=5), prefix="links"
        ).is_valid()

        six = [f"https://example.org/{i}" for i in range(6)]
        assert not link_formset_class(5)(
            link_data(six, initial=5), prefix="links"
        ).is_valid()

    def test_links_lists_the_kept_rows(self):
        data = link_data(["example.org", "", "https://b.org"])
        data["links-2-DELETE"] = "on"

        formset = link_formset_class(0)(data, prefix="links")

        assert formset.is_valid()
        assert formset.links() == ["https://example.org"]


class TestAboutForm:
    """The profile image and biography."""

    def test_it_saves_the_biography_on_the_person(self):
        person = PersonFactory()

        form = AboutForm({"profile": "I study lakes."}, instance=person)

        assert form.is_valid()
        form.save()
        person.refresh_from_db()
        assert person.profile == "I study lakes."

    def test_it_has_only_the_image_and_the_biography(self):
        assert list(AboutForm().fields) == ["image", "profile"]


def date_parts(**dates):
    """Return the posted parts of partial dates given as ISO text, by field name."""
    data = {}
    for name, value in dates.items():
        year, month, day = [*value.split("-"), "", ""][:3]
        data |= {f"{name}_year": year, f"{name}_month": month, f"{name}_day": day}
    return data


class TestAffiliationDetailsFormDates:
    """The dates may not be in the future, and Until may not precede Since."""

    @staticmethod
    def form(**dates):
        return AffiliationDetailsForm(date_parts(**dates), new_org=False, first=False)

    @pytest.mark.parametrize("field", ["start", "end"])
    def test_a_year_that_has_not_come_is_refused(self, field):
        form = self.form(**{field: str(timezone.localdate().year + 1)})

        assert not form.is_valid()
        assert field in form.errors

    @pytest.mark.parametrize("field", ["start", "end"])
    def test_this_year_is_accepted(self, field):
        form = self.form(**{field: str(timezone.localdate().year)})

        assert form.is_valid()

    @pytest.mark.parametrize(
        ("start", "end", "refused"),
        [
            ("2020-06", "2019", True),
            ("2020-06-15", "2020-06-14", True),
            ("2020-06", "2020", False),
            ("2020", "2020-03", False),
            ("2019", "2020", False),
        ],
    )
    def test_until_is_compared_with_since_at_their_precision(self, start, end, refused):
        form = self.form(start=start, end=end)

        assert form.is_valid() is not refused
        assert ("end" in form.errors) is refused

    def test_the_dates_may_be_left_out(self):
        form = self.form()

        assert form.is_valid()
        assert form.cleaned_data["start"] == ""
        assert form.cleaned_data["end"] == ""


class TestAffiliationDetailsFormFields:
    """Which fields the form carries."""

    def test_type_and_city_are_asked_for_a_new_organization_only(self):
        new = AffiliationDetailsForm(new_org=True, first=False)
        known = AffiliationDetailsForm(new_org=False, first=False)

        assert {"type", "city"} <= set(new.fields)
        assert not {"type", "city"} & set(known.fields)
        assert new.fields["type"].initial == "other"

    def test_the_type_is_one_of_the_organization_types(self):
        form = AffiliationDetailsForm({"type": "spaceship"}, new_org=True, first=False)

        assert not form.is_valid()
        assert "type" in form.errors

    def test_primary_is_not_asked_of_a_first_affiliation(self):
        first = AffiliationDetailsForm(new_org=False, first=True)
        later = AffiliationDetailsForm(new_org=False, first=False)

        assert "main" not in first.fields
        assert "main" in later.fields

    def test_the_department_is_limited_to_255_characters(self):
        form = AffiliationDetailsForm(
            {"department": "x" * 256}, new_org=False, first=False
        )

        assert not form.is_valid()
        assert "department" in form.errors
