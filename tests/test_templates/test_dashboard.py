"""Tests for the signed-in home page, ``fairdm/dashboard.html``.

The page is drawn through the test client as a signed-in person and read by structure:
the rows each panel lists, their links, the state mark each carries, the counts and the
create links. Wording, layout and the order of sections are never asserted.
"""

import pytest
from bs4 import BeautifulSoup
from django.urls import reverse

from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.models import Affiliation
from fairdm.factories import (
    AffiliationFactory,
    ContributionFactory,
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
    UserFactory,
)
from fairdm.utils.choices import Visibility

pytestmark = pytest.mark.django_db


def hold(person, record, level=ContributionLevel.MANAGE):
    """Give ``person`` a level on a dataset or a project."""
    return ContributionFactory(contributor=person, content_object=record, level=level)


def page_of(client, person):
    """Sign ``person`` in, draw the home page and return it parsed."""
    client.force_login(person)
    response = client.get(reverse("home"))
    assert response.status_code == 200
    return BeautifulSoup(response.content.decode(), "html.parser")


def hrefs(node):
    """Return the address of every link inside ``node``."""
    return [a["href"] for a in node.find_all("a", href=True)]


class TestDashboardWork:
    def test_each_held_record_is_listed_with_a_link_to_it(self, client):
        person = UserFactory()
        dataset = DatasetFactory()
        project = ProjectFactory()
        hold(person, dataset)
        hold(person, project)

        page = page_of(client, person)

        datasets = page.select_one('[data-card="datasets"]')
        projects = page.select_one('[data-card="projects"]')
        assert dataset.get_absolute_url() in hrefs(datasets)
        assert project.get_absolute_url() in hrefs(projects)
        assert len(datasets.select("li.record-dataset")) == 1
        assert len(projects.select("li.record-project")) == 1

    def test_a_record_the_person_holds_nothing_on_is_not_listed(self, client):
        stranger = DatasetFactory(visibility=Visibility.PUBLIC)

        page = page_of(client, UserFactory())

        assert stranger.get_absolute_url() not in hrefs(page)

    @pytest.mark.parametrize(
        ("visibility", "published", "mark"),
        [
            (Visibility.PRIVATE, False, "ov-state"),
            (Visibility.PUBLIC, False, "ov-state--public"),
            (Visibility.PUBLIC, True, "ov-state--published"),
        ],
    )
    def test_a_dataset_carries_the_mark_of_its_state(
        self, client, visibility, published, mark
    ):
        person = UserFactory()
        dataset = DatasetFactory(visibility=visibility, published=published)
        hold(person, dataset)

        row = page_of(client, person).select_one("li.record-dataset")

        classes = {c for tag in row.select(".ov-state") for c in tag["class"]}
        assert mark in classes
        assert len(row.select(".ov-state")) == 1

    def test_the_full_count_is_shown_and_no_link_leads_to_a_full_list(self, client):
        person = UserFactory()
        for dataset in DatasetFactory.create_batch(7):
            hold(person, dataset)

        panel = page_of(client, person).select_one('[data-card="datasets"]')

        assert panel.select_one(".ov-count").get_text(strip=True) == "7"
        assert len(panel.select("li.record-dataset")) == 5
        row_links = {a["href"] for a in panel.select("li a")}
        assert set(hrefs(panel)) - row_links == {reverse("dataset-create")}

    def test_a_person_with_nothing_is_offered_the_create_links(self, client):
        page = page_of(client, UserFactory())

        datasets = page.select_one('[data-card="datasets"]')
        projects = page.select_one('[data-card="projects"]')
        assert hrefs(datasets) == [reverse("dataset-create")]
        assert hrefs(projects) == [reverse("project-create")]
        assert not datasets.select("li")
        assert not projects.select("li")


class TestDashboardOrganizations:
    def test_the_current_memberships_are_listed_with_a_link_to_each(self, client):
        person = PersonFactory()
        organization = OrganizationFactory()
        AffiliationFactory(person=person, organization=organization)
        pending = AffiliationFactory(
            person=person, type=Affiliation.MembershipType.PENDING
        )

        panel = page_of(client, person).select_one('[data-card="organizations"]')

        links = hrefs(panel)
        assert organization.get_absolute_url() in links
        assert pending.organization.get_absolute_url() not in links
        assert len(panel.select("li.record-portal")) == 1

    def test_a_person_in_none_is_offered_the_list_to_find_theirs(self, client):
        panel = page_of(client, PersonFactory()).select_one(
            '[data-card="organizations"]'
        )

        assert not panel.select("li.record-portal")
        assert len(hrefs(panel)) == 1


class TestDashboardTools:
    def test_the_tools_are_linked(self, client):
        panel = page_of(client, UserFactory()).select_one('[data-card="tools"]')

        assert reverse("account_api_tokens") in hrefs(panel)
        assert reverse("account-center") in hrefs(panel)

    def test_the_control_room_is_offered_to_a_superuser_only(self, client):
        control_room = reverse(
            "admin:dj_control_room_djcontrolroomdashboard_changelist"
        )

        member = page_of(client, UserFactory()).select_one('[data-card="tools"]')
        client.logout()
        admin = page_of(client, UserFactory(is_superuser=True)).select_one(
            '[data-card="tools"]'
        )

        assert control_room not in hrefs(member)
        assert control_room in hrefs(admin)


class TestDashboardWelcome:
    def test_the_heading_greets_the_person_and_one_link_leads_to_their_profile(
        self, client
    ):
        person = UserFactory(first_name="Ada")

        page = page_of(client, person)

        assert "Ada" in page.find("h1").get_text()
        profile = [
            a for a in page.select("main a") if a["href"] == person.get_absolute_url()
        ]
        assert len(profile) == 1
