"""The permissions guide says what the code does."""

import pytest
from django.contrib.auth.models import Group
from django.template import RequestContext
from django.template.loader import get_template
from django.test import RequestFactory
from loans.models import Loan
from sediments.factories import SedimentSampleFactory

from fairdm.contrib.contributors.access import REQUIRED_LEVEL, RecordAccess
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.models import Organization
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.core.utils import (
    assign_perm,
    get_objects_for_user,
    get_perms,
    remove_perm,
)
from fairdm.factories import (
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.plugins import holds_level, reverse
from fairdm.portal_roles import PortalRoles
from fairdm.utils.choices import Visibility


@pytest.fixture
def project():
    return ProjectFactory(visibility=Visibility.PUBLIC)


@pytest.fixture
def dataset(project):
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)


@pytest.fixture
def sample(dataset):
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


def credit(record, level):
    """A person credited on ``record`` at ``level``."""
    person = PersonFactory()
    crediting = Crediting(record)
    contribution = crediting.add(person)
    if level != ContributionLevel.VIEW:
        crediting.update(contribution, roles=[], level=level)
    return person


def request_for(user):
    request = RequestFactory().get("/")
    request.user = user
    return request


def test_the_levels_are_numbers_that_include_the_ones_before():
    assert [(level.name, level.value, level.label) for level in ContributionLevel] == [
        ("VIEW", 1, "Can view"),
        ("EDIT", 2, "Can edit"),
        ("MANAGE", 3, "Can manage"),
    ]


def test_each_permission_asks_for_one_level():
    assert REQUIRED_LEVEL["view_sample"] == ContributionLevel.VIEW
    assert REQUIRED_LEVEL["change_sample"] == ContributionLevel.EDIT
    assert REQUIRED_LEVEL["delete_sample"] == ContributionLevel.MANAGE
    assert REQUIRED_LEVEL["add_contributor"] == ContributionLevel.MANAGE


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("level", "view", "change", "delete"),
    [
        (ContributionLevel.VIEW, True, False, False),
        (ContributionLevel.EDIT, True, True, False),
        (ContributionLevel.MANAGE, True, True, True),
    ],
)
def test_a_level_on_the_sample_decides_what_has_perm_answers(
    sample, level, view, change, delete
):
    person = credit(sample, level)

    assert person.has_perm("sample.view_sample", sample) is view
    assert person.has_perm("sample.change_sample", sample) is change
    assert person.has_perm("sample.delete_sample", sample) is delete


@pytest.mark.django_db
def test_a_registered_type_asks_the_same_question_as_its_base(sample):
    person = credit(sample, ContributionLevel.EDIT)

    assert type(sample).__name__ == "SedimentSample"
    assert person.has_perm("sediments.change_sedimentsample", sample)
    assert not person.has_perm("sediments.delete_sedimentsample", sample)


@pytest.mark.django_db
def test_a_level_on_the_dataset_or_project_reaches_the_samples_below(
    project, dataset, sample
):
    on_dataset = credit(dataset, ContributionLevel.EDIT)
    on_project = credit(project, ContributionLevel.MANAGE)

    assert RecordAccess(sample).above == [dataset, project]
    assert RecordAccess(sample).level_of(on_dataset) == ContributionLevel.EDIT
    assert on_dataset.has_perm("dataset.change_dataset", dataset)
    assert on_dataset.has_perm("sample.change_sample", sample)
    assert not on_dataset.has_perm("project.change_project", project)
    assert on_project.has_perm("dataset.delete_dataset", dataset)
    assert on_project.has_perm("sample.delete_sample", sample)


@pytest.mark.django_db
def test_a_measurement_follows_its_own_dataset_not_its_samples(dataset, sample):
    from sediments.factories import GrainSizeMeasurementFactory

    elsewhere = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
    measurement = GrainSizeMeasurementFactory(dataset=elsewhere, sample=sample)
    person = credit(dataset, ContributionLevel.EDIT)

    assert person.has_perm("sample.change_sample", sample)
    assert not person.has_perm("measurement.change_measurement", measurement)
    assert RecordAccess(measurement).above[0] == elsewhere


