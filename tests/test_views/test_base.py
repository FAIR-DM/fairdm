"""Integration tests for FairDM base view classes in ``fairdm/views/base.py``."""

import django_tables2 as tables
import pytest
from django.contrib.auth.models import AnonymousUser
from django.contrib.messages.storage.fallback import FallbackStorage

from fairdm.core.choices import ProjectStatus
from fairdm.core.models import Project
from fairdm.factories import ProjectFactory
from fairdm.utils.choices import Visibility
from fairdm.views.base import (
    FairDMCreateView,
    FairDMDeleteView,
    FairDMDetailView,
    FairDMListView,
    FairDMTableView,
    FairDMTemplateView,
    FairDMUpdateView,
)


class ConcreteTemplateView(FairDMTemplateView):
    """Minimal TemplateView subclass for testing."""

    template_name = "page_view.html"


class ConcreteListView(FairDMListView):
    """Minimal ListView subclass using the Project model."""

    model = Project
    # Stop django_filters generating a filterset from every Project field, which includes
    # ThumbnailerImageField, an unsupported type.
    filterset_fields = []


class ConcreteDetailView(FairDMDetailView):
    """Minimal DetailView subclass using the Project model."""

    model = Project


class ConcreteCreateView(FairDMCreateView):
    """Minimal CreateView subclass using the Project model."""

    model = Project
    fields = ["name", "status", "visibility"]
    success_url = "/"


class ConcreteUpdateView(FairDMUpdateView):
    """Minimal UpdateView subclass using the Project model."""

    model = Project
    fields = ["name", "status", "visibility"]
    success_url = "/"


class ConcreteDeleteView(FairDMDeleteView):
    """Minimal DeleteView subclass using the Project model."""

    model = Project
    success_url = "/"


class _ProjectTable(tables.Table):
    """Minimal django-tables2 table for testing FairDMTableView."""

    class Meta:
        model = Project
        fields = ["name"]


class ConcreteTableView(FairDMTableView):
    """Minimal TableView subclass using the Project model."""

    model = Project
    table_class = _ProjectTable
    # See ConcreteListView for why this is needed.
    filterset_fields = []


@pytest.mark.django_db
class TestFairDMBaseViews:
    def test_every_base_view_renders_and_carries_the_page_meta(self, rf, user):
        project = ProjectFactory(visibility=Visibility.PUBLIC)
        views = {
            "template": (ConcreteTemplateView, {}, None),
            "list": (ConcreteListView, {}, None),
            "table": (ConcreteTableView, {}, None),
            "detail": (ConcreteDetailView, {"pk": project.pk}, None),
            "create": (ConcreteCreateView, {}, user),
            "update": (ConcreteUpdateView, {"pk": project.pk}, user),
            "delete": (ConcreteDeleteView, {"pk": project.pk}, user),
        }

        failed = []
        for name, (view, kwargs, person) in views.items():
            request = rf.get("/")
            request.user = person or AnonymousUser()
            response = view.as_view()(request, **kwargs)
            if response.status_code != 200:
                failed.append(f"{name}: status {response.status_code}")
            elif "meta" not in response.context_data:
                failed.append(f"{name}: no meta in the context")

        assert not failed, "\n".join(failed)


@pytest.mark.django_db
class TestFairDMFormViewsPost:
    def test_the_create_and_update_views_save_a_valid_post_and_redirect(self, rf, user):
        data = {
            "name": "Posted",
            "status": ProjectStatus.CONCEPT,
            "visibility": Visibility.PUBLIC,
        }

        def post(values):
            request = rf.post("/", values)
            request.user = user
            request.session = {}
            request._messages = FallbackStorage(request)
            return request

        created = ConcreteCreateView.as_view()(post(data))
        project = Project.all_objects.get(name="Posted")
        updated = ConcreteUpdateView.as_view()(
            post({**data, "name": "Renamed"}), pk=project.pk
        )

        assert (created.status_code, updated.status_code) == (302, 302)
        project.refresh_from_db()
        assert project.name == "Renamed"


@pytest.mark.django_db
class TestFairDMListView:
    def test_grid_config_context_key_present(self, rf):
        request = rf.get("/")
        request.user = AnonymousUser()
        response = ConcreteListView.as_view()(request)
        assert "grid_config" in response.context_data

    def test_a_list_at_the_top_of_the_navigation_draws_no_trail(self, rf):
        request = rf.get("/")
        request.user = AnonymousUser()
        view = ConcreteListView()
        view.setup(request)

        assert view.get_breadcrumbs() == []


@pytest.mark.django_db
class TestFairDMTableViewPagination:
    def test_a_subclass_that_declares_no_page_size_pages_at_100(self, rf):
        request = rf.get("/")
        request.user = AnonymousUser()

        response = ConcreteTableView.as_view()(request)

        table = response.context_data["table"]
        assert table.paginator is not None
        assert table.paginator.per_page == 100


@pytest.mark.django_db
class TestListPagesLoadDjangoTomselectOnce:
    """``base.html`` loads django-tomselect's script; a filter must not add it again."""

    SCRIPT = "django_tomselect/js/django-tomselect"

    def test_a_list_page_with_an_autocomplete_filter_loads_it_once(self, client):
        from django.urls import reverse

        response = client.get(reverse("people-list"))

        assert response.content.decode().count(self.SCRIPT) == 1

    def test_a_table_page_with_an_autocomplete_filter_loads_it_once(self, client):
        from django.urls import reverse

        from demo.factories import RockSampleFactory, XRFMeasurementFactory
        from fairdm.factories import DatasetFactory

        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        sample = RockSampleFactory(dataset=dataset)
        XRFMeasurementFactory(dataset=dataset, sample=sample)
        address = reverse("dataset:measurements", kwargs={"uuid": dataset.uuid})

        response = client.get(address)

        assert response.status_code == 200
        assert response.content.decode().count(self.SCRIPT) == 1
