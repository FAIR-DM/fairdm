"""The Contributors and credit guide does what it says."""

import pytest
from django.core.exceptions import ValidationError
from django.urls import reverse
from guardian.conf import settings as guardian_settings
from loans.credits import ARCHIVIST, lend
from loans.models import Loan
from loans.paper_register import record_a_paper_loan
from sediments.factories import SedimentSampleFactory
from sediments.models import SedimentSample

from fairdm.contrib.contributors.access import RecordAccess
from fairdm.contrib.contributors.choices import AccountState, ContributionLevel
from fairdm.contrib.contributors.models import (
    Affiliation,
    Contribution,
    Contributor,
    Organization,
    OrganizationRequest,
    Person,
)
from fairdm.contrib.contributors.services.affiliating import (
    Affiliating,
    AffiliationRefused,
)
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.contrib.contributors.services.managing import Managing, ManagingRefused
from fairdm.core.sample.models import Sample
from fairdm.factories import (
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.utils.choices import Visibility

pytestmark = pytest.mark.django_db


@pytest.fixture
def dataset():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)


@pytest.fixture
def sample(dataset):
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


def account(**given):
    """A person who can sign in."""
    return PersonFactory(is_claimed=True, password="x", **given)


def codes(error):
    return [refusal.code for refusal in error.value.error_list]


def test_a_query_on_contributor_returns_each_row_as_its_own_type():
    PersonFactory(name="Ada Byron")
    OrganizationFactory(name="Geological Survey")

    assert type(Contributor.objects.get(name="Geological Survey")).__name__ == (
        "Organization"
    )
    assert type(Contributor.objects.get(name="Ada Byron")).__name__ == "Person"


def test_a_paper_loan_has_a_ghost_borrower(sample):
    loan = record_a_paper_loan(sample, "Jane", "Doe", "Pollen counts")

    borrower = loan.borrower
    assert borrower.name == "Jane Doe"
    assert borrower.account_state == AccountState.GHOST
    assert AccountState.GHOST.value == "ghost"
    assert borrower.email is None
    assert not borrower.has_usable_password()
    assert not borrower.can_sign_in()
    assert borrower in Person.objects.ghost()
    assert loan.status == Loan.Status.RETURNED


def test_a_ghost_can_be_credited_but_is_not_a_manager(sample):
    ghost = Person.objects.create_unclaimed(first_name="Jane", last_name="Doe")
    crediting = Crediting(sample)
    contribution = crediting.add(ghost)
    crediting.update(contribution, roles=[], level=ContributionLevel.MANAGE)

    assert RecordAccess(sample).managers() == set()


def test_crediting_takes_a_sample_held_as_its_base_class(sample):
    base = Sample.objects.get(pk=sample.pk)
    contribution = Crediting(base).add(PersonFactory())

    assert Crediting(base).record.__class__ is SedimentSample
    assert contribution.content_object == sample


def test_add_lists_a_person_last_at_the_view_level(sample):
    first, second = PersonFactory(), PersonFactory()
    Crediting(sample).add(first)

    contribution = Crediting(sample).add(second)

    assert contribution.level == ContributionLevel.VIEW
    assert contribution.affiliation is None
    people = Contribution.objects.for_entity(sample).people()
    assert [credit.contributor_id for credit in people] == [first.pk, second.pk]


def test_an_organization_has_no_level(sample):
    contribution = Crediting(sample).add(OrganizationFactory())

    assert contribution.level is None


def test_credit_adds_roles_to_a_credit_already_there(sample):
    person = PersonFactory()
    crediting = Crediting(sample)
    crediting.add(person)

    again = crediting.credit(person, roles=[ARCHIVIST])

    assert Contribution.objects.for_entity(sample).count() == 1
    assert [role.uri for role in again.roles.all()] == [ARCHIVIST]
    assert again.level == ContributionLevel.VIEW


def test_the_roles_a_sample_offers():
    offered = Crediting(SedimentSampleFactory(core_number="C-1")).offered_roles()

    assert [role.uri.rsplit("/", 1)[1] for role in offered] == [
        "collection",
        "preparation",
        "storage",
        "destruction",
        "restoration",
    ]


def test_a_dataset_offers_other_roles_than_a_sample(dataset):
    offered = {
        role.uri.rsplit("/", 1)[1] for role in Crediting(dataset).offered_roles()
    }

    assert "data-collector" in offered
    assert "storage" not in offered


def test_a_role_carries_no_rights(sample):
    person = PersonFactory()
    crediting = Crediting(sample)
    contribution = crediting.credit(person, roles=[ARCHIVIST])

    assert contribution.level == ContributionLevel.VIEW


