"""The examples on the person, contributor, contribution, identifier and organization
reference pages run and give the values the pages quote."""

import pytest
from django.contrib.auth.models import Group
from django.contrib.gis.geos import Point
from reference import (
    contribution,
    contributor,
    contributor_identifier,
    organization,
    person,
)
from sediments.factories import SedimentSampleFactory

from fairdm.contrib.contributors.choices import AccountState, ContributionLevel
from fairdm.contrib.contributors.models import (
    Affiliation,
    Contribution,
    Contributor,
    ContributorIdentifier,
    Organization,
    Person,
)
from fairdm.core.vocabularies import CONTRIBUTOR_ROLES, ORCID
from fairdm.factories import (
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.portal_roles import PortalRoles
from fairdm.utils.choices import Visibility

COLLECTION = f"{CONTRIBUTOR_ROLES}/collection"


@pytest.fixture
def core():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


@pytest.fixture
def ada():
    return PersonFactory(name="Ada Lovelace", is_claimed=True)


@pytest.fixture
def gfz():
    return OrganizationFactory(
        name="GFZ Helmholtz Centre", city="Potsdam", country="DE"
    )


@pytest.mark.django_db
class TestPersonExamples:
    def test_a_person_signs_in_by_email(self):
        assert person.sign_in_field() == ("email", None)

    def test_a_ghost_cannot_sign_in_or_reset_a_password(self):
        assert person.ghost_account() == (AccountState.GHOST, False, False)

    def test_a_community_manager_edits_a_ghost_but_not_a_person_who_signs_in(self, ada):
        ghost = Person.objects.create_unclaimed("Grace", "Hopper")
        manager = PersonFactory(is_claimed=True)
        group, _ = Group.objects.get_or_create(name=PortalRoles.COMMUNITY_MANAGER.name)
        manager.groups.add(group)

        assert person.who_may_edit(ghost, manager, ada) == (False, True, False)

    def test_clearing_the_email_of_a_claimed_person_is_refused(self, ada):
        ada.email = "ada@example.org"

        assert person.claimed_without_email(ada) == {
            "email": ["Claimed users cannot remove their email address."]
        }

    def test_a_name_is_written_in_three_other_forms(self):
        assert person.name_forms() == ("Lovelace, Ada", "Lovelace, A.", "A. Lovelace")

    def test_the_primary_organization_and_its_place(self, ada, gfz):
        Affiliation.objects.create(
            person=ada, organization=gfz, type=1, is_primary=True
        )

        assert person.affiliations() == (gfz, "Potsdam, Germany")

    def test_the_completeness_of_a_profile(self, ada, gfz):
        ada.profile = "Mathematician."
        ada.save()
        Affiliation.objects.create(
            person=ada, organization=gfz, type=1, is_primary=True
        )

        assert person.profile_completeness(ada) == {
            "image": False,
            "orcid": False,
            "profile": True,
            "primary_affiliation": True,
            "links": False,
        }

    def test_the_manager_narrows_people_and_makes_a_ghost(self):
        ghosts, cards, name = person.queries()

        assert name == "Grace Hopper"
        assert [p.name for p in ghosts] == ["Grace Hopper"]
        assert "Grace Hopper" in [p.name for p in cards]


@pytest.mark.django_db
class TestContributorExamples:
    def test_a_query_returns_each_row_as_its_own_class(self, ada, gfz):
        found_person, found_organization = contributor.everyone()

        assert type(found_person) is Person
        assert type(found_organization) is Organization

    def test_the_identifier_starts_with_c_and_no_fetch_is_recorded(self, ada):
        uuid, status = contributor.identify(Contributor.objects.get(pk=ada.pk))

        assert (uuid[0], len(uuid), status) == ("c", 23, "")

    def test_the_class_attributes(self):
        assert contributor.class_attributes() == (False, "ROR")

    def test_the_addresses_of_a_person(self, ada):
        url, kind, editable = contributor.addresses(Contributor.objects.get(pk=ada.pk))

        assert url == f"/contributor/{ada.uuid}/"
        assert (kind, editable) == ("person", True)

    def test_only_web_links_are_displayed(self, ada):
        assert contributor.links_display(ada) == [
            {"url": "https://www.github.com/ada", "host": "github.com"}
        ]

    def test_the_default_identifier_is_the_orcid_identifier(self, ada):
        assert contributor.default_identifier() is None
        orcid = ContributorIdentifier.objects.create(
            related=ada, type_id=ORCID, value="0000-0002-1825-0097"
        )

        assert contributor.default_identifier() == orcid

    def test_a_failed_fetch_is_stored(self, ada):
        assert contributor.failed_fetch(ada) == "failed"

    def test_a_credit_shows_on_the_samples_of_the_contributor(self, ada, core):
        credited, samples = contributor.credit_a_core(ada, core)

        assert credited is True
        assert [sample.pk for sample in samples] == [core.pk]

    def test_the_credit_summaries_count_what_a_visitor_sees(self, ada, core):
        ada.add_to(core, roles=[COLLECTION])
        totals, roles, kind = contributor.credit_summaries(ada)

        assert totals == [{"singular": "sample", "plural": "samples", "count": 1}]
        assert roles == {"Collector": 1}
        assert kind == "sample"

    def test_the_public_schema_leaves_out_the_email(self, ada):
        assert contributor.public_schema_org(ada) is False


@pytest.mark.django_db
class TestContributionExamples:
    def test_the_levels_filter_at_least_edit(self, ada, core):
        credit = Contribution.add_to(ada, core)
        assert list(contribution.at_least_edit()) == []

        Contribution.objects.filter(pk=credit.pk).update(level=ContributionLevel.EDIT)

        assert list(contribution.at_least_edit()) == [credit]

    def test_a_person_starts_at_view_and_an_organization_has_no_level(
        self, ada, gfz, core
    ):
        level, affiliation, organization_level = contribution.credit_with_affiliation(
            ada, gfz, core
        )

        assert level == ContributionLevel.VIEW == 1
        assert affiliation == gfz
        assert organization_level is None

    def test_a_credit_knows_its_contributor(self, ada, core):
        Contribution.add_to(ada, core)
        is_person, url = contribution.read_a_credit()

        assert is_person is True
        assert url == ada.get_absolute_url()

    def test_the_manager_narrows_the_credits_of_a_record(self, ada, gfz, core):
        Contribution.add_to(ada, core, roles=[COLLECTION])
        Contribution.add_to(gfz, core)
        everyone, cited, by_role = contribution.narrow_credits(core)

        assert [c.contributor.pk for c in everyone] == [ada.pk]
        assert [c.contributor.pk for c in cited] == [ada.pk]
        assert [c.contributor.pk for c in by_role] == [ada.pk]


@pytest.mark.django_db
class TestContributorIdentifierExamples:
    def test_an_orcid_identifier_is_stored_for_the_person(self, ada):
        identifier = contributor_identifier.add_orcid(ada)

        assert identifier.related.pk == ada.pk
        assert identifier.type_id == ORCID
        assert identifier.value == "0000-0002-1825-0097"

    def test_an_orcid_resolves_to_the_registry(self, ada):
        contributor_identifier.add_orcid(ada)

        assert (
            contributor_identifier.resolver_address()
            == "https://orcid.org/0000-0002-1825-0097"
        )

    def test_a_second_identifier_of_one_type_is_refused(self, ada):
        contributor_identifier.add_orcid(ada)
        messages = contributor_identifier.second_of_a_type(ada)

        assert len(messages) == 1
        assert messages[0].startswith("This contributor already has an identifier")

    def test_a_refresh_with_nothing_due_queues_nothing(self):
        assert contributor_identifier.refresh() == 0

    def test_an_orcid_record_fills_a_blank_name(self):
        blank = Person(name="")

        assert contributor_identifier.fill_a_name(blank) == "Ada Lovelace"
        assert (blank.first_name, blank.last_name) == ("Ada", "Lovelace")


@pytest.mark.django_db
class TestOrganizationExamples:
    @pytest.fixture
    def uni(self):
        return OrganizationFactory(
            name="University of Potsdam",
            type="education",
            city="Potsdam",
            country="DE",
            location=Point(13.06, 52.39, srid=4326),
        )

    def test_the_summary_and_the_owner(self, uni, ada):
        Affiliation.objects.create(person=ada, organization=uni, type=3)

        assert organization.university() == ("Education · Potsdam, Germany", ada)

    def test_a_faculty_has_a_parent_and_a_type_filters(self, uni):
        OrganizationFactory(name="Faculty of Science", parent=uni)
        education, parent = organization.by_type_and_parent()

        assert list(education) == [uni]
        assert parent == uni

    def test_the_place_is_written_from_city_and_country(self, uni):
        assert organization.place() == (
            "Potsdam, Germany",
            "Education · Potsdam, Germany",
        )

    def test_the_hierarchy_names_the_parent_and_the_descendants(self, uni):
        faculty = OrganizationFactory(name="Faculty of Science", parent=uni)
        parent, descendants = organization.hierarchy()

        assert parent == uni
        assert descendants == {faculty.pk}

    def test_ownership_moves_to_a_member(self, gfz, ada):
        owner = PersonFactory(is_claimed=True)
        Affiliation.objects.create(person=owner, organization=gfz, type=3)
        Affiliation.objects.create(person=ada, organization=gfz, type=1)
        managed, new_owner = organization.hand_over(gfz, ada)

        assert (managed, new_owner) == (False, ada)
        assert gfz.is_managed_by(owner) is True

    def test_the_owner_may_manage_the_organization(self, gfz, ada):
        Affiliation.objects.create(person=ada, organization=gfz, type=3)

        assert organization.manage_permission(gfz) is True

    def test_an_address_matches_whole_domains_only(self, gfz):
        assert organization.email_domains() == (True, True, False, False)

    def test_the_public_projects_of_an_organization(self, gfz):
        owned = ProjectFactory(visibility=Visibility.PUBLIC, owner=gfz)

        assert list(organization.public_projects()) == [owned]

    def test_the_initials_come_from_the_name_and_ror_builds_a_record(self, monkeypatch):
        fetched = []
        monkeypatch.setattr(
            Organization,
            "from_ror",
            classmethod(lambda cls, ror: fetched.append(ror) or "fetched"),
        )

        assert organization.initials_and_ror() == ("GFZ", "fetched")
        assert fetched == ["https://ror.org/04aj4c181"]

    def test_the_location_lookups_find_an_organization_near_potsdam(self, uni):
        inside, close, nearest = organization.near_potsdam()

        assert list(inside) == [uni]
        assert list(close) == [uni]
        assert nearest > 0
