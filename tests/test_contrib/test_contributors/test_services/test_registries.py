"""Tests for the ORCID and ROR lookups, with ``requests.get`` replaced.

The replaced responses are trimmed copies of what each endpoint returned when recorded, kept in
``recorded/`` beside the contributor tests. Nothing here reaches the network.
"""

import copy
from types import SimpleNamespace

import pytest
import requests
from django.core.cache import cache
from django.utils import translation

from fairdm.contrib.contributors.choices import AccountState
from fairdm.contrib.contributors.models import (
    ContributorIdentifier,
    Organization,
    Person,
)
from fairdm.contrib.contributors.services.registries import (
    SEARCHES_PER_MINUTE,
    Orcid,
    RegistryUnavailable,
    Ror,
    SearchLimitReached,
    ask,
    count_search,
)
from fairdm.core.vocabularies import IDENTIFIER_TYPES
from fairdm.factories import (
    ContributorIdentifierFactory,
    OrganizationFactory,
    PersonFactory,
)

ORCID_SEARCH = "https://pub.orcid.org/v3.0/expanded-search/"
ROR_SEARCH = "https://api.ror.org/v2/organizations"
JOSIAH = "0000-0002-1825-0097"
GFZ = "04z8jg394"
NOT_REACHED = [
    pytest.param(requests.Timeout("slow"), 200, id="timeout"),
    pytest.param(requests.ConnectionError("down"), 200, id="connection-error"),
    pytest.param(None, 500, id="server-error"),
    pytest.param(None, 429, id="rate-limited"),
]


def orcid_record_address(orcid_id):
    return f"https://pub.orcid.org/v3.0/{orcid_id}/record"


def ror_record_address(ror_id):
    return f"https://api.ror.org/v2/organizations/{ror_id}"


@pytest.fixture
def keeping_cache(settings):
    """Give the test a cache that keeps what it is given, emptied before and after.

    ``settings`` puts the configured cache back afterwards.
    """
    settings.CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "registries",
        }
    }
    cache.clear()
    yield
    cache.clear()


class TestAsk:
    """Every lookup goes through ``ask``, so a registry that fails is shown here."""

    ADDRESS = "https://registry.example/lookup"

    @pytest.mark.parametrize(("error", "status"), NOT_REACHED)
    def test_a_registry_that_cannot_be_reached_raises(
        self, registry_network, error, status
    ):
        if error is not None:
            registry_network.fail(self.ADDRESS, error)
        else:
            registry_network.answer(
                self.ADDRESS, {"errors": ["Service unavailable"]}, status=status
            )

        with pytest.raises(RegistryUnavailable):
            ask(self.ADDRESS, lambda body: body)

    def test_an_answer_that_is_not_json_raises(self, registry_network):
        registry_network.answer(self.ADDRESS, ValueError("not json"))

        with pytest.raises(RegistryUnavailable):
            ask(self.ADDRESS, lambda body: body)

    def test_the_request_carries_a_timeout(self, registry_network):
        registry_network.answer(self.ADDRESS, {})

        ask(self.ADDRESS, lambda body: body)

        assert registry_network.calls[0].timeout > 0


