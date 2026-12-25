"""The views guide does what it says."""

import pytest
from crispy_forms.layout import Layout
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import ImproperlyConfigured
from django.http import Http404
from django_filters.views import FilterView
from loans.all_loans import AllLoans
from loans.filters import LoanFilter
from loans.models import Loan
from loans.views import SampleLoans
from mvp_forms.layout import ToolbarDropdown
from sediments.factories import SedimentSampleFactory
from sediments.forms import SedimentSampleForm
from sediments.models import SedimentSample

from fairdm import plugins
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.contrib.plugins.checks import PluginRegistrationError
from fairdm.core.dataset.views import DatasetCreateView
from fairdm.core.editing import (
    EDITING_PAGES,
    DeleteRecord,
    EditDetails,
    edit_links,
)
from fairdm.core.project.views import ProjectCreateView
from fairdm.core.sample.models import Sample
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.plugins import Plugin, reverse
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
from fairdm.views.mixins import CreatedByUserMixin


@pytest.fixture
def sample():
    """A sediment sample in a published dataset, which everyone may see."""
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


@pytest.fixture
def loans(sample):
    """Two loans of the sample: one waiting and one approved."""
    ada = Loan.objects.create(
        sample=sample, borrower=PersonFactory(name="Ada Byron"), purpose="Pollen"
    )
    grace = Loan.objects.create(
        sample=sample,
        borrower=PersonFactory(name="Grace Hopper"),
        purpose="Charcoal",
        status=Loan.Status.APPROVED,
    )
    return ada, grace


def on_team(record, level):
    """A person credited on ``record`` at ``level``."""
    person = PersonFactory()
    crediting = Crediting(record)
    contribution = crediting.add(person)
    if level != ContributionLevel.VIEW:
        crediting.update(contribution, roles=[], level=level)
    return person


def shown(response):
    """The names of the borrowers a Loans page lists, in the order it lists them."""
    return [loan.borrower.name for loan in response.context["object_list"]]


def test_every_base_view_adds_metadata_to_a_django_mvp_view():
    views = [
        FairDMTemplateView,
        FairDMListView,
        FairDMTableView,
        FairDMDetailView,
        FairDMCreateView,
        FairDMUpdateView,
        FairDMDeleteView,
    ]

    for view in views:
        parents = [parent.__name__ for parent in view.__bases__]
        assert parents == ["MetadataMixin", view.__name__.replace("FairDM", "MVP")]


def test_the_two_collection_views_page_by_different_amounts():
    assert FairDMListView.paginate_by == 25
    assert FairDMTableView.paginate_by == 100
    assert FairDMListView.empty_state_heading == "There's nothing here yet"


def test_a_list_view_refuses_a_search_it_no_longer_reads():
    with pytest.raises(ImproperlyConfigured) as refused:
        type("Notes", (FairDMListView,), {"model": Loan, "search_fields": ["purpose"]})

    assert str(refused.value) == (
        "Notes declares 'search_fields', which list views no longer read. Declare a "
        "SearchFilter from mvp.filters on the view's filterset and set filterset_class."
    )


def test_a_table_view_refuses_an_ordering_the_table_owns():
    with pytest.raises(ImproperlyConfigured) as refused:
        type("Notes", (FairDMTableView,), {"model": Loan, "order_by": ["purpose"]})

    assert str(refused.value) == (
        "Notes declares 'order_by', which table views do not read. Ordering belongs on "
        "the table class, via its own 'order_by' or Meta.order_by."
    )


@pytest.mark.django_db
def test_the_loans_tab_searches_by_borrower_or_purpose(client, sample, loans):
    client.force_login(on_team(sample, ContributionLevel.VIEW))
    tab = reverse(sample, "loans")

    assert shown(client.get(tab)) == ["Ada Byron", "Grace Hopper"][::-1]
    assert shown(client.get(tab, {"q": "ada"})) == ["Ada Byron"]
    assert shown(client.get(tab, {"q": "charcoal"})) == ["Grace Hopper"]
    assert shown(client.get(tab, {"q": "ada charcoal"})) == [
        "Grace Hopper",
        "Ada Byron",
    ]


@pytest.mark.django_db
def test_the_loans_tab_filters_and_sorts_by_status(client, sample, loans):
    client.force_login(on_team(sample, ContributionLevel.VIEW))
    tab = reverse(sample, "loans")

    assert shown(client.get(tab, {"status": "approved"})) == ["Grace Hopper"]
    assert shown(client.get(tab, {"o": "oldest"})) == ["Ada Byron", "Grace Hopper"]
    assert shown(client.get(tab, {"o": "newest"})) == ["Grace Hopper", "Ada Byron"]
    assert shown(client.get(tab, {"o": "status"})) == ["Grace Hopper", "Ada Byron"]
    # An option that does not exist leaves the default order.
    assert shown(client.get(tab, {"o": "random"})) == ["Grace Hopper", "Ada Byron"]


