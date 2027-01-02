"""Tests for a record's Contributors tab as a page, through the test client.

The tab is opened on a project as a manager, as a signed-in reader and as a visitor, and
once on each other kind of record. Elements are found by id, link target and context
value. Nothing here asserts a sentence or a layout.
"""

import pytest
from bs4 import BeautifulSoup
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext

from fairdm.contributors.choices import ContributionLevel
from fairdm.factories import ContributionFactory, OrganizationFactory, PersonFactory
from fairdm.plugins import reverse


def tab(record):
    return reverse(record, "contribution-list")


def browser_as(user):
    browser = Client()
    if user is not None:
        browser.force_login(user)
    return browser


def person_on(record, level):
    """A person who can sign in, credited on the record at the level."""
    person = PersonFactory(is_active=True, is_claimed=True, password="x")
    ContributionFactory(content_object=record, contributor=person, level=level)
    return person


def soup_of(response):
    return BeautifulSoup(response.content.decode(), "html.parser")


@pytest.mark.django_db
class TestContributorsTab:
    def test_it_lists_people_and_organizations_separately(
        self, record, colleague, partner
    ):
        response = browser_as(None).get(tab(record))

        assert response.status_code == 200
        page = soup_of(response)
        assert page.select_one(f"#contrib-person-{colleague.pk}")
        assert page.select_one(f"#contrib-org-{partner.contributor_id}")

    def test_a_manager_is_offered_to_add_and_change(self, record, manager, colleague):
        page = soup_of(browser_as(manager).get(tab(record)))

        wanted = {
            reverse(record, "contribution-list-add-person"),
            reverse(record, "contribution-list-add-organization"),
            reverse(record, "contribution-list-edit", pk=colleague.pk),
            reverse(record, "contribution-list-remove", pk=colleague.pk),
        }
        offered = {tag["hx-get"] for tag in page.select("[hx-get]")} | {
            tag["hx-post"] for tag in page.select("[hx-post]")
        }
        assert wanted <= offered

    @pytest.mark.parametrize("viewer", ["reader", "visitor"])
    def test_nobody_else_is_offered_a_control(
        self, request, record, colleague, partner, viewer
    ):
        user = None if viewer == "visitor" else request.getfixturevalue(viewer)

        response = browser_as(user).get(tab(record))

        assert response.status_code == 200
        page = soup_of(response)
        assert page.select_one("#contrib-region")
        assert not page.select("#contrib-region [hx-get], #contrib-region [hx-post]")

    def test_a_record_with_nobody_credited_still_offers_a_manager_both_adds(
        self, record, curator
    ):
        page = soup_of(browser_as(curator).get(tab(record)))

        assert {tag["hx-get"] for tag in page.select(".contrib-add")} == {
            reverse(record, "contribution-list-add-person"),
            reverse(record, "contribution-list-add-organization"),
        }

    def test_the_tab_opens_on_every_kind_of_record_and_offers_its_manager_both_adds(
        self, public_chain
    ):
        failures = []
        for kind in ("project", "dataset", "sample", "measurement"):
            record = getattr(public_chain, kind)
            manager = person_on(record, ContributionLevel.MANAGE)

            response = browser_as(manager).get(tab(record))

            offered = {
                tag["hx-get"] for tag in soup_of(response).select(".contrib-add")
            }
            wanted = {
                reverse(record, "contribution-list-add-person"),
                reverse(record, "contribution-list-add-organization"),
            }
            if response.status_code != 200 or offered != wanted:
                failures.append((kind, response.status_code, offered))

        assert not failures

    def test_a_manager_sees_who_holds_access_from_a_record_above(self, dataset_pair):
        manager = person_on(dataset_pair.dataset, ContributionLevel.MANAGE)
        holder = person_on(dataset_pair.project, ContributionLevel.EDIT)

        page = soup_of(browser_as(manager).get(tab(dataset_pair.dataset)))

        assert page.select_one(f"#contrib-above-{holder.pk}")

    def test_a_reader_does_not_see_who_holds_access_from_above(self, dataset_pair):
        reader = person_on(dataset_pair.dataset, ContributionLevel.VIEW)
        person_on(dataset_pair.project, ContributionLevel.EDIT)

        page = soup_of(browser_as(reader).get(tab(dataset_pair.dataset)))

        assert not page.select("[data-contrib-above]")


@pytest.mark.django_db
class TestLevelNotYetInEffect:
    """A level for someone with no active account is kept and flagged to managers."""

    def unclaimed_on(self, record, **fields):
        person = PersonFactory(is_active=fields.pop("is_active", True), **fields)
        credit = ContributionFactory(
            content_object=record, contributor=person, level=ContributionLevel.EDIT
        )
        return person, credit

    def flagged(self, page):
        return page.select("[data-contrib-not-in-effect]")

    @pytest.mark.parametrize(
        "fields",
        [
            {"is_claimed": False, "email": None},
            {"is_claimed": True, "is_active": False},
        ],
        ids=["unclaimed", "inactive"],
    )
    def test_a_manager_is_told_on_the_row_and_in_the_sheet(
        self, record, manager, fields
    ):
        credit = self.unclaimed_on(record, **fields)[1]
        browser = browser_as(manager)

        row = soup_of(browser.get(tab(record))).select_one(
            f"#contrib-person-{credit.pk}"
        )
        sheet = soup_of(
            browser.get(reverse(record, "contribution-list-edit", pk=credit.pk))
        )

        assert self.flagged(row)
        assert self.flagged(sheet)
        credit.refresh_from_db()
        assert credit.level == ContributionLevel.EDIT

    def test_nothing_is_said_about_someone_whose_account_is_active(
        self, record, manager
    ):
        person = person_on(record, ContributionLevel.EDIT)
        credit = record.contributors.get(contributor=person)
        browser = browser_as(manager)

        page = soup_of(browser.get(tab(record)))
        sheet = soup_of(
            browser.get(reverse(record, "contribution-list-edit", pk=credit.pk))
        )

        assert not self.flagged(page)
        assert not self.flagged(sheet)

    def test_the_note_goes_once_the_account_is_active(self, record, manager):
        person, _ = self.unclaimed_on(record, is_claimed=True, is_active=False)
        person.is_active = True
        person.set_password("x")
        person.save()

        page = soup_of(browser_as(manager).get(tab(record)))

        assert not self.flagged(page)

    @pytest.mark.parametrize("viewer", ["reader", "visitor"])
    def test_someone_who_cannot_manage_sees_nothing_about_it(
        self, request, record, viewer
    ):
        self.unclaimed_on(record, is_claimed=False, email=None)
        user = None if viewer == "visitor" else request.getfixturevalue(viewer)

        page = soup_of(browser_as(user).get(tab(record)))

        assert not self.flagged(page)


@pytest.mark.django_db
class TestContributorsTabQueries:
    @staticmethod
    def queries_with(record, manager, others):
        """Count the tab's queries once the record also lists this many people."""
        for _number in range(others):
            ContributionFactory(
                content_object=record,
                contributor=PersonFactory(is_active=True, is_claimed=True),
                level=ContributionLevel.VIEW,
                affiliation=OrganizationFactory(),
            )
        browser = browser_as(manager)
        # The first request fills caches that later ones read, such as content types.
        browser.get(tab(record))
        with CaptureQueriesContext(connection) as captured:
            response = browser.get(tab(record))
        assert response.status_code == 200
        return len(captured)

    def test_the_count_does_not_grow_with_the_number_of_people(self, record, manager):
        one = self.queries_with(record, manager, 1)
        three = self.queries_with(record, manager, 2)  # two more, three in all

        assert three == one