def test_the_levels_are_ordered():
    assert [(level.value, level.label) for level in ContributionLevel] == [
        (1, "Can view"),
        (2, "Can edit"),
        (3, "Can manage"),
    ]
    assert ContributionLevel.EDIT > ContributionLevel.VIEW


def test_lending_credits_the_person_who_approved_it(sample):
    decider = account()
    borrower = PersonFactory()
    loan = Loan.objects.create(sample=sample, borrower=borrower, purpose="Pollen")

    contribution = lend(loan, decider)

    loan.refresh_from_db()
    assert loan.status == Loan.Status.APPROVED
    assert contribution.contributor_id == decider.pk
    assert [role.uri for role in contribution.roles.all()] == [ARCHIVIST]


def test_add_refuses_a_duplicate_a_superuser_and_the_visitor_account(sample):
    person = PersonFactory()
    crediting = Crediting(sample)
    crediting.add(person)

    with pytest.raises(ValidationError) as duplicate:
        crediting.add(person)
    with pytest.raises(ValidationError) as superuser:
        crediting.add(PersonFactory(is_superuser=True))

    assert codes(duplicate) == ["duplicate"]
    assert codes(superuser) == ["superuser"]


def test_add_refuses_the_account_that_stands_for_visitors(sample):
    placeholder = guardian_settings.ANONYMOUS_USER_NAME
    if not placeholder:
        pytest.skip("this portal has no visitor account")
    visitor = PersonFactory(email=placeholder)

    with pytest.raises(ValidationError) as refused:
        Crediting(sample).add(visitor)

    assert codes(refused) == ["anonymous"]


def test_a_role_the_record_does_not_offer_is_refused(sample):
    person = PersonFactory()
    crediting = Crediting(sample)
    contribution = crediting.add(person)

    with pytest.raises(ValidationError) as via_credit:
        crediting.credit(PersonFactory(), roles=["https://example.org/roles/other"])
    dataset_role = (
        "https://w3id.org/fairdm/vocabularies/contributor-roles/data-collector"
    )
    with pytest.raises(ValidationError) as via_credit_again:
        crediting.credit(person, roles=[dataset_role])

    assert codes(via_credit) == ["role_not_offered"]
    assert codes(via_credit_again) == ["role_not_offered"]
    assert contribution.roles.count() == 0


def test_the_last_manager_cannot_be_removed_or_lowered(sample):
    manager = account()
    crediting = Crediting(sample)
    contribution = crediting.make_creator(manager)

    with pytest.raises(ValidationError) as removal:
        crediting.remove(contribution)
    with pytest.raises(ValidationError) as lowering:
        crediting.update(contribution, roles=[], level=ContributionLevel.EDIT)

    assert codes(removal) == ["last_manager"]
    assert codes(lowering) == ["last_manager"]
    message = removal.value.error_list[0].messages[0]
    assert message == (
        f"{manager.name} is the only person who can manage this sample. "
        "Give someone else “Can manage” first."
    )
    assert crediting.would_leave_no_manager(contribution) is True
    assert Contribution.objects.filter(pk=contribution.pk).exists()


def test_a_second_manager_frees_the_first(sample):
    crediting = Crediting(sample)
    first = crediting.make_creator(account())
    second = crediting.add(account())
    crediting.update(second, roles=[], level=ContributionLevel.MANAGE)

    crediting.remove(first)

    assert not Contribution.objects.filter(pk=first.pk).exists()


def test_deleting_a_row_by_hand_skips_the_rule(sample):
    manager = account()
    contribution = Crediting(sample).make_creator(manager)
    assert RecordAccess(sample).managers() == {manager.pk}

    Contribution.objects.filter(pk=contribution.pk).delete()

    assert RecordAccess(sample).managers() == set()


def test_a_level_held_from_above_cannot_be_lowered_below_it(dataset, sample):
    person = account()
    above = Crediting(dataset)
    held = above.add(person)
    above.update(held, roles=[], level=ContributionLevel.EDIT)
    on_sample = Crediting(sample).add(person)

    with pytest.raises(ValidationError) as refused:
        Crediting(sample).update(on_sample, roles=[], level=ContributionLevel.VIEW)

    assert codes(refused) == ["below_inherited"]


