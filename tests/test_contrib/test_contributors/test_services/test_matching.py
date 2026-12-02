"""Tests for the fuzzy name matching service."""

import pytest
from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount

from fairdm.contrib.contributors.models import (
    Affiliation,
    ContributorIdentifier,
    Organization,
    Person,
)
from fairdm.contrib.contributors.services.matching import (
    Candidate,
    candidates_for,
    name_match,
)
from fairdm.core.vocabularies import ORCID
from fairdm.factories import PersonFactory


@pytest.fixture
def john_smith(db):
    from fairdm.factories import PersonFactory

    return PersonFactory(name="John Smith")


@pytest.fixture
def john_a_smith(db):
    from fairdm.factories import PersonFactory

    return PersonFactory(name="John A. Smith")


@pytest.fixture
def alice_brown(db):
    from fairdm.factories import PersonFactory

    return PersonFactory(name="Alice Brown")


class TestFindDuplicateCandidates:
    def test_similar_names_surface_above_threshold(self, db, john_smith, john_a_smith):
        from fairdm.contrib.contributors.services.matching import (
            find_duplicate_candidates,
        )

        candidates = find_duplicate_candidates(john_a_smith)

        assert [c["person"] for c in candidates] == [john_smith]
        assert candidates[0]["score"] >= 0.85

    def test_dissimilar_names_excluded(self, db, john_a_smith, alice_brown):
        from fairdm.contrib.contributors.services.matching import (
            find_duplicate_candidates,
        )

        candidates = find_duplicate_candidates(john_a_smith)
        result_persons = [c["person"] for c in candidates]
        assert alice_brown not in result_persons

    def test_self_excluded_from_results(self, db, john_a_smith):
        from fairdm.contrib.contributors.services.matching import (
            find_duplicate_candidates,
        )

        candidates = find_duplicate_candidates(john_a_smith)
        result_persons = [c["person"] for c in candidates]
        assert john_a_smith not in result_persons

    def test_name_reordering_handled(self, db):
        from fairdm.contrib.contributors.services.matching import (
            find_duplicate_candidates,
        )
        from fairdm.factories import PersonFactory

        person_a = PersonFactory(name="John Smith")
        person_b = PersonFactory(name="Smith John")
        candidates = find_duplicate_candidates(person_a)
        result_persons = [c["person"] for c in candidates]
        assert person_b in result_persons

    def test_results_sorted_by_score_descending(self, db, john_a_smith):
        from fairdm.contrib.contributors.services.matching import (
            find_duplicate_candidates,
        )
        from fairdm.factories import PersonFactory

        PersonFactory(name="John Smith")
        PersonFactory(name="J. Smith")
        candidates = find_duplicate_candidates(john_a_smith, threshold=0.5)
        scores = [c["score"] for c in candidates]
        assert len(scores) == 2
        assert scores == sorted(scores, reverse=True)

    def test_custom_threshold_respected(self, db, john_smith, alice_brown):
        from fairdm.contrib.contributors.services.matching import (
            find_duplicate_candidates,
        )

        assert find_duplicate_candidates(john_smith) == []

        candidates = find_duplicate_candidates(john_smith, threshold=0.0)

        assert [c["person"] for c in candidates] == [alice_brown]

    def test_empty_results_when_no_matches(self, db):
        from fairdm.contrib.contributors.services.matching import (
            find_duplicate_candidates,
        )
        from fairdm.factories import PersonFactory

        unique_person = PersonFactory(name="Qxzrptlm Bvnwzxqk")
        candidates = find_duplicate_candidates(unique_person)
        assert candidates == []


ORCID_ID = "0000-0002-1825-0097"


def unclaimed(first_name, last_name, email=None):
    profile = Person.objects.create_unclaimed(
        first_name=first_name, last_name=last_name
    )
    if email:
        Person.objects.filter(pk=profile.pk).update(email=email)
        profile.refresh_from_db()
    return profile


@pytest.fixture
def person(db):
    return PersonFactory(
        first_name="Lena", last_name="Hoffman", is_claimed=True, is_active=True
    )


