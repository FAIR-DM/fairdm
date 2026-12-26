"""Tests for the places a portal template fills on the dashboard.

A test-only template extends ``fairdm/dashboard.html`` and fills places of the page.
The page is read by structure: what each column holds directly, panel by panel,
identified by its ``data-card``. A place with nothing in it must leave no wrapper
behind.
"""

import pytest
from allauth.socialaccount.models import SocialAccount
from bs4 import BeautifulSoup
from django.urls import reverse
from django.utils import timezone

from fairdm.contrib.contributors.services.identifying import Identifying
from fairdm.factories import OnboardingFactory, UserFactory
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


def body_children(client, person):
    """Sign ``person`` in and return the body's children, by class or ``data-card``."""
    client.force_login(person)
    page = BeautifulSoup(client.get(reverse("home")).content.decode(), "html.parser")
    body = page.select_one(".dash > .ov-body")
    return [
        child.get("data-card") or child["class"][0]
        for child in body.find_all(True, recursive=False)
    ]


def setting_up_person():
    """Return a person who has saved their name and has confirming left."""
    return OnboardingFactory(done=["name"]).person


def flat(column):
    """Return the panels of one column in page order."""
    return [card for cards in column for card in cards]


@pytest.fixture
def portal_page(child_template, monkeypatch):
    """Make the home view draw the test-only template."""
    monkeypatch.setattr(
        FairDMHomeView, "dashboard_template_name", child_template(PORTAL_PAGE)
    )


class TestDashboardPlaces:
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


SETTING_UP_REPLACED = """
{% extends "fairdm/dashboard.html" %}
{% block dashboard.setting_up %}<section data-card="own-setup">x</section>{% endblock %}
"""

SETTING_UP_EMPTIED = """
{% extends "fairdm/dashboard.html" %}
{% block dashboard.setting_up %}{% endblock %}
"""

SETTING_UP_BOTH_REPLACED = """
{% extends "fairdm/dashboard.html" %}
{% block dashboard.setting_up %}<section data-card="own-side">x</section>{% endblock %}
{% block dashboard.setting_up_narrow %}
  <section data-card="own-main">x</section>
{% endblock %}
"""

SETTING_UP_BOTH_EMPTIED = """
{% extends "fairdm/dashboard.html" %}
{% block dashboard.setting_up %}{% endblock %}
{% block dashboard.setting_up_narrow %}{% endblock %}
"""

SETTING_UP_KEPT = """
{% extends "fairdm/dashboard.html" %}
{% block dashboard.setting_up %}
  <div data-card="own-wrapper"><p data-card="own-note">x</p>{{ block.super }}</div>
{% endblock %}
"""


