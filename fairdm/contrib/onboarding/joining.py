"""Joining the profiles a person was credited under to their account."""

from django.db import transaction
from django.utils import timezone

from fairdm.contrib.contributors.models import ClaimMethod
from fairdm.contrib.contributors.services.claiming import join_profile
from fairdm.contrib.contributors.services.matching import Candidate

from .models import ProfileClaim

METHODS = {
    Candidate.ORCID: ClaimMethod.ORCID,
    Candidate.EMAIL: ClaimMethod.EMAIL,
}
"""The claiming method each kind of strong evidence is logged under."""


def credits_of(profile):
    """List the records a profile is credited on that anyone may see.

    A record that is not public is left out and counted, so a link to the list
    never names work its visitor cannot open.

    Args:
        profile: The credited profile.

    Returns:
        A dict with ``rows``, one dict of ``kind``, ``name``, ``url`` and ``roles`` for
        each public record, and ``hidden``, how many records were left out.
    """
    rows = []
    hidden = 0
    contributions = profile.contributions.select_related(
        "content_type"
    ).prefetch_related("roles")
    for contribution in contributions:
        model = contribution.content_type.model_class()
        manager = getattr(model, "_default_manager", None)
        queryset = manager.all() if manager is not None else None
        if queryset is None:
            hidden += 1
            continue
        if hasattr(queryset, "visible_to"):
            queryset = queryset.visible_to(None)
        elif hasattr(queryset, "get_visible"):
            queryset = queryset.get_visible()
        else:
            hidden += 1
            continue
        record = queryset.filter(pk=contribution.object_id).first()
        if record is None:
            hidden += 1
            continue
        rows.append(
            {
                "kind": model._meta.verbose_name,
                "name": str(record),
                "url": record.get_absolute_url()
                if hasattr(record, "get_absolute_url")
                else "",
                "roles": [str(role) for role in contribution.roles.all()],
            }
        )
    return {"rows": rows, "hidden": hidden}


def summary_of(profile):
    """Write the records a profile is credited on, for a claim's record.

    Args:
        profile: The profile.

    Returns:
        The names of the records, one per line, whoever may see them.
    """
    return "\n".join(
        str(contribution.content_object)
        for contribution in profile.contributions.all()
        if contribution.content_object is not None
    )


def join(person, candidate):
    """Join a profile matched by ORCID iD or a confirmed email to the person's account.

    Args:
        person: The signed-in person.
        candidate: A strong `Candidate`.

    Returns:
        The approved `ProfileClaim` that records the join.

    Raises:
        ClaimingError: The profile can no longer be claimed.
    """
    profile = candidate.profile
    with transaction.atomic():
        claim = ProfileClaim(
            claimant=person,
            profile_name=profile.name,
            profile_summary=summary_of(profile),
            evidence=candidate.evidence,
            status=ProfileClaim.Status.APPROVED,
            decided=timezone.now(),
        )
        join_profile(person, profile, METHODS[candidate.evidence])
        claim.save()
    return claim


def ask(person, candidate, note):
    """Ask a community manager to join a profile matched by name.

    Args:
        person: The signed-in person.
        candidate: A name `Candidate`.
        note: What the person says to show the profile is theirs.

    Returns:
        The pending `ProfileClaim`.
    """
    profile = candidate.profile
    return ProfileClaim.objects.create(
        claimant=person,
        profile=profile,
        profile_name=profile.name,
        profile_summary=summary_of(profile),
        evidence=ProfileClaim.Evidence.NAME,
        note=note,
    )
