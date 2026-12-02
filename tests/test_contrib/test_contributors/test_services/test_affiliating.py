"""Tests for ``Affiliating``, the one place a person's affiliations are changed."""

import pytest
from allauth.account.models import EmailAddress
from django.utils import timezone

from fairdm.contrib.contributors.models import Affiliation, Organization
from fairdm.contrib.contributors.services.affiliating import (
    Affiliating,
    AffiliationRefused,
)
from fairdm.factories import AffiliationFactory, OrganizationFactory, PersonFactory

Type = Affiliation.MembershipType


@pytest.fixture
def somebody(db):
    return PersonFactory(email="somebody@example.org")


@pytest.fixture
def organization(db):
    return OrganizationFactory(synced_data={"domains": ["example.org"]})


def confirm(person, address, verified=True):
    return EmailAddress.objects.create(
        user=person, email=address, verified=verified, primary=False
    )


class TestHasConfirmedEmailAt:
    @pytest.mark.parametrize(
        ("address", "domain", "matches"),
        [
            ("user@example.org", "example.org", True),
            ("user@mail.example.org", "example.org", True),
            ("User@Mail.Example.ORG", "Example.org", True),
            ("user@evil-example.org", "example.org", False),
            ("user@example.org.evil.net", "example.org", False),
            ("user@other.org", "example.org", False),
        ],
    )
    def test_the_whole_host_is_compared_in_lower_case(
        self, somebody, address, domain, matches
    ):
        confirm(somebody, address)
        organization = OrganizationFactory(synced_data={"domains": [domain]})

        assert Affiliating(somebody).has_confirmed_email_at(organization) is matches

    def test_an_unconfirmed_address_does_not_count(self, somebody, organization):
        confirm(somebody, "user@example.org", verified=False)

        assert Affiliating(somebody).has_confirmed_email_at(organization) is False

    def test_an_organization_with_no_domains_matches_nothing(self, somebody):
        confirm(somebody, "user@example.org")

        assert (
            Affiliating(somebody).has_confirmed_email_at(OrganizationFactory()) is False
        )


class TestConfirmedEmailAt:
    def test_the_first_verified_address_at_the_domains_is_returned(
        self, somebody, organization
    ):
        confirm(somebody, "elsewhere@other.org")
        confirm(somebody, "first@example.org")

        assert Affiliating(somebody).confirmed_email_at(organization) == (
            "first@example.org"
        )

    def test_an_unverified_address_never_counts(self, somebody, organization):
        confirm(somebody, "user@example.org", verified=False)

        assert Affiliating(somebody).confirmed_email_at(organization) is None

    def test_none_is_returned_when_no_address_is_at_the_organization(
        self, somebody, organization
    ):
        confirm(somebody, "user@other.org")

        assert Affiliating(somebody).confirmed_email_at(organization) is None

    def test_an_organization_with_no_domains_gives_none(self, somebody):
        confirm(somebody, "user@example.org")

        assert Affiliating(somebody).confirmed_email_at(OrganizationFactory()) is None


class TestCreateOrganization:
    def test_the_organization_is_made_with_its_owner(self, somebody):
        organization = Affiliating(somebody).create_organization(
            "Open Lab", "nonprofit", "Potsdam"
        )

        organization.refresh_from_db()
        assert (organization.name, organization.type, organization.city) == (
            "Open Lab",
            "nonprofit",
            "Potsdam",
        )
        (owner,) = organization.affiliations.owners()
        assert owner.person == somebody
        assert owner.type == Type.OWNER

    def test_a_failure_making_the_owner_leaves_no_organization(
        self, somebody, monkeypatch
    ):
        def fail(*args, **kwargs):
            raise RuntimeError("no owner")

        monkeypatch.setattr(Affiliation.objects, "create", fail)
        before = Organization.objects.count()

        with pytest.raises(RuntimeError):
            Affiliating(somebody).create_organization("Open Lab", "nonprofit", "Bonn")

        assert Organization.objects.count() == before

    def test_a_parent_makes_the_new_organization_part_of_it_with_its_owner(
        self, somebody
    ):
        parent = OrganizationFactory()

        organization = Affiliating(somebody).create_organization(
            "Open Lab", "nonprofit", "Potsdam", parent=parent
        )

        organization.refresh_from_db()
        assert organization.parent == parent
        (owner,) = organization.affiliations.owners()
        assert owner.person == somebody

    def test_the_description_is_the_profile_and_the_website_the_only_link(
        self, somebody
    ):
        organization = Affiliating(somebody).create_organization(
            "Open Lab",
            "nonprofit",
            "Potsdam",
            website="https://openlab.example.org",
            profile="Open hardware for field work.",
        )

        organization.refresh_from_db()
        assert organization.profile == "Open hardware for field work."
        assert organization.links == ["https://openlab.example.org"]

    def test_no_website_leaves_the_links_empty(self, somebody):
        organization = Affiliating(somebody).create_organization(
            "Open Lab", "nonprofit", "Potsdam"
        )

        organization.refresh_from_db()
        assert not organization.links
        assert organization.parent is None


