"""Tests for ``fairdm/static/js/record-formats.js``, the Metadata viewer of a record.

Only a browser runs the script: it fetches each format from the address that serves it,
remembers the last format in the browser's storage, reads the page address's fragment,
and writes to the clipboard. The markup the page gives it is tested with the test client
in ``tests/test_contrib/test_formats/test_viewer.py``.
"""

import json

import pytest
from playwright.sync_api import expect

from tests.conftest import requires_browser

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


def entry_of(page, key):
    """What the page tells the script about a format."""
    return next(
        f
        for f in json.loads(page.locator("#rf-formats").text_content())
        if f["key"] == key
    )


def served(page, live_server, key):
    """What a format's address answers, as a program asking for it would read it."""
    entry = entry_of(page, key)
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


class TestWhatTheViewerShows:
    def test_a_json_tab_is_indented_and_highlighted(self, viewer, live_server):
        tab(viewer, "json").click()
        expect(viewer.locator("[data-rf-state=ready]")).to_have_count(1)

        shown = viewer.locator("[data-rf-code]").text_content()

        assert shown == json.dumps(
            json.loads(served(viewer, live_server, "json")), indent=2
        )
        assert viewer.locator("[data-rf-code] .rf-k").count() > 0

    @pytest.mark.parametrize(
        ("key", "marker"),
        [("datacite-xml", ".rf-t"), ("bibtex", ".rf-t"), ("ris", ".rf-k")],
    )
    def test_xml_bibtex_and_ris_are_highlighted(self, viewer, key, marker):
        tab(viewer, key).click()
        expect(viewer.locator("[data-rf-state=ready]")).to_have_count(1)

        assert viewer.locator(f"[data-rf-code] {marker}").count() > 0

    def test_the_specification_link_shows_where_the_format_has_one(self, viewer):
        tab(viewer, "jsonld").click()
        link = viewer.locator("[data-rf-spec]")

        expect(link).to_be_visible()
        expect(link).to_have_attribute("href", entry_of(viewer, "jsonld")["spec_url"])

        tab(viewer, "text").click()

        expect(link).to_be_hidden()

    def test_the_citations_note_shows_on_a_citation_tab_only(self, viewer):
        note = viewer.locator("[data-rf-note]")

        tab(viewer, "json").click()
        expect(note).to_be_hidden()
        tab(viewer, "bibtex").click()
        expect(note).to_be_visible()

    def test_open_and_download_point_at_the_formats_addresses(self, viewer):
        tab(viewer, "datacite").click()
        entry = entry_of(viewer, "datacite")
        download = viewer.locator("[data-rf-download]")
        assert entry["download_url"] != entry["url"]

        expect(viewer.locator("[data-rf-raw]")).to_have_attribute("href", entry["url"])
        expect(download).to_have_attribute("href", entry["download_url"])
        expect(download).to_have_attribute("download", entry["filename"])


class TestMovingBetweenTabs:
    def test_the_arrow_keys_home_and_end_move_the_choice_and_wrap(self, viewer):
        keys = viewer.eval_on_selector_all(
            "[data-rf-tab]", "els => els.map(e => e.dataset.rfTab)"
        )
        tab(viewer, keys[0]).focus()

        viewer.keyboard.press("ArrowRight")
        assert selected(viewer) == keys[1]
        viewer.keyboard.press("ArrowLeft")
        viewer.keyboard.press("ArrowLeft")
        assert selected(viewer) == keys[-1]
        viewer.keyboard.press("Home")
        assert selected(viewer) == keys[0]
        viewer.keyboard.press("End")
        assert selected(viewer) == keys[-1]

    def test_only_the_chosen_tab_can_be_reached_with_the_tab_key(self, viewer):
        tab(viewer, "ris").click()

        expect(viewer.locator('[data-rf-tab][tabindex="0"]')).to_have_count(1)
        expect(tab(viewer, "ris")).to_have_attribute("tabindex", "0")

    def test_the_address_follows_the_tab_and_is_cleared_when_it_closes(self, viewer):
        tab(viewer, "bibtex").click()
        assert viewer.evaluate("location.hash") == "#metadata-bibtex"

        viewer.keyboard.press("Escape")

        expect(viewer.locator(DIALOG)).not_to_be_visible()
        assert viewer.evaluate("location.hash") == ""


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


class TestTheMetadataButton:
    def test_a_click_with_a_modifier_goes_to_the_address_not_the_viewer(
        self, page, record_url
    ):
        page.goto(record_url)

        page.locator("a[data-rf-open]").click(modifiers=["Control"])

        expect(page.locator(DIALOG)).not_to_be_visible()


class TestTheAddressFragment:
    def test_metadata_alone_opens_the_last_format_used(self, viewer, record_url):
        tab(viewer, "ris").click()
        expect(viewer.locator("[data-rf-state=ready]")).to_have_count(1)
        viewer.goto(record_url)
        viewer.goto(record_url + "#metadata")

        expect(viewer.locator(DIALOG)).to_be_visible()
        expect(tab(viewer, "ris")).to_have_attribute("aria-selected", "true")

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

        viewer.locator("[data-copy-from=rf-code]").click()

        expect(viewer.locator(".rf-dialog .ov-copied")).to_be_visible()
        assert viewer.evaluate("navigator.clipboard.readText()") == text

    def test_copy_before_the_text_has_loaded_copies_nothing(self, viewer):
        entry = entry_of(viewer, "ris")
        viewer.route(
            "**" + entry["url"].split("?")[0] + "*",
            lambda route: route.fulfill(status=503, body="down"),
        )
        viewer.evaluate("navigator.clipboard.writeText('before')")

        tab(viewer, "ris").click()
        viewer.locator("[data-copy-from=rf-code]").click()

        expect(viewer.locator(".rf-dialog .ov-copied")).not_to_be_visible()
        assert viewer.evaluate("navigator.clipboard.readText()") == "before"

    def test_a_refused_clipboard_write_shows_the_failed_note(self, viewer):
        viewer.evaluate(
            "() => { navigator.clipboard.writeText = "
            "() => Promise.reject(new Error('no')); }"
        )

        viewer.locator("[data-copy-from=rf-code]").click()

        expect(viewer.locator("[data-rf-error]")).to_be_visible()
        expect(viewer.locator(".rf-dialog .ov-copied")).not_to_be_visible()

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
    @pytest.mark.parametrize(
        ("status", "message"),
        [
            (429, "data-busy"),
            (404, "data-unavailable"),
            (403, "data-unavailable"),
            (503, "data-failed"),
        ],
    )
    def test_the_note_says_what_the_status_means(self, viewer, status, message):
        entry = entry_of(viewer, "ris")
        viewer.route(
            "**" + entry["url"].split("?")[0] + "*",
            lambda route: route.fulfill(status=status, body="no"),
        )

        tab(viewer, "ris").click()

        expect(viewer.locator("[data-rf-error]")).to_have_text(
            viewer.locator("template[data-rf-failed]").get_attribute(message)
        )

    def test_the_error_shows_a_retry_works_and_other_tabs_still_work(
        self, viewer, live_server
    ):
        ris_tab = tab(viewer, "ris")
        entry = entry_of(viewer, "ris")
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