@pytest.mark.django_db
class TestSearchOrcid:
    def test_a_name_returns_what_the_template_reads(self, registry_network, recorded):
        registry_network.answer(ORCID_SEARCH, recorded("orcid-search"))

        found = Orcid().search("Carberry")

        results = found["results"]
        assert [r["id"] for r in results] == [
            "0000-0002-1825-0097",
            "0000-0002-9770-3460",
            "0000-0001-8121-2010",
        ]
        josiah = results[0]
        assert josiah["shown_id"] == JOSIAH
        assert josiah["name"] == "Josiah Carberry"
        assert (josiah["given"], josiah["family"]) == ("Josiah", "Carberry")
        assert josiah["employer"] == "Brown University"
        assert "Brown University" in josiah["detail"]
        assert results[2]["employer"] == ""
        assert results[2]["detail"]

    def test_the_name_goes_in_the_parameters_as_a_phrase_with_a_limit(
        self, registry_network, recorded
    ):
        registry_network.answer(ORCID_SEARCH, recorded("orcid-search"))

        Orcid().search("Carberry & rows=1000")

        (call,) = registry_network.calls
        assert call.url == ORCID_SEARCH
        assert call.params["q"] == 'given-and-family-names:"Carberry rows 1000"'
        assert 0 < call.params["rows"] <= 25
        assert call.headers["Accept"] == "application/json"

    def test_a_name_nobody_has_as_a_phrase_is_asked_again_with_every_word(
        self, registry_network, recorded
    ):
        registry_network.answer(
            ORCID_SEARCH,
            {"expanded-result": [], "num-found": 0},
            when={"q": 'given-and-family-names:"Carberry Jo"'},
        )
        registry_network.answer(
            ORCID_SEARCH,
            recorded("orcid-search"),
            when={"q": 'given-and-family-names:("Carberry" AND Jo*)'},
        )

        found = Orcid().search("Carberry Jo")

        assert [call.params["q"] for call in registry_network.calls] == [
            'given-and-family-names:"Carberry Jo"',
            'given-and-family-names:("Carberry" AND Jo*)',
        ]
        assert found["results"]

    def test_an_affiliation_narrows_the_name_to_people_with_that_organization(
        self, registry_network, recorded
    ):
        registry_network.answer(ORCID_SEARCH, recorded("orcid-search"))

        Orcid().search("Josiah Carberry", affiliation="Brown Uni")

        (call,) = registry_network.calls
        assert call.params["q"] == (
            'given-and-family-names:"Josiah Carberry"'
            ' AND affiliation-org-name:("Brown" AND Uni*)'
        )

    def test_an_orcid_id_searches_by_identifier(self, registry_network, recorded):
        registry_network.answer(ORCID_SEARCH, recorded("orcid-search-by-id"))

        found = Orcid().search(JOSIAH)

        assert registry_network.calls[0].params["q"] == f"orcid:{JOSIAH}"
        assert [r["id"] for r in found["results"]] == [JOSIAH]
        assert found["more"] is False

    def test_an_orcid_address_searches_by_identifier(self, registry_network, recorded):
        registry_network.answer(ORCID_SEARCH, recorded("orcid-search-by-id"))

        Orcid().search(f" https://orcid.org/{JOSIAH} ")

        assert registry_network.calls[0].params["q"] == f"orcid:{JOSIAH}"

    def test_part_of_an_identifier_searches_by_name(self, registry_network, recorded):
        registry_network.answer(ORCID_SEARCH, recorded("orcid-search"))

        Orcid().search("0000-0002-1825")

        assert registry_network.calls[0].params["q"] == (
            'given-and-family-names:"0000-0002-1825"'
        )

    def test_a_record_with_no_public_name_is_left_out(self, registry_network, recorded):
        body = recorded("orcid-search")
        body["expanded-result"][1]["given-names"] = None
        body["expanded-result"][1]["family-names"] = None
        registry_network.answer(ORCID_SEARCH, body)

        found = Orcid().search("Carberry")

        assert [r["id"] for r in found["results"]] == [
            "0000-0002-1825-0097",
            "0000-0001-8121-2010",
        ]

    def test_a_person_with_only_a_given_name_can_be_chosen(
        self, registry_network, recorded
    ):
        body = recorded("orcid-search")
        body["expanded-result"][2]["family-names"] = None
        registry_network.answer(ORCID_SEARCH, body)

        found = Orcid().search("Trent")

        trent = found["results"][2]
        assert (trent["given"], trent["family"], trent["name"]) == (
            "Trent",
            "",
            "Trent",
        )

    def test_nothing_found_gives_no_results_and_no_flag(self, registry_network):
        registry_network.answer(ORCID_SEARCH, {"expanded-result": None, "num-found": 0})

        found = Orcid().search("Nobody")

        assert found == {"results": [], "more": False}

    def test_more_matches_than_are_returned_set_the_flag(
        self, registry_network, recorded
    ):
        registry_network.answer(ORCID_SEARCH, recorded("orcid-search"))

        found = Orcid().search("Carberry")

        assert len(found["results"]) == 3
        assert found["more"] is True

    def test_every_match_returned_leaves_the_flag_down(
        self, registry_network, recorded
    ):
        body = recorded("orcid-search")
        body["num-found"] = 3
        registry_network.answer(ORCID_SEARCH, body)

        assert Orcid().search("Carberry")["more"] is False

    def test_a_registry_that_returns_more_than_the_limit_is_cut_at_the_limit(
        self, registry_network, recorded
    ):
        body = recorded("orcid-search")
        body["expanded-result"] = body["expanded-result"] * 10
        body["num-found"] = 30
        registry_network.answer(ORCID_SEARCH, body)

        found = Orcid().search("Carberry")

        assert len(found["results"]) <= registry_network.calls[0].params["rows"]
        assert found["more"] is True

    @pytest.mark.parametrize(
        "body",
        [
            pytest.param(["not", "an", "object"], id="a-list"),
            pytest.param({"unexpected": True}, id="unexpected-keys"),
            pytest.param({"expanded-result": [None], "num-found": 1}, id="null-entry"),
        ],
    )
    def test_an_answer_that_cannot_be_read_raises(self, registry_network, body):
        registry_network.answer(ORCID_SEARCH, body)

        with pytest.raises(RegistryUnavailable):
            Orcid().search("Carberry")


