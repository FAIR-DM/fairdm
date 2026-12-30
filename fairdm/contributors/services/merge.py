"""Person merge service that moves one person's data to another and deletes the first."""

from __future__ import annotations

from typing import TYPE_CHECKING

from django.db import transaction
from django.utils.translation import gettext_lazy as _

from fairdm.contributors.exceptions import ClaimingError
from fairdm.contributors.signals import AccountCare

if TYPE_CHECKING:
    from fairdm.contributors.models import Person


ACCOUNT_MERGE_REFUSAL = _(
    "You may not merge %(person)s into another person. A superuser's account, "
    "another role holder's and your own can be merged away only by a superuser."
)
OWN_MERGE_REFUSAL = _(
    "You cannot merge a profile into your own account. Another Community Manager "
    "or a superuser does that."
)
ROLE_MERGE_REFUSAL = _(
    "%(person)s holds a portal role. Take the role away before merging, so it is not "
    "lost or given to someone else by the merge."
)
REQUEST_MERGE_REFUSAL = _(
    "%(person)s has an organisation request waiting. Decide it before merging."
)


def may_merge_away(person: Person, by: Person | None) -> bool:
    """Say whether ``by`` may merge ``person`` away, deleting it.

    A Community Manager may discard an ordinary member's account, and never a
    superuser's, another role holder's or their own
    (:meth:`~fairdm.contributors.models.Person.account_may_be_changed_by`). A superuser
    may discard anyone. Other staff may discard only a profile nobody holds as an
    account.

    Args:
        person: The person who would be deleted.
        by: The person asking, or None for code that runs without one, such as a shell.

    Returns:
        True when the merge may discard ``person``.
    """
    return by is None or person.account_may_be_changed_by(by)


def merge_persons(
    person_keep: Person,
    person_discard: Person,
    method: str | None = None,
    initiated_by: Person | None = None,
) -> Person:
    """Merge ``person_discard`` into ``person_keep`` in one atomic transaction.

    The kept person receives the discarded person's contributions, identifiers,
    affiliations, email addresses and stored permissions on other objects, and the
    discarded person is deleted. Where both are credited on one record, the kept credit
    holds the roles of both, the higher level, and is named in the citation when either
    was. Where both belong to one organisation, the kept affiliation takes the higher
    membership type. The kept person's account state, claimed and active or not, is left
    as it was, and so is their primary affiliation and primary email address. Stored
    permissions on projects, datasets, samples and measurements are not copied, because
    levels move with the contributions. Any error rolls the whole merge back.

    Args:
        person_keep: The person that survives.
        person_discard: The person that is deleted.
        method: The ``ClaimMethod`` written to the claiming log. Defaults to an
            administrator's merge.
        initiated_by: The person who asked for the merge, for the claiming log and for
            :func:`may_merge_away`.

    Returns:
        The updated ``person_keep``.

    Raises:
        ClaimingError: Both arguments are the same person, either has its name
            withheld, ``initiated_by`` may not discard ``person_discard``
            (:func:`may_merge_away`), or ``person_discard`` holds a portal role or has
            an organisation request waiting, which the merge would lose.
    """
    from fairdm.contributors.models import (
        ClaimMethod,
        OrganizationRequest,
        WithheldProfile,
    )

    if person_keep.pk == person_discard.pk:
        raise ClaimingError("Cannot merge a Person with itself.")
    if WithheldProfile.objects.filter(
        person__in=[person_keep.pk, person_discard.pk]
    ).exists():
        raise ClaimingError(
            "A profile with its name withheld cannot be merged, so its details stay."
        )
    if not may_merge_away(person_discard, initiated_by):
        raise ClaimingError(ACCOUNT_MERGE_REFUSAL % {"person": person_discard})
    if (
        initiated_by is not None
        and initiated_by.pk == person_keep.pk
        and not initiated_by.is_superuser
        and method in (None, ClaimMethod.ADMIN_MERGE)
    ):
        raise ClaimingError(OWN_MERGE_REFUSAL)
    if person_discard.groups.exists():
        raise ClaimingError(ROLE_MERGE_REFUSAL % {"person": person_discard})
    if OrganizationRequest.objects.filter(
        person=person_discard, status=OrganizationRequest.Status.PENDING
    ).exists():
        raise ClaimingError(REQUEST_MERGE_REFUSAL % {"person": person_discard})

    with transaction.atomic():
        _reassign_contributions(person_keep, person_discard)
        _reassign_identifiers(person_keep, person_discard)
        _reassign_affiliations(person_keep, person_discard)
        _reassign_allauth_records(person_keep, person_discard)
        _transfer_permissions(person_keep, person_discard)
        _merge_profile_fields(person_keep, person_discard)
        _reassign_requests(person_keep, person_discard)
        _invalidate_sessions(person_discard)

        from fairdm.contributors.utils.audit import log_claiming_event

        log_claiming_event(
            method=method or ClaimMethod.ADMIN_MERGE,
            source=person_discard,
            target=person_keep,
            initiated_by=initiated_by,
            success=True,
            details={
                "kept_pk": str(person_keep.pk),
                "discarded_pk": str(person_discard.pk),
            },
        )

        if initiated_by is not None and initiated_by.pk != person_keep.pk:
            AccountCare.record(
                initiated_by,
                AccountCare.MERGED,
                person_keep,
                description=str(person_discard),
            )
        person_discard.delete()

    return person_keep