@pytest.mark.django_db
def test_a_permission_the_map_does_not_know_is_refused(sample):
    person = credit(sample, ContributionLevel.MANAGE)

    assert not person.has_perm("sample.fly_sample", sample)


@pytest.mark.django_db
def test_a_stored_permission_grants_nothing_on_a_core_record(sample):
    person = PersonFactory()
    assign_perm("change_sample", person, sample)

    assert not person.has_perm("sample.change_sample", sample)


@pytest.mark.django_db
def test_holds_level_asks_the_permission_the_pages_use(sample, dataset):
    team = credit(dataset, ContributionLevel.EDIT)

    assert holds_level(request_for(team), "view", sample)
    assert holds_level(request_for(team), "edit", sample)
    assert not holds_level(request_for(team), "manage", sample)


@pytest.mark.django_db
def test_holds_level_is_false_for_a_visitor_on_a_public_sample(sample):
    from django.contrib.auth.models import AnonymousUser

    assert sample.dataset.visibility == Visibility.PUBLIC
    assert not holds_level(request_for(AnonymousUser()), "view", sample)


@pytest.mark.django_db
def test_holds_level_is_false_off_the_four_records_and_raises_on_a_mistyped_level(
    sample,
):
    person = credit(sample, ContributionLevel.MANAGE)

    assert not holds_level(request_for(person), "view", OrganizationFactory())
    assert not holds_level(request_for(person), "view", None)
    with pytest.raises(
        ValueError, match="'write' is not a level; use one of view, edit, manage"
    ):
        holds_level(request_for(person), "write", sample)


@pytest.mark.django_db
def test_the_review_link_is_drawn_for_editors_only(sample):
    editor = credit(sample, ContributionLevel.EDIT)
    viewer = credit(sample, ContributionLevel.VIEW)
    template = get_template("loans/review_link.html")

    def render(user):
        request = request_for(user)
        return template.render(
            RequestContext(request, {"object": sample, "request": request}).flatten(),
            request,
        )

    assert reverse(sample, "loans") in render(editor)
    assert "Review loan requests" in render(editor)
    assert "Review loan requests" not in render(viewer)


@pytest.mark.django_db
def test_a_data_curator_holds_every_level_without_being_listed(sample):
    PortalRoles.reconcile()
    curator = PersonFactory()
    curator.groups.add(Group.objects.get(name="Data Curator"))

    assert RecordAccess(sample).level_of(curator) is None
    assert curator.has_perm("sample.change_sample", sample)
    assert holds_level(request_for(curator), "edit", sample)
    assert PortalRoles.reaches_every_record(curator, "sample.change_sample")


@pytest.mark.django_db
def test_a_curator_may_decide_on_a_loan_with_no_credit_on_the_sample(client, sample):
    PortalRoles.reconcile()
    curator = PersonFactory()
    curator.groups.add(Group.objects.get(name="Data Curator"))
    loan = Loan.objects.create(sample=sample, borrower=PersonFactory(), purpose="x")
    client.force_login(curator)

    page = client.get(reverse(sample, "loans-loan-decision", pk=loan.pk))

    assert page.status_code == 200


@pytest.mark.django_db
def test_a_permission_granted_to_a_person_or_a_made_up_group_gives_no_right_on_a_record(
    sample,
):
    from django.contrib.auth.models import Permission

    person = PersonFactory()
    group = Group.objects.create(name="Core store staff")
    group.permissions.add(
        Permission.objects.get(
            content_type__app_label="sample", codename="change_sample"
        )
    )
    person.groups.add(group)

    assert person.has_perm("sample.change_sample")
    assert not person.has_perm("sample.change_sample", sample)
    assert not PortalRoles.reaches_every_record(person, "sample.change_sample")