@pytest.mark.django_db
def test_the_loans_toolbar_holds_the_search_and_the_status_filter(
    client, sample, loans
):
    client.force_login(on_team(sample, ContributionLevel.VIEW))

    page = client.get(reverse(sample, "loans"))

    assert 'name="q"' in page.text
    assert 'id="status-dropdown-button"' in page.text
    assert 'name="o"' in page.text
    assert [
        str(label) for _, label in page.context["filter"].filters["o"].extra["choices"]
    ] == [
        "Newest first",
        "Oldest first",
        "Status",
    ]


@pytest.mark.django_db
def test_a_filter_that_matches_nothing_says_so_and_offers_to_clear_it(
    client, sample, loans
):
    client.force_login(on_team(sample, ContributionLevel.VIEW))
    tab = reverse(sample, "loans")

    page = client.get(tab, {"status": "declined", "o": "oldest"})

    assert shown(page) == []
    assert "No results" in page.text
    assert "Clear all" in page.text
    assert "Nobody has asked to borrow this sample" not in page.text
    assert page.context["applied_filters"] == {"status": "declined"}
    # Clearing the filters keeps the order.
    assert page.context["clear_filters_url"] == f"{tab}?o=oldest"


@pytest.mark.django_db
def test_the_empty_state_shows_only_when_nothing_is_filtered(client, sample):
    client.force_login(on_team(sample, ContributionLevel.VIEW))

    page = client.get(reverse(sample, "loans"))

    assert page.context["empty_state"]["heading"] == (
        "Nobody has asked to borrow this sample"
    )
    assert page.context["empty_state"]["message"] is None
    assert "Nobody has asked to borrow this sample" in page.text


@pytest.mark.django_db
def test_a_view_behind_a_record_finds_the_record_from_its_address(rf, sample, loans):
    request = rf.get("/")
    request.user = PersonFactory()

    response = SampleLoans.as_view()(request, uuid=sample.uuid)

    assert response.status_code == 200
    assert response.context_data["base_object"] == sample
    assert type(response.context_data["base_object"]) is SedimentSample
    assert type(response.context_data["non_polymorphic_object"]) is Sample
    assert response.context_data["sample"] == sample
    assert response.context_data["base_model_name"] == "sample"
    assert {"base_model", "non_polymorphic_object"} <= set(response.context_data)
    assert len(response.context_data["object_list"]) == 2
    assert response.context_data["page"]["title"] == "Loans of this sample"


@pytest.mark.django_db
def test_a_record_that_does_not_exist_is_not_found(rf):
    request = rf.get("/")
    request.user = PersonFactory()

    with pytest.raises(Http404) as missing:
        SampleLoans.as_view()(request, uuid="0" * 22)

    assert str(missing.value) == "No Sample matches the given query."


@pytest.mark.django_db
def test_a_table_view_draws_rows_and_leaves_the_order_to_the_table(rf, loans):
    request = rf.get("/", {"o": "oldest"})
    request.user = PersonFactory()

    response = AllLoans.as_view()(request)

    assert response.status_code == 200
    assert len(response.context_data["table"].rows) == 2
    assert response.context_data["table"].order_by == ("-requested",)


def test_the_views_that_create_a_project_or_a_dataset_credit_their_creator():
    for view in (ProjectCreateView, DatasetCreateView):
        assert CreatedByUserMixin in view.__mro__
        assert view.__mro__.index(CreatedByUserMixin) < view.__mro__.index(
            FairDMCreateView
        )


@pytest.mark.django_db
def test_the_six_editing_pages_have_the_addresses_the_guide_gives(sample):
    base = f"/samples/{sample.uuid}/"

    assert {page.get_name(): page.part for page in EDITING_PAGES} == {
        "edit": "details",
        "descriptions": "descriptions",
        "keywords": "keywords",
        "key-dates": "dates",
        "identifiers": "identifiers",
        "delete": "delete",
    }
    assert [reverse(sample, page.get_name()) for page in EDITING_PAGES] == [
        f"{base}{segment}/"
        for segment in (
            "edit",
            "descriptions",
            "keywords",
            "key-dates",
            "identifiers",
            "delete",
        )
    ]


@pytest.mark.django_db
def test_an_editing_page_answers_each_reader_as_the_guide_says(client, sample):
    edit = reverse(sample, "edit")

    # A visitor who may see the sample is sent to sign in.
    assert client.get(edit).status_code == 302
    # Someone signed in with the view level only is refused.
    client.force_login(on_team(sample, ContributionLevel.VIEW))
    assert client.get(edit).status_code == 403
    # The edit level opens the five pages that edit, and not the one that deletes.
    client.force_login(on_team(sample, ContributionLevel.EDIT))
    assert client.get(edit).status_code == 200
    assert client.get(reverse(sample, "delete")).status_code == 403
    client.force_login(on_team(sample, ContributionLevel.MANAGE))
    assert client.get(reverse(sample, "delete")).status_code == 200


@pytest.mark.django_db
def test_an_editing_page_never_admits_the_existence_of_a_private_sample(client):
    private = SedimentSampleFactory()
    client.force_login(PersonFactory())

    for page in EDITING_PAGES:
        assert client.get(reverse(private, page.get_name())).status_code == 404