@pytest.mark.django_db
class TestFetchOrcid:
    def test_a_record_is_fetched_by_identifier(self, registry_network, recorded):
        registry_network.answer(orcid_record_address(JOSIAH), recorded("orcid-record"))

        record = Orcid().fetch(JOSIAH)

        (call,) = registry_network.calls
        assert call.url == orcid_record_address(JOSIAH)
        assert call.headers["Accept"] == "application/json"
        assert record["id"] == JOSIAH
        assert record["shown_id"] == JOSIAH
        assert record["name"] == "Josiah Carberry"
        assert (record["given"], record["family"]) == ("Josiah", "Carberry")
        assert record["employer"] in {"Brown University", "Wesleyan University"}
        assert record["employer"] in record["detail"]

    def test_an_orcid_address_is_taken_for_its_identifier(
        self, registry_network, recorded
    ):
        registry_network.answer(orcid_record_address(JOSIAH), recorded("orcid-record"))

        record = Orcid().fetch(f"https://orcid.org/{JOSIAH}")

        assert record["id"] == JOSIAH

    def test_a_record_with_no_current_employment_has_no_employer(
        self, registry_network, recorded
    ):
        body = recorded("orcid-record")
        for group in body["activities-summary"]["employments"]["affiliation-group"]:
            for summary in group["summaries"]:
                summary["employment-summary"]["end-date"] = {"year": {"value": "1990"}}
        registry_network.answer(orcid_record_address(JOSIAH), body)

        record = Orcid().fetch(JOSIAH)

        assert record["employer"] == ""
        assert record["detail"]

    @pytest.mark.parametrize(
        "identifier",
        [
            "Josiah Carberry",
            f"{JOSIAH}\n",
            f"https://evil.example/{JOSIAH}",
        ],
    )
    def test_a_malformed_identifier_makes_no_request(
        self, registry_network, identifier
    ):
        record = Orcid().fetch(identifier)

        assert record is None
        assert registry_network.calls == []

    def test_an_identifier_ending_in_x_is_well_formed(self, registry_network, recorded):
        body = recorded("orcid-record")
        registry_network.answer(orcid_record_address("0000-0002-9079-593X"), body)

        Orcid().fetch("0000-0002-9079-593X")

        assert len(registry_network.calls) == 1

    def test_an_identifier_orcid_does_not_know_gives_nothing(self, registry_network):
        registry_network.answer(
            orcid_record_address(JOSIAH), {"error": "not found"}, status=404
        )

        assert Orcid().fetch(JOSIAH) is None

    def test_a_record_with_no_public_name_gives_nothing(
        self, registry_network, recorded
    ):
        body = recorded("orcid-record")
        body["person"]["name"] = None
        registry_network.answer(orcid_record_address(JOSIAH), body)

        assert Orcid().fetch(JOSIAH) is None

    def test_an_answer_that_cannot_be_read_raises(self, registry_network):
        registry_network.answer(orcid_record_address(JOSIAH), ["not", "a", "record"])

        with pytest.raises(RegistryUnavailable):
            Orcid().fetch(JOSIAH)


