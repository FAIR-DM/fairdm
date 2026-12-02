"""Tests for ``Identifying``, where a person's identifiers are read and linked."""

import pytest
from allauth.socialaccount.models import SocialAccount
from django.core.exceptions import ValidationError

from fairdm.contrib.contributors.models import ContributorIdentifier
from fairdm.contrib.contributors.services.identifying import Identifying
from fairdm.core.vocabularies import (
    ISNI,
    ORCID,
    PERSON_IDENTIFIER_TYPES,
    RESEARCHER_ID,
)
from fairdm.factories import (
    ContributorIdentifierFactory,
    OrganizationFactory,
    PersonFactory,
)

ORCID_ID = "0000-0002-1825-0097"
OTHER_ORCID_ID = "0000-0001-5109-3700"


@pytest.fixture
def somebody(db):
    return PersonFactory(is_claimed=True)


def link(person, uid=ORCID_ID):
    return SocialAccount.objects.create(user=person, provider="orcid", uid=uid)


def hold(person, value, type_=ORCID):
    return ContributorIdentifierFactory(related=person, type=type_, value=value)


def orcid_values(person):
    return list(
        ContributorIdentifier.objects.filter(related=person, type_id=ORCID).values_list(
            "value", flat=True
        )
    )


class TestOfferedTypes:
    def test_a_person_is_offered_researcher_id_and_isni(self):
        assert PERSON_IDENTIFIER_TYPES == (RESEARCHER_ID, ISNI)

    def test_every_offered_type_has_a_format(self):
        assert set(Identifying.FORMATS) == set(PERSON_IDENTIFIER_TYPES)


class TestNormalise:
    @pytest.mark.parametrize(
        ("type_", "typed", "stored"),
        [
            (RESEARCHER_ID, "a-1234-2008", "A-1234-2008"),
            (RESEARCHER_ID, "AB-1234-2008", "AB-1234-2008"),
            (RESEARCHER_ID, "ABC-1234-1999", "ABC-1234-1999"),
            (ISNI, "0000 0001 2345 6789", "0000000123456789"),
            (ISNI, "000000012345678x", "000000012345678X"),
        ],
    )
    def test_a_value_in_its_format_is_stored_upper_case_and_without_spaces(
        self, type_, typed, stored
    ):
        assert Identifying.normalise(type_, typed) == stored

    @pytest.mark.parametrize(
        ("type_", "typed"),
        [
            (RESEARCHER_ID, "ABCD-1234-2008"),
            (RESEARCHER_ID, "A-123-2008"),
            (RESEARCHER_ID, "A-1234-08"),
            (RESEARCHER_ID, "A-1234-2008\n"),
            (RESEARCHER_ID, "A-١٢٣٤-2008"),
            (ISNI, "0000 0001 2345 678"),
            (ISNI, "0000 0001 2345 67890"),
            (ISNI, "0000 0001 2345 678Y"),
            (ISNI, "0000000123456789\n"),
            (ISNI, "٠٠٠٠٠٠٠١٢٣٤٥٦٧٨٩"),
            (ISNI, ""),
        ],
    )
    def test_a_value_outside_its_format_is_refused(self, type_, typed):
        assert Identifying.normalise(type_, typed) is None


class TestShown:
    """How a stored identifier is shown to a reader."""

    def test_an_isni_is_shown_in_four_groups_of_four(self):
        assert Identifying.shown(ISNI, "0000000123456789") == "0000 0001 2345 6789"

    def test_an_isni_ending_in_x_keeps_its_x(self):
        assert Identifying.shown(ISNI, "000000012150090X") == "0000 0001 2150 090X"

    def test_a_researcher_id_is_shown_as_stored(self):
        assert Identifying.shown(RESEARCHER_ID, "A-1234-2008") == "A-1234-2008"


