"""Tests for the signed-in home page, ``fairdm/dashboard.html``.

The page is drawn through the test client as a signed-in person and read by structure:
the rows each panel lists, their links, the state mark each carries, the counts and the
create links. Wording, layout and the order of sections are never asserted.
"""

import pytest
from allauth.socialaccount.models import SocialAccount
from bs4 import BeautifulSoup
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.models import Affiliation
from fairdm.contrib.contributors.services.identifying import Identifying
from fairdm.factories import (
    AffiliationFactory,
    ContributionFactory,
    DatasetFactory,
    OnboardingFactory,
    OrganizationFactory,
    PersonFactory,
    ProfileClaimFactory,
    ProjectFactory,
    UserFactory,
)
from fairdm.utils.choices import Visibility
from tests.factories import ConcreteMeasurementFactory, ConcreteSampleFactory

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

        page = page_of(client, person)
        row = page.select_one('[data-card="datasets"] li.record-dataset')

        classes = {c for tag in row.select(".ov-state") for c in tag["class"]}
        assert mark in classes
        assert len(row.select(".ov-state")) == 1

    def test_a_project_carries_the_mark_of_its_state(self, client):
        person = UserFactory()
        hold(person, ProjectFactory(visibility=Visibility.PRIVATE))
        hold(person, ProjectFactory(visibility=Visibility.PUBLIC))

        rows = page_of(client, person).select("li.record-project")

        marks = sorted(
            [c for c in row.select_one(".ov-state")["class"] if c != "ov-state"]
            for row in rows
        )
        assert marks == [[], ["ov-state--public"]]

    @pytest.mark.parametrize("kind", ["dataset", "project"])
    def test_each_level_held_is_labelled_differently(self, client, kind):
        person = UserFactory()
        make = DatasetFactory if kind == "dataset" else ProjectFactory
        for level in (
            ContributionLevel.MANAGE,
            ContributionLevel.EDIT,
            ContributionLevel.VIEW,
        ):
            hold(person, make(), level)

        panel = page_of(client, person).select_one(f'[data-card="{kind}s"]')
        rows = panel.select(f"li.record-{kind}")

        labels = {row.select_one(".ov-row__meta").get_text(" ") for row in rows}
        assert len(rows) == 3
        assert len(labels) == 3

    def test_a_row_shows_how_many_it_holds(self, client):
        person = UserFactory()
        project = ProjectFactory()
        dataset = DatasetFactory(project=project)
        DatasetFactory(project=project)
        sample = ConcreteSampleFactory.create_batch(2, dataset=dataset)[0]
        ConcreteMeasurementFactory.create_batch(3, dataset=dataset, sample=sample)
        hold(person, dataset)
        hold(person, project)

        page = page_of(client, person)

        def end_of(record):
            link = page.find("a", href=record.get_absolute_url())
            return link.find_parent("li").select_one(".ov-row__end")

        dataset_end = end_of(dataset)
        project_end = end_of(project)
        assert dataset_end.find("strong").text == "2"
        assert "3" in dataset_end.select_one(".ov-sub").text
        assert project_end.find("strong").text == "2"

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
        assert reverse("organization-list") in hrefs(panel)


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
        assert all(link.startswith("/") for link in hrefs(member))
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


class TestDashboardStart:
    def test_the_first_two_cards_lead_to_the_create_pages(self, client):
        page = page_of(client, UserFactory())

        start = page.select_one('[data-card="start"]')
        assert {reverse("project-create"), reverse("dataset-create")} <= set(
            hrefs(start)
        )

    def test_an_editor_opens_a_dialog_with_a_link_to_each_dataset_they_may_edit(
        self, client
    ):
        person = UserFactory()
        project = ProjectFactory(name="Alpine Ice")
        mine = DatasetFactory(project=project, name="Core Samples")
        other = DatasetFactory(name="Lake Mud", project=None)
        hold(person, mine, ContributionLevel.EDIT)
        hold(person, other, ContributionLevel.MANAGE)
        hold(person, DatasetFactory(), ContributionLevel.VIEW)

        page = page_of(client, person)

        opener = page.select_one('[data-card="start"] [aria-haspopup="dialog"]')
        dialog = page.select_one('[data-card="start"] dialog')
        assert opener is not None
        assert dialog.select_one("[data-modal-part=header] h2").get_text(strip=True)
        rows = dialog.select("[data-search]")
        assert {row.select_one("a")["href"] for row in rows} == {
            reverse("dataset:imports", kwargs={"uuid": d.uuid}) for d in (mine, other)
        }
        assert {row["data-search"] for row in rows} == {
            "core samples alpine ice",
            "lake mud",
        }

    def test_a_person_who_may_import_into_none_is_sent_to_create_a_dataset(
        self, client
    ):
        person = UserFactory()
        hold(person, DatasetFactory(), ContributionLevel.VIEW)

        page = page_of(client, person)

        start = page.select_one('[data-card="start"]')
        assert start.select_one("dialog") is None
        assert start.select_one('[aria-haspopup="dialog"]') is None
        assert hrefs(start).count(reverse("dataset-create")) == 2

    def test_a_name_with_quotes_and_script_is_escaped_and_never_in_an_expression(
        self, client
    ):
        person = UserFactory()
        name = '"><script>alert(1)</script> \' " x'
        hold(person, DatasetFactory(name=name, project=None), ContributionLevel.EDIT)

        page = page_of(client, person)

        html = str(page.select_one('[data-card="start"] dialog'))
        row = page.select_one('[data-card="start"] dialog [data-search]')
        assert row["data-search"] == name.lower()
        assert not [
            script
            for script in page.select('[data-card="start"] script')
            if "alert" in script.get_text()
        ]
        assert "<script>alert(1)" not in html
        for element in page.select(
            '[data-card="start"] [x-show], [data-card="start"] [x-data]'
        ):
            assert "alert" not in element.get("x-show", "") + element.get("x-data", "")


