"""The reference pages for plugins, overview pages, base views, editing pages, permalinks,
recent activity and the registry quote what the code does."""

import re
from datetime import date, datetime
from pathlib import Path

import pytest
from django.contrib import admin
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import ImproperlyConfigured
from django.template import Context, Template
from django.urls import reverse as django_reverse
from loans.models import Loan
from loans.plugins import Loans
from sediments.factories import SedimentSampleFactory
from sediments.models import SedimentSample

import fairdm
from fairdm.contrib.activity import lines, receivers
from fairdm.contrib.activity.plugins import ActivityList
from fairdm.contrib.collections.plugins import Measurements, SampleMeasurements, Samples
from fairdm.contrib.contributors.models import Contributor
from fairdm.contrib.contributors.plugins.organisation import OrganizationMembers
from fairdm.contrib.plugins.base import Plugin, finish_trail, record_kind
from fairdm.contrib.plugins.checks import PluginRegistrationError
from fairdm.contrib.plugins.registration import PluginRegistry
from fairdm.core.dataset.models import Dataset
from fairdm.core.editing import EDITING_PAGES, DeleteRecord, RecordEditingPage
from fairdm.core.measurement.models import Measurement
from fairdm.core.plugins import (
    CitationFile,
    OverviewPlugin,
    RecordOverviewPlugin,
    SamplePoints,
    TypedOverviewPlugin,
)
from fairdm.core.project.models import Project
from fairdm.core.sample.models import Sample
from fairdm.factories import DatasetFactory, ProjectFactory
from fairdm.plugins import holds_level, is_instance_of, reverse, slugify
from fairdm.plugins import registry as plugin_registry
from fairdm.registry import FairDMRegistry, registry
from fairdm.registry.exceptions import (
    ConfigurationError,
    DuplicateRegistrationError,
    NotRegisteredError,
    RegistryError,
)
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
from fairdm.views.permalink import (
    OVERVIEW_URL_NAMES,
    PORTAL_ID_PATTERN,
    PermalinkView,
    get_permalink,
)

REPO = Path(__file__).resolve().parents[4]


@pytest.fixture
def sample(db):
    """A sediment sample in a published dataset, which everyone may see."""
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


def named(**attrs):
    """A plugin class called ``Notes`` with the attributes given."""
    return type("Notes", (Plugin,), attrs)


def refused(fresh, model, plugin_class):
    """The message a registration is refused with."""
    with pytest.raises(PluginRegistrationError) as error:
        fresh.register(model)(plugin_class)
    return str(error.value)


# Plugins ----------------------------------------------------------------------------------


def test_the_five_record_types_are_mounted_at_the_prefixes_the_page_gives():
    prefixes = {
        "project": "/projects/",
        "dataset": "/datasets/",
        "sample": "/samples/",
        "measurement": "/measurements/",
        "contributor": "/contributor/",
    }
    for namespace, prefix in prefixes.items():
        address = django_reverse(f"{namespace}:overview", kwargs={"uuid": "x"})
        assert address == f"{prefix}x/"
    for model in (Project, Dataset, Sample, Measurement, Contributor):
        assert plugin_registry.route_for(model) == "<str:uuid>"


def test_the_decorator_defaults_are_the_ones_the_page_gives():
    fresh = PluginRegistry()
    notes = named()
    fresh.register(Sample)(notes)
    ((_, options),) = fresh.get_plugins_for_model(Sample)
    tab = fresh.configure_tab(notes, Sample, **options)

    assert options == {}
    assert tab.extra_context == {"label": "Notes", "icon": "circle"}
    assert tab.plugin_order == 0


def test_the_loans_tab_is_registered_with_the_keywords_the_page_shows():
    ((_, options),) = (
        entry
        for entry in plugin_registry.get_plugins_for_model(Sample)
        if entry[0] is Loans
    )

    assert options["order"] == 500
    assert options["label"] == "Loans"


def test_the_plugin_attributes_have_the_defaults_the_page_gives():
    assert (Plugin.name, Plugin.url_path, Plugin.permission, Plugin.check) == (
        None,
        "",
        None,
        True,
    )
    assert (Plugin.extra_views, Plugin.page_title) == ([], "")
    assert (Plugin.slug_field, Plugin.slug_url_kwarg) == ("uuid", "uuid")
    assert (Plugin.registered_model, Plugin.plugin_class) == (None, None)


