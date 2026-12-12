"""Tests for ``fairdm/static/js/record-formats.js``, the Metadata viewer of a record page.

Only a browser runs the script: it fetches each format from the address that serves it,
remembers the last format in the browser's storage, reads the page address's fragment,
and writes to the clipboard. The markup the page gives it is tested with the test client
in ``tests/test_contrib/test_formats/test_viewer.py``.
"""

import json

import pytest
from playwright.sync_api import expect

from tests.conftest import requires_browser, wait_until_still

pytestmark = requires_browser

DIALOG = "[data-rf-dialog]"
STORAGE_KEY = "fairdm.recordFormat"


def tab(page, key):
    """The viewer's tab for a format."""
    return page.locator(f'[data-rf-tab="{key}"]')


def selected(page):
    """The key of the viewer's chosen tab."""
    return page.locator('[data-rf-tab][aria-selected="true"]').get_attribute(
        "data-rf-tab"
    )


@pytest.fixture
def record_url(live_server, open_dataset):
    """The address of a public dataset's page."""
    return live_server.url + open_dataset.get_absolute_url()


@pytest.fixture
def viewer(page, record_url):
    """A dataset's page with the viewer opened by the Metadata button."""
    page.goto(record_url)
    page.locator("a[data-rf-open]").click()
    expect(page.locator(DIALOG)).to_be_visible()
    expect(page.locator("[data-rf-code]")).not_to_be_empty()
    return page


def served(page, live_server, key):
    """What a format's address answers, as a program asking for it would read it."""
    entry = next(
        f
        for f in json.loads(page.locator("#rf-formats").text_content())
        if f["key"] == key
    )
    response = page.context.request.get(
        live_server.url + entry["url"], headers={"Accept": entry["media_type"]}
    )
    assert response.ok
    return response.text()


class TestSwitchingTabs:
    def test_a_tab_shows_the_text_its_address_answers(self, viewer, live_server):
        tab(viewer, "bibtex").click()
        expect(viewer.locator("[data-rf-address]")).to_contain_text("bibtex")

        shown = viewer.locator("[data-rf-code]")
        expect(shown).to_have_text(served(viewer, live_server, "bibtex"))

    def test_a_json_tab_shows_the_same_document_its_address_answers(
        self, viewer, live_server
    ):
        tab(viewer, "datacite").click()
        expect(viewer.locator("[data-rf-address]")).to_contain_text("datacite")
        expect(viewer.locator("[data-rf-state=ready]")).to_have_count(1)

        shown = json.loads(viewer.locator("[data-rf-code]").text_content())
        assert shown == json.loads(served(viewer, live_server, "datacite"))

    def test_the_tabs_stay_on_one_row(self, viewer):
        tops = viewer.eval_on_selector_all(
            "[data-rf-tab]",
            "els => els.map(e => Math.round(e.getBoundingClientRect().top))",
        )
        assert len(set(tops)) == 1

    def test_the_viewer_keeps_its_size_from_tab_to_tab(self, viewer):
        box = viewer.locator(".rf-dialog__box")
        wait_until_still(viewer)
        before = box.bounding_box()

        tab(viewer, "text").click()
        expect(viewer.locator("[data-rf-state=ready]")).to_have_count(1)
        after = box.bounding_box()

        assert (before["width"], before["height"]) == (after["width"], after["height"])


class TestReopening:
    def test_the_viewer_opens_on_json_the_first_time(self, viewer):
        assert selected(viewer) == "json"

    def test_the_viewer_reopens_on_the_last_format_used(self, viewer, record_url):
        tab(viewer, "ris").click()
        expect(viewer.locator("[data-rf-state=ready]")).to_have_count(1)
        assert viewer.evaluate(f"localStorage.getItem('{STORAGE_KEY}')") == "ris"

        viewer.goto(record_url)
        viewer.locator("a[data-rf-open]").click()

        expect(tab(viewer, "ris")).to_have_attribute("aria-selected", "true")


class TestTheAddressFragment:
    def test_metadata_with_a_key_opens_that_tab(self, page, record_url):
        page.goto(record_url + "#metadata-datacite-xml")

        expect(page.locator(DIALOG)).to_be_visible()
        expect(tab(page, "datacite-xml")).to_have_attribute("aria-selected", "true")

    def test_cite_opens_the_citation(self, page, record_url):
        page.goto(record_url + "#cite")

        expect(page.locator(DIALOG)).to_be_visible()
        expect(tab(page, "text")).to_have_attribute("aria-selected", "true")

    def test_a_key_the_record_lacks_leaves_the_viewer_closed(self, page, record_url):
        page.goto(record_url + "#metadata-nothing-like-it")

        expect(page.locator("main, body").first).to_be_visible()
        expect(page.locator(DIALOG)).not_to_be_visible()


class TestCopyAndDownload:
    @pytest.fixture(autouse=True)
    def clipboard(self, page, live_server):
        """Let the page read what it wrote to the clipboard."""
        page.context.grant_permissions(
            ["clipboard-read", "clipboard-write"], origin=live_server.url
        )

    def test_copy_puts_the_whole_text_on_the_clipboard_and_says_so(self, viewer):
        text = viewer.locator("[data-rf-code]").text_content()

        viewer.locator("[data-rf-copy]").click()

        expect(viewer.locator(".rf-dialog .ov-copied")).to_be_visible()
        assert viewer.evaluate("navigator.clipboard.readText()") == text

    def test_copy_address_puts_the_formats_address_on_the_clipboard(self, viewer):
        address = viewer.locator("[data-rf-address]").text_content()

        viewer.locator("[data-copy-from=rf-address]").click()

        expect(viewer.locator("[data-copy-from=rf-address]")).to_have_attribute(
            "data-copied", "true"
        )
        assert viewer.evaluate("navigator.clipboard.readText()") == address

    def test_download_is_the_same_text_as_a_file(self, viewer, live_server):
        tab(viewer, "bibtex").click()
        expect(viewer.locator("[data-rf-state=ready]")).to_have_count(1)
        shown = viewer.locator("[data-rf-code]").text_content()

        with viewer.expect_download() as download:
            viewer.locator("[data-rf-download]").click()

        assert download.value.suggested_filename.endswith(".bib")
        with open(download.value.path(), encoding="utf-8") as saved:
            assert saved.read() == shown


class TestAFailedLoad:
    def test_the_error_shows_a_retry_works_and_other_tabs_still_work(
        self, viewer, live_server
    ):
        ris_tab = tab(viewer, "ris")
        entry = next(
            f
            for f in json.loads(viewer.locator("#rf-formats").text_content())
            if f["key"] == "ris"
        )
        failing = {"on": True}

        def answer(route):
            if failing["on"]:
                route.fulfill(status=503, body="down")
            else:
                route.continue_()

        viewer.route("**" + entry["url"].split("?")[0] + "*", answer)

        ris_tab.click()
        expect(viewer.locator("[data-rf-state=error]")).to_have_count(1)
        expect(viewer.locator("[data-rf-retry]")).to_be_visible()

        tab(viewer, "json").click()
        expect(viewer.locator("[data-rf-state=ready]")).to_have_count(1)
        expect(viewer.locator("[data-rf-retry]")).to_have_count(0)

        failing["on"] = False
        ris_tab.click()
        expect(viewer.locator("[data-rf-state=ready]")).to_have_count(1)
        expect(viewer.locator("[data-rf-code]")).to_have_text(
            served(viewer, live_server, "ris")
        )
