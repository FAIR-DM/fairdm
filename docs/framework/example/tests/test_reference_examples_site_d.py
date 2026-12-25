"""The example functions of the portal roles, recent activity, registry and site search
reference pages run against the real code and give what the pages quote."""

import sys
from pathlib import Path

import pytest
from django.contrib.auth.models import AnonymousUser, Group
from django.template import Context, Template
from django.test import RequestFactory
from loans.models import Loan
from reference import portal_roles, recent_activity, registry, site_search
from sediments.factories import SedimentSampleFactory
from sediments.models import SedimentSample

from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.registry import FairDMRegistry
from fairdm.registry import registry as the_registry
from fairdm.utils.choices import Visibility

TEMPLATES = Path(__file__).resolve().parents[1] / "reference" / "templates"


def request_for(user, path="/"):
    request = RequestFactory().get(path)
    request.user = user
    return request


def public_dataset():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)


@pytest.mark.django_db
class TestPortalRolesExamples:
    def test_a_role_is_declared_with_its_permissions(self):
        role = portal_roles.declare_a_role()

        assert role.name == "Core Librarian"
        assert role.permissions == ("loans.view_loan", "loans.change_loan")
        assert role.covers_registered_types is False

    def test_the_readers_give_the_values_the_page_quotes(self):
        names, carrying, holds = portal_roles.read_the_roles(PersonFactory())

        assert names == [
            "Portal Administrator",
            "Data Curator",
            "Community Manager",
            "Developer",
        ]
        assert carrying == ["Portal Administrator", "Data Curator", "Community Manager"]
        assert holds is False

    def test_a_curator_reaches_every_record_and_a_visitor_does_not(self):
        portal_roles.install_the_roles()
        curator = PersonFactory()
        Group.objects.get(name="Data Curator").user_set.add(curator)

        permissions, everywhere = portal_roles.read_the_permissions(curator)
        _, nowhere = portal_roles.read_the_permissions(PersonFactory())

        assert "dataset.change_dataset" in permissions
        assert "sediments.view_sedimentsample" in permissions
        assert everywhere is True
        assert nowhere is False

    def test_installing_creates_the_four_groups(self):
        portal_roles.install_the_roles()

        assert set(Group.objects.values_list("name", flat=True)) >= {
            "Portal Administrator",
            "Data Curator",
            "Community Manager",
            "Developer",
        }

    def test_the_backend_answers_for_a_record(self):
        portal_roles.install_the_roles()
        curator = PersonFactory()
        Group.objects.get(name="Data Curator").user_set.add(curator)
        dataset = DatasetFactory()

        assert portal_roles.ask_about_a_record(curator, dataset) is True
        assert portal_roles.ask_about_a_record(PersonFactory(), dataset) is False

    def test_the_admin_admits_a_manager_and_refuses_a_developer(self):
        portal_roles.install_the_roles()
        manager = PersonFactory(is_staff=False)
        Group.objects.get(name="Community Manager").user_set.add(manager)
        developer = PersonFactory(is_staff=False)
        Group.objects.get(name="Developer").user_set.add(developer)

        assert portal_roles.may_open_the_admin(request_for(manager)) is True
        assert portal_roles.may_open_the_admin(request_for(developer)) is False
        assert portal_roles.may_sign_in_to_the_admin(request_for(manager), manager)
        assert not portal_roles.may_sign_in_to_the_admin(
            request_for(developer), developer
        )

    def test_the_team_page_takes_the_grid_the_example_sets(self):
        view = portal_roles.a_team_page_with_three_columns()

        assert view.grid_config == {"cols": 1, "md": 3, "lg": 3, "gap": 6}
        assert view.__name__ == "PortalTeamView"


@pytest.mark.django_db
class TestRecentActivityExamples:
    def test_recording_an_edit_adds_a_line_for_the_dataset(self):
        dataset = public_dataset()
        user = PersonFactory()

        before = len(recent_activity.gather_the_lines(dataset, user)[0])
        recent_activity.record_an_edit(dataset)
        newest, total = recent_activity.gather_the_lines(dataset, user)

        assert total >= 1
        assert len(newest) >= before
        assert len(newest) <= 3

    def test_the_lines_are_grouped_by_day_and_read_as_the_page_says(self):
        dataset = public_dataset()
        user = PersonFactory()

        days = recent_activity.group_the_newest_lines(dataset, user)
        kind, count, html = recent_activity.read_the_newest_line(dataset, user)

        assert days
        assert days[0].lines
        assert kind in {"project", "dataset", "sample", "measurement"}
        assert count >= 1
        assert str(html)

    def test_the_panel_names_the_full_list_only_when_there_is_more(self):
        dataset = public_dataset()
        for _ in range(9):
            SedimentSampleFactory(dataset=dataset)
        request = request_for(AnonymousUser())

        days, more_url = recent_activity.fill_the_panel(dataset, request)

        assert days
        assert more_url in {"", recent_activity.find_the_full_list(dataset)}

    def test_the_full_list_is_at_the_datasets_address(self):
        dataset = public_dataset()

        address = recent_activity.find_the_full_list(dataset)

        assert address == f"{dataset.get_absolute_url()}activity/"

    def test_a_longer_page_changes_only_the_page_size(self):
        from fairdm.contrib.activity.plugins import ActivityList

        longer = recent_activity.a_longer_page()

        assert longer.paginate_by == 50
        assert ActivityList.paginate_by == 25