def test_names_segments_and_url_names_follow_the_class(sample):
    class UrlTestPlugin(Plugin):
        url_path = None

    assert slugify("URLTestPlugin") == "url-test-plugin"
    assert UrlTestPlugin.get_name() == "url-test-plugin"
    assert UrlTestPlugin.get_url_path() is None
    assert Loans.get_name() == "loans"
    assert reverse(sample, "loans") == f"/samples/{sample.uuid}/loans/"
    assert reverse(sample, "loans-loan-request") == (
        f"/samples/{sample.uuid}/loans/request/"
    )
    assert reverse(sample, "loans-loan-decision", pk=3) == (
        f"/samples/{sample.uuid}/loans/3/decide/"
    )


def test_the_default_addressing_and_a_declared_one():
    fresh = PluginRegistry()

    assert fresh.get_addressing(Sample) == ("<str:uuid>", {"uuid": "uuid"})

    fresh.declare_addressing(Sample, route="<str:code>", lookup={"code": "code"})

    assert fresh.route_for(Sample) == "<str:code>"
    assert fresh.lookup_for(Sample) == {"code": "code"}
    with pytest.raises(ValueError):
        fresh.declare_addressing(Sample, route="<str:code>", lookup={"x": "x"})


def test_a_registration_with_no_model_or_a_wrong_value_is_refused():
    fresh = PluginRegistry()

    with pytest.raises(PluginRegistrationError) as nothing:
        fresh.register()(named())

    assert str(nothing.value) == (
        "Notes registered against 'nothing': no model was given to register against"
    )
    assert refused(fresh, "sample", named()) == (
        "Notes registered against 'sample': expected a Django model, got str"
    )


def test_a_classmethod_check_is_refused():
    fresh = PluginRegistry()

    message = refused(fresh, Sample, named(check=classmethod(lambda cls, r, o: True)))

    assert message.startswith(
        "Notes registered against Sample: check is a classmethod, which cannot be called."
    )


def test_a_url_path_django_rejects_is_refused():
    message = refused(PluginRegistry(), Sample, named(url_path="<bad:x>"))

    assert message.startswith(
        "Notes registered against Sample: url_path '<bad:x>' is not a valid route ("
    )


def test_the_extra_views_refusals_read_as_the_page_gives():
    fresh = PluginRegistry()
    page = type("Page", (Plugin,), {"url_path": "page"})
    twin = type("Twin", (Plugin,), {"url_path": "page"})
    bare = type("Bare", (Plugin,), {"url_path": None})
    nested = type("Nested", (Plugin,), {"url_path": "nested", "extra_views": [page]})

    assert refused(fresh, Sample, named(extra_views=["x"])) == (
        "Notes registered against Sample: extra_views contains 'x', "
        "which is not a Plugin subclass"
    )
    assert refused(fresh, Sample, named(extra_views=[nested])) == (
        "Notes registered against Sample: extra_views contains Nested, which "
        "declares extra_views of its own; nesting is not supported"
    )
    assert refused(fresh, Sample, named(extra_views=[bare])) == (
        "Notes registered against Sample: Bare has no url_path, so it would "
        "collide with the plugin's own address"
    )
    assert refused(fresh, Sample, named(extra_views=[page, twin])) == (
        "Notes registered against Sample: Twin and Page both claim the segment 'page'"
    )
    itself = named()
    itself.extra_views = [itself]
    assert refused(fresh, Sample, itself) == (
        "Notes registered against Sample: extra_views contains the plugin itself"
    )


