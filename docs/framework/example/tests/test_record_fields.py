"""The record fields guide's claims hold: who is offered what, and what a form accepts."""

import pytest
from controlled_vocabularies.models import Record
from django.test import RequestFactory, override_settings
from django.urls import reverse
from loans.anywhere_forms import BorrowAnywhereForm
from loans.dataset_filters import LoansByDatasetFilter
from loans.forms import BorrowForm
from loans.models import Loan
from loans.sediment_forms import BorrowCoreForm
from sediments.factories import SedimentSampleFactory

from demo.factories import RockSampleFactory
from fairdm.contrib.autocomplete.fields import (
    DatasetChoiceField,
    OrganizationChoiceField,
    PersonChoiceField,
    ProjectMultipleChoiceField,
    SampleChoiceField,
)
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.core.dataset.models import Dataset
from fairdm.core.project.filters import ProjectFilter
from fairdm.core.project.models import Project
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.utils.choices import Visibility

SEDIMENT_TEXTURE = "https://vocab.example.org/sediment-texture"


def credit(record, person, level):
    """Credit ``person`` on ``record`` at ``level``."""
    crediting = Crediting(record)
    contribution = crediting.add(person)
    if level != ContributionLevel.VIEW:
        crediting.update(contribution, roles=[], level=level)


def request_for(user):
    request = RequestFactory().get("/")
    request.user = user
    return request


@pytest.fixture
def person():
    return PersonFactory()


@pytest.fixture
def datasets(person):
    """Four datasets: a published public one, two private ones the person is on, and a stranger's."""
    public = DatasetFactory(
        name="Lake Tana", visibility=Visibility.PUBLIC, published=True
    )
    read = DatasetFactory(name="Read-only cores", visibility=Visibility.PRIVATE)
    edit = DatasetFactory(name="Our cores", visibility=Visibility.PRIVATE)
    hidden = DatasetFactory(name="Someone else's cores", visibility=Visibility.PRIVATE)
    credit(read, person, ContributionLevel.VIEW)
    credit(edit, person, ContributionLevel.EDIT)
    return {"public": public, "read": read, "edit": edit, "hidden": hidden}


def names(records):
    return sorted(record.name for record in records)


def offered_by(field, person):
    """What ``field`` offers ``person``, as a form built in their request would."""
    form = BorrowForm(request=request_for(person))
    form.fields["dataset"] = field
    form["dataset"]  # binds the field to the form
    return field.offered()


# Scopes


@pytest.mark.django_db
def test_each_scope_offers_what_the_guide_says(person, datasets):
    assert names(offered_by(DatasetChoiceField(scope="public"), person)) == [
        "Lake Tana"
    ]
    assert names(offered_by(DatasetChoiceField(), person)) == [
        "Lake Tana",
        "Our cores",
        "Read-only cores",
    ]
    assert names(offered_by(DatasetChoiceField(scope="edit"), person)) == ["Our cores"]


@pytest.mark.django_db
def test_a_visitor_is_offered_public_records_only(datasets):
    assert names(offered_by(DatasetChoiceField(), None)) == ["Lake Tana"]
    assert names(offered_by(DatasetChoiceField(scope="edit"), None)) == []


@pytest.mark.django_db
def test_a_private_dataset_is_refused_whatever_the_browser_sent(person, datasets):
    sample = SedimentSampleFactory(dataset=datasets["hidden"])
    form = BorrowForm(
        {
            "dataset": datasets["hidden"].pk,
            "sample": sample.pk,
            "purpose": "Pollen",
        },
        request=request_for(person),
    )

    assert not form.is_valid()
    assert form.errors["dataset"].as_data()[0].code == "invalid_choice"
    assert form.errors["sample"].as_data()[0].code == "invalid_choice"


@pytest.mark.django_db
def test_a_form_accepts_a_sample_the_person_may_see_and_saves_a_loan(person, datasets):
    sample = SedimentSampleFactory(dataset=datasets["read"])
    form = BorrowForm(
        {"dataset": datasets["read"].pk, "sample": sample.pk, "purpose": "Pollen"},
        request=request_for(person),
    )

    assert form.is_valid(), form.errors
    assert isinstance(form.cleaned_data["dataset"], Dataset)
    loan = form.save(commit=False)
    loan.borrower = person
    loan.save()
    assert Loan.objects.get().sample.pk == sample.pk


# Narrowing


@pytest.mark.django_db
def test_a_sample_of_another_dataset_is_refused_when_the_field_depends_on_dataset(
    person, datasets
):
    elsewhere = SedimentSampleFactory(dataset=datasets["public"])
    form = BorrowForm(
        {"dataset": datasets["read"].pk, "sample": elsewhere.pk, "purpose": "Pollen"},
        request=request_for(person),
    )

    assert not form.is_valid()
    assert list(form.errors) == ["sample"]
    assert form.errors["sample"].as_data()[0].code == "invalid_choice"