@pytest.mark.django_db
class TestSearchRor:
    def test_a_name_returns_what_the_template_reads(self, registry_network, recorded):
        registry_network.answer(ROR_SEARCH, recorded("ror-search"))

        found = Ror().search("Potsdam")

        results = found["results"]
        assert [r["id"] for r in results] == [
            "https://ror.org/04z8jg394",
            "https://ror.org/032qgrc76",
            "https://ror.org/017bbsh25",
            "https://ror.org/03e8s1d88",
            "https://ror.org/03bnmw459",
        ]
        gfz = results[0]
        assert gfz["shown_id"] == "ror.org/04z8jg394"
        assert gfz["name"] == "GFZ Helmholtz Centre for Geosciences"
        assert "Potsdam" in gfz["detail"]
        assert "Germany" in gfz["detail"]
        assert results[1]["name"] == "State University of New York at Potsdam"
        assert "Berlin" in results[2]["detail"]

    def test_a_result_carries_its_place_kind_parent_and_other_names(
        self, registry_network, recorded
    ):
        registry_network.answer(ROR_SEARCH, recorded("ror-search"))

        gfz = Ror().search("Potsdam")["results"][0]

        assert gfz["detail"] == f"{gfz['place']} · {gfz['kind']}"
        assert gfz["parent"] == "Helmholtz Association of German Research Centres"
        assert gfz["others"] == [
            "Helmholtz Centre Potsdam - GFZ German Research Centre for Geosciences",
            "Helmholtz-Zentrum Potsdam - Deutsches GeoForschungsZentrum GFZ",
            "GFZ",
        ]

    def test_the_term_goes_in_the_parameters(self, registry_network, recorded):
        registry_network.answer(ROR_SEARCH, recorded("ror-search"))

        Ror().search("Potsdam/../04z8jg394?x=1")

        (call,) = registry_network.calls
        assert call.url == ROR_SEARCH
        assert call.params["query"] == "Potsdam/../04z8jg394?x=1"

    @pytest.mark.parametrize(
        "term", [GFZ, f"https://ror.org/{GFZ}", f" https://ror.org/{GFZ} "]
    )
    def test_a_ror_id_searches_by_identifier(self, registry_network, recorded, term):
        registry_network.answer(ror_record_address(GFZ), recorded("ror-record"))

        found = Ror().search(term)

        assert [call.url for call in registry_network.calls] == [
            ror_record_address(GFZ)
        ]
        assert [r["id"] for r in found["results"]] == [f"https://ror.org/{GFZ}"]
        assert found["more"] is False

    def test_a_ror_id_nobody_holds_finds_nothing(self, registry_network, recorded):
        registry_network.answer(ror_record_address(GFZ), recorded("ror-missing"), 404)

        assert Ror().search(GFZ) == {"results": [], "more": False}

    def test_a_withdrawn_organization_is_left_out(self, registry_network, recorded):
        body = recorded("ror-search")
        body["items"][1]["status"] = "withdrawn"
        body["items"][2]["status"] = "inactive"
        registry_network.answer(ROR_SEARCH, body)

        found = Ror().search("Potsdam")

        assert [r["id"] for r in found["results"]] == [
            "https://ror.org/04z8jg394",
            "https://ror.org/03e8s1d88",
            "https://ror.org/03bnmw459",
        ]

    def test_a_withdrawn_organization_found_by_its_id_is_left_out(
        self, registry_network, recorded
    ):
        body = recorded("ror-record")
        body["status"] = "withdrawn"
        registry_network.answer(ror_record_address(GFZ), body)

        assert Ror().search(GFZ)["results"] == []

    def test_an_organization_with_no_display_name_is_left_out(
        self, registry_network, recorded
    ):
        body = recorded("ror-search")
        for name in body["items"][0]["names"]:
            name["types"] = [t for t in name["types"] if t != "ror_display"]
        registry_network.answer(ROR_SEARCH, body)

        found = Ror().search("Potsdam")

        assert "https://ror.org/04z8jg394" not in [r["id"] for r in found["results"]]

    def test_more_matches_than_are_returned_set_the_flag(
        self, registry_network, recorded
    ):
        body = recorded("ror-search")
        body["number_of_results"] = 214
        registry_network.answer(ROR_SEARCH, body)

        assert Ror().search("Potsdam")["more"] is True

    def test_every_match_returned_leaves_the_flag_down(
        self, registry_network, recorded
    ):
        registry_network.answer(ROR_SEARCH, recorded("ror-search"))

        assert Ror().search("Potsdam")["more"] is False

    def test_a_page_longer_than_the_limit_is_cut_and_sets_the_flag(
        self, registry_network, recorded
    ):
        body = recorded("ror-search")
        body["items"] = [copy.deepcopy(body["items"][0]) for _ in range(30)]
        body["number_of_results"] = 30
        registry_network.answer(ROR_SEARCH, body)

        found = Ror().search("Potsdam")

        assert 0 < len(found["results"]) < 30
        assert found["more"] is True

    @pytest.mark.parametrize(
        "body",
        [
            pytest.param(["not", "an", "object"], id="a-list"),
            pytest.param({"unexpected": True}, id="unexpected-keys"),
        ],
    )
    def test_an_answer_that_cannot_be_read_raises(self, registry_network, body):
        registry_network.answer(ROR_SEARCH, body)

        with pytest.raises(RegistryUnavailable):
            Ror().search("Potsdam")