@pytest.mark.django_db
def test_the_edit_links_name_only_the_pages_the_viewer_may_open(rf, sample):
    request = rf.get("/")
    request.user = on_team(sample, ContributionLevel.EDIT)
    manager = rf.get("/")
    manager.user = on_team(sample, ContributionLevel.MANAGE)
    visitor = rf.get("/")
    visitor.user = AnonymousUser()

    assert set(edit_links(request, sample)) == {
        "details",
        "descriptions",
        "keywords",
        "dates",
        "identifiers",
    }
    assert set(edit_links(manager, sample)) == {
        "details",
        "descriptions",
        "keywords",
        "dates",
        "identifiers",
        "delete",
    }
    assert edit_links(visitor, sample) == {}


@pytest.mark.django_db
def test_the_edit_details_page_uses_the_form_the_types_configuration_names(
    client, sample
):
    client.force_login(on_team(sample, ContributionLevel.EDIT))

    page = client.get(reverse(sample, "edit"))
    form = page.context["form"]

    assert issubclass(EditDetails, FairDMUpdateView)
    assert type(form) is SedimentSampleForm
    assert "core_number" in form.fields
    # A record can't be moved from here, whatever the form declares.
    assert "dataset" not in form.fields


def test_the_delete_page_asks_for_the_records_name():
    assert issubclass(DeleteRecord, FairDMDeleteView)
    assert DeleteRecord.require_confirmation is True
    assert DeleteRecord.show_related_objects is True


@pytest.mark.django_db
def test_the_table_of_loans_filters_by_the_samples_chosen(rf, sample, loans):
    other = SedimentSampleFactory(dataset=sample.dataset)
    Loan.objects.create(sample=other, borrower=PersonFactory(), purpose="Ostracods")
    person = on_team(sample, ContributionLevel.VIEW)
    Crediting(other).add(person)

    def rows(**query):
        request = rf.get("/", query)
        request.user = person
        table = AllLoans.as_view()(request).context_data["table"]
        return {row.record.purpose for row in table.rows}

    assert rows() == {"Pollen", "Charcoal", "Ostracods"}
    assert rows(sample=[str(sample.pk)]) == {"Pollen", "Charcoal"}
    assert rows(sample=[str(sample.pk), str(other.pk)]) == {
        "Pollen",
        "Charcoal",
        "Ostracods",
    }
    assert rows(status="approved") == {"Charcoal"}


@pytest.mark.django_db
def test_a_filter_layout_that_names_a_missing_field_is_refused(rf):
    class Misnamed(FairDMListView):
        model = Loan
        filterset_class = LoanFilter
        filter_layout = Layout(ToolbarDropdown("colour"))

    request = rf.get("/")
    request.user = AnonymousUser()

    with pytest.raises(ImproperlyConfigured) as refused:
        Misnamed.as_view()(request)

    assert str(refused.value) == (
        "The filter layout of Misnamed names 'colour', which LoanFilter has no field for."
    )


def test_a_list_view_that_also_filters_with_django_filter_is_refused():
    with pytest.raises(ImproperlyConfigured):
        type("Both", (FilterView, FairDMListView), {"model": Loan})


@pytest.mark.django_db
def test_a_create_view_with_no_success_url_needs_an_address_on_the_object(rf):
    view = FairDMCreateView()
    view.model = Loan
    view.object = Loan()
    view.request = rf.get("/")

    with pytest.raises(ImproperlyConfigured):
        view.get_success_url()


@pytest.mark.django_db
def test_a_sample_form_withholds_the_dataset_from_someone_who_cannot_manage(rf, sample):
    def form_for(person):
        request = rf.get("/")
        request.user = person
        return SedimentSampleForm(request=request, instance=sample)

    assert "dataset" not in form_for(on_team(sample, ContributionLevel.EDIT)).fields
    assert "dataset" in form_for(on_team(sample, ContributionLevel.MANAGE)).fields


@pytest.mark.django_db
def test_the_creator_mixin_records_and_credits_the_person_who_creates(rf, sample):
    class Created:
        def form_valid(self, form):
            self.object = form.instance
            self.object.save()
            return "saved"

    class CreateLoanProject(CreatedByUserMixin, Created):
        pass

    project = ProjectFactory()
    person = PersonFactory()
    view = CreateLoanProject()
    view.request = rf.get("/")
    view.request.user = person

    class Form:
        instance = project

    assert view.form_valid(Form()) == "saved"
    project.refresh_from_db()
    assert project.created_by == person
    contribution = project.contributors.get(contributor=person)
    assert contribution.level == ContributionLevel.MANAGE
    assert {role.uri.rsplit("/", 1)[-1] for role in contribution.roles.all()} == {
        "creator",
        "project-member",
        "contact-person",
    }


def test_an_addon_cannot_take_the_name_of_an_editing_page():
    with pytest.raises(PluginRegistrationError) as refused:

        @plugins.register(Sample)
        class Edit(Plugin, FairDMTemplateView):
            name = "edit"

    assert str(refused.value) == (
        "Edit registered against Sample: another plugin already uses the name 'edit'"
    )
