"""The examples on the services reference pages run and give what the pages say."""

import pytest
from loans.credits import ARCHIVIST
from reference import crediting as crediting_examples
from sediments.factories import SedimentSampleFactory

from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.models import Contribution
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.factories import (
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.utils.choices import Visibility

pytestmark = pytest.mark.django_db


@pytest.fixture
def sample():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


def account(**given):
    """A person who can sign in."""
    return PersonFactory(is_claimed=True, password="x", **given)


class TestCreditingExamples:
    @pytest.fixture
    def crediting(self, sample):
        return Crediting(sample)

    def test_start_credits_the_archivist(self, sample):
        archivist = account()

        contribution = crediting_examples.start(archivist)

        assert contribution.contributor == archivist
        assert [r.uri for r in contribution.roles.all()] == [ARCHIVIST]

    def test_add_lists_the_person_from_an_organization(self, crediting, sample):
        ada, survey = account(), OrganizationFactory()

        contribution = crediting_examples.add(crediting, ada, survey)

        assert contribution.level == ContributionLevel.VIEW
        assert contribution.affiliation == survey
        assert Contribution.objects.for_entity(sample).organizations().count() == 1

    def test_credit_gives_roles(self, crediting):
        ada = account()
        first = crediting_examples.credit(crediting, ada)
        second = crediting_examples.credit(crediting, ada)

        assert first.pk == second.pk
        assert [r.uri for r in first.roles.all()] == [ARCHIVIST]

    def test_update_remove_and_move(self, crediting, sample):
        ada, grace = account(), account()
        manager = crediting.add(PersonFactory())
        crediting.update(manager, roles=[], level=ContributionLevel.MANAGE)
        contribution = crediting.add(ada)
        later = crediting.add(grace)

        crediting_examples.update(crediting, contribution)
        contribution.refresh_from_db()
        assert contribution.level == ContributionLevel.EDIT

        crediting_examples.move(crediting, later)
        people = Contribution.objects.for_entity(sample).people()
        assert list(people).index(later) < list(people).index(contribution)

        crediting_examples.remove(crediting, contribution)
        assert not Contribution.objects.filter(pk=contribution.pk).exists()

    def test_make_creator_for_a_request(self, crediting):
        class Request:
            user = account()

        contribution = crediting_examples.make_creator(crediting, Request)

        assert contribution.level == ContributionLevel.MANAGE
        assert [r.uri for r in contribution.roles.all()] == [
            ARCHIVIST.replace("storage", "collection")
        ]

    def test_organization_reads(self, crediting):
        survey = OrganizationFactory()
        ada = crediting.add(account(), organization=survey)

        people = crediting_examples.credited_from(crediting, survey)
        assert [person.pk for person in people] == [ada.contributor.pk]
        crediting_examples.list_organization(crediting, survey)
        assert crediting_examples.offered_roles(crediting)

    def test_the_last_manager_is_kept(self, crediting):
        contribution = crediting.add(account(name="Ada Byron"))
        crediting.update(contribution, roles=[], level=ContributionLevel.MANAGE)

        assert crediting_examples.would_leave_no_manager(crediting, contribution)
        assert crediting_examples.error_codes(crediting, contribution) == [
            "last_manager"
        ]
        with pytest.raises(Exception) as refusal:
            crediting_examples.last_manager_refusal(crediting, contribution)
        assert refusal.value.code == "last_manager"

    def test_locked_and_unchanged(self, crediting):
        ada, grace = account(), account()
        survey = OrganizationFactory()

        crediting_examples.locked(crediting, ada, grace)
        contribution = crediting.add(PersonFactory(), organization=survey)
        crediting_examples.unchanged(crediting, contribution)

        assert Contribution.objects.filter(contributor=ada).exists()
        assert Contribution.objects.filter(contributor=grace).exists()
        assert contribution.affiliation == survey

    def test_ordering_and_citation(self, crediting, sample):
        crediting.add(account())

        people, cited = crediting_examples.ordering(sample)

        assert people.count() == 1
        assert cited.count() == 1

    def test_tab_addresses(self, crediting, sample):
        contribution = crediting.add(account())

        addresses = crediting_examples.tab_addresses(sample, contribution)

        assert addresses[0].endswith("/contributors/")
        assert addresses[2].endswith(f"/contributors/{contribution.pk}/edit/")

    def test_tab_helpers(self, sample):
        ada = account(first_name="Ada Augusta", last_name="Byron")

        levels = crediting_examples.level_choices(sample)
        assert [level["disabled"] for level in levels] == [True, False, False]
        assert crediting_examples.first_name_of(ada) == "Ada"
        assert crediting_examples.split_name() == {
            "first_name": "Ada Augusta",
            "last_name": "Byron",
        }
        assert crediting_examples.initials_of({"name": "Survey Office"}) == "SO"
        theirs = crediting_examples.affiliation_choices(ada)[0]
        assert theirs == []

    def test_role_and_portal_organization(self, sample):
        survey = OrganizationFactory(name="Geological Survey")

        found = crediting_examples.portal_organization(
            {"name": "geological survey", "ror": ""}
        )

        assert found == survey
        assert crediting_examples.role_by_slug().uri == ARCHIVIST