class TestDashboardQueries:
    def test_the_page_costs_no_more_queries_as_organizations_with_images_grow(
        self, client
    ):
        def queries_for(person):
            client.force_login(person)
            client.get(reverse("home"))
            with CaptureQueriesContext(connection) as captured:
                client.get(reverse("home"))
            return len(captured)

        one = PersonFactory()
        AffiliationFactory(
            person=one, organization=OrganizationFactory(with_image=True)
        )
        several = PersonFactory()
        for _n in range(4):
            AffiliationFactory(
                person=several, organization=OrganizationFactory(with_image=True)
            )

        assert queries_for(several) == queries_for(one)


class TestDashboardSettingUp:
    def test_the_panel_lists_each_part_left_with_its_link_and_the_count(self, client):
        record = OnboardingFactory(done=["name", "affiliations"])

        page = page_of(client, record.person)

        panels = page.select('[data-card="setting_up"]')
        assert len(panels) == 1
        assert hrefs(panels[0]) == [
            reverse("onboarding:identifiers"),
            reverse("onboarding:confirm"),
        ]
        assert panels[0].select_one("progress")["value"] == "2"
        assert panels[0].select_one("progress")["max"] == "4"
        assert "2 of 4 done" in [
            p.get_text(strip=True) for p in panels[0].find_all("p")
        ]

    def test_a_waiting_claim_is_noted_apart_from_what_is_left(self, client):
        record = OnboardingFactory(done=["name"])
        ProfileClaimFactory(claimant=record.person)

        page = page_of(client, record.person)

        (panel,) = page.select('[data-card="setting_up"]')
        assert panel.select_one("#setting-up") is not None
        assert panel.select_one("#in-review") is not None

    def test_a_person_who_confirmed_with_a_claim_waiting_sees_only_the_note(
        self, client
    ):
        record = OnboardingFactory(
            done=["name"], completed=timezone.now(), independent=True
        )
        Identifying(record.person).link_orcid(
            SocialAccount.objects.create(
                user=record.person, provider="orcid", uid="0000-0002-1825-0097"
            )
        )
        ProfileClaimFactory(claimant=record.person)

        page = page_of(client, record.person)

        (panel,) = page.select('[data-card="setting_up"]')
        assert panel.select_one("#setting-up") is None
        assert panel.select_one("#in-review") is not None

    def test_the_panel_is_absent_when_nothing_is_left(self, client):
        record = OnboardingFactory(
            done=["name"], completed=timezone.now(), independent=True
        )
        Identifying(record.person).link_orcid(
            SocialAccount.objects.create(
                user=record.person, provider="orcid", uid="0000-0002-1825-0097"
            )
        )

        page = page_of(client, record.person)

        assert page.select('[data-card="setting_up"]') == []

    def test_the_panel_is_absent_for_a_person_who_never_started(self, client):
        page = page_of(client, UserFactory())

        assert page.select('[data-card="setting_up"]') == []

    def test_the_place_draws_no_wrapper_when_nothing_is_left(self, client):
        page = page_of(client, UserFactory())

        body = page.select_one(".dash > .ov-body")
        assert [
            child.get("class") for child in body.find_all(True, recursive=False)
        ] == [
            ["ov-main"],
            ["ov-side"],
        ]