def test_the_same_name_the_same_segment_and_a_shared_url_name_are_refused():
    fresh = PluginRegistry()
    notes = named()
    fresh.register(Sample)(notes)

    assert refused(fresh, Sample, notes) == (
        "Notes registered against Sample: test_reference_pages.Notes already uses the "
        "name 'notes'"
    )

    other = type("Other", (Plugin,), {"url_path": "notes"})
    assert refused(fresh, Sample, other) == (
        "Other registered against Sample: Notes already serves the segment 'notes'"
    )

    child = type("Child", (Plugin,), {"name": "b", "url_path": "b"})
    parent = type("Parent", (Plugin,), {"name": "a", "extra_views": [child]})
    fresh.register(Sample)(parent)
    joined = type("Joined", (Plugin,), {"name": "a-b", "url_path": "joined"})
    assert refused(fresh, Sample, joined) == (
        "Joined registered against Sample: would generate the address name 'a-b', "
        "which Parent already generates"
    )


@pytest.mark.django_db
def test_the_helpers_read_as_the_page_gives(rf, sample):
    request = rf.get("/")
    request.user = AnonymousUser()

    assert is_instance_of(SedimentSample)(None, sample) is True
    assert is_instance_of(SedimentSample)(None, None) is True
    assert is_instance_of(Loan)(None, sample) is False
    assert holds_level(request, "view", sample) is False
    assert holds_level(request, "view", None) is False
    with pytest.raises(ValueError):
        holds_level(request, "own", sample)


def test_the_trail_helpers_do_what_the_page_says():
    trail = [{"text": "Samples", "href": "/samples/"}, {"text": "C-14", "href": "/x/"}]

    finished = finish_trail(trail, "sample")

    assert finished[0]["icon"] == "sample"
    assert "href" not in finished[-1]
    assert "href" in trail[-1]
    assert record_kind(SedimentSample) == "sample"
    assert record_kind(Loan) == ""
    assert record_kind(None) == ""


def test_the_tabs_fairdm_registers_have_the_orders_the_page_gives():
    def order(model, plugin_class):
        return next(
            options.get("order", 0)
            for cls, options in plugin_registry.get_plugins_for_model(model)
            if cls is plugin_class
        )

    assert order(Sample, Loans) == 500
    assert order(Dataset, Samples) == order(Project, Samples) == 300
    assert order(Contributor, Samples) == 300
    assert order(Dataset, Measurements) == order(Contributor, Measurements) == 400
    assert order(Sample, SampleMeasurements) == 400
    assert order(Contributor, OrganizationMembers) == 50
    assert (OrganizationMembers.url_path, Samples.url_path) == ("members", "samples")
    assert django_reverse("sample:measurements", kwargs={"uuid": "x"}) == (
        "/samples/x/measurements/"
    )
    members = django_reverse("contributor:organization-members", kwargs={"uuid": "x"})
    assert members == "/contributor/x/members/"


def test_the_other_tabs_have_the_orders_the_page_gives():
    def tabs(model):
        return {
            cls.get_name(): options.get("order", 0)
            for cls, options in plugin_registry.get_plugins_for_model(model)
            if options.get("menu", True)
        }

    for model in (Project, Dataset, Sample, Measurement):
        assert tabs(model)["contribution-list"] == 150
        assert tabs(model)["overview"] == 0
    assert tabs(Project)["dataset-list"] == 100
    assert tabs(Contributor)["contributor-projects"] == 100
    assert tabs(Contributor)["contributor-datasets"] == 200


def test_the_samples_tab_defaults():
    assert Samples.paginate_by == Measurements.paginate_by == 50
    assert (Samples.base_model, Measurements.base_model) == (Sample, Measurement)
    assert Samples.record_state == "listed"
    assert Samples.template_name == "record_lists/records.html"
    assert SampleMeasurements.template_name == "record_lists/sample_measurements.html"


def test_the_measurement_address_that_moved_is_redirected(client, db):
    response = client.get("/measurement/abc/?x=1")

    assert response.status_code == 301
    assert response["Location"] == "/measurements/abc/?x=1"


# Overview plugins -------------------------------------------------------------------------


