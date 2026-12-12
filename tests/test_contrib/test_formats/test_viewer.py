"""The Metadata button in a record's header and the viewer it opens."""

import json
from dataclasses import replace

import pytest
from bs4 import BeautifulSoup
from django.test import Client

from demo.factories import RockSampleFactory, XRFMeasurementFactory
from fairdm.contrib.formats.addresses import format_address
from fairdm.contrib.formats.registry import FAMILIES, formats
from fairdm.factories import (
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.utils.choices import Visibility


@pytest.fixture
def every_kind(db):
    """One public record of each of the six kinds."""
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    sample = RockSampleFactory(dataset=dataset, name="Basalt cobble")
    return {
        "project": ProjectFactory(funding=None, visibility=Visibility.PUBLIC),
        "dataset": dataset,
        "sample": sample,
        "measurement": XRFMeasurementFactory(dataset=dataset, sample=sample),
        "person": PersonFactory(),
        "organization": OrganizationFactory(),
    }


def page_of(record):
    """Fetch a record's page as a reader and parse it."""
    response = Client().get(record.get_absolute_url())
    assert response.status_code == 200
    return BeautifulSoup(response.content, "html.parser")


def tabs_of(soup):
    """The viewer's tabs, as the data the script reads from the page."""
    return json.loads(soup.find("script", id="rf-formats").string)


@pytest.mark.django_db
class TestTheMetadataButton:
    def test_every_kind_has_a_button_that_links_to_the_records_json(self, every_kind):
        failures = []
        for kind, record in every_kind.items():
            button = page_of(record).select_one("a[data-rf-open]")
            want = format_address(record, formats.get("json"))
            if button is None or button["href"] != want:
                failures.append(kind)
        assert failures == []

    def test_the_button_announces_that_it_opens_a_dialog(self, every_kind):
        button = page_of(every_kind["dataset"]).select_one("a[data-rf-open]")

        assert button["aria-haspopup"] == "dialog"

    def test_a_record_with_no_api_address_has_no_button(self, every_kind, monkeypatch):
        person = every_kind["person"]
        monkeypatch.setattr(type(person), "get_api_url", lambda self: None)
        soup = page_of(person)
        assert soup.select_one("[data-rf-open]") is None
        assert soup.select_one("[data-rf-dialog]") is None

    def test_the_cite_and_rest_api_buttons_stay(self, every_kind):
        assert page_of(every_kind["dataset"]).select_one("[data-jump-cite]")
        hrefs = [a["href"] for a in page_of(every_kind["person"]).select("a")]
        assert every_kind["person"].get_api_url() in hrefs


@pytest.mark.django_db
class TestTheViewer:
    def test_it_lists_each_format_of_the_kind_in_family_order_with_its_address(
        self, every_kind
    ):
        failures = []
        for kind, record in every_kind.items():
            soup = page_of(record)
            tabs = tabs_of(soup)
            want = [
                (f.key, format_address(record, f)) for f in formats.for_record(record)
            ]
            shown = [t["data-rf-tab"] for t in soup.select("[data-rf-tab]")]
            ranks = [FAMILIES.index(t["family"]) for t in tabs]
            if [(t["key"], t["url"]) for t in tabs] != want:
                failures.append(f"{kind}: addresses")
            if shown != [key for key, _ in want] or ranks != sorted(ranks):
                failures.append(f"{kind}: order")
        assert failures == []

    def test_a_divider_sits_between_two_tabs_of_different_families_only(
        self, every_kind
    ):
        failures = []
        for kind, record in every_kind.items():
            row = page_of(record).select_one(".rf-tabs").find_all(recursive=False)
            order = [
                formats.get(el["data-rf-tab"]).family
                if el.has_attr("data-rf-tab")
                else None
                for el in row
            ]
            tabs = [family for family in order if family]
            want = [tabs[0]]
            for family in tabs[1:]:
                if family != want[-1]:
                    want.append(None)
                want.append(family)
            if order != want:
                failures.append(kind)
        assert failures == []

    def test_each_tab_carries_the_download_address_file_name_and_highlighting(
        self, every_kind
    ):
        highlighting = {
            "json": "json",
            "jsonld": "json",
            "datacite": "json",
            "datacite-xml": "xml",
            "text": "prose",
            "bibtex": "plain",
            "ris": "plain",
        }
        failures = []
        for kind, record in every_kind.items():
            for tab in tabs_of(page_of(record)):
                fmt = formats.get(tab["key"])
                got = (tab["download_url"], tab["filename"], tab["language"])
                want = (
                    format_address(record, fmt, download=True),
                    f"{record.uuid}.{fmt.extension}",
                    highlighting[tab["key"]],
                )
                if got != want:
                    failures.append(f"{kind} {tab['key']}")
        assert failures == []

    def test_a_person_and_an_organization_have_no_datacite_xml_or_citation(
        self, every_kind
    ):
        for kind in ("person", "organization"):
            tabs = tabs_of(page_of(every_kind[kind]))
            assert {t["key"] for t in tabs}.isdisjoint({"datacite-xml", "text"})
            assert "citation" not in {t["family"] for t in tabs}

    def test_the_citations_note_is_in_the_viewer_where_the_citation_has_one(
        self, every_kind
    ):
        project = page_of(every_kind["project"])
        assert project.select_one("[data-rf-note]").get_text(strip=True)
        assert page_of(every_kind["person"]).select_one("[data-rf-note]") is None

    def test_a_registered_format_appears_in_the_tabs(self, every_kind, monkeypatch):
        extra = replace(
            formats.get("json"),
            key="extra",
            name="Extra",
            media_type="application/x-extra",
            kinds=("dataset",),
        )
        monkeypatch.setattr(formats, "by_key", {**formats.by_key, "extra": extra})
        assert "extra" in [t["key"] for t in tabs_of(page_of(every_kind["dataset"]))]
        assert "extra" not in [
            t["key"] for t in tabs_of(page_of(every_kind["project"]))
        ]


@pytest.mark.django_db
class TestTheViewersSpecificationLink:
    def test_each_tab_carries_its_formats_specification_address(self, every_kind):
        tabs = tabs_of(page_of(every_kind["dataset"]))
        assert {t["key"]: t["spec_url"] for t in tabs} == {
            t["key"]: formats.get(t["key"]).spec_url for t in tabs
        }

    def test_a_shipped_formats_specification_address_is_secure_or_absent(self):
        insecure = [
            f.key
            for f in formats.by_key.values()
            if f.spec_url and not f.spec_url.startswith("https://")
        ]
        assert insecure == []

    def test_the_link_is_hidden_until_a_format_has_an_address(self, every_kind):
        link = page_of(every_kind["dataset"]).select_one("a[data-rf-spec]")
        assert link is not None and link.has_attr("hidden")


@pytest.mark.django_db
class TestTheViewersFailedLoadNote:
    def test_no_alert_is_in_the_page_until_a_load_fails(self, every_kind):
        dialog = page_of(every_kind["dataset"]).select_one("[data-rf-dialog]")
        template = dialog.find("template", attrs={"data-rf-failed": True})
        assert template is not None
        assert template.select_one("[data-rf-retry]") is not None
        outside = [
            el
            for el in dialog.select(".alert")
            if template not in el.find_parents("template")
        ]
        assert outside == []