@pytest.mark.django_db
class TestFetchRor:
    def test_a_record_is_fetched_by_identifier(self, registry_network, recorded):
        registry_network.answer(ror_record_address(GFZ), recorded("ror-record"))

        record = Ror().fetch(GFZ)

        (call,) = registry_network.calls
        assert call.url == ror_record_address(GFZ)
        assert record["id"] == f"https://ror.org/{GFZ}"
        assert record["shown_id"] == f"ror.org/{GFZ}"
        assert record["name"] == "GFZ Helmholtz Centre for Geosciences"

    def test_a_ror_address_is_taken_for_its_identifier(
        self, registry_network, recorded
    ):
        registry_network.answer(ror_record_address(GFZ), recorded("ror-record"))

        record = Ror().fetch(f"https://ror.org/{GFZ}")

        assert record["id"] == f"https://ror.org/{GFZ}"

    @pytest.mark.parametrize(
        "identifier",
        [
            "GFZ Helmholtz",
            f"https://ror.org/{GFZ}/extra",
            f"https://evil.example/{GFZ}",
        ],
    )
    def test_a_malformed_identifier_makes_no_request(
        self, registry_network, identifier
    ):
        record = Ror().fetch(identifier)

        assert record is None
        assert registry_network.calls == []

    def test_an_identifier_ror_does_not_know_gives_nothing(
        self, registry_network, recorded
    ):
        registry_network.answer(ror_record_address(GFZ), recorded("ror-missing"), 404)

        assert Ror().fetch(GFZ) is None

    def test_a_withdrawn_organization_gives_nothing(self, registry_network, recorded):
        body = recorded("ror-record")
        body["status"] = "withdrawn"
        registry_network.answer(ror_record_address(GFZ), body)

        assert Ror().fetch(GFZ) is None


@pytest.mark.django_db
class TestRorDomains:
    def test_a_record_carries_the_domains_ror_lists(self, registry_network, recorded):
        registry_network.answer(ror_record_address(GFZ), recorded("ror-record"))

        assert Ror().fetch(GFZ)["domains"] == ["gfz-potsdam.de", "gfz.de"]

    def test_domains_are_lower_case(self, registry_network, recorded):
        body = recorded("ror-record")
        body["domains"] = ["GFZ.de"]
        registry_network.answer(ror_record_address(GFZ), body)

        assert Ror().fetch(GFZ)["domains"] == ["gfz.de"]

    @pytest.mark.parametrize("listed", [None, []])
    def test_a_record_listing_none_has_an_empty_list(
        self, registry_network, recorded, listed
    ):
        body = recorded("ror-record")
        body["domains"] = listed
        registry_network.answer(ror_record_address(GFZ), body)

        assert Ror().fetch(GFZ)["domains"] == []


@pytest.mark.django_db
class TestRorData:
    def test_the_raw_record_is_returned(self, registry_network, recorded):
        registry_network.answer(ror_record_address(GFZ), recorded("ror-record"))

        data = Ror().data(GFZ)

        assert data["id"] == f"https://ror.org/{GFZ}"
        assert data["domains"] == ["gfz-potsdam.de", "gfz.de"]
        assert "names" in data

    def test_an_identifier_ror_does_not_know_gives_nothing(
        self, registry_network, recorded
    ):
        registry_network.answer(ror_record_address(GFZ), recorded("ror-missing"), 404)

        assert Ror().data(GFZ) is None

    def test_a_malformed_identifier_makes_no_request(self, registry_network):
        assert Ror().data("not-a-ror-id") is None
        assert registry_network.calls == []

    def test_an_unreachable_registry_raises(self, registry_network):
        registry_network.fail(ror_record_address(GFZ), requests.Timeout("slow"))

        with pytest.raises(RegistryUnavailable):
            Ror().data(GFZ)

    @pytest.mark.usefixtures("keeping_cache")
    def test_fetch_and_data_share_one_request(self, registry_network, recorded):
        registry_network.answer(ror_record_address(GFZ), recorded("ror-record"))

        Ror().data(GFZ)
        Ror().fetch(GFZ)

        assert len(registry_network.calls) == 1