def test_an_organization_people_are_credited_from_cannot_be_removed(sample):
    person, institute = PersonFactory(), OrganizationFactory()
    crediting = Crediting(sample)
    crediting.add(person, organization=institute)

    assert Contribution.objects.for_entity(sample).organizations().count() == 1
    assert {
        key: [p.pk for p in people] for key, people in crediting.credited_from().items()
    } == {institute.pk: [person.pk]}
    listed = Contribution.objects.for_entity(sample).organizations().get()
    with pytest.raises(ValidationError) as refused:
        crediting.remove(listed)

    assert codes(refused) == ["credited_from"]
    assert [p.pk for p in refused.value.error_list[0].params["people"]] == [person.pk]


def test_move_and_its_refusals(sample):
    first, second = PersonFactory(), PersonFactory()
    crediting = Crediting(sample)
    one = crediting.add(first)
    two = crediting.add(second)

    crediting.move(two, "up")
    people = Contribution.objects.for_entity(sample).people()
    assert [credit.contributor_id for credit in people] == [second.pk, first.pk]
    with pytest.raises(ValidationError) as direction:
        crediting.move(one, "sideways")
    elsewhere = Crediting(SedimentSampleFactory(core_number="C-2")).add(PersonFactory())
    with pytest.raises(ValidationError) as not_listed:
        crediting.move(elsewhere, "up")

    assert codes(direction) == ["direction"]
    assert codes(not_listed) == ["not_listed"]


def test_the_shortcuts_all_credit_through_the_service(sample):
    person = PersonFactory()

    person.add_to(sample, roles=[ARCHIVIST])
    again = Contribution.add_to(person, sample, roles=[ARCHIVIST])
    sample.add_contributor(person)

    assert Contribution.objects.for_entity(sample).count() == 1
    assert person.has_contribution_to(sample)
    assert again.roles.count() == 1


def test_a_person_is_affiliated_as_pending_unless_the_organization_is_unmanaged():
    person, other = PersonFactory(), PersonFactory()
    managed = OrganizationFactory(name="Geological Survey")
    Affiliation.objects.create(
        person=other, organization=managed, type=Affiliation.MembershipType.OWNER
    )

    affiliation = Affiliating(person).affiliate(
        managed, department="", start="2024", end="", primary=False
    )

    assert affiliation.type == Affiliation.MembershipType.PENDING
    assert [(t.value, t.label) for t in Affiliation.MembershipType] == [
        (0, "Pending"),
        (1, "Member"),
        (2, "Admin"),
        (3, "Owner"),
    ]
    assert affiliation.is_primary is True
    with pytest.raises(AffiliationRefused):
        Affiliating(person).affiliate(
            managed, department="", start="", end="", primary=False
        )


def test_the_owner_of_an_organization_is_never_removed():
    owner = PersonFactory()
    organization = Affiliating(owner).create_organization(
        "Core Library", "facility", "Bremen"
    )
    affiliation = owner.affiliations.get()

    assert isinstance(organization, Organization)
    assert affiliation.type == Affiliation.MembershipType.OWNER
    with pytest.raises(AffiliationRefused):
        Affiliating(owner).remove(affiliation)


def test_the_route_to_managing_an_organization():
    organization = OrganizationFactory(name="Core Library")
    person = PersonFactory()

    assert Managing(organization, by=person).route_for(person).kind == "community"

    owner = PersonFactory()
    Affiliation.objects.create(
        person=owner, organization=organization, type=Affiliation.MembershipType.OWNER
    )

    assert Managing(organization, by=person).route_for(person).kind == "managers"
    assert Managing(organization, by=owner).route_for(owner).kind == "manager"


def test_an_owner_is_never_ended():
    owner = PersonFactory()
    Affiliating(owner).create_organization("Core Library", "facility", "Bremen")

    with pytest.raises(AffiliationRefused):
        Affiliating(owner).end(owner.affiliations.get())


def test_asking_to_manage_an_unmanaged_organization_waits_for_the_community():
    organization = OrganizationFactory(name="Core Library")
    person = PersonFactory()

    request = Managing(organization, by=person).take_control(
        person, position="Librarian"
    )

    assert request.status == OrganizationRequest.Status.PENDING
    assert request.goes_to == OrganizationRequest.GoesTo.COMMUNITY
    assert list(
        OrganizationRequest.objects.waiting_for(OrganizationRequest.GoesTo.COMMUNITY)
    ) == [request]
    with pytest.raises(ManagingRefused):
        Managing(organization, by=person).take_control(person)


def test_the_people_of_an_organization_have_a_page():
    organization = OrganizationFactory(name="Core Library")

    assert (
        reverse("onboarding:organization-people", kwargs={"uuid": organization.uuid})
        == f"/manage/organizations/{organization.uuid}/people/"
    )