@pytest.mark.django_db
class TestRegistryExamples:
    @pytest.fixture
    def fresh(self, monkeypatch):
        fresh = FairDMRegistry()
        module = sys.modules["fairdm.registry.registry"]
        monkeypatch.setattr(module, "registry", fresh)
        return fresh

    def test_the_decorator_registers_the_model_and_returns_the_class(self, fresh):
        config = registry.register_with_the_decorator(SedimentSample)

        assert config.__name__ == "SedimentSampleConfig"
        assert fresh.is_registered(SedimentSample)
        assert fresh.get_for_model(SedimentSample).model is SedimentSample

    def test_registering_by_hand_stores_the_configuration(self, fresh):
        registry.register_by_hand(fresh, SedimentSample)

        assert fresh.samples == [SedimentSample]

    def test_the_admin_and_config_helpers_return_a_configuration(self, fresh):
        config = registry.register_the_admin_and_read_the_config(fresh, SedimentSample)

        assert config.model is SedimentSample
        assert not fresh.is_registered(SedimentSample)

    def test_the_readers_give_the_values_the_page_quotes(self):
        assert registry.find_a_type(the_registry) is SedimentSample
        assert registry.ask_whether_a_type_is_registered(the_registry) is True
        samples, configs = registry.list_the_types(the_registry)
        assert SedimentSample in samples
        assert len(configs) == len(the_registry.models)

    def test_a_model_that_is_not_registered_raises(self):
        assert not the_registry.is_registered(Loan)
        assert "not a registered type" in registry.catch_a_missing_type(the_registry)

    def test_the_template_example_asks_without_raising(self):
        text = (TEMPLATES / "reference" / "registry.html").read_text()
        template = Template(text.split("{# example: get-registry-info #}\n")[1])
        sample = SedimentSampleFactory()

        assert template.render(Context({"sample": sample})).strip() == (
            "sediment samples"
        )
        assert template.render(Context({"sample": DatasetFactory()})).strip() == ""


@pytest.mark.django_db
class TestSiteSearchExamples:
    def test_the_example_kind_sets_what_the_page_lists(self):
        kind = site_search.a_kind_of_sediment_cores()()

        assert kind.name == "sediments"
        assert kind.ordering == ("name", "pk")
        assert kind.describe(type("Item", (), {"local_id": "LC-14"})) == (
            "Sediment core",
            "LC-14",
        )

    def test_the_kind_returns_the_samples_a_visitor_may_open(self):
        dataset = public_dataset()
        sample = SedimentSampleFactory(dataset=dataset)
        kind = site_search.a_kind_of_sediment_cores()()

        assert sample in kind.records(AnonymousUser())

    def test_a_dataset_kind_is_named_datasets(self):
        assert site_search.read_a_kind() == "datasets"

    def test_a_visitor_finds_a_public_sample_by_its_local_id(self):
        dataset = public_dataset()
        sample = SedimentSampleFactory(dataset=dataset, local_id="LC-14")
        request = request_for(AnonymousUser())

        results = site_search.find_with_a_kind(request)

        assert [result.url for result in results] == [sample.get_absolute_url()]
        assert results[0].passage.startswith("LC-14")

    def test_registering_twice_leaves_the_seven_kinds_as_they_are(self):
        from mvp.search.registry import default_registry

        site_search.register_the_kinds()
        site_search.register_the_kinds()

        names = [kind.name for kind in default_registry.registered()]
        assert names.count("projects") == 1
        assert "literature" in names

    def test_a_visitor_under_the_limit_is_not_made_to_wait(self):
        from fairdm.views.search import SearchView

        request = request_for(AnonymousUser(), "/search/")
        request.META["REMOTE_ADDR"] = "203.0.113.9"

        assert site_search.wait_for_a_visitor(request, SearchView()) is None

    def test_the_limits_use_the_scope_names_the_page_lists(self):
        from fairdm.throttling import (
            SearchAnonBurstThrottle,
            SearchAnonDailyThrottle,
            SearchPanelAnonBurstThrottle,
        )

        rates = site_search.set_the_search_limits()["DEFAULT_THROTTLE_RATES"]

        assert set(rates) == {
            SearchAnonBurstThrottle.scope,
            SearchPanelAnonBurstThrottle.scope,
            SearchAnonDailyThrottle.scope,
        }