class TestAffiliate:
    def add(self, person, organization, **given):
        arguments = {"department": "", "start": "", "end": "", "primary": False}
        return Affiliating(person).affiliate(organization, **arguments | given)

    def test_a_confirmed_email_at_the_domain_makes_a_member(
        self, somebody, organization
    ):
        confirm(somebody, "somebody@example.org")
        AffiliationFactory(organization=organization, type=Type.OWNER)

        assert self.add(somebody, organization).type == Type.MEMBER

    def test_an_organization_with_no_managers_makes_a_member(
        self, somebody, organization
    ):
        AffiliationFactory(organization=organization, type=Type.MEMBER)
        AffiliationFactory(organization=organization, type=Type.OWNER, end_date="2020")

        assert self.add(somebody, organization).type == Type.MEMBER

    @pytest.mark.parametrize("manager", [Type.OWNER, Type.ADMIN])
    def test_a_manager_and_no_confirmed_email_makes_a_pending_one(
        self, somebody, organization, manager
    ):
        AffiliationFactory(organization=organization, type=manager)

        assert self.add(somebody, organization).type == Type.PENDING

    def test_the_department_and_dates_are_kept(self, somebody, organization):
        affiliation = self.add(
            somebody,
            organization,
            department="Section 4.8",
            start="2021-03",
            end="2023",
        )

        affiliation.refresh_from_db()
        assert affiliation.department == "Section 4.8"
        assert str(affiliation.start_date) == "2021-03"
        assert str(affiliation.end_date) == "2023"

    def test_a_first_current_affiliation_is_primary(self, somebody, organization):
        assert self.add(somebody, organization).is_primary is True

    def test_a_second_is_not_primary_unless_asked(self, somebody, organization):
        first = self.add(somebody, organization)

        second = self.add(somebody, OrganizationFactory())
        assert second.is_primary is False

        third = self.add(somebody, OrganizationFactory(), primary=True)
        first.refresh_from_db()
        assert (third.is_primary, first.is_primary) == (True, False)

    def test_a_person_with_only_ended_ones_gets_a_primary(self, somebody, organization):
        AffiliationFactory(person=somebody, end_date="2019")

        assert self.add(somebody, organization).is_primary is True

    @pytest.mark.parametrize("primary", [False, True])
    def test_an_ended_one_is_never_primary(self, somebody, organization, primary):
        affiliation = self.add(somebody, organization, end="2020", primary=primary)

        assert affiliation.is_primary is False

    @pytest.mark.parametrize("existing", [Type.PENDING, Type.MEMBER, Type.OWNER])
    def test_a_repeat_is_refused_and_nothing_changes(
        self, somebody, organization, existing
    ):
        held = AffiliationFactory(
            person=somebody, organization=organization, type=existing, is_primary=False
        )

        with pytest.raises(AffiliationRefused):
            self.add(somebody, organization, department="New", primary=True)

        held.refresh_from_db()
        assert somebody.affiliations.count() == 1
        assert (held.type, held.department, held.is_primary) == (existing, "", False)