@pytest.mark.django_db
class TestRorProfileFromTheRawRecord:
    @pytest.fixture
    def ror_record(self, registry_network, recorded):
        registry_network.answer(ror_record_address(GFZ), recorded("ror-record"))
        return Ror().fetch(GFZ)

    def test_a_new_organization_has_its_names_place_and_domains(self, ror_record):
        organization = Ror().profile(ror_record)

        organization.refresh_from_db()
        assert "GFZ" in organization.alternative_names
        assert (
            "Helmholtz-Zentrum Potsdam - Deutsches GeoForschungsZentrum GFZ"
            in organization.alternative_names
        )
        assert organization.city == "Potsdam"
        assert organization.synced_data["domains"] == ["gfz-potsdam.de", "gfz.de"]

    def test_the_same_record_twice_makes_one_organization(self, ror_record):
        first = Ror().profile(ror_record)
        second = Ror().profile(ror_record)

        assert first.pk == second.pk
        assert (
            Organization.objects.filter(identifiers__value__endswith=GFZ).count() == 1
        )
        assert first.identifiers.filter(value__endswith=GFZ).count() == 1


@pytest.mark.django_db
class TestOrcidDatesAndDepartment:
    def employment(self, **entry):
        return {
            "employments": {
                "affiliation-group": [
                    {
                        "summaries": [
                            {
                                "employment-summary": {
                                    "end-date": None,
                                    "organization": {"name": "Somewhere"},
                                    **entry,
                                }
                            }
                        ]
                    }
                ]
            }
        }

    @pytest.mark.parametrize(
        ("date", "shown"),
        [
            ({"year": {"value": "2021"}}, "2021"),
            ({"year": {"value": "2021"}, "month": {"value": "03"}}, "2021-03"),
            (
                {
                    "year": {"value": "2021"},
                    "month": {"value": "03"},
                    "day": {"value": "05"},
                },
                "2021-03-05",
            ),
        ],
    )
    def test_a_start_date_is_a_partial_date_string(self, date, shown):
        (row,) = Orcid().affiliations_from(self.employment(**{"start-date": date}))

        assert row["start"] == shown

    def test_an_end_date_is_a_partial_date_string(self):
        ended = {"year": {"value": "2019"}, "month": {"value": "07"}}

        (row,) = Orcid().affiliations_from(self.employment(**{"end-date": ended}))

        assert row["end"] == "2019-07"
        assert row["current"] is False

    def test_dates_and_department_absent_are_empty(self):
        (row,) = Orcid().affiliations_from(self.employment())

        assert (row["start"], row["end"], row["department"]) == ("", "", "")

    def test_the_department_is_read(self):
        (row,) = Orcid().affiliations_from(
            self.employment(**{"department-name": "Section 4.8"})
        )

        assert row["department"] == "Section 4.8"

    def test_the_three_are_passed_through_on_each_row(self, registry_network, recorded):
        body = recorded("orcid-activities")
        summary = body["employments"]["affiliation-group"][0]["summaries"][0][
            "employment-summary"
        ]
        summary["start-date"] = {"year": {"value": "2021"}}
        summary["department-name"] = "Geoenergy"
        registry_network.answer(f"https://pub.orcid.org/v3.0/{JOSIAH}/activities", body)
        registry_network.answer(ROR_SEARCH, {"number_of_results": 0, "items": []})

        rows = {row["name"]: row for row in Orcid().affiliations(JOSIAH)}

        first = rows["GFZ Helmholtz Centre for Geosciences"]
        assert (first["start"], first["end"], first["department"]) == (
            "2021",
            "",
            "Geoenergy",
        )
        assert rows["Deutsche Forschungsgemeinschaft"]["end"] == "2019"