def _reassign_contributions(keep: Person, discard: Person) -> None:
    """Move Contributions from discard to keep, joining the two where both are credited.

    A record both people are credited on keeps the kept person's entry, with its
    organization as it is. It takes the higher of the two levels, the roles of both, and
    is named in the citation when either was. The discarded person's entry there is
    dropped.

    Args:
        keep: The person who remains.
        discard: The person merged into ``keep``.
    """
    from fairdm.contributors.models import Contribution

    for contrib in Contribution.objects.filter(contributor=discard):
        kept = Contribution.objects.filter(
            contributor=keep,
            content_type=contrib.content_type,
            object_id=contrib.object_id,
        ).first()
        if kept is None:
            contrib.contributor = keep
            contrib.save(update_fields=["contributor"])
            continue
        if contrib.level is not None and (
            kept.level is None or contrib.level > kept.level
        ):
            kept.level = contrib.level
        kept.in_citation = kept.in_citation or contrib.in_citation
        kept.save(update_fields=["level", "in_citation"])
        kept.roles.add(*contrib.roles.all())
        contrib.delete()


def _reassign_identifiers(keep: Person, discard: Person) -> None:
    """Move ContributorIdentifiers from discard to keep, avoiding constraint violations.

    Args:
        keep: The person who remains.
        discard: The person merged into ``keep``.
    """
    from fairdm.contributors.models import ContributorIdentifier

    for identifier in ContributorIdentifier.objects.filter(related=discard):
        # `value` is globally unique, and a contributor holds one identifier per type.
        value_exists = (
            ContributorIdentifier.objects.filter(value=identifier.value)
            .exclude(pk=identifier.pk)
            .exists()
        )
        type_exists_on_keep = ContributorIdentifier.objects.filter(
            related=keep, type=identifier.type
        ).exists()

        if value_exists or type_exists_on_keep:
            identifier.delete()
        else:
            # `update()` skips the AFTER_CREATE hook that would queue a sync task.
            ContributorIdentifier.objects.filter(pk=identifier.pk).update(
                related_id=keep.pk
            )


def _reassign_affiliations(keep: Person, discard: Person) -> None:
    """Move Affiliations from discard to keep, joining the two where both belong.

    Where both belong to one organisation, the kept affiliation takes the higher
    membership type, so an owner stays its owner. A moved affiliation is primary only
    when the kept person has no primary affiliation of their own.

    Args:
        keep: The person who remains.
        discard: The person merged into ``keep``.
    """
    from fairdm.contributors.models import Affiliation

    keep_has_primary = Affiliation.objects.filter(person=keep, is_primary=True).exists()
    for affil in Affiliation.objects.filter(person=discard):
        kept = Affiliation.objects.filter(
            person=keep, organization=affil.organization
        ).first()
        if kept is None:
            # `update()` skips `Affiliation.save`, which would demote the kept primary.
            Affiliation.objects.filter(pk=affil.pk).update(
                person=keep, is_primary=affil.is_primary and not keep_has_primary
            )
            keep_has_primary = keep_has_primary or affil.is_primary
            continue
        if affil.type > kept.type:
            Affiliation.objects.filter(pk=kept.pk).update(type=affil.type)
        affil.delete()


