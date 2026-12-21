"""One access decision, reached identically by navigation and by dispatch."""

import pytest
from django.contrib.auth.models import Group, Permission
from django.urls import reverse
from django.views.generic import TemplateView

from demo.factories import RockSampleFactory
from fairdm import plugins
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.plugins import Plugin
from fairdm.contrib.plugins.access import (
    can_open,
    check_is_valid,
    has_perm,
    holds_level,
    is_instance_of,
    menu_check,
    resolve_check,
)
from fairdm.core.sample.models import Sample
from fairdm.factories import (
    ContributionFactory,
    DatasetFactory,
    UserFactory,
)
from fairdm.portal_roles import PortalRoles
from fairdm.utils.choices import Visibility


class TestResolveCheck:
    def test_plain_function(self):
        def predicate(request, obj):
            return True

        class P(Plugin, TemplateView):
            check = predicate

        assert resolve_check(P) is predicate

    def test_staticmethod(self):
        def predicate(request, obj):
            return True

        class P(Plugin, TemplateView):
            check = staticmethod(predicate)

        assert resolve_check(P)("request", "obj") is True

    def test_lambda(self):
        class P(Plugin, TemplateView):
            check = lambda request, obj: False

        assert resolve_check(P)("request", "obj") is False

    def test_inherited_attribute(self):
        def predicate(request, obj):
            return True

        class Parent(Plugin, TemplateView):
            check = predicate

        class Child(Parent):
            pass

        assert resolve_check(Child) is predicate

    def test_default_is_true(self):
        class P(Plugin, TemplateView):
            pass

        assert resolve_check(P) is True


class TestCheckIsValid:
    def test_plain_function_is_valid(self):
        assert check_is_valid(lambda request, obj: True) is True

    def test_bool_is_valid(self):
        assert check_is_valid(True) is True
        assert check_is_valid(False) is True

    def test_classmethod_is_refused(self):
        class P:
            @classmethod
            def check(cls, request, obj):
                return False

        static = resolve_check(P)
        # This is precisely why it needs refusing: a callable() guard falls through, and
        # bool(classmethod_object) is True, so the page would be published.
        assert not callable(static)
        assert bool(static) is True
        assert check_is_valid(static) is False


@pytest.mark.django_db
class TestPermissionResolution:
    def test_a_model_wide_grant_outside_the_shipped_roles_gives_no_right_on_a_record(
        self, as_user, model_perm_user, sample
    ):
        request = as_user(model_perm_user)
        assert has_perm(request, "sample.change_sample", sample) is False

    def test_a_model_wide_grant_still_answers_when_no_record_is_asked_about(
        self, as_user, model_perm_user
    ):
        request = as_user(model_perm_user)
        assert has_perm(request, "sample.change_sample") is True

    def test_a_right_held_through_a_shipped_role_reaches_the_record(
        self, as_user, plain_user, sample
    ):
        plain_user.groups.add(Group.objects.get(name=PortalRoles.DATA_CURATOR.name))
        request = as_user(plain_user)
        assert has_perm(request, "sample.change_sample", sample) is True

    def test_a_superuser_passes_on_any_record(self, as_user, admin_user, sample):
        request = as_user(admin_user)
        assert has_perm(request, "sample.change_sample", sample) is True

    def test_object_level_permission_alone_passes(
        self, as_user, object_perm_user, sample
    ):
        request = as_user(object_perm_user)
        assert has_perm(request, "sample.change_sample", sample) is True

    def test_neither_is_refused(self, as_user, plain_user, sample):
        request = as_user(plain_user)
        assert has_perm(request, "sample.change_sample", sample) is False

    def test_result_is_memoised_on_the_request(self, as_user, plain_user, sample):
        request = as_user(plain_user)
        has_perm(request, "sample.change_sample", sample)
        cache = request._fairdm_plugin_perm_cache
        assert (
            "sample.change_sample",
            sample._meta.label,
            sample.pk,
        ) in cache

    def test_memo_key_survives_a_new_instance_of_the_same_record(
        self, as_user, plain_user, sample
    ):
        request = as_user(plain_user)
        has_perm(request, "sample.change_sample", sample)
        reloaded = Sample.objects.get(pk=sample.pk)
        assert reloaded is not sample
        assert len(request._fairdm_plugin_perm_cache) == 1
        has_perm(request, "sample.change_sample", reloaded)
        assert len(request._fairdm_plugin_perm_cache) == 1


