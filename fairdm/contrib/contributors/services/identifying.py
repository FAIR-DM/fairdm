"""The one place a person's ORCID iD and other identifiers are read and linked."""

import re

from allauth.socialaccount.models import SocialAccount
from django.db import IntegrityError, transaction
from django.db.models import Value
from django.db.models.functions import Replace
from django.utils.translation import gettext_lazy as _

from fairdm.core.abstract import AbstractIdentifier
from fairdm.core.vocabularies import ISNI, ORCID, RESEARCHER_ID

from ..models import ContributorIdentifier


class Identifying:
    """Say which identifiers a person holds and keep their ORCID iD in step with allauth.

    Args:
        person: The person whose identifiers are read and changed.

    Attributes:
        person: The person whose identifiers are read and changed.
        FORMATS: For each identifier type a person is offered, its ``label``, a
            ``pattern`` and an ``example``. A pattern is applied with ``fullmatch`` to
            a value in upper case and without spaces.
    """

    FORMATS = {
        RESEARCHER_ID: {
            "label": _("ResearcherID"),
            "pattern": re.compile(r"[A-Z]{1,3}-[0-9]{4}-[0-9]{4}"),
            "example": "A-1234-2008",
        },
        ISNI: {
            "label": _("ISNI"),
            "pattern": re.compile(r"[0-9]{15}[0-9X]"),
            "example": "0000 0001 2345 6789",
        },
    }

    def __init__(self, person):
        self.person = person

    @classmethod
    def normalise(cls, type_, value):
        """Write a typed value the way it is stored.

        Args:
            type_: One of the offered identifier types.
            value: The value as typed.

        Returns:
            The value in upper case and without spaces, or None when it does not
            match the format of its type.
        """
        stored = value.upper().replace(" ", "")
        if cls.FORMATS[type_]["pattern"].fullmatch(stored):
            return stored
        return None

    @staticmethod
    def holder_of(type_, value, exclude=None):
        """Find the identifier that holds a value, in any identifier model.

        An ISNI is compared with its spaces removed on both sides, so the same ISNI is
        found in either spelling.

        Args:
            type_: The identifier type.
            value: The value to look for.
            exclude: A contributor whose own identifiers are not counted.

        Returns:
            The identifier row holding the value, or None.
        """
        spaceless = type_ == ISNI
        wanted = value.replace(" ", "") if spaceless else value
        for model in AbstractIdentifier.__subclasses__():
            queryset = model.objects.all()
            if spaceless:
                queryset = queryset.alias(
                    spaceless=Replace("value", Value(" "), Value(""))
                ).filter(spaceless=wanted)
            else:
                queryset = queryset.filter(value=wanted)
            if exclude is not None and model is ContributorIdentifier:
                queryset = queryset.exclude(related_id=exclude.pk)
            found = queryset.first()
            if found is not None:
                return found
        return None

    def orcid_account(self):
        """Return the person's linked ORCID account.

        Returns:
            The person's allauth ``SocialAccount`` of provider ``orcid``, or None.
        """
        return SocialAccount.objects.filter(user=self.person, provider="orcid").first()

    def orcid(self):
        """Return the person's ORCID iD when it was proved by signing in.

        Returns:
            The iD when the person has a linked ORCID account and their profile holds
            an ORCID identifier equal to its ``uid``, otherwise None.
        """
        account = self.orcid_account()
        if account is None:
            return None
        holds = ContributorIdentifier.objects.filter(
            related=self.person, type_id=ORCID, value=account.uid
        ).exists()
        return account.uid if holds else None

    def link_orcid(self, account):
        """Put the iD of a linked ORCID account on the person's profile.

        Nothing changes when any profile already holds the iD: the person's own, or
        another that keeps it until its holder is settled. Otherwise the person's own
        ORCID identifier takes the new value, or one is created.

        Args:
            account: The person's ``SocialAccount`` of provider ``orcid``.
        """
        if self.holder_of(ORCID, account.uid) is not None:
            return
        own = ContributorIdentifier.objects.filter(
            related=self.person, type_id=ORCID
        ).first()
        try:
            with transaction.atomic():
                if own is None:
                    ContributorIdentifier.objects.create(
                        related=self.person, type_id=ORCID, value=account.uid
                    )
                else:
                    own.value = account.uid
                    own.save(update_fields=["value"])
        except IntegrityError:
            return

    def unlink_orcid(self, account):
        """Take the iD of an unlinked ORCID account off the person's profile.

        Args:
            account: The ``SocialAccount`` allauth removed. Its ``uid`` is read from
                the object, as the row is gone.
        """
        ContributorIdentifier.objects.filter(
            related=self.person, type_id=ORCID, value=account.uid
        ).delete()