@pytest.mark.django_db
def test_the_shipped_roles_and_what_holding_one_means():
    assert PortalRoles.shipped_names() == [
        "Portal Administrator",
        "Data Curator",
        "Community Manager",
        "Developer",
    ]
    assert PortalRoles.rights_carrying() == [
        "Portal Administrator",
        "Data Curator",
        "Community Manager",
    ]


@pytest.mark.django_db
def test_visible_to_shows_released_records_and_the_teams_own(project):
    released_dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    private_dataset = DatasetFactory(visibility=Visibility.PRIVATE)
    from fairdm.core.sample.models import Sample

    released = SedimentSampleFactory(dataset=released_dataset)
    hidden = SedimentSampleFactory(dataset=private_dataset)
    team = credit(hidden, ContributionLevel.VIEW)
    stranger = PersonFactory()

    assert set(Sample.objects.visible_to(None)) == {released}
    assert set(Sample.objects.visible_to(stranger)) == {released}
    assert set(Sample.objects.visible_to(team)) == {released, hidden}


@pytest.mark.django_db
def test_helpers_grant_and_find_a_permission_on_a_polymorphic_model():
    person = PersonFactory()
    organization = OrganizationFactory()

    assign_perm("change_contributor", person, organization)

    assert person.has_perm("contributors.change_contributor", organization)
    assert get_perms(person, organization) == ["change_contributor"]
    found = get_objects_for_user(
        person, "contributors.change_organization", Organization
    )
    assert list(found) == [organization]

    remove_perm("change_contributor", person, organization)

    assert get_perms(person, organization) == []
    assert not person.has_perm("contributors.change_contributor", organization)


@pytest.mark.django_db
def test_with_level_and_accessible_to_read_levels(sample, dataset):
    from fairdm.core.sample.models import Sample

    editor = credit(dataset, ContributionLevel.EDIT)
    viewer = credit(dataset, ContributionLevel.VIEW)
    PortalRoles.reconcile()
    curator = PersonFactory()
    curator.groups.add(Group.objects.get(name="Data Curator"))
    other = SedimentSampleFactory(dataset=DatasetFactory())

    assert list(Sample.objects.with_level(editor, ContributionLevel.EDIT)) == [sample]
    assert list(Sample.objects.with_level(viewer, ContributionLevel.EDIT)) == []
    assert set(Sample.objects.accessible_to(curator, ContributionLevel.EDIT)) == {
        sample,
        other,
    }
    assert list(Sample.objects.with_level(curator, ContributionLevel.EDIT)) == []


@pytest.mark.django_db
def test_guardians_own_lookup_finds_no_core_record(sample):
    from guardian.shortcuts import get_objects_for_user as guardian_objects

    from fairdm.core.sample.models import Sample

    editor = credit(sample, ContributionLevel.EDIT)

    assert list(guardian_objects(editor, "sample.change_sample", Sample)) == []
    assert list(Sample.objects.with_level(editor, ContributionLevel.EDIT)) == [sample]


@pytest.mark.django_db
def test_a_move_that_leaves_nobody_to_manage_is_refused(sample, dataset):
    from django.core.exceptions import ValidationError

    crediting = Crediting(dataset)
    manager = PersonFactory(is_claimed=True)
    crediting.update(crediting.add(manager), roles=[], level=ContributionLevel.MANAGE)
    sample.dataset = DatasetFactory()

    with pytest.raises(ValidationError) as refused:
        sample.clean()

    assert refused.value.error_dict["dataset"][0].code == "no_manager"


@pytest.mark.django_db
def test_the_answer_is_remembered_for_the_request(sample, django_assert_num_queries):
    editor = credit(sample, ContributionLevel.EDIT)
    request = request_for(editor)

    assert holds_level(request, "edit", sample)
    with django_assert_num_queries(0):
        assert holds_level(request, "edit", sample)
