"""Tests for the portal home page in ``fairdm/views/generic.py``."""

import pytest
from allauth.socialaccount.models import SocialAccount
from django.contrib.auth.models import AnonymousUser
from django.db import connection
from django.test import RequestFactory
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from demo.factories import RockSampleFactory, SoilSampleFactory, WaterSampleFactory
from demo.models import RockSample, SoilSample, WaterSample
from fairdm.contrib.identity.models import Identity
from fairdm.contrib.onboarding.models import Onboarding
from fairdm.contributors.choices import ContributionLevel
from fairdm.contributors.models import Affiliation
from fairdm.contributors.services.identifying import Identifying
from fairdm.core.dataset.models import Dataset
from fairdm.core.sample.models import Sample
from fairdm.factories import (
    AffiliationFactory,
    ContributionFactory,
    DatasetFactory,
    OnboardingFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
    UserFactory,
)
from fairdm.utils.choices import Visibility
from fairdm.views.generic import FairDMHomeView
from tests.factories import ConcreteMeasurementFactory, ConcreteSampleFactory

pytestmark = pytest.mark.django_db

view = FairDMHomeView()


def limited(**limits):
    """Build a home view with some of its limits changed, as a portal's subclass would."""
    return type("LimitedHomeView", (FairDMHomeView,), limits)()


def public_dataset(**kwargs):
    """Build a public dataset in a public project."""
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, **kwargs)


class TestFairDMHomeView:
    def test_a_visitor_gets_the_landing_page(self, client):
        response = client.get(reverse("home"))

        assert response.status_code == 200
        assert "fairdm/landing.html" in [t.name for t in response.templates]

    def test_a_visitor_gets_no_sidebar(self, client):
        content = client.get(reverse("home")).content.decode()

        assert "mvp-sidebar" not in content

    def test_a_signed_in_user_gets_the_dashboard(self, authenticated_client):
        response = authenticated_client.get(reverse("home"))

        assert "fairdm/dashboard.html" in [t.name for t in response.templates]
        assert "latest_datasets" not in response.context

    def test_a_public_dataset_is_shown_and_links_to_its_page(self, client):
        dataset = public_dataset(name="Kaiserstuhl cores")

        content = client.get(reverse("home")).content.decode()

        assert "Kaiserstuhl cores" in content
        assert dataset.get_absolute_url() in content

    def test_a_private_dataset_is_not_shown(self, client):
        DatasetFactory(name="Embargoed cores", visibility=Visibility.PRIVATE)

        content = client.get(reverse("home")).content.decode()

        assert "Embargoed cores" not in content

    def test_a_public_project_is_shown(self, client):
        ProjectFactory(name="Graben survey", visibility=Visibility.PUBLIC)

        content = client.get(reverse("home")).content.decode()

        assert "Graben survey" in content

    def test_sections_with_nothing_to_show_are_left_out(self, client):
        content = client.get(reverse("home")).content.decode()

        for section in ("stats", "datasets", "projects"):
            assert f'id="landing-{section}"' not in content
        assert 'id="landing-hero"' in content

    def test_the_hero_carries_the_configured_title(self, client, settings):
        settings.SITE_NAME = "Rhine Portal"
        settings.HOME_PAGE_CONFIG = {"title": "Data from {site_name}"}

        content = client.get(reverse("home")).content.decode()

        assert "Data from Rhine Portal" in content

    def test_account_creation_is_offered_while_registration_is_open(
        self, client, settings
    ):
        settings.ACCOUNT_ALLOW_REGISTRATION = True

        content = client.get(reverse("home")).content.decode()

        assert reverse("account_signup") in content

    def test_account_creation_is_not_offered_when_registration_is_closed(
        self, client, settings
    ):
        settings.ACCOUNT_ALLOW_REGISTRATION = False

        content = client.get(reverse("home")).content.decode()

        assert reverse("account_signup") not in content

    def test_the_page_costs_no_more_queries_as_datasets_are_added(self, client):
        public_dataset()
        # The first request fills caches a later one reads, so it is not the one to compare.
        client.get(reverse("home"))
        with CaptureQueriesContext(connection) as one:
            client.get(reverse("home"))
        public_dataset()
        public_dataset()

        with CaptureQueriesContext(connection) as three:
            client.get(reverse("home"))

        assert len(three) == len(one)

    def test_the_page_costs_no_more_queries_as_projects_are_added(self, client):
        ProjectFactory(visibility=Visibility.PUBLIC)
        client.get(reverse("home"))
        with CaptureQueriesContext(connection) as one:
            client.get(reverse("home"))
        ProjectFactory(visibility=Visibility.PUBLIC)
        ProjectFactory(visibility=Visibility.PUBLIC)

        with CaptureQueriesContext(connection) as three:
            client.get(reverse("home"))

        assert len(three) == len(one)

    def test_the_page_costs_no_more_queries_as_people_are_added(self, client):
        PersonFactory()
        client.get(reverse("home"))
        with CaptureQueriesContext(connection) as one:
            client.get(reverse("home"))
        PersonFactory()
        PersonFactory()

        with CaptureQueriesContext(connection) as three:
            client.get(reverse("home"))

        assert len(three) == len(one)

    def test_a_portal_template_adds_a_section_through_a_block(self, client):
        # The demo portal, installed in the test settings, extends the page with a notice.
        content = client.get(reverse("home")).content.decode()

        assert 'id="landing-demo"' in content