def test_the_overview_attributes_have_the_defaults_the_page_gives():
    from fairdm.contrib.contributors.plugins.overview import Overview as PersonOverview
    from fairdm.core.dataset.plugins import Overview as DatasetOverview
    from fairdm.core.measurement.plugins import Overview as MeasurementOverview
    from fairdm.core.project.plugins import Overview as ProjectOverview
    from fairdm.core.sample.plugins import Overview as SampleOverview

    assert RecordOverviewPlugin.people_named == 6
    assert RecordOverviewPlugin.people_faces == 10
    assert RecordOverviewPlugin.map_counts_datasets is False
    assert ProjectOverview.map_counts_datasets is True
    types = [
        t.rsplit("/", 1)[1] for t in RecordOverviewPlugin.resolvable_identifier_types
    ]
    assert types == ["doi", "igsn"]
    assert TypedOverviewPlugin.base_model is None
    assert TypedOverviewPlugin.fallback_template is None
    assert ProjectOverview.dataset_preview == 5
    assert len(ProjectOverview.lead_roles) == 2
    assert "uuid" in DatasetOverview.bookkeeping_fields
    assert SampleOverview.measurements_shown == 30
    assert SampleOverview.fallback_template == "sample/sample_overview.html"
    assert MeasurementOverview.siblings_shown == 12
    assert (
        MeasurementOverview.fallback_template == "measurement/measurement_overview.html"
    )
    assert PersonOverview.collaborators_shown == 18
    assert PersonOverview.records_shown == 5
    assert PersonOverview.member_slots == 10
    assert (OverviewPlugin.page_lead, OverviewPlugin.page_icon) == (
        "Overview",
        "overview",
    )
    assert ProjectOverview.template_name == "project/project_detail.html"
    assert DatasetOverview.template_name == "dataset/dataset_detail.html"


def test_the_overview_pages_and_their_extra_views_are_as_the_page_lists():
    from fairdm.contrib.contributors.plugins.update import Update
    from fairdm.core.dataset.plugins import Overview as DatasetOverview
    from fairdm.core.project.plugins import Overview as ProjectOverview
    from fairdm.core.sample.plugins import Overview as SampleOverview
    from fairdm.core.sample.plugins import OverviewRedirect

    for overview in (ProjectOverview, DatasetOverview, SampleOverview):
        assert overview.url_path is None
    assert RecordOverviewPlugin.extra_views == [CitationFile]
    assert SampleOverview.extra_views == [OverviewRedirect, CitationFile]
    assert ProjectOverview.get_extra_views() == [CitationFile, SamplePoints]
    assert DatasetOverview.get_extra_views() == [CitationFile, SamplePoints]
    assert (
        django_reverse(
            "sample:overview-citation", kwargs={"uuid": "x", "format": "ris"}
        )
        == "/samples/x/cite/ris/"
    )
    assert django_reverse("project:overview-sample-points", kwargs={"uuid": "x"}) == (
        "/projects/x/sample-points/"
    )
    assert django_reverse("sample:overview-redirect", kwargs={"uuid": "x"}) == (
        "/samples/x/overview/"
    )
    assert django_reverse("contributor:overview-update", kwargs={"uuid": "x"}) == (
        "/contributor/x/update/"
    )
    assert Update.url_path == "update"
    assert OverviewRedirect.permanent is True


@pytest.mark.django_db
def test_the_citation_files_are_the_formats_the_page_lists(client, sample):
    expected = {
        "text": ("text/x-bibliography; charset=utf-8", "txt"),
        "bibtex": ("application/x-bibtex; charset=utf-8", "bib"),
        "ris": ("application/x-research-info-systems; charset=utf-8", "ris"),
    }
    for key, (content_type, extension) in expected.items():
        address = django_reverse(
            "sample:overview-citation", kwargs={"uuid": sample.uuid, "format": key}
        )
        response = client.get(address)

        assert response.status_code == 200
        assert response["Content-Type"] == content_type
        assert response["Content-Disposition"].startswith("attachment")
        assert response["Content-Disposition"].rstrip('"').endswith(f".{extension}")
    unknown = django_reverse(
        "sample:overview-citation", kwargs={"uuid": sample.uuid, "format": "x"}
    )
    assert client.get(unknown).status_code == 404


@pytest.mark.django_db
def test_the_type_overview_names_the_templates_the_page_gives(sample):
    from fairdm.core.sample.plugins import Overview

    view = Overview()
    view.base_object = sample

    assert view.get_template_names() == [
        "sediments/sedimentsample_overview.html",
        "sample/sample_overview.html",
    ]