class TestHolderOf:
    def test_a_value_nobody_holds_has_no_holder(self, somebody):
        assert Identifying.holder_of(ORCID, ORCID_ID) is None

    def test_the_identifier_holding_a_value_is_found(self, somebody):
        row = hold(somebody, ORCID_ID)

        assert Identifying.holder_of(ORCID, ORCID_ID) == row

    @pytest.mark.parametrize("held", ["0000000123456789", "0000 0001 2345 6789"])
    @pytest.mark.parametrize("asked", ["0000000123456789", "0000 0001 2345 6789"])
    def test_an_isni_is_found_in_either_spelling(self, somebody, held, asked):
        row = hold(somebody, held, ISNI)

        assert Identifying.holder_of(ISNI, asked) == row

    def test_an_organization_holding_a_value_is_found(self, db):
        row = hold(OrganizationFactory(), "A-1234-2008", RESEARCHER_ID)

        assert Identifying.holder_of(RESEARCHER_ID, "A-1234-2008") == row

    def test_the_excluded_contributor_is_not_a_holder(self, somebody):
        hold(somebody, ORCID_ID)

        assert Identifying.holder_of(ORCID, ORCID_ID, exclude=somebody) is None

    def test_a_value_another_contributor_holds_is_found_when_one_is_excluded(
        self, somebody
    ):
        row = hold(PersonFactory(), ORCID_ID)

        assert Identifying.holder_of(ORCID, ORCID_ID, exclude=somebody) == row


class TestOrcid:
    def test_a_linked_account_and_a_matching_identifier_show_the_id(self, somebody):
        link(somebody)
        hold(somebody, ORCID_ID)

        assert Identifying(somebody).orcid() == ORCID_ID

    def test_an_account_without_the_identifier_shows_nothing(self, somebody):
        link(somebody)

        assert Identifying(somebody).orcid() is None

    def test_an_identifier_without_an_account_shows_nothing(self, somebody):
        hold(somebody, ORCID_ID)

        assert Identifying(somebody).orcid() is None

    def test_an_identifier_of_another_value_shows_nothing(self, somebody):
        link(somebody)
        hold(somebody, OTHER_ORCID_ID)

        assert Identifying(somebody).orcid() is None

    def test_the_account_is_the_persons_own(self, somebody):
        account = link(somebody)
        link(PersonFactory(), OTHER_ORCID_ID)

        assert Identifying(somebody).orcid_account() == account


class TestLinkOrcid:
    def test_a_person_with_no_id_gets_the_accounts_id(self, somebody):
        Identifying(somebody).link_orcid(link(somebody))

        assert orcid_values(somebody) == [ORCID_ID]

    def test_the_same_id_again_changes_nothing(self, somebody):
        row = hold(somebody, ORCID_ID)

        Identifying(somebody).link_orcid(link(somebody))

        assert orcid_values(somebody) == [ORCID_ID]
        assert ContributorIdentifier.objects.get(related=somebody).pk == row.pk

    def test_an_unproved_id_of_another_value_is_replaced(self, somebody):
        row = hold(somebody, OTHER_ORCID_ID)

        Identifying(somebody).link_orcid(link(somebody))

        assert orcid_values(somebody) == [ORCID_ID]
        assert ContributorIdentifier.objects.get(related=somebody).pk == row.pk

    def test_an_id_an_unclaimed_profile_holds_stays_there(self, somebody):
        unclaimed = PersonFactory(is_claimed=False)
        hold(unclaimed, ORCID_ID)
        hold(somebody, OTHER_ORCID_ID)

        Identifying(somebody).link_orcid(link(somebody))

        assert orcid_values(unclaimed) == [ORCID_ID]
        assert orcid_values(somebody) == [OTHER_ORCID_ID]
        unclaimed.refresh_from_db()
        assert unclaimed.is_claimed is False

    def test_an_id_a_claimed_profile_holds_changes_nothing(self, somebody):
        claimed = PersonFactory(is_claimed=True)
        hold(claimed, ORCID_ID)

        Identifying(somebody).link_orcid(link(somebody))

        assert orcid_values(claimed) == [ORCID_ID]
        assert orcid_values(somebody) == []

    def test_an_id_taken_after_it_was_checked_is_read_as_held(
        self, somebody, monkeypatch
    ):
        holder = PersonFactory(is_claimed=True)
        hold(holder, ORCID_ID)
        monkeypatch.setattr(
            Identifying, "holder_of", staticmethod(lambda *args, **kwargs: None)
        )

        Identifying(somebody).link_orcid(link(somebody))

        assert orcid_values(somebody) == []
        assert orcid_values(holder) == [ORCID_ID]