def _reassign_allauth_records(keep: Person, discard: Person) -> None:
    """Transfer allauth EmailAddress and SocialAccount records to keep.

    The kept person's primary address stays their only primary one. The address the
    discarded person was credited under becomes an unconfirmed address of the kept
    person, unless somebody already has it.

    Args:
        keep: The person who remains.
        discard: The person merged into ``keep``.
    """
    from allauth.account.models import EmailAddress

    keep_has_primary = EmailAddress.objects.filter(user=keep, primary=True).exists()
    for email_addr in EmailAddress.objects.filter(user=discard):
        already_exists = EmailAddress.objects.filter(
            user=keep,
            email__iexact=email_addr.email,
        ).exists()
        if already_exists:
            email_addr.delete()
            continue
        email_addr.user = keep
        email_addr.primary = email_addr.primary and not keep_has_primary
        keep_has_primary = keep_has_primary or email_addr.primary
        email_addr.save(update_fields=["user", "primary"])
    if (
        discard.email
        and not EmailAddress.objects.filter(email__iexact=discard.email).exists()
    ):
        EmailAddress.objects.create(
            user=keep, email=discard.email, primary=False, verified=False
        )

    try:
        from allauth.socialaccount.models import SocialAccount

        SocialAccount.objects.filter(user=discard).update(user=keep)
    except ImportError:
        pass


def _transfer_permissions(keep: Person, discard: Person) -> None:
    """Copy guardian object-level permissions from discard to keep, except on core records.

    A stored row grants nothing on a project, dataset, sample or measurement: what a person may
    do there is the level of their contribution, which ``_reassign_contributions`` carries over.
    A failure rolls the merge back, so no permission is lost silently.

    Args:
        keep: The person who remains.
        discard: The person merged into ``keep``.
    """
    from guardian.models import UserObjectPermission

    from fairdm.contributors.access import RecordAccess

    for perm in UserObjectPermission.objects.filter(user=discard):
        if RecordAccess.is_core_record(perm.content_object):
            continue
        UserObjectPermission.objects.assign_perm(
            perm.permission.codename,
            keep,
            perm.content_object,  # type: ignore[arg-type]
        )


def requests_moving(discard: Person, keep: Person | None = None):
    """Return the claims and invitations that move when ``discard`` is merged away.

    Claims of every status move, so a decided claim stays on record. A claim between the
    two people does not move: it has nothing left to ask for. Without ``keep``, as on
    the page that asks who to merge into, every claim of ``discard`` is counted.

    Args:
        discard: The person who would be merged away.
        keep: The person who would remain, if known.

    Returns:
        A tuple of the claims, as a queryset, and the invitations, as a queryset.
    """
    from django.db.models import Q

    from fairdm.contrib.onboarding.models import Invitation, ProfileClaim

    claims = ProfileClaim.objects.filter(Q(claimant=discard) | Q(profile=discard))
    if keep is not None:
        claims = claims.exclude(
            Q(claimant=discard, profile=keep) | Q(claimant=keep, profile=discard)
        )
    return claims, Invitation.objects.filter(profile=discard)


def _reassign_requests(keep: Person, discard: Person) -> None:
    """Move the claims and invitations of the discarded person to the survivor.

    Args:
        keep: The person who remains.
        discard: The person merged into ``keep``.
    """
    claims, invitations = requests_moving(discard, keep)
    claim_ids = list(claims.values_list("pk", flat=True))
    claims = claims.model.objects.filter(pk__in=claim_ids)
    claims.filter(claimant=discard).update(claimant=keep)
    claims.filter(profile=discard).update(profile=keep)
    invitations.update(profile=keep)


def _invalidate_sessions(person: Person) -> None:
    """End every session the discarded person is signed in with.

    allauth records each sign-in against the account, so only that person's sessions
    are read.

    Args:
        person: The person merged away.
    """
    from allauth.usersessions.models import UserSession

    for session in UserSession.objects.filter(user=person):
        session.end()


def _merge_profile_fields(keep: Person, discard: Person) -> None:
    """Copy non-blank fields from discard to keep if keep's field is blank/None.

    Args:
        keep: The person who remains.
        discard: The person merged into ``keep``.
    """
    fields_to_check = ["profile", "image"]
    update_fields = []
    for field_name in fields_to_check:
        keep_val = getattr(keep, field_name, None)
        discard_val = getattr(discard, field_name, None)
        if not keep_val and discard_val:
            setattr(keep, field_name, discard_val)
            update_fields.append(field_name)

    if update_fields:
        keep.save(update_fields=update_fields)