@pytest.mark.django_db
class TestCanOpen:
    def test_no_predicate_and_no_permission_opens(self, as_user, plain_user, sample):
        class P(Plugin, TemplateView):
            pass

        request = as_user(plain_user)
        assert can_open(P, request, sample) is True

    def test_false_predicate_refuses(self, as_user, plain_user, sample):
        class P(Plugin, TemplateView):
            check = staticmethod(lambda request, obj: False)

        request = as_user(plain_user)
        assert can_open(P, request, sample) is False

    def test_predicate_receives_the_record(self, as_user, plain_user, sample):
        seen = {}

        def predicate(request, obj):
            seen["obj"] = obj
            return True

        class P(Plugin, TemplateView):
            check = staticmethod(predicate)

        request = as_user(plain_user)
        can_open(P, request, sample)
        assert seen["obj"] is sample

    def test_is_instance_of_narrows_by_subtype(self, as_user, plain_user, sample):
        class P(Plugin, TemplateView):
            check = staticmethod(is_instance_of(Sample))

        class Other:
            pass

        request = as_user(plain_user)
        assert can_open(P, request, sample) is True
        assert can_open(P, request, Other()) is False

    def test_missing_permission_refuses(self, as_user, plain_user, sample):
        class P(Plugin, TemplateView):
            permission = "sample.delete_sample"

        request = as_user(plain_user)
        assert can_open(P, request, sample) is False

    def test_extra_view_inherits_the_owning_plugin_predicate(
        self, as_user, plain_user, sample
    ):

        class Curation(Plugin, TemplateView):
            check = staticmethod(lambda request, obj: False)

        class CurationEdit(Plugin, TemplateView):
            plugin_class = Curation

        request = as_user(plain_user)
        assert can_open(Curation, request, sample) is False
        assert can_open(CurationEdit, request, sample) is False

    def test_extra_view_keeps_its_own_permission(self, as_user, plain_user, sample):
        class Parent(Plugin, TemplateView):
            pass

        class Child(Plugin, TemplateView):
            plugin_class = Parent
            permission = "sample.delete_sample"

        request = as_user(plain_user)
        assert can_open(Parent, request, sample) is True
        assert can_open(Child, request, sample) is False


@pytest.mark.django_db
class TestHoldsLevel:
    @pytest.mark.parametrize(
        ("level", "held"), [("view", True), ("edit", True), ("manage", False)]
    )
    def test_a_level_includes_the_ones_below_it_and_none_above(
        self, as_user, object_perm_user, sample, level, held
    ):
        request = as_user(object_perm_user)

        assert holds_level(request, level, sample) is held

    def test_a_level_on_a_record_above_is_held_on_the_record(
        self, as_user, plain_user, project, sample
    ):
        ContributionFactory(
            content_object=project,
            contributor=plain_user,
            level=ContributionLevel.MANAGE,
        )

        assert holds_level(as_user(plain_user), "manage", sample) is True

    def test_a_portal_role_counts_as_the_level(self, as_user, plain_user, sample):
        plain_user.groups.add(Group.objects.get(name=PortalRoles.DATA_CURATOR.name))

        assert holds_level(as_user(plain_user), "manage", sample) is True

    def test_a_model_wide_grant_outside_the_shipped_roles_is_no_level(
        self, as_user, model_perm_user, sample
    ):
        assert holds_level(as_user(model_perm_user), "edit", sample) is False

    def test_someone_with_no_level_holds_none(self, as_user, plain_user, sample):
        assert holds_level(as_user(plain_user), "view", sample) is False

    def test_a_visitor_holds_no_level_even_on_a_public_record(
        self, as_user, anonymous_user, project
    ):
        assert holds_level(as_user(anonymous_user), "view", project) is False

    def test_no_record_holds_no_level(self, as_user, admin_user):
        assert holds_level(as_user(admin_user), "view", None) is False

    def test_something_that_is_not_a_record_holds_no_level(
        self, as_user, admin_user, plain_user
    ):
        assert holds_level(as_user(admin_user), "view", plain_user) is False

    def test_a_level_that_does_not_exist_is_an_error(self, as_user, plain_user, sample):
        with pytest.raises(ValueError, match="mange"):
            holds_level(as_user(plain_user), "mange", sample)


