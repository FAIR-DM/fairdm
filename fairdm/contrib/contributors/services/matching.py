"""Matching that finds duplicate people and the profiles that may be a person's own."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import TYPE_CHECKING, ClassVar

from django.db.models import Count, F
from django.db.models.functions import Lower
from django.utils.translation import gettext as _
from rapidfuzz.distance import Levenshtein
from rapidfuzz.fuzz import token_sort_ratio

if TYPE_CHECKING:
    from fairdm.contrib.contributors.models import Person

EXACT = "exact"
"""A name that is the same after folding accents and case, or whose family names
are one letter apart while the given names are the same written out."""
LOOSE = "loose"
"""A name whose family names are one letter apart or the same and whose first given
names share an initial, one side being only an initial."""


def find_duplicate_candidates(person: Person, threshold: float = 0.85) -> list[dict]:
    """Find people whose names closely match this person's name.

    Scores use rapidfuzz ``token_sort_ratio``, so reordered names such as
    "Smith, John" and "John Smith" score alike.

    Args:
        person: The person to find duplicates for.
        threshold: Minimum similarity score between 0 and 1.

    Returns:
        ``{"person": Person, "score": float}`` dicts with a score from 0 to 1, highest
        first. The person itself is excluded, and so is every profile with its name
        withheld, since they all share one name.
    """
    from fairdm.contrib.contributors.models import Person as PersonModel

    query_name = (person.name or "").strip()
    if (
        not query_name
        or PersonModel.objects.filter(pk=person.pk, withheld__isnull=False).exists()
    ):
        return []

    candidates: list[dict] = []
    for candidate in (
        PersonModel.objects.exclude(pk=person.pk)
        .exclude(withheld__isnull=False)
        .only("pk", "name")
    ):
        candidate_name = (candidate.name or "").strip()
        if not candidate_name:
            continue
        raw_score = token_sort_ratio(query_name, candidate_name)
        score = raw_score / 100.0
        if score >= threshold:
            candidates.append({"person": candidate, "score": score})

    candidates.sort(key=lambda c: c["score"], reverse=True)
    return candidates


def fold(text: str) -> str:
    """Write a name in lower case, without accents and without punctuation.

    Args:
        text: The name.

    Returns:
        The name's words, joined by single spaces.
    """
    plain = unicodedata.normalize("NFKD", text or "")
    plain = "".join(c for c in plain if not unicodedata.combining(c)).lower()
    return " ".join(re.sub(r"[^\w\s-]", " ", plain).split())


def name_parts(name: str) -> tuple[str, str]:
    """Split a name into its first given name and its family name, folded.

    Args:
        name: ``Family, Given names`` or ``Given names Family``.

    Returns:
        The first given name and the family name, either empty when the name lacks it.
    """
    if "," in name:
        family, given = name.partition(",")[::2]
    else:
        *given_words, family = name.split() or [""]
        given = " ".join(given_words)
    given_words = fold(given).split()
    return (given_words[0] if given_words else ""), fold(family)


def name_match(mine: str, theirs: str) -> str | None:
    """Say how a name matches another.

    Two names are exact when they are the same after folding accents, case and word
    order, or when the family names are one letter apart and the first given names are
    the same. They are loose when the family names are within one letter and the first
    given names share an initial, one side being only an initial. Two different
    written-out given names never match.

    Args:
        mine: One name.
        theirs: The other name.

    Returns:
        ``EXACT``, ``LOOSE`` or None.
    """
    if sorted(fold(mine).split()) == sorted(fold(theirs).split()):
        return EXACT
    first_a, family_a = name_parts(mine)
    first_b, family_b = name_parts(theirs)
    if not (first_a and first_b and family_a and family_b):
        return None
    if Levenshtein.distance(family_a, family_b) > 1:
        return None
    if len(first_a) > 1 and len(first_b) > 1:
        return EXACT if first_a == first_b else None
    return LOOSE if first_a[0] == first_b[0] else None


def names_of(person: Person) -> list[str]:
    """List the names a person may be written under.

    Args:
        person: The person.

    Returns:
        The public name, ``Family, Given`` from the name parts, and the other names.
    """
    names = [person.name, *(person.alternative_names or [])]
    if person.first_name and person.last_name:
        names.append(f"{person.last_name}, {person.first_name}")
    return [name for name in dict.fromkeys(names) if name and name.strip()]


@dataclass(frozen=True)
class Candidate:
    """A profile that may be the person's, and why.

    Attributes:
        profile: The unclaimed profile.
        evidence: ``ORCID``, ``EMAIL`` or ``NAME``.
        match: For a name, ``EXACT`` or ``LOOSE``. None for the other evidence.
        same_organization: Whether the profile is credited at one of the person's
            organizations.
        organization: The name of the profile's main organization, or "".
    """

    ORCID: ClassVar[str] = "orcid"
    EMAIL: ClassVar[str] = "email"
    NAME: ClassVar[str] = "name"

    profile: Person
    evidence: str
    match: str | None = None
    same_organization: bool = False
    organization: str = ""

    @property
    def strong(self) -> bool:
        """Whether the profile joins at once, without a community manager's check."""
        return self.evidence != self.NAME

    @property
    def rank(self) -> int:
        """Where the evidence sorts: lower is stronger."""
        if self.evidence == self.NAME:
            return 2
        return 0 if self.evidence == self.ORCID else 1

    @property
    def badges(self) -> list[tuple[str, str]]:
        """The text and colour of each badge naming how the profile matched."""
        if self.evidence == self.ORCID:
            first = (_("ORCID iD match"), "success")
        elif self.evidence == self.EMAIL:
            first = (_("Email match"), "success")
        elif self.match == EXACT:
            first = (_("Exact match"), "success")
        else:
            first = (_("Loose match"), "warning")
        badges = [first]
        if self.same_organization:
            badges.append((_("Same organization"), "info"))
        return badges