class TestFairDMHomeViewHero:
    def test_the_placeholder_is_filled_with_the_site_name(self, settings):
        settings.SITE_NAME = "Rhine Portal"
        settings.HOME_PAGE_CONFIG = {"title": "Welcome to {site_name}"}

        assert view.get_hero()["title"] == "Welcome to Rhine Portal"

    def test_the_saved_portal_name_replaces_the_site_name(self, settings):
        settings.SITE_NAME = "Rhine Portal"
        settings.HOME_PAGE_CONFIG = {"title": "{site_name}"}
        identity = Identity.get_solo()
        identity.set_current_language("en")
        identity.name = "Upper Rhine Data"
        identity.description = "About it."
        identity.save()

        assert view.get_hero()["title"] == "Upper Rhine Data"

    def test_false_hides_a_line(self, settings):
        settings.HOME_PAGE_CONFIG = {"lead": False, "eyebrow": False}

        content = view.get_hero()

        assert content["lead"] == ""
        assert content["eyebrow"] == ""

    def test_a_key_left_out_keeps_its_default(self, settings):
        settings.HOME_PAGE_CONFIG = {"title": "Only a title"}

        assert view.get_hero()["lead"]

    def test_a_static_path_becomes_a_static_address(self, settings):
        settings.HOME_PAGE_CONFIG = {"image": "portal/hero.jpg"}

        assert view.get_hero()["image"] == f"{settings.STATIC_URL}portal/hero.jpg"

    def test_a_full_address_is_left_as_given(self, settings):
        settings.HOME_PAGE_CONFIG = {"image": "https://example.org/hero.jpg"}

        assert view.get_hero()["image"] == "https://example.org/hero.jpg"

    def test_no_picture_is_the_default(self, settings):
        settings.HOME_PAGE_CONFIG = {}

        assert view.get_hero()["image"] == ""


class TestFairDMHomeViewAbout:
    def test_the_setting_describes_a_portal_with_no_saved_description(self, settings):
        settings.PORTAL_DESCRIPTION = "From the settings."

        assert view.get_about()["description"] == "From the settings."

    def test_the_saved_description_wins(self, settings):
        settings.PORTAL_DESCRIPTION = "From the settings."
        identity = Identity.get_solo()
        identity.set_current_language("en")
        identity.name = "Portal"
        identity.description = "From the administration."
        identity.save()

        assert view.get_about()["description"] == "From the administration."


class TestFairDMHomeViewCounts:
    def figures(self):
        return {str(figure["title"]): figure["value"] for figure in view.get_counts()}

    def test_an_empty_portal_has_no_figures(self):
        assert view.get_counts() == []

    def test_a_private_dataset_is_not_counted(self):
        public_dataset()
        DatasetFactory(visibility=Visibility.PRIVATE)

        assert self.figures()["Datasets"] == 1

    def test_samples_are_counted_only_in_public_published_datasets(self):
        RockSampleFactory(dataset=public_dataset(published=True))
        RockSampleFactory(dataset=public_dataset(published=False))
        hidden = DatasetFactory(visibility=Visibility.PRIVATE)
        Dataset.all_objects.filter(pk=hidden.pk).update(
            visibility=Visibility.PRIVATE, published=True
        )
        RockSampleFactory(dataset=Dataset.all_objects.get(pk=hidden.pk))

        assert self.figures()["Samples"] == 1

    def test_a_superuser_is_not_counted_among_the_people(self):
        PersonFactory()
        UserFactory(is_superuser=True)

        assert self.figures()["People"] == 1


