"""Tests for the organization picker's results for a signed-in person."""

from urllib.parse import parse_qs, urlsplit

import pytest
from django.urls import reverse

from fairdm.contrib.contributors.models import Affiliation
from fairdm.contrib.contributors.services import registries
from fairdm.contrib.contributors.services.registries import (
    Orcid,
    RegistryUnavailable,
    Ror,
    SearchLimitReached,
)
from fairdm.contrib.onboarding import picker
from fairdm.contrib.onboarding.picker import affiliation_results
from fairdm.core.vocabularies import ORCID, ROR
from fairdm.factories import (
    AffiliationFactory,
    ContributorIdentifierFactory,
    OrganizationFactory,
    PersonFactory,
)

pytestmark = pytest.mark.django_db

HERE = "/welcome/where-you-work/?x=1"
ORCID_ID = "0000-0002-1825-0097"


def ror_record(ror_id, name):
    return {
        "id": f"https://ror.org/{ror_id}",
        "shown_id": f"ror.org/{ror_id}",
        "name": name,
        "detail": "Bremen, Germany · Education",
        "place": "Bremen, Germany",
        "kind": "Education",
        "parent": "",
        "others": [],
        "domains": [],
    }


def orcid_row(name, ror="", **extra):
    return {
        "name": name,
        "ror": ror,
        "current": True,
        "start": "",
        "end": "",
        "department": "",
        **extra,
    }


def query_of(url):
    return {key: values[0] for key, values in parse_qs(urlsplit(url).query).items()}


def names_of(rows):
    return [row[0].name for row in rows]


@pytest.fixture
def person():
    return PersonFactory()


@pytest.fixture
def with_orcid(person):
    ContributorIdentifierFactory(related=person, type=ORCID, value=ORCID_ID)
    return person


@pytest.fixture
def orcid_says(monkeypatch):
    """Set what ORCID holds for the person's iD, and note each iD asked for."""
    asked = []

    def say(*rows):
        def affiliations(self, orcid_id):
            asked.append(orcid_id)
            return list(rows)

        monkeypatch.setattr(Orcid, "affiliations", affiliations)
        return asked

    say()
    return say


@pytest.fixture
def ror_says(monkeypatch):
    """Set what ROR finds, and note each search made."""
    searched = []

    def say(*records):
        def search(self, term):
            searched.append(term)
            return {"results": list(records), "more": False}

        monkeypatch.setattr(Ror, "search", search)
        return searched

    say()
    return say


class TestOrcidGroupWithoutRor:
    def test_a_name_the_portal_holds_points_at_that_organization(
        self, with_orcid, orcid_says, ror_says
    ):
        held = OrganizationFactory(name="Alfred Wegener Institute")
        orcid_says(orcid_row("Alfred Wegener Institute"))

        context = affiliation_results(with_orcid, "", HERE)

        assert query_of(context["orcid"][0]["url"])["org"] == str(held.uuid)

    def test_a_name_the_portal_does_not_hold_is_added_by_name(
        self, with_orcid, orcid_says, ror_says
    ):
        orcid_says(orcid_row("Open Lab"))

        context = affiliation_results(with_orcid, "", HERE)

        address = query_of(context["orcid"][0]["url"])
        assert address["org_name"] == "Open Lab"
        assert "org" not in address