def main_organization(profile: Person) -> str:
    """Name where a profile works.

    Args:
        profile: The profile.

    Returns:
        Its main current organization, else the one it is most often credited at,
        else "".
    """
    affiliation = (
        profile.affiliations.select_related("organization")
        .order_by("-is_primary", F("end_date").asc(nulls_first=True))
        .first()
    )
    if affiliation is not None:
        return affiliation.organization.name
    top = (
        profile.contributions.filter(affiliation__isnull=False)
        .values("affiliation__name")
        .annotate(n=Count("pk"))
        .order_by("-n", "affiliation__name")
        .first()
    )
    return top["affiliation__name"] if top else ""


def organizations_of(profile: Person) -> set:
    """Collect the organizations a profile works at or is credited at.

    Args:
        profile: The profile.

    Returns:
        The primary keys of the organizations.
    """
    held = set(profile.affiliations.values_list("organization_id", flat=True))
    credited = profile.contributions.filter(affiliation__isnull=False).values_list(
        "affiliation_id", flat=True
    )
    return held | set(credited)


def candidates_for(person: Person, exclude=()) -> list[Candidate]:
    """Find the unclaimed profiles that may be this person's.

    A profile matches by the ORCID iD the person signed in with, then by an email the
    person confirmed, then by name. It is offered once, under its strongest evidence. A
    profile that is claimed, deactivated or has signed in is never offered.

    Args:
        person: The person looking for their profiles.
        exclude: Primary keys of profiles not to offer, such as ones already decided.

    Returns:
        The candidates, strongest evidence first and, within that, those credited at one
        of the person's organizations first.
    """
    from allauth.account.models import EmailAddress

    from fairdm.contrib.contributors.models import ContributorIdentifier, Person
    from fairdm.core.vocabularies import ORCID

    pool = Person.objects.filter(
        is_claimed=False, is_active=True, last_login__isnull=True, is_superuser=False
    ).exclude(pk__in=[person.pk, *exclude])
    found: dict = {}

    orcid = (
        person.socialaccount_set.filter(provider="orcid")
        .values_list("uid", flat=True)
        .first()
    )
    if orcid:
        held = ContributorIdentifier.objects.filter(
            type_id=ORCID, value=orcid
        ).values_list("related_id", flat=True)
        for profile in pool.filter(pk__in=held):
            found[profile.pk] = (profile, Candidate.ORCID, None)

    emails = list(
        EmailAddress.objects.filter(user=person, verified=True).values_list(
            "email", flat=True
        )
    )
    if emails:
        by_email = (
            pool.exclude(pk__in=found)
            .alias(lowered=Lower("email"))
            .filter(lowered__in=[email.lower() for email in emails])
        )
        for profile in by_email:
            found[profile.pk] = (profile, Candidate.EMAIL, None)

    mine = names_of(person)
    for profile in pool.exclude(pk__in=found):
        matches = {
            how
            for theirs in names_of(profile)
            for ours in mine
            if (how := name_match(ours, theirs))
        }
        if matches:
            found[profile.pk] = (
                profile,
                Candidate.NAME,
                EXACT if EXACT in matches else LOOSE,
            )

    mine_orgs = organizations_of(person)
    candidates = [
        Candidate(
            profile=profile,
            evidence=evidence,
            match=match,
            same_organization=bool(mine_orgs & organizations_of(profile)),
            organization=main_organization(profile),
        )
        for profile, evidence, match in found.values()
    ]
    candidates.sort(
        key=lambda c: (c.rank, not c.same_organization, c.profile.name or "")
    )
    return candidates