def test_the_helper_functions_do_what_the_page_says():
    from fairdm.contrib.contributors import profiles
    from fairdm.core import citation, overview

    assert citation.publication_types("no-such-type") == ("misc", "GEN")
    assert citation.file_stem("", "s123") == "s123"
    assert len(citation.file_stem("a" * 80, "k")) == 60
    assert overview.sentence_case("core C-14") == "Core C-14"
    assert overview.safe_reverse("no-such-url-name") is None
    assert profiles.link_host("https://www.example.org/a") == "example.org"
    assert profiles.checklist([{"done": True}, {"done": False}])["total"] == 2
    assert profiles.ranked_shares({"a": 4, "b": 2})[0]["percent"] == 100
    assert list(citation.CitedName.__dataclass_fields__) == [
        "family",
        "given",
        "suffix",
        "literal",
    ]
    assert list(citation.Citation.__dataclass_fields__) == [
        "key",
        "authors",
        "year",
        "title",
        "publisher",
        "doi",
        "url",
        "bibtex_type",
        "ris_type",
    ]


def test_the_visibility_methods_are_on_both_record_querysets():
    from fairdm.core.measurement.models import MeasurementQuerySet
    from fairdm.core.sample.models import SampleQuerySet

    for queryset in (SampleQuerySet, MeasurementQuerySet):
        for method in (
            "published",
            "outside_private_projects",
            "visible_to",
            "with_level",
        ):
            assert hasattr(queryset, method)


# Overview page blocks ---------------------------------------------------------------------


def test_every_block_the_page_lists_is_in_the_shared_template():
    page = (REPO / "fairdm/templates/overview/page.html").read_text()
    blocks = set(re.findall(r"{% block ([\w.]+)", page))
    text = (REPO / "docs/framework/reference/overview-page-blocks.md").read_text()
    listed = set(re.findall(r"^\| `(overview\.\w+)` \|", text, flags=re.M))

    assert listed & blocks == {name for name in blocks if name.startswith("overview.")}
    assert {"page.title", "page.content", "head", "extra_js"} <= blocks


def test_the_blocks_each_record_template_adds_exist():
    root = "fairdm/core"
    templates = {
        "project": f"{root}/project/templates/project/project_detail.html",
        "dataset": f"{root}/dataset/templates/dataset/dataset_detail.html",
        "sample": f"{root}/sample/templates/sample/sample_overview.html",
        "measurement": f"{root}/measurement/templates/measurement/measurement_overview.html",
        "person": "fairdm/contrib/contributors/templates/contributors/overview/person.html",
        "organization": "fairdm/contrib/contributors/templates/contributors/overview/organization.html",
    }
    adds = {
        "project": "about datasets charts map activity",
        "dataset": "about lifecycle data charts map activity publications",
        "sample": "properties notes history measurements location samples",
        "measurement": "properties procedure notes sample siblings location result",
        "person": "about records roles future identifiers links affiliations activity",
        "organization": "about members records future identifiers links location hierarchy activity",
    }
    for kind, names in adds.items():
        found = set(
            re.findall(r"{% block ([\w.]+)", (REPO / templates[kind]).read_text())
        )
        wanted = {f"overview.{name}" for name in names.split()}
        assert wanted <= found, (kind, wanted - found)


# Base views -------------------------------------------------------------------------------


def test_the_page_defaults_table_matches_the_views():
    from mvp.views import PageWidth

    for view in (FairDMTemplateView, FairDMListView, FairDMDetailView):
        assert view.page_width == PageWidth.WIDE
    assert FairDMTableView.page_width == "full"
    assert FairDMTableView.page_class == "mvp-table-page"
    assert FairDMDetailView.page_class == "mvp-detail-page"
    for view in (FairDMCreateView, FairDMUpdateView, FairDMDeleteView):
        assert view.page_width == PageWidth.NARROW
    assert str(FairDMCreateView.page_title) == "Create %(verbose_name)s"
    assert str(FairDMUpdateView.page_title) == "Update %(verbose_name)s"
    assert str(FairDMDeleteView.page_title) == "Delete %(verbose_name)s"
    assert FairDMCreateView.page_class == "mvp-form-page mvp-create-page"
    assert FairDMUpdateView.page_class == "mvp-form-page mvp-update-page"
    assert FairDMDeleteView.page_class == "mvp-delete-page"
    assert FairDMTemplateView.page_info == {}
    assert FairDMTemplateView.page_info_actions == []
    assert FairDMTemplateView.template_name == "page_view.html"


