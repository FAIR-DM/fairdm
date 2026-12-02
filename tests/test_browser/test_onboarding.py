"""Tests for setting up a profile, from the name step to the dashboard.

The live preview and the rows that come and go happen in the browser only.
"""

import re

import pytest
from django.urls import reverse
from playwright.sync_api import expect

from fairdm.contrib.onboarding.models import Onboarding
from fairdm.core.vocabularies import RESEARCHER_ID
from fairdm.factories import PersonFactory
from tests.conftest import requires_browser, wait_until_still

pytestmark = [requires_browser, pytest.mark.e2e]


@pytest.fixture
def nameless_person():
    """A person who has joined and has no name yet."""
    person = PersonFactory(first_name="", last_name="", name="")
    person.name = ""
    person.save(update_fields=["name"])
    return person


class TestSettingUpAProfile:
    def test_a_person_with_no_name_goes_from_the_name_step_to_the_dashboard(
        self, page, live_server, sign_in, nameless_person
    ):
        sign_in(nameless_person)
        page.goto(live_server.url + "/")
        wait_until_still(page)
        expect(page).to_have_url(live_server.url + reverse("onboarding:name"))

        form = page.locator("form#name-form")
        form.get_by_label("Given names").first.fill("Lena")
        form.get_by_label("Family name").first.fill("Hoffmann")
        preview = page.locator(".ob-preview")
        expect(preview).to_contain_text("Hoffmann")
        expect(preview).to_contain_text("Lena")

        rows = form.locator('[x-data^="mvpFormsetRow"]').locator("visible=true")
        add = form.get_by_role("button", name=re.compile("^Add"))
        expect(rows).to_have_count(0)
        add.click()
        add.click()
        expect(rows).to_have_count(2)
        rows.nth(0).get_by_label("Given names").fill("Lena")
        rows.nth(0).get_by_label("Family name").fill("Meyer")
        rows.nth(1).get_by_label("Given names").fill("Lenka")
        rows.nth(1).get_by_label("Family name").fill("Hoffmann")
        rows.nth(1).get_by_role("button").click()
        expect(rows).to_have_count(1)

        form.get_by_role("button", name=re.compile("^Continue")).click()
        expect(page).to_have_url(
            live_server.url + reverse("onboarding:affiliations")
        )
        nameless_person.refresh_from_db()
        assert nameless_person.alternative_names == ["Lena Meyer"]

        page.get_by_role("button", name=re.compile("^I'm not affiliated")).click()
        expect(page).to_have_url(live_server.url + reverse("onboarding:identifiers"))

        expect(page.locator("#orcid")).to_be_visible()
        identifiers = page.locator("form#identifiers")
        id_rows = identifiers.locator('[x-data^="mvpFormsetRow"]').locator(
            "visible=true"
        )
        expect(id_rows).to_have_count(1)
        identifiers.get_by_role("button", name=re.compile("^Add")).click()
        expect(id_rows).to_have_count(2)
        id_rows.last.locator('select[name$="-type"]').select_option(RESEARCHER_ID)
        id_rows.last.locator('input[name$="-value"]').fill("A-1234-2008")
        identifiers.locator('button[name="action"][value="continue"]').click()
        expect(page).to_have_url(live_server.url + reverse("onboarding:profiles"))

        page.get_by_role("button", name=re.compile("^Continue")).click()
        expect(page).to_have_url(live_server.url + reverse("onboarding:about"))

        page.get_by_role("button", name=re.compile("^Skip")).click()
        expect(page).to_have_url(live_server.url + reverse("onboarding:confirm"))
        listed = page.locator("[data-identifiers-row] [data-identifier]")
        expect(listed).to_have_count(1)
        expect(listed).to_contain_text("A-1234-2008")
        page.locator("form.ob-actions").get_by_role("button").last.click()

        expect(page).to_have_url(live_server.url + "/")
        wait_until_still(page)
        expect(page.locator('[data-card="setting_up"]')).to_have_count(0)
        nameless_person.refresh_from_db()
        assert nameless_person.name == "Lena Hoffmann"
        assert Onboarding.objects.get(person=nameless_person).completed is not None