class TestOrcidGroup:
    def test_it_lists_the_organizations_the_person_lacks_with_their_details(
        self, with_orcid, orcid_says, ror_says
    ):
        held = OrganizationFactory(name="Held University")
        ContributorIdentifierFactory(
            related=held, type=ROR, value="https://ror.org/02nr0ka47"
        )
        AffiliationFactory(person=with_orcid, organization=held)
        named = OrganizationFactory(name="Named Institute")
        AffiliationFactory(person=with_orcid, organization=named)
        asked = orcid_says(
            orcid_row("Held University Bremen", ror="02nr0ka47"),
            orcid_row("Named Institute", ror=""),
            orcid_row(
                "Lacked College",
                ror="03yrm5c26",
                start="2019-05",
                end="2021",
                department="Geology",
            ),
        )

        context = affiliation_results(with_orcid, "", HERE)

        assert asked == [ORCID_ID]
        assert [entry["name"] for entry in context["orcid"]] == ["Lacked College"]
        address = query_of(context["orcid"][0]["url"])
        assert address == {
            "x": "1",
            "stage": "details",
            "ror": "03yrm5c26",
            "start": "2019-05",
            "end": "2021",
            "department": "Geology",
        }
        assert context["orcid"][0]["url"].startswith(HERE + "&")

    def test_the_typed_query_narrows_it(self, with_orcid, orcid_says, ror_says):
        orcid_says(orcid_row("Alpha Institute"), orcid_row("Beta College"))

        context = affiliation_results(with_orcid, "beta", HERE)

        assert [entry["name"] for entry in context["orcid"]] == ["Beta College"]

    def test_a_person_without_a_valid_iD_gets_no_group_and_no_request(
        self, person, orcid_says, ror_says
    ):
        asked = orcid_says(orcid_row("Alpha Institute"))
        assert affiliation_results(person, "", HERE)["orcid"] == []

        ContributorIdentifierFactory(related=person, type=ORCID, value="not-an-iD")

        assert affiliation_results(person, "", HERE)["orcid"] == []
        assert asked == []


class TestPortalOrganizations:
    def test_they_are_narrowed_by_name_and_by_another_name(self, person, ror_says):
        OrganizationFactory(name="Alpine Research")
        OrganizationFactory(name="Coastal Studies")
        aliased = OrganizationFactory(
            name="Universität Bremen", alternative_names=["University of Bremen"]
        )
        ContributorIdentifierFactory(
            related=aliased, type=ROR, value="https://ror.org/04ers2y35"
        )

        by_name = affiliation_results(person, "alpine", HERE)["others"]
        by_alias = affiliation_results(person, "university of", HERE)["others"]

        assert names_of(by_name) == ["Alpine Research"]
        assert names_of(by_alias) == ["Universität Bremen"]

    def test_they_leave_out_the_persons_own_and_lead_to_their_details(
        self, person, ror_says
    ):
        own = OrganizationFactory(name="Own Institute")
        AffiliationFactory(person=person, organization=own)
        other = OrganizationFactory(name="Other Institute")

        rows = affiliation_results(person, "", HERE)["others"]

        assert names_of(rows) == ["Other Institute"]
        assert query_of(rows[0][1]) == {
            "x": "1",
            "stage": "details",
            "org": str(other.uuid),
        }

    def test_an_organization_held_under_an_ORCID_rows_ROR_ID_is_left_out(
        self, with_orcid, orcid_says, ror_says
    ):
        twin = OrganizationFactory(name="Twin Institute")
        ContributorIdentifierFactory(
            related=twin, type=ROR, value="https://ror.org/03yrm5c26"
        )
        OrganizationFactory(name="Plain Institute")
        orcid_says(orcid_row("Twin", ror="03yrm5c26"))

        context = affiliation_results(with_orcid, "", HERE)

        assert names_of(context["others"]) == ["Plain Institute"]
        assert [entry["name"] for entry in context["orcid"]] == ["Twin"]

    def test_no_more_than_the_tabs_cap_are_listed(self, person, ror_says):
        OrganizationFactory.create_batch(picker.PORTAL_RESULTS + 1)

        rows = affiliation_results(person, "", HERE)["others"]

        assert len(rows) == picker.PORTAL_RESULTS