class TestFairDMHomeViewLatestDatasets:
    def test_private_datasets_are_left_out(self):
        shown = public_dataset()
        DatasetFactory(visibility=Visibility.PRIVATE)

        assert list(view.get_latest_datasets()) == [shown]

    def test_a_public_dataset_in_a_private_project_is_listed(self):
        shown = DatasetFactory(
            project=ProjectFactory(visibility=Visibility.PRIVATE),
            visibility=Visibility.PUBLIC,
        )

        assert list(view.get_latest_datasets()) == [shown]

    def test_the_most_recently_changed_come_first_up_to_the_limit(self):
        first, second, third = public_dataset(), public_dataset(), public_dataset()
        first.save()

        assert list(limited(latest_limit=2).get_latest_datasets()) == [first, third]


class TestFairDMHomeViewLatestProjects:
    def test_private_projects_are_left_out(self):
        shown = ProjectFactory(visibility=Visibility.PUBLIC)
        ProjectFactory(visibility=Visibility.PRIVATE)

        assert list(view.get_latest_projects()) == [shown]

    def test_the_newest_come_first_up_to_the_limit(self):
        ProjectFactory(visibility=Visibility.PUBLIC)
        second = ProjectFactory(visibility=Visibility.PUBLIC)
        third = ProjectFactory(visibility=Visibility.PUBLIC)

        assert list(limited(latest_limit=2).get_latest_projects()) == [third, second]


class TestFairDMHomeViewRecordTypes:
    models = [RockSample, SoilSample, WaterSample]

    def test_each_type_carries_its_public_count_and_its_table(self):
        dataset = public_dataset(published=True)
        RockSampleFactory.create_batch(2, dataset=dataset)

        types = view.get_record_types(Sample, self.models)

        rock = next(
            kind for kind in types["shown"] if kind["url"] == reverse("rocksample-list")
        )
        assert rock["count"] == 2

    def test_records_a_visitor_may_not_open_are_not_counted(self):
        RockSampleFactory(dataset=public_dataset(published=False))

        types = view.get_record_types(Sample, self.models)

        assert [kind["count"] for kind in types["shown"]] == [0, 0, 0]

    def test_the_types_with_the_most_records_come_first(self):
        dataset = public_dataset(published=True)
        WaterSampleFactory.create_batch(3, dataset=dataset)
        SoilSampleFactory.create_batch(2, dataset=dataset)
        RockSampleFactory(dataset=dataset)

        types = view.get_record_types(Sample, self.models)

        assert [kind["count"] for kind in types["shown"]] == [3, 2, 1]

    def test_types_past_the_limit_are_counted_and_not_listed(self):
        types = limited(record_type_limit=2).get_record_types(Sample, self.models)

        assert len(types["shown"]) == 2
        assert types["more"] == 1

    def test_nothing_is_left_over_within_the_limit(self):
        types = view.get_record_types(Sample, self.models)

        assert types["more"] == 0


class TestFairDMHomeViewPeople:
    def test_the_most_credited_person_comes_first(self):
        quiet = PersonFactory()
        busy = PersonFactory()
        for _ in range(2):
            ContributionFactory(
                contributor=busy, content_object=public_dataset(published=True)
            )

        assert list(view.get_people())[:2] == [busy, quiet]

    def test_a_superuser_is_left_out(self):
        UserFactory(is_superuser=True)

        assert list(view.get_people()) == []


class TestFairDMHomeViewPeopleLeftOut:
    def test_credits_on_private_records_do_not_rank_a_person(self):
        quiet = PersonFactory()
        hidden = PersonFactory()
        for _ in range(3):
            ContributionFactory(
                contributor=hidden,
                content_object=DatasetFactory(visibility=Visibility.PRIVATE),
            )
        ContributionFactory(
            contributor=quiet, content_object=public_dataset(published=True)
        )

        assert list(view.get_people())[:2] == [quiet, hidden]

    def test_a_withheld_profile_is_left_out(self):
        from fairdm.contributors.services.withholding import Withholding

        shown = PersonFactory()
        withheld = PersonFactory(is_claimed=False)
        Withholding(withheld).withhold(by=None)

        assert list(view.get_people()) == [shown]

    def test_a_deactivated_account_is_left_out_and_not_counted(self):
        shown = PersonFactory()
        PersonFactory(is_active=False)

        assert list(view.get_people()) == [shown]
        counted = {str(f["title"]): f["value"] for f in view.get_counts()}
        assert counted["People"] == 1