class TestMenuCheck:
    def test_matches_the_navigation_package_signature(
        self, as_user, plain_user, sample
    ):
        class P(Plugin, TemplateView):
            pass

        request = as_user(plain_user)
        # flex_menu calls check(request, **kwargs); it never passes the record positionally.
        assert menu_check(P)(request, object=sample, uuid=sample.uuid) is True

    def test_a_raising_predicate_hides_rather_than_500s(
        self, as_user, plain_user, sample
    ):
        def explodes(request, obj):
            raise RuntimeError("author error")

        class P(Plugin, TemplateView):
            check = staticmethod(explodes)

        request = as_user(plain_user)
        assert menu_check(P)(request, object=sample, uuid=sample.uuid) is False

    def test_anonymous_user_is_handled(self, as_user, anonymous_user, sample):
        class P(Plugin, TemplateView):
            permission = "sample.change_sample"

        request = as_user(anonymous_user)
        assert menu_check(P)(request, object=sample, uuid=sample.uuid) is False

    def test_navigation_and_dispatch_reach_the_same_decision(
        self, as_user, plain_user, sample
    ):
        calls = []

        class P(Plugin, TemplateView):
            template_name = "base.html"
            check = staticmethod(lambda request, obj: calls.append("check") is None)

        request = as_user(plain_user)
        menu_check(P)(request, object=sample, uuid=sample.uuid)
        from_menu = len(calls)

        view = P()
        view.request = request
        view.kwargs = {"uuid": sample.uuid}
        view.registered_model = Sample
        view.has_permission()
        assert len(calls) == from_menu + 1


@pytest.mark.django_db
class TestRecordPageAccess:
    def test_dataset_overview_refuses_an_anonymous_visitor_to_a_private_record_not_found(
        self, client
    ):
        dataset = DatasetFactory()
        response = client.get(
            reverse("dataset:overview", kwargs={"uuid": dataset.uuid})
        )
        assert response.status_code == 404

    def test_dataset_overview_refuses_a_signed_in_stranger_to_a_private_record_not_found(
        self, client
    ):
        dataset = DatasetFactory()
        client.force_login(UserFactory())
        response = client.get(
            reverse("dataset:overview", kwargs={"uuid": dataset.uuid})
        )
        assert response.status_code == 404

    def test_dataset_overview_admits_a_holder_of_view_permission(self, client):
        dataset = DatasetFactory()
        user = UserFactory()
        ContributionFactory(
            content_object=dataset, contributor=user, level=ContributionLevel.VIEW
        )
        client.force_login(user)
        response = client.get(
            reverse("dataset:overview", kwargs={"uuid": dataset.uuid})
        )
        assert response.status_code == 200

    def test_a_direct_model_wide_grant_does_not_open_the_editing_page(self, client):
        dataset = DatasetFactory(
            project=None, visibility=Visibility.PUBLIC, published=True
        )
        user = UserFactory()
        user.user_permissions.add(
            Permission.objects.get(codename="change_dataset"),
        )
        client.force_login(user)

        response = client.get(reverse("dataset:edit", kwargs={"uuid": dataset.uuid}))

        assert response.status_code == 403

    def test_a_direct_model_wide_grant_does_not_open_a_private_overview(self, client):
        dataset = DatasetFactory(project=None, visibility=Visibility.PRIVATE)
        user = UserFactory()
        user.user_permissions.add(Permission.objects.get(codename="view_dataset"))
        client.force_login(user)

        response = client.get(
            reverse("dataset:overview", kwargs={"uuid": dataset.uuid})
        )

        assert response.status_code == 404

    def test_a_data_curator_opens_the_editing_page_of_a_record_they_are_not_on(
        self, client
    ):
        dataset = DatasetFactory(project=None, visibility=Visibility.PRIVATE)
        user = UserFactory()
        user.groups.add(Group.objects.get(name=PortalRoles.DATA_CURATOR.name))
        client.force_login(user)

        response = client.get(reverse("dataset:edit", kwargs={"uuid": dataset.uuid}))

        assert response.status_code == 200


@pytest.mark.django_db
class TestPredicateFailureDoesNotBreakThePage:
    def test_a_predicate_written_to_the_wrong_signature_hides_its_entry(
        self, client, monkeypatch, sample
    ):
        from fairdm.contrib.plugins import registry
        from fairdm.core.sample.models import Sample

        registered = registry.get_plugins_for_model(Sample)
        assert registered, "expected sample plugins to be registered"

        def wrong_signature(request, instance, **kwargs):
            return True

        plugin_class = registered[0][0]
        monkeypatch.setattr(plugin_class, "check", wrong_signature, raising=False)

        response = client.get(reverse("sample:overview", kwargs={"uuid": sample.uuid}))
        assert response.status_code == 200


