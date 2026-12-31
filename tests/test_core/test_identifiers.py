"""Tests for the form each identifier scheme defines and the lookup at its registry."""

import pytest
import requests
from django.core.exceptions import ValidationError

from fairdm.core.dataset.models import DatasetIdentifier
from fairdm.core.identifiers import (
    does_not_resolve,
    normalise_identifier,
    resolver_link,
    validate_identifier,
)
from fairdm.core.vocabularies import DOI, IDENTIFIER_TYPES, IGSN, ISNI, ORCID
from fairdm.factories import DatasetFactory

GRANT_NUMBER = f"{IDENTIFIER_TYPES}/grant-number"


class TestValidateIdentifier:
    @pytest.mark.parametrize(
        ("type_id", "value"),
        [
            (DOI, "10.1000/xyz123"),
            (DOI, "10.1002/(SICI)1097-4571(199806)49:8<693::AID-ASI4>3.0.CO;2-O"),
            (IGSN, "10.60516/AU1101"),
            (IGSN, "10273/BGRB5054RX05201"),
            (ORCID, "0000-0002-1825-0097"),
            (ORCID, "0000-0001-5109-3700"),
            (ORCID, "0000-0002-1694-233X"),
            (ISNI, "0000000121032683"),
            (ISNI, "0000 0001 2281 955X"),
            (GRANT_NUMBER, "anything at all"),
        ],
    )
    def test_a_value_in_the_form_of_its_scheme_is_accepted(self, type_id, value):
        validate_identifier(type_id, value)

    @pytest.mark.parametrize(
        ("type_id", "value", "expected"),
        [
            (DOI, "doi-without-registrant", "10.<registrant>/<suffix>"),
            (DOI, "10.1000/", "10.<registrant>/<suffix>"),
            (DOI, "10273/BGRB5054RX05201", "10.<registrant>/<suffix>"),
            (IGSN, "AU1101", "10273/<suffix>"),
            (ORCID, "0000-0002-1825-009", "0000-0000-0000-0000"),
            (ORCID, "0000000218250097", "0000-0000-0000-0000"),
            (ISNI, "0000 0001 2281", "16 digits"),
        ],
    )
    def test_a_value_in_the_wrong_form_is_refused_naming_the_form_expected(
        self, type_id, value, expected
    ):
        with pytest.raises(ValidationError) as exc_info:
            validate_identifier(type_id, value)

        assert expected in exc_info.value.messages[0]


class TestCheckDigit:
    @pytest.mark.parametrize(
        ("type_id", "value"),
        [
            (ORCID, "0000-0002-1825-0098"),
            (ORCID, "0000-0000-0000-0000"),
            (ISNI, "0000000121032684"),
            (ISNI, "0000 0001 2281 9550"),
        ],
    )
    def test_a_value_whose_check_digit_is_wrong_is_refused(self, type_id, value):
        with pytest.raises(ValidationError) as exc_info:
            validate_identifier(type_id, value)

        assert "check digit" in exc_info.value.messages[0]


class TestNormaliseIdentifier:
    @pytest.mark.parametrize(
        "value",
        [
            "https://doi.org/10.1000/xyz123",
            "HTTP://dx.doi.org/10.1000/xyz123",
            "doi:10.1000/xyz123",
            " 10.1000/xyz123 ",
        ],
    )
    def test_a_doi_is_stored_without_what_it_was_pasted_with(self, value):
        assert normalise_identifier(DOI, value) == "10.1000/xyz123"

    def test_a_value_of_another_scheme_is_left_as_it_was(self):
        assert normalise_identifier(GRANT_NUMBER, "doi:GR-1") == "doi:GR-1"


class TestResolverLink:
    @pytest.mark.parametrize("type_id", [DOI, IGSN])
    def test_a_doi_form_is_linked_with_its_value_encoded(self, type_id):
        assert (
            resolver_link(type_id, "10.1000/a b?c#d")
            == "https://doi.org/10.1000/a%20b%3Fc%23d"
        )

    @pytest.mark.parametrize(
        ("type_id", "value"),
        [(IGSN, "10273/BGRB5054RX05201"), (GRANT_NUMBER, "10.1000/xyz")],
    )
    def test_a_legacy_handle_and_a_scheme_with_no_resolver_have_no_link(
        self, type_id, value
    ):
        assert resolver_link(type_id, value) is None


class TestDoesNotResolve:
    def test_a_not_found_answer_is_the_only_one_that_counts(self, resolver):
        resolver.status = 404

        assert does_not_resolve(DOI, "10.1000/xyz123") is True
        assert resolver.requested == ["https://doi.org/10.1000/xyz123"]

    @pytest.mark.parametrize(
        "outcome",
        [302, 200, 429, 503, requests.ConnectionError(), requests.Timeout()],
    )
    def test_any_other_answer_and_a_failure_to_ask_say_nothing(self, resolver, outcome):
        resolver.status = outcome

        assert does_not_resolve(DOI, "10.1000/xyz123") is False

    def test_a_value_with_no_resolver_is_not_asked_about(self, resolver):
        resolver.status = 404

        assert does_not_resolve(IGSN, "10273/BGRB5054RX05201") is False
        assert does_not_resolve(GRANT_NUMBER, "10.1000/xyz123") is False
        assert resolver.requested == []


@pytest.mark.django_db
class TestIdentifierModel:
    def test_a_doi_pasted_as_an_address_is_stored_bare(self):
        identifier = DatasetIdentifier(
            related=DatasetFactory(),
            type_id=DOI,
            value="https://doi.org/10.1000/xyz123",
        )

        identifier.full_clean()

        assert identifier.value == "10.1000/xyz123"

    def test_a_doi_in_the_wrong_form_is_refused_on_the_value(self):
        identifier = DatasetIdentifier(
            related=DatasetFactory(), type_id=DOI, value="not-a-doi"
        )

        with pytest.raises(ValidationError) as exc_info:
            identifier.full_clean()

        assert "10.<registrant>/<suffix>" in exc_info.value.message_dict["value"][0]
