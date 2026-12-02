"""Claiming services that activate an unclaimed person by ORCID, email or token.

Expected, user-facing failures raise ``ClaimingError``. Programmer errors propagate unchanged.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

WITHHELD_MESSAGE = "This profile's name is withheld, so it cannot be joined."
"""What a person is told when the profile they try to join has its name withheld."""

if TYPE_CHECKING:
    from allauth.socialaccount.models import SocialLogin

    from fairdm.contrib.contributors.models import Person


def claim_via_orcid(person: Person, sociallogin: SocialLogin) -> Person:
    """Activate an unclaimed person through an ORCID social login.

    The person is marked claimed and active, the social login is connected to them,
    and the outcome is written to the claiming audit log, failures included.

    Args:
        person: The unclaimed person to activate.
        sociallogin: The allauth social login for the ORCID account.

    Returns:
        The now-claimed person.

    Raises:
        ClaimingError: The person is already claimed or deactivated.
    """
    from fairdm.contrib.contributors.exceptions import ClaimingError
    from fairdm.contrib.contributors.models import ClaimMethod
    from fairdm.contrib.contributors.utils.audit import log_claiming_event

    orcid_uid = getattr(getattr(sociallogin, "account", None), "uid", "")

    if person.is_claimed:
        log_claiming_event(
            method=ClaimMethod.ORCID,
            source=person,
            target=None,
            success=False,
            failure_reason="Person is already claimed.",
            details={"orcid": orcid_uid},
        )
        raise ClaimingError("This profile has already been claimed.")

    if not person.is_active:
        log_claiming_event(
            method=ClaimMethod.ORCID,
            source=person,
            target=None,
            success=False,
            failure_reason="Person is banned (is_active=False).",
            details={"orcid": orcid_uid},
        )
        raise ClaimingError("This profile is banned and cannot be claimed.")

    person.is_claimed = True
    person.is_active = True
    person.save(update_fields=["is_claimed", "is_active"])

    sociallogin.connect(
        sociallogin.request if hasattr(sociallogin, "request") else None, person
    )

    log_claiming_event(
        method=ClaimMethod.ORCID,
        source=person,
        target=person,
        success=True,
        details={"orcid": orcid_uid},
    )

    return person


def claim_via_email(person: Person) -> Person | None:
    """Activate an unclaimed person after email verification.

    Does nothing unless ``ACCOUNT_EMAIL_VERIFICATION`` is ``mandatory``, so a signal handler
    can call it without checking. The outcome is written to the claiming audit log.

    Args:
        person: The unclaimed person to activate.

    Returns:
        The now-claimed person, or None when verification is not mandatory.

    Raises:
        ClaimingError: The person is already claimed or deactivated.
    """
    from django.conf import settings

    from fairdm.contrib.contributors.exceptions import ClaimingError
    from fairdm.contrib.contributors.models import ClaimMethod
    from fairdm.contrib.contributors.utils.audit import log_claiming_event

    if getattr(settings, "ACCOUNT_EMAIL_VERIFICATION", "mandatory") != "mandatory":
        return None

    if person.is_claimed:
        log_claiming_event(
            method=ClaimMethod.EMAIL,
            source=person,
            target=None,
            success=False,
            failure_reason="Person is already claimed.",
        )
        raise ClaimingError("This profile has already been claimed.")

    if not person.is_active:
        log_claiming_event(
            method=ClaimMethod.EMAIL,
            source=person,
            target=None,
            success=False,
            failure_reason="Person is banned (is_active=False).",
        )
        raise ClaimingError("This profile is banned and cannot be claimed.")

    person.is_claimed = True
    person.is_active = True
    person.save(update_fields=["is_claimed", "is_active"])

    log_claiming_event(
        method=ClaimMethod.EMAIL,
        source=person,
        target=person,
        success=True,
    )

    return person


def join_profile(
    account: Person,
    profile: Person,
    method: str,
    initiated_by: Person | None = None,
) -> Person:
    """Attach an unclaimed profile to the account that proved it is theirs.

    The account survives. The profile's contributions, identifiers, affiliations and
    email addresses move to it, the profile's names are kept among the account's other
    names, and the profile is deleted. The outcome is written to the claiming audit
    log, failures included.

    Args:
        account: The person who holds the login and keeps their record.
        profile: The unclaimed profile that is joined to the account.
        method: The ``ClaimMethod`` the evidence came by.
        initiated_by: The person who decided the join, when it was not the account.

    Returns:
        The account, now holding the profile's records.

    Raises:
        ClaimingError: The profile is the account itself, is already claimed, has
            signed in, is deactivated or has its name withheld.
    """
    from django.db import transaction

    from fairdm.contrib.contributors.exceptions import ClaimingError
    from fairdm.contrib.contributors.models import Person, WithheldProfile
    from fairdm.contrib.contributors.services.merge import merge_persons
    from fairdm.contrib.contributors.utils.audit import log_claiming_event

    if profile.pk == account.pk:
        raise ClaimingError("A profile cannot be joined to itself.")

    with transaction.atomic():
        locked = Person.objects.select_for_update().filter(pk=profile.pk).first()
        if locked is None:
            reason = "Person no longer exists."
        elif locked.is_claimed or locked.last_login is not None:
            reason = "Person is already claimed."
        elif not locked.is_active:
            reason = "Person is banned (is_active=False)."
        elif WithheldProfile.objects.filter(person=locked).exists():
            reason = "Person's name is withheld."
        else:
            reason = ""
        if not reason:
            others = list(account.alternative_names or [])
            for name in (locked.name, *(locked.alternative_names or [])):
                if name and name != account.name and name not in others:
                    others.append(name)
            merge_persons(
                account,
                locked,
                method=method,
                initiated_by=initiated_by or account,
            )
            account.refresh_from_db()
            account.alternative_names = others
            account.save(update_fields=["alternative_names"])
    if reason:
        log_claiming_event(
            method=method,
            source=locked,
            target=None,
            initiated_by=initiated_by or account,
            success=False,
            failure_reason=reason,
        )
        if (
            locked is not None
            and WithheldProfile.objects.filter(person=locked).exists()
        ):
            raise ClaimingError(WITHHELD_MESSAGE)
        raise ClaimingError(
            "This profile is banned and cannot be claimed."
            if locked is not None and not locked.is_active and not locked.is_claimed
            else "This profile has already been claimed."
        )
    return account


def claim_via_token(token_string: str, user: Person) -> Person:
    """Attach the unclaimed person a signed claim token names to the signed-in account.

    The account that confirms keeps their record and receives the profile's
    contributions, through ``join_profile``. The outcome is written to the claiming
    audit log.

    Args:
        token_string: The signed token from ``generate_claim_token``.
        user: The authenticated person claiming the profile.

    Returns:
        The account, now holding the profile's records.

    Raises:
        ClaimingError: The token is tampered, expired or already used, or its person is deactivated.
    """
    from fairdm.contrib.contributors.exceptions import ClaimingError
    from fairdm.contrib.contributors.models import ClaimMethod
    from fairdm.contrib.contributors.utils.audit import log_claiming_event
    from fairdm.contrib.contributors.utils.tokens import validate_claim_token

    try:
        person = validate_claim_token(token_string)
    except ClaimingError as exc:
        log_claiming_event(
            method=ClaimMethod.TOKEN,
            source=None,
            target=None,
            initiated_by=user,
            success=False,
            failure_reason=str(exc),
        )
        raise

    return join_profile(user, person, ClaimMethod.TOKEN)