class TestRorGroup:
    def test_it_is_asked_only_from_three_characters_and_counted_first(
        self, person, ror_says, monkeypatch
    ):
        searched = ror_says(ror_record("03yrm5c26", "Bremen Institute"))
        counted = []
        monkeypatch.setattr(picker, "count_search", counted.append)

        short = affiliation_results(person, "br", HERE)
        assert (searched, counted, short["ror"]) == ([], [], [])

        context = affiliation_results(person, "bre", HERE)

        assert searched == ["bre"]
        assert counted == [person]
        row = context["ror"][0]
        assert row["name"] == "Bremen Institute"
        assert row["detail"] == "Bremen, Germany"
        assert row["initials"]
        assert query_of(row["url"]) == {
            "x": "1",
            "stage": "details",
            "ror": "03yrm5c26",
        }

    def test_it_leaves_out_what_the_portal_holds_or_the_ORCID_group_lists(
        self, with_orcid, orcid_says, ror_says
    ):
        held = OrganizationFactory(name="Held College")
        ContributorIdentifierFactory(
            related=held, type=ROR, value="https://ror.org/02nr0ka47"
        )
        orcid_says(orcid_row("Listed College", ror="03yrm5c26"))
        ror_says(
            ror_record("02nr0ka47", "Held College"),
            ror_record("03yrm5c26", "Listed College"),
            ror_record("04ers2y35", "Fresh College"),
        )

        context = affiliation_results(with_orcid, "college", HERE)

        assert [row["name"] for row in context["ror"]] == ["Fresh College"]
        assert context["ror_unavailable"] is False

    @pytest.mark.parametrize(
        "failure", [RegistryUnavailable("down"), SearchLimitReached("too often")]
    )
    def test_a_registry_that_cannot_answer_leaves_the_rest(
        self, person, ror_says, monkeypatch, failure
    ):
        OrganizationFactory(name="Bremen Portal Institute")

        def refuse(user):
            raise failure

        monkeypatch.setattr(picker, "count_search", refuse)

        context = affiliation_results(person, "bremen", HERE)

        assert context["ror_unavailable"] is True
        assert context["ror"] == []
        assert names_of(context["others"]) == ["Bremen Portal Institute"]
        assert context["new_row"]

    def test_a_search_that_fails_after_counting_is_unavailable_too(
        self, person, monkeypatch
    ):
        def fail(self, term):
            raise RegistryUnavailable("down")

        monkeypatch.setattr(Ror, "search", fail)
        monkeypatch.setattr(registries, "SEARCHES_PER_MINUTE", 100)

        context = affiliation_results(person, "bremen", HERE)

        assert context["ror_unavailable"] is True


class TestAddByName:
    def test_a_typed_name_no_listed_organization_carries_is_offered(
        self, person, ror_says
    ):
        context = affiliation_results(person, "Our Lab", HERE)

        assert query_of(context["new_row"]["url"]) == {
            "x": "1",
            "stage": "details",
            "org_name": "Our Lab",
        }

    def test_it_is_not_offered_for_a_name_a_listed_organization_carries(
        self, person, ror_says
    ):
        OrganizationFactory(name="Our Lab")
        ror_says(ror_record("03yrm5c26", "Ror Lab"))

        assert "new_row" not in affiliation_results(person, "our lab", HERE)
        assert "new_row" not in affiliation_results(person, "ror lab", HERE)

    def test_it_is_not_offered_for_one_character_or_nothing(self, person, ror_says):
        assert "new_row" not in affiliation_results(person, "", HERE)
        assert "new_row" not in affiliation_results(person, "x", HERE)


class TestContext:
    def test_it_carries_the_query_and_what_the_component_reads(self, person, ror_says):
        context = affiliation_results(person, "lab", HERE)

        assert context["query"] == "lab"


def new_address():
    return reverse("onboarding:organization-new")


def organization_results(person, query, **options):
    return picker.organization_results(person, query, HERE, **options)


