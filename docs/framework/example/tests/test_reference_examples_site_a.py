"""The base views, dashboard, DataCite and JSON-LD reference examples run."""

import copy
import json
import re
from pathlib import Path

import pytest
from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.http import Http404
from django.template.loader import render_to_string
from django.test import override_settings
from mvp.views import PageWidth
from reference import base_views, dashboard_page, datacite, jsonld
from sediments.factories import SedimentSampleFactory

from fairdm.contributors.services.crediting import Crediting
from fairdm.core.project.forms import ProjectCreateForm
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.utils.choices import Visibility
from fairdm.views import (
    FairDMCreateView,
    FairDMDeleteView,
    FairDMDetailView,
    FairDMListView,
    FairDMTableView,
    FairDMTemplateView,
    FairDMUpdateView,
)
from fairdm.views.generic import FairDMHomeView
from fairdm.views.mixins import CreatedByUserMixin

TEMPLATES = Path(dashboard_page.__file__).parent / "templates" / "reference"


def example(name, text):
    """The source of one example of a template file, between its marker lines."""
    found = re.search(
        rf"\{{# example: {name} #\}}\n(.*?)(?=\{{# example:|\Z)", text, re.S
    )
    return found.group(1)


@pytest.fixture
def request_for_writers(rf):
    request = rf.get("/")
    request.user = AnonymousUser()
    return request


@pytest.fixture
def public_dataset():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)


@pytest.fixture
def sample(public_dataset):
    return SedimentSampleFactory(dataset=public_dataset, core_number="C-14")


class TestBaseViews:
    def test_the_defaults_the_page_gives_are_the_ones_the_views_have(self):
        assert FairDMListView.paginate_by == 25
        assert FairDMTableView.paginate_by == 100
        assert FairDMTemplateView.template_name == "mvp/placeholder_view.html"
        assert FairDMTableView.table_fit == "screen"
        assert FairDMTableView.table_filters_as == "drawer"
        assert FairDMDeleteView.show_related_objects is False
        assert FairDMDeleteView.require_confirmation is False
        assert FairDMDeleteView.confirmation_label == "Type the name to confirm"
        assert FairDMDeleteView.related_objects_max_per_group == 25
        assert FairDMDeleteView.related_objects_attrs == {"variant": "info"}

    def test_the_template_view_example_sets_the_page_and_the_metadata(self, rf):
        view = base_views.template_view()
        assert issubclass(view, FairDMTemplateView)
        assert (view.page_title, view.template_name) == (
            "Borrowing a sample",
            "loans/help.html",
        )
        instance = view()
        instance.setup(rf.get("/"))
        assert (
            instance.get_meta_description()
            == "How a researcher asks to borrow a sample."
        )
        assert instance.get_meta_title() == "Borrowing a sample"

    @pytest.mark.django_db
    def test_the_detail_view_example_finds_a_sample_by_its_core_number(
        self, rf, sample
    ):
        view = base_views.detail_view()()
        view.setup(rf.get("/"), core="C-14")
        assert issubclass(type(view), FairDMDetailView)
        assert view.get_object() == sample
        view.kwargs = {"core": "missing"}
        with pytest.raises(Http404):
            view.get_object()

    def test_the_update_view_example_edits_the_purpose_of_a_loan(self):
        view = base_views.update_view()
        assert issubclass(view, FairDMUpdateView)
        assert (view.fields, view.success_url) == (["purpose"], "detail")
        assert view.model.__name__ == "Loan"

    def test_the_delete_view_example_asks_for_the_name_and_returns_to_the_list(self):
        view = base_views.delete_view()
        assert issubclass(view, FairDMDeleteView)
        assert (view.success_url, view.require_confirmation) == ("list", True)

    def test_the_create_view_example_keeps_the_credit_by_listing_the_mixin(self):
        view = base_views.created_by_view()
        names = [cls.__name__ for cls in view.__mro__]
        assert issubclass(view, FairDMCreateView)
        assert names.index("CreatedByUserMixin") < names.index("FairDMCreateView")
        assert issubclass(view, CreatedByUserMixin)
        assert view.form_class is ProjectCreateForm
        assert view.template_name == "projects/create.html"

    def test_the_record_card_list_example_lays_out_one_card_per_row(self):
        view = base_views.record_card_list_view()
        names = [cls.__name__ for cls in view.__mro__]
        assert names.index("RecordCardListMixin") < names.index("FairDMListView")
        assert view.list_item_template == "projects/project_card.html"
        assert view.grid == {"cols": 1, "gap": 4}
        assert view.page_width == PageWidth.MEDIUM
        assert view.page_class == "record-list"