class TestDashboardSettingUpPlace:
    def use(self, monkeypatch, child_template, source):
        monkeypatch.setattr(
            FairDMHomeView, "dashboard_template_name", child_template(source)
        )

    def test_the_panel_is_the_first_child_of_the_side_column(self, client):
        client.force_login(setting_up_person())
        page = BeautifulSoup(
            client.get(reverse("home")).content.decode(), "html.parser"
        )

        side = page.select_one(".dash > .ov-body > .ov-side")

        assert side["aria-label"] == "The community"
        assert side.find(True, recursive=False)["data-card"] == "setting_up"

    def test_a_narrow_copy_is_the_first_child_of_the_wide_column(self, client):
        client.force_login(setting_up_person())
        page = BeautifulSoup(
            client.get(reverse("home")).content.decode(), "html.parser"
        )

        main = page.select_one(".dash > .ov-body > .ov-main")

        assert main.find(True, recursive=False)["data-card"] == "setting_up_narrow"

    def test_the_body_holds_only_the_two_columns(self, client):
        assert body_children(client, setting_up_person()) == ["ov-main", "ov-side"]
        assert body_children(client, UserFactory()) == ["ov-main", "ov-side"]

    def test_a_person_with_nothing_left_has_no_place_drawn(self, client):
        record = OnboardingFactory(
            done=["name"], completed=timezone.now(), independent=True
        )
        Identifying(record.person).link_orcid(
            SocialAccount.objects.create(
                user=record.person, provider="orcid", uid="0000-0002-1825-0097"
            )
        )

        assert flat(columns_of(client, record.person)["side"]) == [
            "organizations",
            "tools",
        ]

    def test_a_block_without_super_replaces_the_panel(
        self, client, monkeypatch, child_template
    ):
        self.use(monkeypatch, child_template, SETTING_UP_REPLACED)
        client.force_login(setting_up_person())
        page = BeautifulSoup(
            client.get(reverse("home")).content.decode(), "html.parser"
        )

        side = page.select_one(".dash > .ov-body > .ov-side")

        assert side.find(True, recursive=False)["data-card"] == "own-setup"
        assert page.select("[data-card='setting_up']") == []

    def test_an_emptied_block_draws_nothing(self, client, monkeypatch, child_template):
        self.use(monkeypatch, child_template, SETTING_UP_EMPTIED)

        assert "setting_up" not in flat(columns_of(client, setting_up_person())["side"])

    def test_block_super_inside_one_element_shows_both(
        self, client, monkeypatch, child_template
    ):
        self.use(monkeypatch, child_template, SETTING_UP_KEPT)
        client.force_login(setting_up_person())
        page = BeautifulSoup(
            client.get(reverse("home")).content.decode(), "html.parser"
        )

        wrapper = page.select_one(".dash .ov-side > [data-card='own-wrapper']")

        assert wrapper.select_one("[data-card='own-note']") is not None
        assert wrapper.select_one("[data-card='setting_up']") is not None

    def test_a_page_that_fills_getting_started_shows_both(self, client, portal_page):
        client.force_login(setting_up_person())
        page = BeautifulSoup(
            client.get(reverse("home")).content.decode(), "html.parser"
        )

        assert page.select_one(".ov-main > [data-card='portal-main']") is not None
        assert len(page.select("[data-card='setting_up']")) == 1

    def test_a_person_still_setting_up_sees_the_panel_in_both_places(self, client):
        client.force_login(setting_up_person())
        page = BeautifulSoup(
            client.get(reverse("home")).content.decode(), "html.parser"
        )

        assert len(page.select("[data-card='setting_up']")) == 1
        assert len(page.select("[data-card='setting_up_narrow']")) == 1
        assert page.select_one(".ov-main > [data-card='start']") is not None
        assert page.select(".ov-main [data-card='setting_up']") == []
        assert page.select_one(".ov-side > [data-card='setting_up']") is not None


class TestDashboardSettingUpPlaces:
    """A portal that replaces or removes the panel fills both of its places."""

    def page_of(self, client, monkeypatch, child_template, source):
        monkeypatch.setattr(
            FairDMHomeView, "dashboard_template_name", child_template(source)
        )
        client.force_login(setting_up_person())
        return BeautifulSoup(
            client.get(reverse("home")).content.decode(), "html.parser"
        )

    def test_emptying_both_blocks_removes_the_panel_from_both_columns(
        self, client, monkeypatch, child_template
    ):
        page = self.page_of(
            client, monkeypatch, child_template, SETTING_UP_BOTH_EMPTIED
        )

        assert page.select("[data-card^='setting_up']") == []

    def test_replacing_both_blocks_shows_the_portals_content_in_each_column(
        self, client, monkeypatch, child_template
    ):
        page = self.page_of(
            client, monkeypatch, child_template, SETTING_UP_BOTH_REPLACED
        )

        assert page.select_one(".ov-main > [data-card='own-main']") is not None
        assert page.select_one(".ov-side > [data-card='own-side']") is not None
        assert page.select("[data-card^='setting_up']") == []

    def test_emptying_only_the_side_block_leaves_the_panel_in_the_wide_column(
        self, client, monkeypatch, child_template
    ):
        page = self.page_of(client, monkeypatch, child_template, SETTING_UP_EMPTIED)

        assert page.select("[data-card='setting_up']") == []
        assert page.select_one(".ov-main > [data-card='setting_up_narrow']")
