"""Tests for the places a portal template fills on the dashboard.

A test-only template extends ``fairdm/dashboard.html`` and fills places of the page. The
page is read by structure: what each column holds directly, panel by panel, identified by
its ``data-card``. A place with nothing in it must leave no wrapper behind.
"""

import pytest
from bs4 import BeautifulSoup
from django.urls import reverse

from fairdm.factories import UserFactory
from fairdm.views.generic import FairDMHomeView

pytestmark = pytest.mark.django_db

PORTAL_PAGE = """
{% extends "fairdm/dashboard.html" %}
{% block dashboard.getting_started %}
  <section data-card="portal-main">x</section>
{% endblock %}
{% block dashboard.news %}<section data-card="portal-side">x</section>{% endblock %}
{% block dashboard.start %}
  <section data-card="before-start">x</section>
  {{ block.super }}
  <section data-card="after-start">x</section>
{% endblock %}
{% block dashboard.organizations %}
  <section data-card="portal-organizations">x</section>
{% endblock %}
{% block dashboard.tools %}{% endblock %}
"""


def cards_in(node):
    """Return the ``data-card`` of ``node``, else those of the panels inside it."""
    if node.get("data-card"):
        return [node["data-card"]]
    return [panel["data-card"] for panel in node.select("[data-card]")]


def columns_of(client, person):
    """Sign ``person`` in and return the panels each column draws directly.

    Every direct child of a column must be a panel or hold panels: a child with none
    is a wrapper drawn around nothing, and is returned as an empty list so a test
    sees it.
    """
    client.force_login(person)
    response = client.get(reverse("home"))
    assert response.status_code == 200
    page = BeautifulSoup(response.content.decode(), "html.parser")
    return {
        name: [
            cards_in(child)
            for child in page.select_one(selector).find_all(True, recursive=False)
        ]
        for name, selector in {"main": ".ov-main", "side": ".ov-side"}.items()
    }


def flat(column):
    """Return the panels of one column in page order."""
    return [card for cards in column for card in cards]


class TestDashboardPlaces:
    @pytest.fixture
    def portal_page(self, child_template, monkeypatch):
        """Make the home view draw the test-only template."""
        monkeypatch.setattr(
            FairDMHomeView, "dashboard_template_name", child_template(PORTAL_PAGE)
        )

    def test_the_stock_page_draws_only_its_panels(self, client):
        columns = columns_of(client, UserFactory())

        assert flat(columns["main"]) == ["start", "datasets", "projects"]
        assert flat(columns["side"]) == ["organizations", "tools"]
        assert all(cards for column in columns.values() for cards in column)

    def test_an_empty_place_fills_in_each_column(self, client, portal_page):
        columns = columns_of(client, UserFactory())

        assert flat(columns["main"])[0] == "portal-main"
        assert flat(columns["side"])[0] == "portal-side"

    def test_block_super_keeps_a_panel_and_adds_around_it(self, client, portal_page):
        main = flat(columns_of(client, UserFactory())["main"])

        start = main.index("start")
        assert main[start - 1] == "before-start"
        assert main[start + 1] == "after-start"

    def test_a_block_without_super_replaces_the_panel(self, client, portal_page):
        side = flat(columns_of(client, UserFactory())["side"])

        assert "portal-organizations" in side
        assert side.count("organizations") == 0

    def test_an_emptied_block_draws_nothing(self, client, portal_page):
        columns = columns_of(client, UserFactory())

        assert "tools" not in flat(columns["side"])

    def test_the_extended_page_has_only_panels_as_direct_children(
        self, client, portal_page
    ):
        columns = columns_of(client, UserFactory())

        assert flat(columns["main"]) == [
            "portal-main",
            "before-start",
            "start",
            "after-start",
            "datasets",
            "projects",
        ]
        assert flat(columns["side"]) == ["portal-side", "portal-organizations"]
        assert all(cards for column in columns.values() for cards in column)