def test_the_list_and_table_attributes_have_the_defaults_the_page_gives():
    assert FairDMListView.grid == {"cols": 1, "gap": 2}
    assert FairDMListView.list_item_template is None
    assert FairDMListView.filterset_class is None
    assert FairDMListView.filter_layout is None
    assert FairDMListView.toolbar_filters == FairDMTableView.toolbar_filters == []
    assert FairDMListView.empty_state_message.startswith(
        "You haven't added any records"
    )
    assert FairDMTableView.table_fit == "screen"
    assert FairDMTableView.table_filters_as == "drawer"
    assert FairDMTableView.table_class is None
    assert FairDMTableView.template_name is None


def test_the_delete_view_attributes_have_the_defaults_the_page_gives():
    assert FairDMDeleteView.show_related_objects is False
    assert FairDMDeleteView.require_confirmation is False
    assert FairDMDeleteView.confirmation_label == "Type the name to confirm"
    assert FairDMDeleteView.related_objects_max_per_group == 25
    assert FairDMDeleteView.related_objects_attrs == {"variant": "info"}
    assert FairDMDeleteView.success_url is None


@pytest.mark.parametrize(
    "name",
    [
        "search_fields",
        "max_search_words",
        "get_search_fields",
        "order_by",
        "get_order_by_choices",
    ],
)
def test_a_list_view_refuses_each_removed_setting(name):
    value = (lambda self: []) if name.startswith("get_") else ["x"]

    with pytest.raises(ImproperlyConfigured):
        type("Notes", (FairDMListView,), {"model": Loan, name: value})


def test_the_template_candidates_the_page_gives(rf):
    expected = {
        FairDMDetailView: ["sediments/sedimentsample_detail.html", "detail_view.html"],
        FairDMCreateView: ["sediments/sedimentsample_form.html", "form_view.html"],
        FairDMUpdateView: ["sediments/sedimentsample_form.html", "form_view.html"],
        FairDMDeleteView: [
            "sediments/sedimentsample_confirm_delete.html",
            "delete_view.html",
        ],
    }
    for cls, names in expected.items():
        view = cls()
        view.model = SedimentSample
        view.object = None
        view.request = rf.get("/")
        assert view.get_template_names() == names


def test_the_related_object_mixin_defaults():
    from fairdm.views.mixins import RelatedObjectMixin

    assert RelatedObjectMixin.base_model is None
    assert RelatedObjectMixin.base_object_url_kwarg == "uuid"


# Record editing pages ---------------------------------------------------------------------


def test_the_editing_pages_table_matches_the_classes():
    from fairdm.core.editing import (
        EditDescriptions,
        EditDetails,
        EditIdentifiers,
        EditKeyDates,
        EditKeywords,
    )

    assert [
        (page, page.get_name(), page.part, page.access) for page in EDITING_PAGES
    ] == [
        (EditDetails, "edit", "details", "change"),
        (EditDescriptions, "descriptions", "descriptions", "change"),
        (EditKeywords, "keywords", "keywords", "change"),
        (EditKeyDates, "key-dates", "dates", "change"),
        (EditIdentifiers, "identifiers", "identifiers", "change"),
        (DeleteRecord, "delete", "delete", "delete"),
    ]
    assert (RecordEditingPage.access, RecordEditingPage.part) == ("change", "")
    assert RecordEditingPage.OPEN == "open"
    assert RecordEditingPage.MISSING == "missing"
    assert RecordEditingPage.REFUSED == "refused"


def test_each_page_is_registered_on_the_four_records_without_a_tab():
    for model in (Project, Dataset, Sample, Measurement):
        registered = dict(plugin_registry.get_plugins_for_model(model))
        for page in EDITING_PAGES:
            assert registered[page]["menu"] is False


