"""Tests for the forms of the organization pages."""

import json
from pathlib import Path
from unittest import mock

import pytest

from fairdm.contrib.contributors.models import Affiliation, Organization
from fairdm.contrib.contributors.services.affiliating import Affiliating
from fairdm.contrib.contributors.services.registries import (
    RegistryUnavailable,
    Ror,
    SearchLimitReached,
)
from fairdm.contrib.onboarding.organization_forms import (
    NewOrganizationForm,
    TakeControlForm,
)
from fairdm.factories import OrganizationFactory, PersonFactory

GFZ = "04z8jg394"
RECORDED_ROR = (
    Path(__file__).parents[1] / "test_contributors" / "recorded" / "ror-record.json"
)


class TestTakeControlForm:
    def test_the_domain_route_asks_for_a_position_and_no_note(self):
        form = TakeControlForm(route="domain")

        assert list(form.fields) == ["position"]

    @pytest.mark.parametrize("route", ["managers", "community"])
    def test_the_other_routes_ask_for_a_position_and_a_note(self, route):
        form = TakeControlForm(route=route)

        assert list(form.fields) == ["position", "note"]

    def test_both_may_be_left_empty(self):
        form = TakeControlForm({}, route="community")

        assert form.is_valid()
        assert form.cleaned_data == {"position": "", "note": ""}

    def test_every_field_says_what_it_is_for(self):
        form = TakeControlForm(route="community")

        assert all(field.help_text for field in form.fields.values())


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


@pytest.mark.django_db
class TestNewOrganizationForm:
    @pytest.fixture
    def person(self):
        return PersonFactory()

    def form(self, person, **given):
        data = {"name": "Open Water Lab", "type": "other", **given}
        return NewOrganizationForm(data, person=person)

    def test_a_name_and_a_kind_are_enough(self, person):
        form = self.form(person)

        assert form.is_valid(), form.errors
        assert form.cleaned_data["parent"] is None

    @pytest.mark.parametrize("missing", ["name", "type"])
    def test_a_name_and_a_kind_are_required(self, person, missing):
        form = self.form(person, **{missing: ""})

        assert missing in form.errors

    def test_an_invalid_website_is_refused(self, person):
        form = self.form(person, website="not a web address")

        assert "website" in form.errors

    def test_a_website_typed_without_a_scheme_gets_https(self, person):
        form = self.form(person, website="example.org/lab")

        assert form.is_valid(), form.errors
        assert form.cleaned_data["website"] == "https://example.org/lab"

    def test_the_website_box_asks_the_browser_for_a_web_address(self, person):
        form = self.form(person)

        assert form["website"].field.widget.input_type == "url"

    def test_a_name_the_portal_holds_is_refused(self, person):
        OrganizationFactory(name="Open Water Lab")

        form = self.form(person, name="open water lab")

        assert "name" in form.errors

    def test_a_portal_parent_is_accepted(self, person):
        parent = OrganizationFactory()

        form = self.form(person, parent=f"org:{parent.uuid}")

        assert form.is_valid(), form.errors
        assert form.cleaned_data["parent"] == parent

    @pytest.mark.parametrize(
        "value",
        ["garbage", "org:not-a-uuid!", "org:", "ror:", "ror:not-an-id", "team:1"],
    )
    def test_a_malformed_parent_is_refused(self, person, ror_says, value):
        form = self.form(person, parent=value)

        assert "parent" in form.errors

    def test_a_portal_parent_nobody_holds_is_refused(self, person):
        form = self.form(person, parent="org:6f1c1f0e-9f4b-4d3c-8b0e-2f7a1e5d9c11")

        assert "parent" in form.errors

    def test_a_registry_parent_the_registry_does_not_hold_is_refused(
        self, person, ror_says
    ):
        ror_says(None)

        form = self.form(person, parent=f"ror:{GFZ}")

        assert "parent" in form.errors

    @pytest.mark.parametrize("failure", [RegistryUnavailable, SearchLimitReached])
    def test_a_registry_that_does_not_answer_is_a_form_error(
        self, person, ror_says, monkeypatch, failure
    ):
        def refuse(self, identifier):
            raise failure("no")

        monkeypatch.setattr(Ror, "data", refuse)

        form = self.form(person, parent=f"ror:{GFZ}")

        assert "parent" in form.errors

    def test_checking_a_registry_parent_adds_nothing(self, person, ror_says):
        form = self.form(person, parent=f"ror:{GFZ}")

        assert form.is_valid(), form.errors
        assert Organization.objects.count() == 0

    def test_saving_adds_the_organization_with_the_person_as_owner(self, person):
        form = self.form(
            person, city="Bonn", website="example.org", profile="A small lab."
        )
        assert form.is_valid(), form.errors

        organization = form.save()

        assert organization.name == "Open Water Lab"
        assert organization.city == "Bonn"
        assert organization.links == ["https://example.org"]
        assert organization.profile == "A small lab."
        owner = organization.affiliations.get(person=person)
        assert owner.type == Affiliation.MembershipType.OWNER

    def test_saving_with_a_portal_parent_makes_it_the_parent(self, person):
        parent = OrganizationFactory()
        form = self.form(person, parent=f"org:{parent.uuid}")
        assert form.is_valid(), form.errors

        assert form.save().parent == parent

    def test_saving_with_a_registry_parent_adds_it_with_the_organization(
        self, person, ror_says
    ):
        form = self.form(person, parent=f"ror:{GFZ}")
        assert form.is_valid(), form.errors

        organization = form.save()

        assert organization.parent is not None
        assert organization.parent.identifiers.filter(value__contains=GFZ).exists()

    def test_a_failure_after_the_registry_parent_is_added_leaves_nothing(
        self, person, ror_says, monkeypatch
    ):
        form = self.form(person, parent=f"ror:{GFZ}")
        assert form.is_valid(), form.errors
        monkeypatch.setattr(
            Affiliating, "create_organization", mock.Mock(side_effect=ValueError)
        )

        with pytest.raises(ValueError):
            form.save()

        assert Organization.objects.count() == 0
