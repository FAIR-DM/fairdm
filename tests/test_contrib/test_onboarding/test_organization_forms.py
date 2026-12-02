"""Tests for the forms of the organization pages."""

import pytest

from fairdm.contrib.onboarding.organization_forms import TakeControlForm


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