@pytest.mark.django_db
def test_the_permission_of_a_page_follows_its_access(sample):
    from fairdm.core.editing import EditDetails

    assert EditDetails.permission_for(sample) == "sample.change_sample"
    assert DeleteRecord.permission_for(sample) == "sample.delete_sample"
    assert RecordEditingPage.PERMISSIONS["change"][Project] == "project.change_project"
    assert RecordEditingPage.PERMISSIONS["delete"][Measurement] == (
        "measurement.delete_measurement"
    )


@pytest.mark.django_db
def test_a_visitor_has_no_edit_links_and_a_page_leads_back_to_the_record(rf, sample):
    from fairdm.core.editing import EditDetails, edit_links

    request = rf.get("/")
    request.user = AnonymousUser()
    page = EditDetails()
    page.base_object = sample

    assert edit_links(request, sample) == {}
    assert page.get_success_message({}) == f"Saved {sample}."
    assert page.get_success_url() == sample.get_absolute_url()


def test_the_row_sets_and_the_ordering_rule():
    from fairdm.core import related_records as rr
    from fairdm.core.project.models import ProjectDate

    assert rr.RelatedRecordInline.fields == ("type", "value")
    assert rr.RelatedRecordInline.extra == 0
    for name in [
        "ProjectDatesInline",
        "ProjectIdentifierInline",
        "DatasetDatesInline",
        "DatasetIdentifierInline",
        "SampleDateInline",
        "SampleIdentifierInline",
        "MeasurementDateInline",
        "MeasurementIdentifierInline",
    ]:
        assert issubclass(getattr(rr, name), rr.RelatedRecordInline)
    assert issubclass(rr.ProjectDatesInline, rr.ProjectDateInline)
    assert issubclass(rr.DatasetDatesInline, rr.DatasetDateInline)
    message = str(ProjectDate.END_BEFORE_START_MESSAGE)
    assert "%(end)s" in message
    assert "%(start)s" in message


def test_the_delete_page_asks_for_confirmation():
    assert DeleteRecord.require_confirmation is True
    assert DeleteRecord.show_related_objects is True
    assert DeleteRecord.template_name == "editing/delete_record.html"


# Permalinks -------------------------------------------------------------------------------


@pytest.mark.django_db
def test_a_permalink_is_the_portal_id_at_the_root_and_redirects_with_a_302(
    client, sample
):
    link = get_permalink(sample)

    assert link == f"/{sample.uuid}/"
    assert django_reverse("permalink", kwargs={"portal_id": sample.uuid}) == link
    assert re.fullmatch(PORTAL_ID_PATTERN, sample.uuid)
    assert PermalinkView.permanent is False
    assert PermalinkView.query_string is True
    response = client.get(f"{link}?tab=x")
    assert response.status_code == 302
    assert response["Location"] == f"/samples/{sample.uuid}/?tab=x"


def test_the_letters_name_the_overviews():
    assert OVERVIEW_URL_NAMES == {
        "p": "project:overview",
        "d": "dataset:overview",
        "s": "sample:overview",
        "m": "measurement:overview",
        "c": "contributor:overview",
    }


@pytest.mark.django_db
def test_an_absolute_permalink_and_the_tag_use_the_requests_host(rf, sample):
    request = rf.get("/", HTTP_HOST="portal.example.org")

    assert get_permalink(sample, request) == f"http://portal.example.org/{sample.uuid}/"
    rendered = Template(
        "{% load fairdm %}{% permalink record as link %}{{ link }}"
    ).render(Context({"record": sample, "request": request}))
    assert rendered == f"http://portal.example.org/{sample.uuid}/"


def test_the_permalink_route_comes_last():
    from fairdm.conf import urls

    assert urls.urlpatterns[-1].name == "permalink"


# Recent activity --------------------------------------------------------------------------


