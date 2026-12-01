"""Tests for adding a person to a record's Contributors tab, through the test client."""

import pytest
import requests
from bs4 import BeautifulSoup
from django.core.cache import cache
from django.template.loader import render_to_string
from django.test import Client

from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.models import ContributorIdentifier, Person
from fairdm.contrib.contributors.plugins.tab_base import MEMBER, role_by_slug
from fairdm.contrib.contributors.services import registries
from fairdm.contrib.plugins import reverse
from fairdm.factories import OrganizationFactory, PersonFactory

ORCID_SEARCH = "https://pub.orcid.org/v3.0/expanded-search/"
JOSIAH = "0000-0002-1825-0097"
JOSIAH_RECORD = f"https://pub.orcid.org/v3.0/{JOSIAH}/record"


def page_of(record, name, **kwargs):
    return reverse(record, f"contribution-list-{name}", **kwargs)


def browser_as(user):
    browser = Client()
    if user is not None:
        browser.force_login(user)
    return browser


def soup_of(response):
    return BeautifulSoup(response.content.decode(), "html.parser")


def picked(response):
    """The addresses the pick buttons of a sheet's results lead to."""
    return [tag["hx-get"] for tag in soup_of(response).select("button.contrib-pick")]


def toast_is_error(response):
    return bool(soup_of(response).select_one(".contrib-toast .alert-error"))


@pytest.mark.django_db
class TestAddPerson:
    def test_the_sheet_lists_people_not_yet_credited(self, record, manager, colleague):
        outsider = PersonFactory(is_active=True, is_claimed=True)

        response = browser_as(manager).get(page_of(record, "add-person"))

        assert response.status_code == 200
        addresses = " ".join(picked(response))
        assert str(outsider.uuid) in addresses
        assert str(colleague.contributor.person.uuid) not in addresses
        assert response["HX-Trigger-After-Settle"]

    def test_a_search_narrows_the_list_by_name(self, record, manager):
        wanted = PersonFactory(name="Zelda Alphonse")
        other = PersonFactory(name="Boris Gamma")

        response = browser_as(manager).get(
            page_of(record, "add-person"), {"q": "alphonse"}
        )

        addresses = " ".join(picked(response))
        assert str(wanted.uuid) in addresses
        assert str(other.uuid) not in addresses

    def test_a_name_nobody_has_is_offered_as_a_new_row(self, record, manager):
        response = browser_as(manager).get(
            page_of(record, "add-person"), {"q": "Nobody Atall"}
        )

        assert soup_of(response).select_one("[data-contrib-new-row]")

    def test_someone_from_the_portal_is_added_at_the_view_level_with_project_member(
        self, record, manager
    ):
        person = PersonFactory(is_active=True, is_claimed=True)

        browser_as(manager).post(
            page_of(record, "add-person-step"), {"person": person.uuid}
        )

        credit = record.contributors.get(contributor=person)
        assert credit.level == ContributionLevel.VIEW
        assert role_by_slug(MEMBER) in credit.roles.all()

    def test_someone_added_by_name_alone_is_made_unclaimed(self, record, manager):
        before = Person.objects.count()

        browser_as(manager).post(
            page_of(record, "add-person-step"),
            {"first_name": "Ada", "last_name": "Lovelace"},
        )

        made = Person.objects.get(last_name="Lovelace")
        assert Person.objects.count() == before + 1
        assert record.contributors.filter(contributor=made).exists()

    def test_a_last_name_is_required_for_someone_new(self, record, manager):
        response = browser_as(manager).post(
            page_of(record, "add-person-step"), {"first_name": "Ada"}
        )

        assert response.status_code == 400


@pytest.mark.django_db
class TestAddPersonFromOrcid:
    @pytest.fixture(autouse=True)
    def orcid(self, registry_network, recorded):
        registry_network.answer(ORCID_SEARCH, recorded("orcid-search"))
        registry_network.answer(JOSIAH_RECORD, recorded("orcid-record"))
        self.network = registry_network

    def test_an_iD_nobody_holds_is_offered_as_a_new_row(self, record, manager):
        response = browser_as(manager).get(page_of(record, "add-person"), {"q": JOSIAH})

        assert soup_of(response).select_one("[data-contrib-new-row]")

    def test_adding_them_keeps_their_ORCID_iD(self, record, manager):
        browser_as(manager).post(page_of(record, "add-person-step"), {"orcid": JOSIAH})

        stored = ContributorIdentifier.objects.get(value=JOSIAH)
        assert record.contributors.filter(contributor=stored.related).exists()

    def test_an_unreachable_ORCID_adds_nobody_and_says_so(self, record, manager):
        self.network.fail(JOSIAH_RECORD, requests.Timeout("slow"))
        before = Person.objects.count()

        response = browser_as(manager).post(
            page_of(record, "add-person-step"), {"orcid": JOSIAH}
        )

        assert toast_is_error(response)
        assert Person.objects.count() == before


@pytest.mark.django_db
class TestAddPersonSearchLimit:
    @pytest.fixture(autouse=True)
    def keeping_cache(self, settings, monkeypatch, registry_network, recorded):
        settings.CACHES = {
            "default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}
        }
        # The limit itself is tested with the registries: a low one keeps this short.
        monkeypatch.setattr(registries, "SEARCHES_PER_MINUTE", 2)
        registry_network.answer(ORCID_SEARCH, recorded("orcid-search"))
        self.network = registry_network
        cache.clear()
        yield
        cache.clear()

    def test_searching_too_often_stops_asking_ORCID(self, record, manager):
        browser = browser_as(manager)
        query = {"first_name": "Josiah", "via": "search"}

        for number in range(registries.SEARCHES_PER_MINUTE + 1):
            browser.get(
                page_of(record, "add-person-step"),
                {**query, "last_name": f"Carberry{number}"},
            )

        assert len(self.network.calls) == registries.SEARCHES_PER_MINUTE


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