class TestFairDMHomeViewOrganizations:
    def test_the_most_credited_organization_comes_first(self):
        OrganizationFactory()
        busy = OrganizationFactory()
        ContributionFactory(
            contributor=busy, content_object=public_dataset(published=True)
        )

        assert view.get_organizations()[0] == busy


def home_for(person, view_class=FairDMHomeView):
    """Build a home view for a request made by ``person``."""
    request = RequestFactory().get("/")
    request.user = person
    home = view_class()
    home.setup(request)
    return home


def hold(person, record, level):
    """Give ``person`` a level on a dataset or a project."""
    return ContributionFactory(contributor=person, content_object=record, level=level)


class TestDashboard:
    def test_a_person_is_listed_the_records_they_hold_at_any_level(self):
        person = UserFactory()
        viewed, edited, managed = DatasetFactory.create_batch(3)
        hold(person, viewed, ContributionLevel.VIEW)
        hold(person, edited, ContributionLevel.EDIT)
        hold(person, managed, ContributionLevel.MANAGE)
        DatasetFactory()
        public_dataset()

        work = home_for(person).get_work()

        assert {d.pk for d in work["datasets"]} == {viewed.pk, edited.pk, managed.pk}
        assert work["dataset_count"] == 3

    def test_a_level_on_the_project_reaches_its_datasets(self):
        person = UserFactory()
        project = ProjectFactory()
        inside = DatasetFactory(project=project)
        hold(person, project, ContributionLevel.EDIT)

        work = home_for(person).get_work()

        assert [d.pk for d in work["datasets"]] == [inside.pk]
        assert [p.pk for p in work["projects"]] == [project.pk]

    def test_a_superuser_who_holds_nothing_lists_nothing(self):
        DatasetFactory()
        ProjectFactory()

        work = home_for(UserFactory(is_superuser=True)).get_work()

        assert list(work["datasets"]) == []
        assert list(work["projects"]) == []
        assert (work["dataset_count"], work["project_count"]) == (0, 0)

    def test_the_most_recently_changed_come_first_up_to_the_limit(self):
        person = UserFactory()
        older, newer = DatasetFactory.create_batch(2)
        for record in (older, newer):
            hold(person, record, ContributionLevel.VIEW)
        older.save()
        newer.save()
        extra = DatasetFactory()
        hold(person, extra, ContributionLevel.VIEW)
        home = home_for(
            person, type("Short", (FairDMHomeView,), {"dashboard_work_limit": 2})
        )

        work = home.get_work()

        assert [d.pk for d in work["datasets"]] == [extra.pk, newer.pk]
        assert work["dataset_count"] == 3

    def test_the_access_is_the_highest_level_held(self):
        person = UserFactory()
        project = ProjectFactory()
        by_project = DatasetFactory(project=project)
        viewed, edited, managed = DatasetFactory.create_batch(3)
        hold(person, project, ContributionLevel.MANAGE)
        hold(person, viewed, ContributionLevel.VIEW)
        hold(person, edited, ContributionLevel.EDIT)
        hold(person, managed, ContributionLevel.MANAGE)

        work = home_for(person).get_work()

        access = {d.pk: d.access for d in work["datasets"]}
        assert access == {
            by_project.pk: "manage",
            viewed.pk: "view",
            edited.pk: "edit",
            managed.pk: "manage",
        }
        assert [p.access for p in work["projects"]] == ["manage"]

    def test_a_dataset_is_published_only_when_published_and_public(self):
        person = UserFactory()
        states = {
            "published": {"published": True, "visibility": Visibility.PUBLIC},
            "public": {"published": False, "visibility": Visibility.PUBLIC},
            "private": {"published": False, "visibility": Visibility.PRIVATE},
        }
        by_state = {}
        for state, fields in states.items():
            by_state[state] = DatasetFactory(**fields)
            hold(person, by_state[state], ContributionLevel.VIEW)
        hidden = DatasetFactory(visibility=Visibility.PRIVATE)
        Dataset.all_objects.filter(pk=hidden.pk).update(
            visibility=Visibility.PRIVATE, published=True
        )
        hold(person, hidden, ContributionLevel.VIEW)

        work = home_for(person).get_work()

        found = {d.pk: d.state for d in work["datasets"]}
        assert found == {
            by_state["published"].pk: "published",
            by_state["public"].pk: "public",
            by_state["private"].pk: "private",
            hidden.pk: "private",
        }

    def test_a_project_is_public_or_private(self):
        person = UserFactory()
        public = ProjectFactory(visibility=Visibility.PUBLIC)
        private = ProjectFactory(visibility=Visibility.PRIVATE)
        for record in (public, private):
            hold(person, record, ContributionLevel.VIEW)

        work = home_for(person).get_work()

        assert {p.pk: p.state for p in work["projects"]} == {
            public.pk: "public",
            private.pk: "private",
        }

    def test_the_rows_carry_their_counts(self):
        person = UserFactory()
        project = ProjectFactory()
        dataset = DatasetFactory(project=project)
        DatasetFactory(project=project)
        first, _second = ConcreteSampleFactory.create_batch(2, dataset=dataset)
        ConcreteMeasurementFactory.create_batch(3, dataset=dataset, sample=first)
        hold(person, project, ContributionLevel.VIEW)

        work = home_for(person).get_work()

        row = next(d for d in work["datasets"] if d.pk == dataset.pk)
        assert row.n_samples == 2
        assert row.n_measurements == 3
        assert work["projects"][0].n_datasets == 2

    def test_the_current_memberships_are_listed_primary_first(self):
        person = UserFactory()
        plain = AffiliationFactory(person=person)
        primary = AffiliationFactory(person=person, is_primary=True)
        admin = AffiliationFactory(person=person, type=Affiliation.MembershipType.ADMIN)
        owner = AffiliationFactory(person=person, type=Affiliation.MembershipType.OWNER)
        AffiliationFactory(person=person, type=Affiliation.MembershipType.PENDING)
        AffiliationFactory(person=person, end_date="2021")
        AffiliationFactory()

        rows = home_for(person).get_memberships()

        assert rows[0]["organization"] == primary.organization
        assert rows[0]["primary"] is True
        assert {r["organization"] for r in rows} == {
            plain.organization,
            primary.organization,
            admin.organization,
            owner.organization,
        }
        assert rows[-1]["primary"] is False

    def test_the_tools_are_the_four_addresses(self):
        tools = home_for(UserFactory()).get_tools()

        assert set(tools) == {
            "tokens_url",
            "docs_url",
            "account_url",
            "control_room_url",
        }
        assert tools["control_room_url"] is None
        assert all(tools[key] for key in ("tokens_url", "docs_url", "account_url"))

    def test_a_superuser_is_offered_the_control_room(self):
        tools = home_for(UserFactory(is_superuser=True)).get_tools()

        assert tools["control_room_url"]

    def test_a_route_the_portal_lacks_leaves_its_tool_out(self, monkeypatch):
        monkeypatch.setattr(
            "fairdm.views.generic.safe_reverse",
            lambda name, **kwargs: None if name == "account-center" else "/x/",
        )

        tools = home_for(UserFactory()).get_tools()

        assert tools["account_url"] is None
        assert tools["docs_url"] == "/x/"

    @pytest.mark.parametrize(
        ("fields", "name"),
        [
            ({"first_name": "Ada", "last_name": "Lovelace"}, "Ada"),
            ({"first_name": "", "last_name": "Lovelace"}, "Lovelace"),
            (
                {"first_name": "", "last_name": "", "email": "ada@example.com"},
                "ada@example.com",
            ),
        ],
    )
    def test_the_welcome_names_the_person_by_the_first_name_that_exists(
        self, fields, name
    ):
        person = UserFactory(**fields)

        welcome = home_for(person).get_welcome(holds_records=False)

        assert name in welcome["title"]
        assert welcome["profile_url"] == person.get_absolute_url()

    def test_the_welcome_differs_for_a_person_who_holds_records(self):
        home = home_for(UserFactory())

        assert (
            home.get_welcome(holds_records=True)["title"]
            != (home.get_welcome(holds_records=False)["title"])
        )

    def test_the_start_panel_offers_the_two_create_pages(self):
        start = home_for(UserFactory()).get_start()

        assert start["create_project"] == reverse("project-create")
        assert start["create_dataset"] == reverse("dataset-create")
        assert start["importable"] == []

    def test_only_the_datasets_the_person_may_edit_are_importable(self):
        person = UserFactory()
        project = ProjectFactory()
        edited = DatasetFactory()
        managed = DatasetFactory()
        through_project = DatasetFactory(project=project)
        hold(person, edited, ContributionLevel.EDIT)
        hold(person, managed, ContributionLevel.MANAGE)
        hold(person, project, ContributionLevel.EDIT)
        hold(person, DatasetFactory(), ContributionLevel.VIEW)
        DatasetFactory()

        importable = home_for(person).get_start()["importable"]

        assert {row["url"] for row in importable} == {
            reverse("dataset:imports", kwargs={"uuid": d.uuid})
            for d in (edited, managed, through_project)
        }

    def test_a_viewer_has_nothing_to_import_into(self):
        person = UserFactory()
        hold(person, DatasetFactory(), ContributionLevel.VIEW)

        assert home_for(person).get_start()["importable"] == []

    def test_every_importable_dataset_is_listed_newest_change_first(self):
        person = UserFactory()
        count = FairDMHomeView.dashboard_work_limit + 3
        datasets = DatasetFactory.create_batch(count)
        for dataset in datasets:
            hold(person, dataset, ContributionLevel.EDIT)

        importable = home_for(person).get_start()["importable"]

        assert [row["name"] for row in importable] == [
            d.name for d in reversed(datasets)
        ]

    def test_a_row_names_its_dataset_and_project_and_carries_the_search_text(self):
        person = UserFactory()
        project = ProjectFactory(name="Alpine Ice")
        dataset = DatasetFactory(project=project, name="Core Samples")
        hold(person, dataset, ContributionLevel.EDIT)

        start = home_for(person).get_start()

        assert start["importable"][0]["name"] == "Core Samples"
        assert start["importable"][0]["project"] == "Alpine Ice"
        assert start["importable"][0]["search"] == "core samples alpine ice"

    def test_the_dashboard_context_holds_every_panel(self):
        person = UserFactory()
        hold(person, DatasetFactory(), ContributionLevel.VIEW)

        context = home_for(person).get_dashboard_context({})

        assert set(context["dash"]) == {
            "welcome",
            "start",
            "work",
            "organizations",
            "tools",
        }
        assert context["dash"]["work"]["dataset_count"] == 1

    def test_a_visitor_has_nothing_to_set_up(self):
        assert home_for(AnonymousUser()).get_setting_up() is None

    def test_a_person_who_never_started_has_nothing_to_set_up(self):
        assert home_for(UserFactory()).get_setting_up() is None

    def test_a_person_who_confirmed_with_nothing_left_has_nothing_to_set_up(self):
        record = OnboardingFactory(
            done=["name"], completed=timezone.now(), independent=True
        )
        Identifying(record.person).link_orcid(
            SocialAccount.objects.create(
                user=record.person, provider="orcid", uid="0000-0002-1825-0097"
            )
        )

        assert home_for(record.person).get_setting_up() is None

    def test_a_person_with_parts_left_is_given_what_the_record_reports(self):
        record = OnboardingFactory(done=["name", "affiliations"])

        setting_up = home_for(record.person).get_setting_up()

        assert setting_up == Onboarding.objects.status_for(record.person)
        assert setting_up["done"] == 2
        assert [part["url_name"] for part in setting_up["parts"]] == [
            "onboarding:identifiers",
            "onboarding:confirm",
        ]

    def test_the_panel_is_in_the_context_only_while_parts_are_left(self):
        record = OnboardingFactory(done=["name", "affiliations"])

        with_parts = home_for(record.person).get_dashboard_context({})
        without = home_for(UserFactory()).get_dashboard_context({})

        assert with_parts["dash"]["setting_up"]["total"] == 4
        assert "setting_up" not in without["dash"]

    def test_a_signed_in_page_is_named_the_dashboard(self):
        home = home_for(UserFactory())

        assert home.get_page_title() == "Dashboard"
        assert not home.get_page_lead()

    def test_a_visitor_still_gets_the_landing_page_and_no_dashboard(self):
        home = home_for(AnonymousUser())

        context = home.get_context_data()

        assert home.get_template_names() == ["fairdm/landing.html"]
        assert "dash" not in context
        assert "hero" in context

    def test_the_context_costs_no_more_queries_as_records_are_held(self):
        def build(person):
            home = home_for(person)
            home.get_dashboard_context({})
            with CaptureQueriesContext(connection) as queries:
                home.get_dashboard_context({})
            return len(queries)

        one = UserFactory()
        hold(one, DatasetFactory(project=ProjectFactory()), ContributionLevel.EDIT)
        hold(one, ProjectFactory(), ContributionLevel.EDIT)
        AffiliationFactory(person=one)
        several = UserFactory()
        for level in (
            ContributionLevel.VIEW,
            ContributionLevel.EDIT,
            ContributionLevel.MANAGE,
        ):
            for _n in range(3):
                hold(several, DatasetFactory(project=ProjectFactory()), level)
                hold(several, ProjectFactory(), level)
        AffiliationFactory.create_batch(3, person=several)

        assert build(several) == build(one)
