"""The one place the organizations a person works at are changed."""

from allauth.account.models import EmailAddress
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.utils.translation import gettext as _

from ..models import Affiliation, Organization


class AffiliationRefused(Exception):
    """Signal that a change to a person's affiliations is not allowed.

    The message is the sentence the person reads, in their language, so a page shows it
    as it is.
    """


class Affiliating:
    """Add, end and remove the organizations one person works at.

    Args:
        person: The person whose affiliations are changed.

    Attributes:
        person: The person whose affiliations are changed.
    """

    def __init__(self, person):
        self.person = person

    def has_confirmed_email_at(self, organization):
        """Say whether the person has a confirmed email address at the organization.

        An address counts when its whole host, in lower case, is one of the
        organization's domains or ends with a dot and one of them, so
        ``user@mail.example.org`` is at ``example.org`` while ``user@evil-example.org``
        and ``user@example.org.evil.net`` are not. Only addresses the person has
        verified count.

        Args:
            organization: The organization, whose ``domains()`` are compared.

        Returns:
            True when one of the person's verified addresses is at the organization.
        """
        return self.confirmed_email_at(organization) is not None

    def confirmed_email_at(self, organization, exact=False):
        """Return the person's first verified address at the organization.

        The address is compared as ``has_confirmed_email_at`` describes. Addresses the
        person has not verified never count.

        Args:
            organization: The organization, whose ``domains()`` are compared.
            exact: Count only an address whose whole host is one of the domains, never
                a host beneath one.

        Returns:
            The address, or None when none of the verified ones is at the
            organization.
        """
        domains = organization.domains()
        if not domains:
            return None
        addresses = (
            EmailAddress.objects.filter(user=self.person, verified=True)
            .order_by("pk")
            .values_list("email", flat=True)
        )
        return next(
            (
                address
                for address in addresses
                if organization.has_email_at(address, domains, exact=exact)
            ),
            None,
        )

    def create_organization(
        self,
        name,
        kind,
        city,
        *,
        parent=None,
        website="",
        profile="",
        department="",
        start="",
        end="",
        primary=False,
    ):
        """Make an organization the portal does not hold, with the person as its owner.

        The organization and the owner's affiliation are made together or not at all.
        The affiliation takes the department, the start date and the primary rules of
        ``affiliate``.

        Args:
            name: The organization's name.
            kind: One of the organization types.
            city: The city it is in.
            parent: The organization it is part of, none for a top-level one.
            website: Its web address, empty for none. It is stored as the only entry
                of the organization's links.
            profile: A description of it, empty for none.
            department: The department or group there, empty for none.
            start: When the person began, as ``YYYY``, ``YYYY-MM`` or ``YYYY-MM-DD``,
                empty for unknown.
            end: When the person left. It has to be empty: an ended owner affiliation
                gives no ownership.
            primary: Whether to make it the person's primary affiliation.

        Returns:
            The new organization.

        Raises:
            AffiliationRefused: ``end`` is given. Nothing is made.
        """
        if end:
            raise AffiliationRefused(
                _(
                    "You cannot have left an organization you have just added. "
                    "Leave Until empty."
                )
            )
        with transaction.atomic():
            first = not self.person.affiliations.current().exists()
            organization = Organization.objects.create(
                name=name,
                type=kind,
                city=city,
                parent=parent,
                profile=profile,
                links=[website] if website else [],
            )
            Affiliation.objects.create(
                person=self.person,
                organization=organization,
                type=Affiliation.MembershipType.OWNER,
                department=department,
                start_date=start or None,
                is_primary=primary or first,
            )
        return organization

    def affiliate(self, organization, *, department, start, end, primary):
        """Add an organization to the person's affiliations.

        The affiliation is a member's when the person has a confirmed email address at
        the organization or when nobody else manages it, and pending otherwise, until a
        manager confirms it. It is the person's primary one when they have no current
        affiliation or ``primary`` is set, and never when it has ended.

        Args:
            organization: The organization.
            department: The department or group there, empty for none.
            start: When the person began, as ``YYYY``, ``YYYY-MM`` or ``YYYY-MM-DD``,
                empty for unknown.
            end: When the person left, in the same forms, empty when they still work
                there.
            primary: Whether to make it the person's primary affiliation.

        Returns:
            The new affiliation.

        Raises:
            AffiliationRefused: The person already has an affiliation to the
                organization, of any type. Nothing is changed.
        """
        refusal = AffiliationRefused(
            _("You are already affiliated with %(organization)s.")
            % {"organization": organization}
        )
        if self.person.affiliations.filter(organization=organization).exists():
            raise refusal
        confirmed = self.has_confirmed_email_at(organization)
        try:
            with transaction.atomic():
                vouched = (
                    organization.affiliations.managers()
                    .exclude(person=self.person)
                    .exists()
                )
                first = not self.person.affiliations.current().exists()
                kind = (
                    Affiliation.MembershipType.MEMBER
                    if confirmed or not vouched
                    else Affiliation.MembershipType.PENDING
                )
                return Affiliation.objects.create(
                    person=self.person,
                    organization=organization,
                    type=kind,
                    department=department,
                    start_date=start or None,
                    end_date=end or None,
                    is_primary=not end and (primary or first),
                )
        except IntegrityError as error:
            raise refusal from error

    def end(self, affiliation):
        """End one of the person's affiliations this year.

        The affiliation stops being primary and no other one becomes primary.

        Args:
            affiliation: The affiliation to end.

        Raises:
            AffiliationRefused: It is not the person's, it has already ended, or it is
                an owner's, which has to be handed on first.
        """
        self.require_changeable(affiliation, _("end"))
        if affiliation.end_date is not None:
            raise AffiliationRefused(_("This affiliation has already ended."))
        affiliation.end_date = str(timezone.now().year)
        affiliation.is_primary = False
        affiliation.save()

    def remove(self, affiliation):
        """Delete one of the person's affiliations.

        Args:
            affiliation: The affiliation to delete.

        Raises:
            AffiliationRefused: It is not the person's, or it is an owner's, which has
                to be handed on first.
        """
        self.require_changeable(affiliation, _("remove"))
        affiliation.delete()

    def make_primary(self, affiliation):
        """Make one of the person's current affiliations their only primary one.

        Args:
            affiliation: The affiliation to make primary.

        Raises:
            AffiliationRefused: It is not the person's, or it has ended.
        """
        self.require_theirs(affiliation)
        if affiliation.end_date is not None:
            raise AffiliationRefused(
                _("An affiliation that has ended cannot be your primary one.")
            )
        affiliation.is_primary = True
        affiliation.save()

    def require_theirs(self, affiliation):
        """Refuse an affiliation that belongs to somebody else.

        Args:
            affiliation: The affiliation to check.

        Raises:
            AffiliationRefused: It is not the person's.
        """
        if affiliation.person_id != self.person.pk:
            raise AffiliationRefused(_("That affiliation is not yours to change."))

    def require_changeable(self, affiliation, action):
        """Refuse to end or remove an affiliation that is not the person's or is an
        owner's.

        Args:
            affiliation: The affiliation to check.
            action: The word for what is refused, ``end`` or ``remove``, in the person's
                language.

        Raises:
            AffiliationRefused: It is not the person's, or it is an owner's.
        """
        self.require_theirs(affiliation)
        if affiliation.type == Affiliation.MembershipType.OWNER:
            raise AffiliationRefused(
                _(
                    "You own %(organization)s. Hand it on to somebody else before "
                    "you %(action)s your affiliation."
                )
                % {"organization": affiliation.organization, "action": action}
            )