@pytest.mark.django_db
class TestProfileFromRegistry:
    @pytest.fixture
    def orcid_record(self, registry_network, recorded):
        registry_network.answer(orcid_record_address(JOSIAH), recorded("orcid-record"))
        return Orcid().fetch(JOSIAH)

    @pytest.fixture
    def ror_record(self, registry_network, recorded):
        registry_network.answer(ror_record_address(GFZ), recorded("ror-record"))
        return Ror().fetch(GFZ)

    def test_a_person_is_made_with_their_name_and_orcid_id_and_no_account(
        self, orcid_record
    ):
        person = Orcid().profile(orcid_record)

        person.refresh_from_db()
        assert isinstance(person, Person)
        assert (person.first_name, person.last_name) == ("Josiah", "Carberry")
        assert person.name == "Josiah Carberry"
        assert (
            person.identifiers.get(type_id=f"{IDENTIFIER_TYPES}/orcid").value == JOSIAH
        )
        assert person.email is None
        assert not person.has_usable_password()
        assert person.account_state == AccountState.GHOST
        assert not person.can_sign_in()
        assert not person.socialaccount_set.exists()

    def test_the_person_the_portal_already_holds_under_the_id_is_returned(
        self, orcid_record
    ):
        held = PersonFactory(name="J. Carberry")
        ContributorIdentifierFactory(
            related=held, type_id=f"{IDENTIFIER_TYPES}/orcid", value=JOSIAH
        )
        people, identifiers = (
            Person.objects.count(),
            ContributorIdentifier.objects.count(),
        )

        person = Orcid().profile(orcid_record)

        assert person.pk == held.pk
        assert Person.objects.count() == people
        assert ContributorIdentifier.objects.count() == identifiers

    def test_a_namesake_without_the_id_is_not_taken_for_them(self, orcid_record):
        namesake = PersonFactory(first_name="Josiah", last_name="Carberry")

        person = Orcid().profile(orcid_record)

        assert person.pk != namesake.pk
        assert not namesake.identifiers.exists()

    def test_the_same_record_twice_makes_one_person(self, orcid_record):
        first = Orcid().profile(orcid_record)
        second = Orcid().profile(orcid_record)

        assert first.pk == second.pk
        assert Person.objects.filter(identifiers__value=JOSIAH).count() == 1

    def test_an_organization_is_made_with_its_name_and_ror_id(self, ror_record):
        organization = Ror().profile(ror_record)

        organization.refresh_from_db()
        assert isinstance(organization, Organization)
        assert organization.name == "GFZ Helmholtz Centre for Geosciences"
        assert (
            organization.identifiers.get(type_id=f"{IDENTIFIER_TYPES}/ror").value == GFZ
        )

    @pytest.mark.parametrize("stored", [GFZ, f"https://ror.org/{GFZ}"])
    def test_the_organization_the_portal_already_holds_under_the_id_is_returned(
        self, ror_record, stored
    ):
        held = OrganizationFactory(name="GFZ Potsdam")
        ContributorIdentifierFactory(
            related=held, type_id=f"{IDENTIFIER_TYPES}/ror", value=stored
        )
        count = Organization.objects.count()

        organization = Ror().profile(ror_record)

        assert organization.pk == held.pk
        assert Organization.objects.count() == count

    def test_an_organization_with_the_same_name_but_no_id_is_not_taken_for_it(
        self, ror_record
    ):
        namesake = OrganizationFactory(name="GFZ Helmholtz Centre for Geosciences")

        organization = Ror().profile(ror_record)

        assert organization.pk != namesake.pk


@pytest.mark.usefixtures("keeping_cache")
class TestAnswersAreKept:
    def test_a_repeated_lookup_asks_the_registry_once(self, registry_network, recorded):
        registry_network.answer(ORCID_SEARCH, recorded("orcid-search"))

        first = Orcid().search("Carberry")
        again = Orcid().search("Carberry")

        assert len(registry_network.calls) == 1
        assert again == first

    def test_another_term_asks_the_registry_again(self, registry_network, recorded):
        registry_network.answer(ORCID_SEARCH, recorded("orcid-search"))

        Orcid().search("Carberry")
        Orcid().search("Carberry J")

        assert len(registry_network.calls) == 2

    def test_a_record_the_registry_does_not_hold_is_asked_for_once(
        self, registry_network
    ):
        registry_network.answer(orcid_record_address(JOSIAH), {}, status=404)

        Orcid().fetch(JOSIAH)

        assert Orcid().fetch(JOSIAH) is None
        assert len(registry_network.calls) == 1

    def test_a_registry_that_could_not_be_reached_is_asked_again(
        self, registry_network, recorded
    ):
        registry_network.fail(ORCID_SEARCH, requests.Timeout("slow"))
        with pytest.raises(RegistryUnavailable):
            Orcid().search("Carberry")
        registry_network.answer(ORCID_SEARCH, recorded("orcid-search"))

        found = Orcid().search("Carberry")

        assert found["results"]
        assert len(registry_network.calls) == 2

    def test_an_answer_kept_in_one_language_is_not_given_in_another(
        self, registry_network, recorded
    ):
        registry_network.answer(ORCID_SEARCH, recorded("orcid-search"))

        with translation.override("en"):
            Orcid().search("Carberry")
        with translation.override("de"):
            Orcid().search("Carberry")

        assert len(registry_network.calls) == 2