class TestDashboardPage:
    def test_the_home_view_example_overrides_both_attributes(self):
        view = dashboard_page.home_view()
        assert issubclass(view, FairDMHomeView)
        assert (view.dashboard_template_name, view.dashboard_work_limit) == (
            "portal/dashboard.html",
            10,
        )
        assert FairDMHomeView.dashboard_work_limit == 5

    @pytest.mark.django_db
    def test_the_block_example_fills_the_work_place_and_keeps_the_panels(
        self, client, tmp_path, monkeypatch
    ):
        source = (TEMPLATES / "dashboard_page.html").read_text()
        page = tmp_path / "portal" / "dashboard.html"
        page.parent.mkdir()
        page.write_text(example("fill-block", source))
        templates = copy.deepcopy(settings.TEMPLATES)
        templates[0]["DIRS"] = [tmp_path, *templates[0]["DIRS"]]
        monkeypatch.setattr(
            FairDMHomeView, "dashboard_template_name", "portal/dashboard.html"
        )
        client.force_login(PersonFactory())
        with override_settings(TEMPLATES=templates):
            html = client.get("/").content.decode()
        assert "No loans are waiting for you." in html
        assert 'data-card="datasets"' in html
        assert 'data-card="projects"' in html

    @pytest.mark.django_db
    def test_the_component_example_draws_the_two_work_panels(self, rf, tmp_path):
        source = (TEMPLATES / "dashboard_page.html").read_text()
        (tmp_path / "work_component.html").write_text(example("work-component", source))
        templates = copy.deepcopy(settings.TEMPLATES)
        templates[0]["DIRS"] = [tmp_path, *templates[0]["DIRS"]]
        request = rf.get("/")
        request.user = PersonFactory()
        view = FairDMHomeView()
        view.request = request
        dash = view.get_dashboard_context({})["dash"]
        with override_settings(TEMPLATES=templates):
            html = render_to_string("work_component.html", {"dash": dash}, request)
        assert 'data-card="datasets"' in html
        assert 'data-card="projects"' in html


class TestDataCitePage:
    @pytest.mark.django_db
    def test_the_writer_example_gives_the_publisher_and_the_xml(
        self, public_dataset, request_for_writers
    ):
        publisher, xml = datacite.describe(public_dataset, request_for_writers)
        assert publisher
        assert xml.lstrip().startswith("<")
        assert "https://schema.datacite.org/meta/kernel-4.7/metadata.xsd" in xml
        assert f">{publisher}</publisher>" in xml

    @pytest.mark.django_db
    def test_the_function_example_writes_json_and_xml_of_one_dataset(
        self, public_dataset, request_for_writers
    ):
        text, xml = datacite.write_both(public_dataset, request_for_writers)
        data = json.loads(text)
        assert data["types"]["resourceTypeGeneral"] == "Dataset"
        assert data["schemaVersion"] == "http://datacite.org/schema/kernel-4"
        assert data["formats"] == ["csv"]
        assert xml.lstrip().startswith("<")


class TestJsonLdPage:
    @pytest.mark.django_db
    def test_the_write_example_gives_the_sample_as_a_thing(
        self, sample, request_for_writers
    ):
        data = json.loads(jsonld.write_text(sample, request_for_writers))
        assert data["@type"] == "Thing"
        assert data["additionalType"] == "Sediment sample"
        assert data["@context"] == "https://schema.org/"
        assert data["isPartOf"]["@type"] == "Dataset"
        assert "email" not in json.dumps(data)

    @pytest.mark.django_db
    def test_the_function_example_describes_a_project_a_person_and_a_page(
        self, sample, request_for_writers
    ):
        project = sample.dataset.project
        person = PersonFactory()
        Crediting(project).add(person)
        results = jsonld.kind_functions(project, person, sample, request_for_writers)
        project_data, person_data, people, address, overview = results
        assert project_data["@type"] == "ResearchProject"
        assert person_data["@type"] == "Person"
        assert "email" not in person_data
        assert [entry["@type"] for entry in people] == ["Person"]
        assert address == str(address).strip()
        assert address.startswith("http://testserver/")
        assert overview.get_context_data()

    @pytest.mark.django_db
    def test_the_class_example_describes_a_sample_as_a_thing(
        self, sample, request_for_writers
    ):
        assert jsonld.describe_sample(sample, request_for_writers) == "Thing"

    @pytest.mark.django_db
    def test_the_subclass_example_changes_what_describe_gives(
        self, sample, request_for_writers
    ):
        from fairdm.contrib.formats.writers import overview_of

        overview = overview_of(sample, request_for_writers)
        writer = jsonld.subclassed_description()(overview, overview.get_context_data())
        assert writer.describe()["keywords"] == ["sediment core"]
        assert writer.describe()["@type"] == "Thing"