@pytest.mark.django_db
class TestWhatARecordPageCosts:
    def test_the_cost_does_not_scale_with_the_number_of_plugins(
        self, client, plain_user
    ):
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        sample = RockSampleFactory()
        client.force_login(plain_user)
        url = reverse("sample:overview", kwargs={"uuid": sample.uuid})

        def add_plugins(start, count):
            for index in range(start, start + count):
                plugins.register(Sample, label=f"Extra {index}", order=900 + index)(
                    type(
                        f"ExtraCost{index}",
                        (Plugin, TemplateView),
                        {
                            "template_name": "fairdm/plugin.html",
                            "permission": "sample.change_sample",
                        },
                    )
                )
            plugins.registry.get_urls_for_model(Sample)

        def queries_for_a_page():
            client.get(url)  # warm up one-time per-process setup
            with CaptureQueriesContext(connection) as captured:
                client.get(url)
            return len(captured.captured_queries)

        add_plugins(0, 1)
        with_one = queries_for_a_page()
        add_plugins(1, 2)
        with_three = queries_for_a_page()

        assert with_three == with_one, (
            f"{with_one} -> {with_three}: permission checks are not being memoised"
        )


@pytest.mark.django_db
class TestEveryPageFollowsItsRecord:
    """A page of a record opens only for someone who may see the record."""

    @staticmethod
    def open_page(plugin_class, record, user):
        from django.contrib.auth.models import AnonymousUser
        from django.test import RequestFactory

        request = RequestFactory().get("/")
        request.user = user or AnonymousUser()
        return plugin_class.as_view(registered_model=type(record)._meta.concrete_model)(
            request, uuid=record.uuid
        )

    @staticmethod
    def page(**attributes):
        return type(
            "Notes",
            (Plugin, TemplateView),
            {"template_name": "fairdm/plugin.html", **attributes},
        )

    @pytest.fixture
    def private_dataset(self):
        return DatasetFactory(project=None, visibility=Visibility.PRIVATE)

    @pytest.mark.parametrize(
        "rule", [{}, {"check": True}], ids=["no rule", "explicitly open"]
    )
    def test_a_private_record_is_not_found_by_a_visitor(self, private_dataset, rule):
        from django.http import Http404

        with pytest.raises(Http404):
            self.open_page(self.page(**rule), private_dataset, None)

    def test_a_check_of_its_own_does_not_open_a_private_sample(self):
        from django.http import Http404

        sample = RockSampleFactory(
            dataset=DatasetFactory(project=None, visibility=Visibility.PRIVATE)
        )
        plugin = self.page(check=staticmethod(is_instance_of(type(sample))))

        with pytest.raises(Http404):
            self.open_page(plugin, sample, None)

    def test_a_person_with_a_level_on_the_record_opens_it(self, private_dataset):
        user = UserFactory()
        ContributionFactory(
            content_object=private_dataset,
            contributor=user,
            level=ContributionLevel.VIEW,
        )

        response = self.open_page(self.page(), private_dataset, user)

        assert response.status_code == 200

    def test_a_public_record_opens_for_a_visitor(self):
        dataset = DatasetFactory(
            project=None, visibility=Visibility.PUBLIC, published=True
        )

        response = self.open_page(self.page(), dataset, None)

        assert response.status_code == 200

    def test_a_lookup_that_fails_does_not_open_the_page(self, private_dataset):
        def failing_lookup(self):
            raise RuntimeError("lookup failed")

        plugin = self.page(get_base_object=failing_lookup)

        with pytest.raises(RuntimeError):
            self.open_page(plugin, private_dataset, None)

    def test_a_page_of_a_record_type_without_its_record_is_not_found(
        self, private_dataset
    ):
        from django.http import Http404

        plugin = self.page(get_base_object=lambda self: None)

        with pytest.raises(Http404):
            self.open_page(plugin, private_dataset, None)

    def test_a_page_of_no_record_type_opens_without_a_record(self):
        from django.contrib.auth.models import AnonymousUser
        from django.test import RequestFactory

        request = RequestFactory().get("/")
        request.user = AnonymousUser()

        response = self.page().as_view()(request)

        assert response.status_code == 200

    def test_the_tab_is_hidden_too(self, private_dataset):
        from django.contrib.auth.models import AnonymousUser
        from django.test import RequestFactory

        request = RequestFactory().get("/")
        request.user = AnonymousUser()

        assert can_open(self.page(check=True), request, private_dataset) is False

    def test_the_rule_is_public(self, private_dataset):
        from django.contrib.auth.models import AnonymousUser
        from django.test import RequestFactory

        from fairdm.plugins import record_is_visible

        request = RequestFactory().get("/")
        request.user = AnonymousUser()

        assert record_is_visible(request, private_dataset) is False