class TestEnd:
    def test_it_sets_until_to_the_current_year_and_leaves_no_primary(self, somebody):
        primary = AffiliationFactory(person=somebody, is_primary=True)
        other = AffiliationFactory(person=somebody, is_primary=False)

        Affiliating(somebody).end(primary)

        primary.refresh_from_db()
        other.refresh_from_db()
        assert primary.end_display == str(timezone.now().year)
        assert primary.is_primary is False
        assert other.is_primary is False

    def test_an_ended_one_is_refused_and_keeps_its_until(self, somebody):
        ended = AffiliationFactory(person=somebody, end_date="2019-03")

        with pytest.raises(AffiliationRefused):
            Affiliating(somebody).end(ended)

        ended.refresh_from_db()
        assert str(ended.end_date) == "2019-03"

    def test_an_owner_is_refused_and_keeps_everything(self, somebody):
        owner = AffiliationFactory(person=somebody, type=Type.OWNER, is_primary=True)

        with pytest.raises(AffiliationRefused):
            Affiliating(somebody).end(owner)

        owner.refresh_from_db()
        assert owner.end_date is None
        assert owner.is_primary is True


class TestRemove:
    def test_it_deletes_the_affiliation(self, somebody):
        held = AffiliationFactory(person=somebody)

        Affiliating(somebody).remove(held)

        assert not somebody.affiliations.exists()

    def test_an_owner_is_refused(self, somebody):
        owner = AffiliationFactory(person=somebody, type=Type.OWNER)

        with pytest.raises(AffiliationRefused):
            Affiliating(somebody).remove(owner)

        assert somebody.affiliations.filter(pk=owner.pk).exists()


class TestMakePrimary:
    def test_it_makes_a_current_one_the_only_primary(self, somebody):
        first = AffiliationFactory(person=somebody, is_primary=True)
        second = AffiliationFactory(person=somebody)

        Affiliating(somebody).make_primary(second)

        first.refresh_from_db()
        second.refresh_from_db()
        assert (first.is_primary, second.is_primary) == (False, True)

    def test_an_ended_one_is_refused(self, somebody):
        ended = AffiliationFactory(person=somebody, end_date="2019")

        with pytest.raises(AffiliationRefused):
            Affiliating(somebody).make_primary(ended)

        ended.refresh_from_db()
        assert ended.is_primary is False


class TestSomebodyElsesAffiliation:
    @pytest.mark.parametrize("action", ["end", "remove", "make_primary"])
    def test_it_is_refused_and_unchanged(self, somebody, action):
        theirs = AffiliationFactory(is_primary=False)

        with pytest.raises(AffiliationRefused):
            getattr(Affiliating(somebody), action)(theirs)

        theirs.refresh_from_db()
        assert (theirs.end_date, theirs.is_primary) == (None, False)


class TestCreateOrganizationDetails:
    def create(self, person, **given):
        arguments = {"department": "", "start": "", "end": "", "primary": False}
        return Affiliating(person).create_organization(
            "Open Lab", "nonprofit", "Potsdam", **arguments | given
        )

    def test_the_owner_affiliation_keeps_the_department_and_start(self, somebody):
        organization = self.create(somebody, department="Data", start="2018-03")

        (owner,) = organization.affiliations.owners()
        assert owner.department == "Data"
        assert str(owner.start_date) == "2018-03"

    def test_the_first_current_affiliation_is_primary(self, somebody):
        organization = self.create(somebody)

        assert organization.affiliations.get(person=somebody).is_primary is True

    def test_a_later_one_is_primary_only_when_asked_and_then_the_only_one(
        self, somebody
    ):
        first = self.create(somebody)
        second = Affiliating(somebody).create_organization(
            "Second Lab",
            "other",
            "",
            department="",
            start="",
            end="",
            primary=False,
        )
        third = Affiliating(somebody).create_organization(
            "Third Lab", "other", "", department="", start="", end="", primary=True
        )

        primaries = list(somebody.affiliations.filter(is_primary=True))
        assert [a.organization for a in primaries] == [third]
        assert first.affiliations.get(person=somebody).is_primary is False
        assert second.affiliations.get(person=somebody).is_primary is False

    def test_an_end_date_is_refused_and_nothing_is_made(self, somebody):
        before = Organization.objects.count()

        with pytest.raises(AffiliationRefused):
            self.create(somebody, end="2020")

        assert Organization.objects.count() == before
        assert not somebody.affiliations.exists()
