"""Tests that the autocomplete controls start on the page they are drawn on.

``base.html`` loads django-tomselect's script deferred, so it runs after the page is
parsed. A control drawn with the page waits for it, which only a browser shows.
"""

import pytest
from django.urls import reverse

from fairdm.factories import PersonFactory
from tests.conftest import requires_browser, wait_until_still

pytestmark = [requires_browser, pytest.mark.e2e]

STARTED = (
    "name => document.querySelector(`select[name='${name}']`).tomselect !== undefined"
)


class TestAutocompleteControls:
    def test_a_list_filter_starts_its_control(self, page, live_server, open_dataset):
        page.goto(live_server.url + reverse("dataset-list"))
        wait_until_still(page)

        assert page.evaluate(STARTED, "project") is True

    def test_a_form_starts_its_control(self, page, live_server, sign_in):
        sign_in(PersonFactory())
        page.goto(live_server.url + reverse("dataset-create"))
        wait_until_still(page)

        assert page.evaluate(STARTED, "project") is True