class TestUnlinkOrcid:
    def test_the_accounts_id_leaves_the_profile(self, somebody):
        account = link(somebody)
        hold(somebody, ORCID_ID)

        Identifying(somebody).unlink_orcid(account)

        assert orcid_values(somebody) == []

    def test_an_id_of_another_value_stays(self, somebody):
        account = link(somebody)
        hold(somebody, OTHER_ORCID_ID)

        Identifying(somebody).unlink_orcid(account)

        assert orcid_values(somebody) == [OTHER_ORCID_ID]

    def test_another_persons_id_stays(self, somebody):
        account = link(somebody)
        other = PersonFactory(is_claimed=True)
        hold(other, ORCID_ID)

        Identifying(somebody).unlink_orcid(account)

        assert orcid_values(other) == [ORCID_ID]


def held_by(person):
    return dict(
        ContributorIdentifier.objects.filter(related=person).values_list(
            "type_id", "value"
        )
    )


class TestSaveOtherIdentifiers:
    def test_a_type_not_held_is_created(self, somebody):
        Identifying(somebody).save_other_identifiers([(RESEARCHER_ID, "A-1234-2008")])

        assert held_by(somebody) == {RESEARCHER_ID: "A-1234-2008"}

    def test_a_type_held_takes_the_new_value(self, somebody):
        hold(somebody, "A-1234-2008", RESEARCHER_ID)

        Identifying(somebody).save_other_identifiers([(RESEARCHER_ID, "B-1234-2008")])

        assert held_by(somebody) == {RESEARCHER_ID: "B-1234-2008"}
        assert ContributorIdentifier.objects.filter(related=somebody).count() == 1

    def test_an_offered_type_not_given_is_removed(self, somebody):
        hold(somebody, "A-1234-2008", RESEARCHER_ID)
        hold(somebody, "0000000123456789", ISNI)

        Identifying(somebody).save_other_identifiers([(ISNI, "0000000123456789")])

        assert held_by(somebody) == {ISNI: "0000000123456789"}

    def test_no_rows_removes_every_offered_type(self, somebody):
        hold(somebody, "A-1234-2008", RESEARCHER_ID)
        hold(somebody, "0000000123456789", ISNI)

        Identifying(somebody).save_other_identifiers([])

        assert held_by(somebody) == {}

    def test_a_type_that_is_not_offered_is_left_alone(self, somebody):
        hold(somebody, ORCID_ID)

        Identifying(somebody).save_other_identifiers(
            [(RESEARCHER_ID, "A-1234-2008"), (ISNI, "0000000123456789")]
        )

        assert held_by(somebody) == {
            ORCID: ORCID_ID,
            RESEARCHER_ID: "A-1234-2008",
            ISNI: "0000000123456789",
        }

    def test_a_value_another_holds_is_refused_and_nothing_changes(self, somebody):
        hold(PersonFactory(), "B-1234-2008", RESEARCHER_ID)
        hold(somebody, "0000000123456789", ISNI)

        with pytest.raises(ValidationError):
            Identifying(somebody).save_other_identifiers(
                [(RESEARCHER_ID, "B-1234-2008"), (ISNI, "0000000123456780")]
            )

        assert held_by(somebody) == {ISNI: "0000000123456789"}

    def test_an_isni_another_holds_with_spaces_is_refused_by_the_service(
        self, somebody
    ):
        ContributorIdentifierFactory(
            related=OrganizationFactory(), type=ISNI, value="0000 0001 2345 6789"
        )

        with pytest.raises(ValidationError):
            Identifying(somebody).save_other_identifiers([(ISNI, "0000000123456789")])

        assert held_by(somebody) == {}