class TestOrganizationPicker:
    def test_it_has_no_orcid_group_and_never_asks_orcid(
        self, with_orcid, orcid_says, ror_says
    ):
        asked = orcid_says(orcid_row("Open Lab"))

        context = organization_results(with_orcid, "")

        assert context["orcid"] == []
        assert asked == []

    def test_the_persons_own_organizations_are_listed_with_the_others(
        self, person, ror_says
    ):
        own = OrganizationFactory(name="Own Institute")
        AffiliationFactory(person=person, organization=own)
        other = OrganizationFactory(name="Other Institute")

        context = organization_results(person, "institute")

        assert set(names_of(context["others"])) >= {own.name, other.name}
        assert not context.get("theirs")

    def test_a_portal_row_leads_to_the_pick_address_of_its_organization(
        self, person, ror_says
    ):
        held = OrganizationFactory(name="Alfred Wegener Institute")

        context = organization_results(person, "wegener")

        address = context["others"][0][1]
        assert urlsplit(address).path == reverse("onboarding:organization-pick")
        assert query_of(address) == {"org": str(held.uuid)}

    def test_a_registry_row_leads_to_the_pick_address_with_the_registry_id(
        self, person, ror_says
    ):
        ror_says(ror_record("04z8jg394", "GFZ Helmholtz Centre"))

        context = organization_results(person, "gfz")

        address = context["ror"][0]["url"]
        assert urlsplit(address).path == reverse("onboarding:organization-pick")
        assert query_of(address) == {"ror": "04z8jg394"}

    def test_a_name_that_matches_nothing_gets_a_new_row_with_the_name(
        self, person, ror_says
    ):
        context = organization_results(person, "Open Water Lab")

        address = context["new_row"]["url"]
        assert urlsplit(address).path == new_address()
        assert query_of(address) == {"name": "Open Water Lab"}

    def test_a_name_the_portal_holds_gets_no_new_row(self, person, ror_says):
        OrganizationFactory(name="Open Water Lab")

        context = organization_results(person, "Open Water Lab")

        assert "new_row" not in context

    def test_with_the_parent_option_rows_ask_for_the_chosen_parent(
        self, person, ror_says
    ):
        held = OrganizationFactory(name="Alfred Wegener Institute")
        ror_says(ror_record("04z8jg394", "Alfred Wegener Centre"))

        context = organization_results(person, "alfred", parent=True)

        portal = context["others"][0][1]
        registry = context["ror"][0]["url"]
        assert urlsplit(portal).path == new_address()
        assert query_of(portal) == {"stage": "parent", "parent": f"org:{held.uuid}"}
        assert query_of(registry) == {"stage": "parent", "parent": "ror:04z8jg394"}
        assert "new_row" not in context


class TestOrganizationPickerRegistryRows:
    def test_a_row_lists_what_the_registry_knows_in_the_order_of_a_portal_row(
        self, person, ror_says
    ):
        ror_says(
            {
                **ror_record("04z8jg394", "GFZ Potsdam"),
                "parent": "Helmholtz Association",
                "others": ["GFZ", "Helmholtz Centre Potsdam"],
            }
        )

        row = organization_results(person, "gfz")["ror"][0]

        assert row["detail"] == (
            "Bremen, Germany · Education · part of Helmholtz Association"
            " · also GFZ, Helmholtz Centre Potsdam"
        )

    def test_a_row_with_no_parent_and_no_other_names_has_only_its_place_and_kind(
        self, person, ror_says
    ):
        ror_says(ror_record("04z8jg394", "GFZ Potsdam"))

        row = organization_results(person, "gfz")["ror"][0]

        assert row["detail"] == "Bremen, Germany · Education"


class TestOrganizationPickerBeforeTyping:
    def test_nothing_is_listed_until_something_is_typed(self, person, ror_says):
        OrganizationFactory(name="Alfred Wegener Institute")

        context = organization_results(person, "")

        assert context["others"] == []
        assert context["portal"] == []
        assert context["ror"] == []
        assert "new_row" not in context


class TestOrganizationPickerPortalRows:
    def test_a_row_says_whether_the_organization_has_managers(self, person, ror_says):
        managed = OrganizationFactory(name="Wegener Managed")
        AffiliationFactory(organization=managed, type=Affiliation.MembershipType.OWNER)
        OrganizationFactory(name="Wegener Unmanaged")

        context = organization_results(person, "wegener")

        assert {
            row["organization"].name: row["managed"] for row in context["portal"]
        } == {
            "Wegener Managed": True,
            "Wegener Unmanaged": False,
        }

    def test_a_row_carries_the_address_of_its_pick(self, person, ror_says):
        held = OrganizationFactory(name="Alfred Wegener Institute")

        context = organization_results(person, "wegener")

        row = context["portal"][0]
        assert row["organization"] == held
        assert query_of(row["url"]) == {"org": str(held.uuid)}

    def test_a_row_names_its_parent_and_its_registry_id(self, person, ror_says):
        parent = OrganizationFactory(name="Helmholtz Association")
        held = OrganizationFactory(name="Alfred Wegener Institute", parent=parent)
        ContributorIdentifierFactory(
            related=held, type=ROR, value="https://ror.org/032e6b942"
        )

        facts = organization_results(person, "wegener")["portal"][0]["facts"]

        assert "Helmholtz Association" in facts
        assert "ROR 032e6b942" in facts