class TestNameMatch:
    @pytest.mark.parametrize(
        ("mine", "theirs", "expected"),
        [
            ("Jonas Weber", "jonas weber", "exact"),
            ("Chloé Martin", "Chloe Martin", "exact"),
            ("Weber, Jonas", "Jonas Weber", "exact"),
            ("Lena Hoffman", "Lena Hoffmann", "exact"),
            ("Lena Hoffman", "L. Hoffmann", "loose"),
            ("Lena M. Hoffmann", "L. Hoffmann", "loose"),
            ("Lena Hoffman", "Lukas Hoffmann", None),
            ("Lena Hoffman", "Lena Hoffmannn", None),
            ("Lena Hoffman", "Lena Schulz", None),
            ("Lena Hoffman", "K. Hoffmann", None),
        ],
    )
    def test_how_two_names_match(self, mine, theirs, expected):
        assert name_match(mine, theirs) == expected


class TestCandidatesFor:
    def test_an_orcid_id_match_comes_before_a_name_match(self, person):
        by_name = unclaimed(first_name="Lena", last_name="Hoffmann")
        by_orcid = unclaimed(first_name="Someone", last_name="Else")
        ContributorIdentifier.objects.create(
            related=by_orcid, type_id=ORCID, value=ORCID_ID
        )
        SocialAccount.objects.create(user=person, provider="orcid", uid=ORCID_ID)

        found = candidates_for(person)

        assert [(c.profile, c.evidence) for c in found] == [
            (by_orcid, Candidate.ORCID),
            (by_name, Candidate.NAME),
        ]

    def test_a_confirmed_email_matches_and_an_unconfirmed_one_does_not(self, person):
        held = unclaimed(first_name="Other", last_name="Name", email="held@example.org")
        unproved = unclaimed(
            first_name="Else", last_name="Where", email="unproved@example.org"
        )
        EmailAddress.objects.create(
            user=person, email="held@example.org", verified=True, primary=True
        )
        EmailAddress.objects.create(
            user=person, email="unproved@example.org", verified=False
        )

        found = candidates_for(person)

        assert [(c.profile, c.evidence) for c in found] == [(held, Candidate.EMAIL)]
        assert unproved not in [c.profile for c in found]

    def test_only_unclaimed_active_profiles_that_never_signed_in_are_offered(
        self, person
    ):
        offered = unclaimed(first_name="Lena", last_name="Hoffmann")
        for state in (
            {"is_claimed": True},
            {"is_active": False},
            {"last_login": "2026-01-01T00:00:00Z"},
        ):
            other = unclaimed(first_name="Lena", last_name="Hoffmann")
            Person.objects.filter(pk=other.pk).update(**state)

        assert [c.profile for c in candidates_for(person)] == [offered]

    def test_a_profile_credited_at_the_persons_organization_comes_first(self, person):
        elsewhere = unclaimed(first_name="Lena", last_name="Hoffmann")
        here = unclaimed(first_name="Lena", last_name="Hoffmann")
        organization = Organization.objects.create(name="GFZ")
        Affiliation.objects.create(person=person, organization=organization)
        Affiliation.objects.create(person=here, organization=organization)

        found = candidates_for(person)

        assert [c.profile for c in found] == [here, elsewhere]
        assert [c.same_organization for c in found] == [True, False]

    def test_an_exact_and_a_loose_name_are_ordered_by_organization_then_name(
        self, person
    ):
        organization = Organization.objects.create(name="GFZ")
        Affiliation.objects.create(person=person, organization=organization)
        exact = unclaimed(first_name="Lena", last_name="Hoffmann")
        loose = unclaimed(first_name="L.", last_name="Hoffmann")
        Affiliation.objects.create(person=loose, organization=organization)

        found = candidates_for(person)

        assert [c.profile for c in found] == [loose, exact]

    def test_a_person_is_not_offered_themselves(self, person):
        assert candidates_for(person) == []

    def test_another_name_the_person_published_under_matches(self, person):
        profile = unclaimed(first_name="Lena", last_name="Meier")
        person.alternative_names = ["Lena Meier"]
        person.save()

        assert [c.profile for c in candidates_for(person)] == [profile]

    def test_an_excluded_profile_is_not_offered(self, person):
        decided = unclaimed(first_name="Lena", last_name="Hoffmann")
        offered = unclaimed(first_name="Lena", last_name="Hoffmann")

        found = candidates_for(person, exclude=[decided.pk])

        assert [c.profile for c in found] == [offered]
