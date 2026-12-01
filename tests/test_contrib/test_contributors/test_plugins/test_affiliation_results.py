"""Tests for the organization picker's components, drawn without a page around them."""

import pytest
from bs4 import BeautifulSoup
from django.template.loader import render_to_string

from fairdm.factories import OrganizationFactory

RESULTS = "cotton/contributor/tab/affiliation_results.html"
PICK = "cotton/contributor/tab/pick.html"


def draw(template, **context):
    return BeautifulSoup(render_to_string(template, context), "html.parser")


def icons_of(soup):
    return [
        next(c for c in icon["class"] if c != "bi")
        for icon in soup.select("button.contrib-pick i.bi")
    ]


@pytest.fixture
def portal():
    return [(OrganizationFactory(name="Portal Institute"), "/portal")]


@pytest.mark.django_db
class TestPickIcon:
    def test_a_row_ends_in_a_chevron_unless_given_an_icon(self):
        assert icons_of(draw(PICK, url="/x", name="Row")) == ["bi-chevron-right"]
        assert icons_of(draw(PICK, url="/x", name="Row", icon="plus")) == ["bi-plus"]


@pytest.mark.django_db
class TestAffiliationResults:
    def test_the_inputs_left_out_draw_what_the_tab_always_drew(self, portal):
        soup = draw(RESULTS, others=portal, query="")

        assert not soup.select("[data-contrib-ror-organizations]")
        assert icons_of(soup) == ["bi-chevron-right"]

    def test_the_icon_given_ends_each_portal_and_ORCID_row(self, portal):
        orcid = [
            {"name": "From ORCID", "initials": "FO", "url": "/orcid", "current": True}
        ]

        soup = draw(RESULTS, others=portal, orcid=orcid, pick_icon="plus")

        assert icons_of(soup) == ["bi-plus", "bi-plus"]

    def test_the_heading_given_names_the_ORCID_group(self):
        orcid = [{"name": "From ORCID", "initials": "FO", "url": "/orcid"}]

        soup = draw(RESULTS, orcid=orcid, orcid_label="Sentinel heading")

        assert soup.select_one("ul[aria-label='Sentinel heading']")

    def test_each_ROR_record_is_a_row_of_its_own_group_marked_new(self, portal):
        ror = [
            {"name": "One", "initials": "O", "detail": "Education", "url": "/one"},
            {"name": "Two", "initials": "T", "detail": "Company", "url": "/two"},
        ]

        soup = draw(RESULTS, others=portal, ror=ror)

        rows = soup.select("[data-contrib-ror-organizations] button.contrib-pick")
        assert [row["hx-get"] for row in rows] == ["/one", "/two"]
        assert all(row.select_one(".badge") for row in rows)