@pytest.mark.django_db
class TestOrcidAffiliations:
    ACTIVITIES = "https://pub.orcid.org/v3.0/{}/activities"

    def test_every_section_is_read_with_current_organizations_first(
        self, registry_network, recorded
    ):
        registry_network.answer(
            self.ACTIVITIES.format(JOSIAH), recorded("orcid-activities")
        )
        registry_network.answer(ROR_SEARCH, {"number_of_results": 0, "items": []})

        found = Orcid().affiliations(JOSIAH)

        assert [(row["name"], row["current"]) for row in found] == [
            ("GFZ Helmholtz Centre for Geosciences", True),
            ("Helmholtz-Zentrum Potsdam - Deutsches GeoForschungsZentrum GFZ", True),
            ("Deutsche Forschungsgemeinschaft", False),
            ("University of Somewhere", False),
            ("Old College", False),
        ]

    def test_an_organization_ORCID_names_by_grid_is_the_one_ROR_names_by_that_grid(
        self, registry_network, recorded
    ):
        registry_network.answer(
            self.ACTIVITIES.format(JOSIAH), recorded("orcid-activities")
        )
        registry_network.answer(
            ROR_SEARCH,
            recorded("ror-by-external-id"),
            when={"query.advanced": 'external_ids.all:"grid.23731.34"'},
        )
        registry_network.answer(ROR_SEARCH, {"number_of_results": 0, "items": []})

        found = Orcid().affiliations(JOSIAH)

        assert [row["name"] for row in found] == [
            "GFZ Helmholtz Centre for Geosciences",
            "Deutsche Forschungsgemeinschaft",
            "University of Somewhere",
            "Old College",
        ]
        assert found[0]["ror"] == GFZ

    def test_a_funder_registry_id_is_looked_up_by_its_number(
        self, registry_network, recorded
    ):
        registry_network.answer(
            self.ACTIVITIES.format(JOSIAH), recorded("orcid-activities")
        )
        registry_network.answer(ROR_SEARCH, {"number_of_results": 0, "items": []})

        Orcid().affiliations(JOSIAH)

        asked = [call.params["query.advanced"] for call in registry_network.calls[1:]]
        assert 'external_ids.all:"501100001659"' in asked

    def test_an_organization_with_no_identifier_ROR_can_resolve_has_no_ror_id(
        self, registry_network, recorded
    ):
        registry_network.answer(
            self.ACTIVITIES.format(JOSIAH), recorded("orcid-activities")
        )
        registry_network.answer(ROR_SEARCH, {"number_of_results": 0, "items": []})

        found = Orcid().affiliations(JOSIAH)

        assert {row["name"]: row["ror"] for row in found}["Old College"] == ""

    def test_ORCID_that_cannot_be_reached_gives_no_organizations(
        self, registry_network
    ):
        registry_network.fail(self.ACTIVITIES.format(JOSIAH), requests.Timeout("slow"))

        assert Orcid().affiliations(JOSIAH) == []


@pytest.mark.django_db
class TestResolveToRor:
    def test_an_identifier_one_organization_holds_gives_its_ror_id(
        self, registry_network, recorded
    ):
        registry_network.answer(ROR_SEARCH, recorded("ror-by-external-id"))

        assert Ror().resolve("GRID", "grid.23731.34") == GFZ

    def test_an_identifier_several_organizations_hold_gives_nothing(
        self, registry_network, recorded
    ):
        registry_network.answer(ROR_SEARCH, recorded("ror-search"))

        assert Ror().resolve("GRID", "grid.23731.34") is None

    def test_a_registry_ROR_does_not_index_makes_no_request(self, registry_network):
        assert Ror().resolve("DOI", "10.1/2") is None
        assert registry_network.calls == []

    def test_an_identifier_with_quotes_in_it_makes_no_request(self, registry_network):
        assert Ror().resolve("GRID", 'x" OR "y') is None
        assert registry_network.calls == []

    def test_ROR_that_cannot_be_reached_raises(self, registry_network):
        registry_network.fail(ROR_SEARCH, requests.Timeout("slow"))

        with pytest.raises(RegistryUnavailable):
            Ror().resolve("GRID", "grid.23731.34")


@pytest.mark.usefixtures("keeping_cache")
class TestSearchLimit:
    def test_a_person_may_search_up_to_the_limit_in_a_minute(self):
        person = SimpleNamespace(pk=1)

        for _ in range(SEARCHES_PER_MINUTE):
            count_search(person)

        with pytest.raises(SearchLimitReached):
            count_search(person)

    def test_one_person_s_searches_do_not_count_against_another(self):
        busy, quiet = SimpleNamespace(pk=1), SimpleNamespace(pk=2)
        for _ in range(SEARCHES_PER_MINUTE):
            count_search(busy)

        count_search(quiet)