def test_the_activity_constants_are_the_ones_the_page_gives():
    assert receivers.EDITED == "edited"
    assert receivers.PUBLISHED == "published"
    assert receivers.JOINED == "joined"
    assert {"modified", "visibility", "published"} == receivers.UNREPORTED_FIELDS
    assert lines.PANEL_LINES == 8
    assert ActivityList.paginate_by == 25
    assert ActivityList.template_name == "activity/activity_list.html"
    assert django_reverse("project:activity", kwargs={"uuid": "x"}) == (
        "/projects/x/activity/"
    )
    assert django_reverse("dataset:activity", kwargs={"uuid": "x"}) == (
        "/datasets/x/activity/"
    )
    assert set(lines.Line.__dataclass_fields__) == {
        "timestamp",
        "day",
        "kind",
        "html",
        "count",
    }
    assert set(lines.Row.__dataclass_fields__) == {
        "timestamp",
        "day",
        "source",
        "model",
        "record_id",
        "count",
        "contributor_id",
    }
    assert set(lines.Day.__dataclass_fields__) == {"day", "lines"}


@pytest.mark.django_db
def test_the_panel_has_days_and_no_more_link_for_a_quiet_dataset(rf):
    dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    request = rf.get("/")
    request.user = AnonymousUser()

    panel = lines.recent_activity(dataset, request)

    assert set(panel) == {"days", "more_url"}
    assert panel["more_url"] == ""


def test_group_days_groups_contiguous_lines():
    first = lines.Line(datetime(2026, 1, 2), date(2026, 1, 2), "dataset", "a")
    second = lines.Line(datetime(2026, 1, 2), date(2026, 1, 2), "dataset", "b")
    third = lines.Line(datetime(2026, 1, 1), date(2026, 1, 1), "dataset", "c")

    days = lines.group_days([first, second, third])

    assert [(d.day, len(d.lines)) for d in days] == [
        (date(2026, 1, 2), 2),
        (date(2026, 1, 1), 1),
    ]


# The registry -----------------------------------------------------------------------------


def test_the_registry_reads_as_the_page_gives():
    config = registry.get_for_model("sediments.sedimentsample")

    assert config.model is SedimentSample
    assert registry.is_registered("sediments.sedimentsample")
    assert not registry.is_registered("nodot")
    assert not registry.is_registered("sediments.nothing")
    assert fairdm.registry is registry
    with pytest.raises(ValueError):
        registry.get_for_model("nodot")
    with pytest.raises(LookupError):
        registry.get_for_model("sediments.nothing")
    with pytest.raises(NotRegisteredError) as missing:
        registry.get_for_model(Loan)
    assert isinstance(missing.value, KeyError)
    assert isinstance(missing.value, RegistryError)
    assert config in registry.get_all_configs()


def test_a_model_that_is_not_a_concrete_type_is_refused():
    fresh = FairDMRegistry()

    for model in (Sample, Measurement, Loan):
        with pytest.raises(ConfigurationError):
            fresh.register(model)
    with pytest.raises(ValueError):
        fairdm.register(type("NoModel", (), {}))


def test_registering_twice_is_refused_and_the_admin_is_left_alone():
    fresh = FairDMRegistry()
    fresh.register(SedimentSample)

    with pytest.raises(DuplicateRegistrationError) as twice:
        fresh.register(SedimentSample)

    assert twice.value.model is SedimentSample
    assert twice.value.original_location
    assert twice.value.new_location
    assert SedimentSample in admin.site._registry
    assert fresh.samples == [SedimentSample]
    assert fresh.measurements == []
    assert fresh.models == [SedimentSample]
    assert fresh.get_config(SedimentSample) is fresh.get_for_model(SedimentSample)


def test_the_exception_classes_have_the_bases_the_page_gives():
    assert issubclass(ConfigurationError, RegistryError)
    assert issubclass(DuplicateRegistrationError, RegistryError)
    assert issubclass(NotRegisteredError, (RegistryError, KeyError))
    refusal = ConfigurationError("bad", model=SedimentSample)
    assert refusal.args[0] == "SedimentSample: bad"
    assert refusal.model is SedimentSample


@pytest.mark.django_db
def test_the_registry_tag_returns_nothing_for_an_unregistered_model(sample):
    template = Template(
        "{% load fairdm %}{% get_registry_info obj as info %}"
        "{% if info %}registered{% else %}none{% endif %}"
    )

    assert template.render(Context({"obj": Loan})) == "none"
    assert template.render(Context({"obj": sample})) == "registered"