@pytest.mark.django_db
def test_the_samples_offered_follow_the_chosen_dataset(person, datasets):
    here = SedimentSampleFactory(dataset=datasets["read"], name="Core R-1")
    SedimentSampleFactory(dataset=datasets["public"], name="Core P-1")
    form = BorrowForm({"dataset": datasets["read"].pk}, request=request_for(person))

    field = form.fields["sample"]
    form["sample"]

    assert names(field.offered(narrowed=True)) == ["Core R-1"]
    assert names(field.offered()) == ["Core P-1", "Core R-1"]
    assert field.depends_on == "dataset"
    assert here.pk in field.offered(narrowed=True).values_list("pk", flat=True)


@pytest.mark.django_db
def test_with_no_dataset_chosen_the_sample_field_is_not_narrowed(person, datasets):
    SedimentSampleFactory(dataset=datasets["read"], name="Core R-1")
    SedimentSampleFactory(dataset=datasets["public"], name="Core P-1")
    form = BorrowForm({}, request=request_for(person))
    field = form.fields["sample"]
    form["sample"]

    assert names(field.offered(narrowed=True)) == ["Core P-1", "Core R-1"]


@pytest.mark.django_db
def test_prefer_orders_and_never_refuses(person, datasets):
    elsewhere = SedimentSampleFactory(dataset=datasets["public"])
    form = BorrowAnywhereForm(
        {"dataset": datasets["read"].pk, "sample": elsewhere.pk, "purpose": "Pollen"},
        request=request_for(person),
    )

    assert form.is_valid(), form.errors
    assert form.fields["sample"].prefer == "dataset"


@pytest.mark.parametrize("name", ["dataset", "polymorphic_ctype"])
def test_depends_on_and_prefer_take_these_names(name):
    assert SampleChoiceField(depends_on=name).depends_on == name
    assert SampleChoiceField(prefer=name).prefer == name


def test_any_other_name_is_refused_when_the_field_is_created():
    with pytest.raises(ValueError) as refused:
        SampleChoiceField(depends_on="name")

    assert str(refused.value) == (
        "depends_on must be one of dataset, polymorphic_ctype, not 'name'"
    )


# One sample type


@pytest.mark.django_db
def test_the_core_form_offers_cores_and_refuses_other_types(person, datasets):
    core = SedimentSampleFactory(dataset=datasets["read"], name="Core R-1")
    rock = RockSampleFactory(dataset=datasets["read"], name="Granite G-1")
    form = BorrowCoreForm({"dataset": datasets["read"].pk}, request=request_for(person))
    field = form.fields["sample"]
    form["sample"]

    assert names(field.offered()) == ["Core R-1"]

    refused = BorrowCoreForm(
        {"dataset": datasets["read"].pk, "sample": rock.pk, "purpose": "x"},
        request=request_for(person),
    )
    accepted = BorrowCoreForm(
        {"dataset": datasets["read"].pk, "sample": core.pk, "purpose": "x"},
        request=request_for(person),
    )
    assert not refused.is_valid()
    assert refused.errors["sample"].as_data()[0].code == "invalid_choice"
    assert accepted.is_valid(), accepted.errors


def test_a_type_that_is_not_a_sample_type_is_refused_when_the_field_is_created():
    with pytest.raises(ValueError) as refused:
        SampleChoiceField(type=Project)

    assert "type must be a registered sample type" in str(refused.value)


# A link the person cannot see


@pytest.mark.django_db
def test_a_stored_link_to_a_private_sample_is_kept_and_never_named(person, datasets):
    sample = SedimentSampleFactory(dataset=datasets["hidden"], name="Secret core")
    loan = Loan.objects.create(sample=sample, borrower=person, purpose="Pollen")
    form = BorrowForm(
        {"dataset": datasets["hidden"].pk, "sample": sample.pk, "purpose": "Pollen"},
        instance=loan,
        request=request_for(person),
    )
    field = form.fields["sample"]
    form["sample"]

    assert field.selected_options(sample.pk) == [
        {"value": str(sample.pk), "label": "Private record"}
    ]
    assert names(field.offered()) == []
    assert "sample" not in form.errors


# One person's records


@pytest.mark.django_db
def test_owner_offers_their_private_records_to_them_and_public_ones_to_others(person):
    ProjectFactory(name="Private project", visibility=Visibility.PRIVATE)
    mine = ProjectFactory(name="My private project", visibility=Visibility.PRIVATE)
    credit(mine, person, ContributionLevel.EDIT)
    public = ProjectFactory(name="My public project", visibility=Visibility.PUBLIC)
    credit(public, person, ContributionLevel.EDIT)

    def offered(viewer):
        field = ProjectMultipleChoiceField(owner=person)
        form = BorrowForm(request=request_for(viewer))
        form.fields["dataset"] = field
        form["dataset"]
        return names(field.offered())

    assert offered(person) == ["My private project", "My public project"]
    assert offered(PersonFactory()) == ["My public project"]


@pytest.mark.django_db
def test_owner_cannot_be_given_with_a_scope(person):
    with pytest.raises(ValueError) as refused:
        ProjectMultipleChoiceField(owner=person, scope="edit")

    assert str(refused.value) == (
        "owner is for a field of records, and cannot be given with a scope"
    )


