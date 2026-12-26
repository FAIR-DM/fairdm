"""The Identifiers reference page's claims hold for ``fairdm.core.identifiers``.

Checks ``docs/portal-developers/reference/identifiers.md`` against
``reference/identifiers.py`` and the module it documents.
"""

import re
from pathlib import Path
from unittest import mock

import pytest
import requests
from django.core.exceptions import ValidationError
from reference import identifiers as examples

from fairdm.core import identifiers
from fairdm.core.vocabularies import DOI, IGSN

PAGE = (Path(__file__).resolve().parents[2] / "reference" / "identifiers.md").read_text(
    encoding="utf-8"
)


class TestTheForms:
    @pytest.mark.parametrize(
        ("type_id", "value"),
        [
            (DOI, "10.1000/xyz123"),
            (IGSN, "10.60516/AU1101"),
            (IGSN, "10273/BGRB5054RX05201"),
        ],
    )
    def test_each_example_in_the_table_is_accepted(self, type_id, value):
        assert f"`{value}`" in PAGE
        identifiers.validate_identifier(type_id, value)

    def test_another_type_accepts_any_value(self):
        identifiers.validate_identifier("https://example.org/other", "anything")


class TestNormaliseIdentifier:
    def test_the_page_lists_every_prefix_removed(self):
        entry = PAGE[PAGE.index("commonly pasted with") :].split("\n", 1)[0]

        assert re.findall(r"`([^`]+)`", entry) == list(identifiers.DISPLAY_PREFIXES)

    def test_the_example_removes_the_resolver(self):
        assert examples.doi == "10.1000/xyz123"

    def test_another_type_keeps_its_value(self):
        value = "https://doi.org/10.1000/xyz123"

        assert identifiers.normalise_identifier("https://example.org/x", value) == value


class TestValidateIdentifier:
    def test_the_refusal_names_the_form_expected(self):
        assert examples.refusal.startswith(
            "'xyz123' is not a valid DOI. Expected the form"
        )

    def test_a_malformed_igsn_is_refused(self):
        with pytest.raises(ValidationError):
            identifiers.validate_identifier(IGSN, "BGRB5054RX05201")


class TestResolverLink:
    def test_a_doi_links_to_doi_org_and_a_legacy_handle_to_nothing(self):
        assert examples.link == "https://doi.org/10.1000/xyz123"
        assert examples.no_link is None

    def test_another_type_has_no_link(self):
        assert identifiers.resolver_link("https://example.org/x", "10.1/x") is None


class TestDoesNotResolve:
    def test_one_head_request_with_a_three_second_timeout_and_no_redirect(self):
        answer = mock.Mock(status_code=404)
        with mock.patch("requests.head", return_value=answer) as head:
            assert examples.warn_if_unknown("10.1000/xyz123") is True

        head.assert_called_once_with(
            "https://doi.org/10.1000/xyz123", allow_redirects=False, timeout=3
        )
        assert "three-second timeout" in PAGE

    @pytest.mark.parametrize("status", [200, 302, 500])
    def test_any_other_answer_is_false(self, status):
        with mock.patch("requests.head", return_value=mock.Mock(status_code=status)):
            assert examples.warn_if_unknown("10.1000/xyz123") is False

    def test_a_network_failure_is_false(self):
        with mock.patch("requests.head", side_effect=requests.ConnectionError):
            assert examples.warn_if_unknown("10.1000/xyz123") is False