# A filter


@pytest.mark.django_db
def test_the_loan_filter_offers_public_datasets_and_narrows_the_list(person, datasets):
    first = SedimentSampleFactory(dataset=datasets["public"])
    ziway = DatasetFactory(name="Lake Ziway", visibility=Visibility.PUBLIC)
    second = SedimentSampleFactory(dataset=ziway)
    asked = Loan.objects.create(sample=first, borrower=person, purpose="Pollen")
    Loan.objects.create(sample=second, borrower=person, purpose="Charcoal")
    request = request_for(person)

    narrowed = LoansByDatasetFilter(
        {"dataset": [datasets["public"].pk]},
        queryset=Loan.objects.all(),
        request=request,
    )
    filter_field = narrowed.form.fields["dataset"]

    assert narrowed.is_valid()
    assert list(narrowed.qs) == [asked]
    assert filter_field.scope == "public"
    assert names(filter_field.offered()) == ["Lake Tana", "Lake Ziway"]


# Keywords


@pytest.mark.django_db
def test_a_keyword_filter_is_made_for_each_vocabulary_the_setting_lists():
    with override_settings(FAIRDM_PROJECT={"keywords": [SEDIMENT_TEXTURE]}):
        assert ProjectFilter.keyword_vocabularies() == {
            "keywords_sediment-texture": SEDIMENT_TEXTURE
        }
        keyword_filter = ProjectFilter().filters["keywords_sediment-texture"]

    assert keyword_filter.label == "Sediment texture"


@pytest.mark.django_db
def test_two_keywords_keep_only_the_projects_that_carry_both():
    clay, silt = (
        Record.objects.get(uri=f"{SEDIMENT_TEXTURE}/{term}")
        for term in ("clay", "silt")
    )
    both = ProjectFactory(visibility=Visibility.PUBLIC)
    both.keywords.set([clay, silt])
    ProjectFactory(visibility=Visibility.PUBLIC).keywords.set([clay])

    with override_settings(FAIRDM_PROJECT={"keywords": [SEDIMENT_TEXTURE]}):
        filterset = ProjectFilter(
            data={"keywords_sediment-texture": [clay.pk, silt.pk]},
            queryset=Project.objects.all(),
        )
        offered = [
            record.pk
            for record in filterset.filters["keywords_sediment-texture"].field.queryset
        ]

        assert filterset.is_valid()
        assert list(filterset.qs) == [both]
    assert sorted(offered) == sorted([clay.pk, silt.pk])


@pytest.mark.django_db
def test_with_no_vocabulary_set_there_is_one_filter_over_every_keyword():
    with override_settings(FAIRDM_PROJECT={"keywords": []}):
        assert ProjectFilter.keyword_vocabularies() == {}
        assert "keywords" in ProjectFilter().filters


# The addresses


@pytest.mark.django_db
def test_the_address_of_a_scope_groups_the_results_and_cannot_be_widened(
    client, person, datasets
):
    DatasetFactory(name="Lake Tana cores", visibility=Visibility.PUBLIC, published=True)
    client.force_login(person)

    view = client.get(reverse("autocomplete:dataset-view"), {"q": "cores"}).json()
    edit = client.get(reverse("autocomplete:dataset-edit"), {"q": "cores"}).json()
    client.logout()
    public = client.get(reverse("autocomplete:dataset-public"), {"q": "cores"}).json()
    visitor_edit = client.get(reverse("autocomplete:dataset-edit"), {"q": "cores"})

    assert [(r["name"], r["optgroup"]) for r in view["results"]] == [
        ("Our cores", "Your datasets"),
        ("Read-only cores", "Your datasets"),
        ("Lake Tana cores", "Public datasets"),
    ]
    assert [r["name"] for r in edit["results"]] == ["Our cores"]
    assert [r["name"] for r in public["results"]] == ["Lake Tana cores"]
    assert visitor_edit.json()["results"] == []


@pytest.mark.django_db
def test_a_page_of_results_holds_twenty_whatever_the_request_asks(client):
    for number in range(21):
        DatasetFactory(
            name=f"Lake {number:02}", visibility=Visibility.PUBLIC, published=True
        )

    page = client.get(
        reverse("autocomplete:dataset-public"), {"q": "Lake", "page_size": 100}
    ).json()

    assert len(page["results"]) == 20
    assert page["has_more"] is True


@pytest.mark.django_db
def test_a_form_built_outside_a_request_accepts_no_dataset(datasets):
    form = BorrowForm({"dataset": datasets["public"].pk}, request=None)

    assert not form.is_valid()
    assert form.errors["dataset"].as_data()[0].code == "invalid_choice"


def test_a_person_field_takes_the_public_scope_only():
    assert PersonChoiceField().scope == "public"
    with pytest.raises(ValueError):
        PersonChoiceField(scope="edit")
    with pytest.raises(ValueError):
        OrganizationChoiceField(scope="view")


def test_a_search_is_cut_at_a_hundred_characters():
    assert DatasetChoiceField().view().max_query_length == 100
