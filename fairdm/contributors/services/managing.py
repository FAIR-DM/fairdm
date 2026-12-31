"""The one place who manages an organization is decided."""

from contextlib import contextmanager
from typing import NamedTuple

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.utils.translation import gettext as _

from ..models import Affiliation, Organization, OrganizationRequest
from .affiliating import Affiliating

Type = Affiliation.MembershipType
Evidence = OrganizationRequest.Evidence
Status = OrganizationRequest.Status
GoesTo = OrganizationRequest.GoesTo


class ManagingRefused(Exception):
    """Signal that a change to who manages an organization is not allowed.

    The message is the sentence the person reads, in their language, so a page shows it
    as it is.
    """


class Route(NamedTuple):
    """Where a person's wish to manage an organization goes.

    Attributes:
        kind: ``manager`` when the person already manages it, ``managers`` when its
            managers decide, ``domain`` when the person's address at its domain makes
            them the owner, ``community`` when a community manager decides.
        email: The person's verified address at the organization's domains, or None.
            With ``managers`` it is evidence only and never decides.
        managers: The organization's current owner and administrator affiliations.
    """

    kind: str
    email: str | None
    managers: object


class Waiting(NamedTuple):
    """What waits for an organization's managers to decide.

    Attributes:
        affiliations: The current pending affiliations, oldest first.
        requests: The waiting requests that go to the managers, oldest first.
    """

    affiliations: object
    requests: object

    @property
    def count(self):
        """Return how many people wait, the affiliations and requests together."""
        return len(self.affiliations) + len(self.requests)


class Managing:
    """Decide who manages one organization.

    Every method that writes locks the organization's row first and reads the route
    again inside the transaction, so two people acting together get one answer.

    Args:
        organization: The organization.
        by: The person acting, none when nobody acts.

    Attributes:
        organization: The organization.
        by: The person acting.
    """

    def __init__(self, organization, by=None):
        self.organization = organization
        self.by = by

    def route_for(self, person):
        """Say where the person's wish to manage the organization goes.

        The order is: the person already manages it, there are managers, the person
        has a verified address at exactly one of its domains, and otherwise the
        community. An address on a host beneath a domain is evidence for the
        community to weigh, never ownership at once.

        Args:
            person: The person who wants to manage it.

        Returns:
            A ``Route``.
        """
        managers = self.organization.affiliations.managers().select_related("person")
        affiliating = Affiliating(person)
        email = affiliating.confirmed_email_at(self.organization, exact=True)
        beneath = None if email else affiliating.confirmed_email_at(self.organization)
        if any(affiliation.person_id == person.pk for affiliation in managers):
            kind = "manager"
        elif managers:
            kind = "managers"
        elif email:
            kind = "domain"
        else:
            kind = "community"
        return Route(kind, email or beneath, managers)

    def has_waiting_request(self, person):
        """Say whether the person has a request to manage the organization waiting.

        Args:
            person: The person.

        Returns:
            True when one is waiting.
        """
        return OrganizationRequest.objects.filter(
            person=person, organization=self.organization, status=Status.PENDING
        ).exists()

    def take_control(self, person, position="", note=""):
        """Follow the route: make the person owner or record a waiting request.

        On the ``domain`` route the person becomes the owner, an existing affiliation
        of any type or state being raised, and the request is recorded as approved by
        their address; a request of theirs already waiting is the one decided, never a
        second row. On the others a waiting request is recorded and no affiliation
        changes.

        Args:
            person: The person who wants to manage the organization.
            position: Their role at the organization.
            note: What they add for whoever decides.

        Returns:
            The recorded request.

        Raises:
            ManagingRefused: The person already manages it, or has a request waiting
                and is not on the domain route. Nothing is saved.
        """
        try:
            with transaction.atomic():
                self.lock()
                route = self.route_for(person)
                if route.kind == "manager":
                    raise ManagingRefused(
                        _("You already manage %(organization)s.")
                        % {"organization": self.organization}
                    )
                waiting = OrganizationRequest.objects.filter(
                    person=person,
                    organization=self.organization,
                    status=Status.PENDING,
                ).first()
                if waiting and route.kind != "domain":
                    raise ManagingRefused(
                        _(
                            "You already have a request to manage %(organization)s "
                            "waiting."
                        )
                        % {"organization": self.organization}
                    )
                request = waiting or OrganizationRequest(
                    person=person, organization=self.organization
                )
                request.evidence = (
                    Evidence.EMAIL_DOMAIN if route.email else Evidence.WORD
                )
                request.evidence_detail = route.email or ""
                request.goes_to = OrganizationRequest.GoesTo(route.kind)
                request.position = position or request.position
                request.note = note or request.note
                if route.kind == "domain":
                    self.raise_affiliation(person, Type.OWNER)
                    request.status = Status.APPROVED
                    request.decided_by = person
                    request.decided = timezone.now()
                request.save()
                return request
        except IntegrityError as error:
            raise ManagingRefused(
                _("You already have a request to manage %(organization)s waiting.")
                % {"organization": self.organization}
            ) from error

    def people_waiting(self):
        """Return what waits for the organization's managers.

        Returns:
            A ``Waiting`` of the current pending affiliations and the waiting requests
            that go to the managers, each oldest first, with a ``count``.
        """
        affiliations = (
            self.organization.affiliations.current()
            .filter(type=Type.PENDING)
            .select_related("person")
            .order_by("pk")
        )
        requests = (
            self.organization.manage_requests.filter(
                status=Status.PENDING, goes_to=OrganizationRequest.GoesTo.MANAGERS
            )
            .select_related("person")
            .order_by("added", "pk")
        )
        return Waiting(list(affiliations), list(requests))

    @contextmanager
    def changing(self, row):
        """Open a transaction in which the row may be changed by the acting person.

        The organization is locked, the row is read again, and the row is refused when
        it belongs to another organization, is the acting person's own or is the
        current owner's. A database constraint that stops a write is a refusal too.

        Args:
            row: An ``Affiliation`` or an ``OrganizationRequest``.

        Yields:
            The row, read again.

        Raises:
            ManagingRefused: The row is gone or may not be changed.
        """
        try:
            with transaction.atomic():
                self.lock()
                try:
                    row.refresh_from_db()
                except row.DoesNotExist as error:
                    raise ManagingRefused(
                        _("That change was already made by someone else.")
                    ) from error
                if row.organization_id != self.organization.pk:
                    raise ManagingRefused(
                        _("That does not belong to %(organization)s.")
                        % {"organization": self.organization}
                    )
                if self.by is not None and row.person_id == self.by.pk:
                    raise ManagingRefused(_("You cannot change your own standing."))
                if self.organization.affiliations.owners().filter(
                    person_id=row.person_id
                ):
                    raise ManagingRefused(
                        _("The owner of %(organization)s cannot be changed here.")
                        % {"organization": self.organization}
                    )
                yield row
        except IntegrityError as error:
            raise ManagingRefused(
                _("That change conflicts with one made at the same time.")
            ) from error

    def holds(self, affiliation, *kinds):
        """Say whether the affiliation is current and of one of the types.

        Args:
            affiliation: The affiliation.
            *kinds: Types from ``Affiliation.MembershipType``.

        Returns:
            True when it has no end date and its type is one of ``kinds``.
        """
        return affiliation.end_date is None and affiliation.type in kinds

    def awaits(self, request, decider):
        """Say whether the request waits for the given decider.

        Args:
            request: The request.
            decider: Who must be deciding it, from ``OrganizationRequest.GoesTo``.

        Returns:
            True when it is pending and goes to the decider.
        """
        return request.status == Status.PENDING and request.goes_to == decider

    def refuse_unless(self, allowed, message):
        """Refuse with the message unless the condition holds.

        Args:
            allowed: Whether the change is allowed.
            message: The sentence to show when it is not.

        Raises:
            ManagingRefused: The change is not allowed.
        """
        if not allowed:
            raise ManagingRefused(message)

    def list_as_member(self, affiliation):
        """List a waiting person as a member.

        Args:
            affiliation: The person's pending affiliation to the organization.

        Returns:
            The affiliation, now a current member's.

        Raises:
            ManagingRefused: The affiliation is not a current pending one, or may not
                be changed by the acting person.
        """
        with self.changing(affiliation) as row:
            self.refuse_unless(
                self.holds(row, Type.PENDING), _("That person is not waiting.")
            )
            row.type = Type.MEMBER
            row.save()
        return row

    def decline(self, affiliation):
        """Decline a waiting person, deleting their affiliation.

        Args:
            affiliation: The person's pending affiliation to the organization.

        Raises:
            ManagingRefused: The affiliation is not a current pending one, or may not
                be changed by the acting person.
        """
        with self.changing(affiliation) as row:
            self.refuse_unless(
                self.holds(row, Type.PENDING), _("That person is not waiting.")
            )
            row.delete()

    def approve_request(self, request, decider=GoesTo.MANAGERS):
        """Approve a request to manage the organization.

        The person becomes the owner when the organization has no current owner and an
        administrator otherwise. An existing affiliation of any type or state is
        raised, never duplicated.

        Args:
            request: A waiting request that goes to the decider.
            decider: Who is deciding it, from ``OrganizationRequest.GoesTo``: the
                organization's managers, or the community.

        Returns:
            The request, now approved and recorded as decided by the acting person.

        Raises:
            ManagingRefused: The request is not waiting for the decider, or may not be
                decided by the acting person.
        """
        with self.changing(request) as row:
            self.refuse_unless(self.awaits(row, decider), _("That request is decided."))
            owned = self.organization.affiliations.owners().exists()
            self.raise_affiliation(row.person, Type.ADMIN if owned else Type.OWNER)
            row.status = Status.APPROVED
            row.decided_by = self.by
            row.decided = timezone.now()
            row.save()
        return row

    def decline_request(self, request, note="", decider=GoesTo.MANAGERS):
        """Decline a request to manage the organization.

        Args:
            request: A waiting request that goes to the decider.
            note: What the acting person adds for the requester.
            decider: Who is deciding it, from ``OrganizationRequest.GoesTo``: the
                organization's managers, or the community.

        Returns:
            The request, now declined and recorded as decided by the acting person.

        Raises:
            ManagingRefused: The request is not waiting for the decider, or may not be
                decided by the acting person.
        """
        with self.changing(request) as row:
            self.refuse_unless(self.awaits(row, decider), _("That request is decided."))
            row.status = Status.DECLINED
            row.decided_by = self.by
            row.decided = timezone.now()
            row.decision_note = note
            row.save()
        return row

    def make_manager(self, affiliation):
        """Make a member who has joined the portal an administrator.

        Args:
            affiliation: The person's current member affiliation.

        Returns:
            The affiliation, now an administrator's.

        Raises:
            ManagingRefused: The affiliation is not a current member's, the person
                cannot sign in, or the acting person may not change it.
        """
        with self.changing(affiliation) as row:
            self.refuse_unless(
                self.holds(row, Type.MEMBER),
                _("Only a member can be made a manager."),
            )
            self.refuse_unless(
                row.person.can_sign_in(),
                _("%(person)s has not joined, so cannot manage anything.")
                % {"person": row.person},
            )
            row.type = Type.ADMIN
            row.save()
        return row

    def make_member(self, affiliation):
        """Make an administrator a member, keeping their affiliation.

        Args:
            affiliation: The person's current administrator affiliation.

        Returns:
            The affiliation, now a member's.

        Raises:
            ManagingRefused: The affiliation is not a current administrator's, or the
                acting person may not change it.
        """
        with self.changing(affiliation) as row:
            self.refuse_unless(
                self.holds(row, Type.ADMIN),
                _("Only a manager can be made a member."),
            )
            row.type = Type.MEMBER
            row.save()
        return row

    def remove(self, affiliation):
        """Remove a member or a waiting person, deleting their affiliation.

        Args:
            affiliation: The person's current member or pending affiliation.

        Raises:
            ManagingRefused: The affiliation is not a current member's or pending one,
                or the acting person may not change it.
        """
        with self.changing(affiliation) as row:
            self.refuse_unless(
                self.holds(row, Type.PENDING, Type.MEMBER),
                _("Only a member can be removed. Make a manager a member first."),
            )
            row.delete()

    def hand_over(self, affiliation):
        """Hand ownership to a current administrator, who becomes the owner.

        The former owner stays an administrator, in the same step.

        Args:
            affiliation: The administrator's current affiliation.

        Returns:
            The affiliation, now the owner's.

        Raises:
            ManagingRefused: The acting person is not the current owner, the affiliation
                is not a current administrator's, or the person cannot become owner.
        """
        with self.changing(affiliation) as row:
            self.refuse_unless(
                self.by is not None
                and self.organization.affiliations.owners()
                .filter(person_id=self.by.pk)
                .exists(),
                _("Only the owner can hand over ownership."),
            )
            self.refuse_unless(
                self.holds(row, Type.ADMIN),
                _("Ownership can only be handed to a manager."),
            )
            try:
                self.organization.transfer_ownership(row.person)
            except ValidationError as error:
                raise ManagingRefused(" ".join(error.messages)) from error
            row.refresh_from_db()
        return row

    def lock(self):
        """Lock the organization's row until the surrounding transaction ends.

        Call it inside ``transaction.atomic()``.
        """
        Organization.objects.select_for_update(of=("self",)).get(
            pk=self.organization.pk
        )

    def raise_affiliation(self, person, kind):
        """Give the person an affiliation of at least the type, current.

        An existing affiliation, of any type or state, has its end date cleared and
        keeps the higher of its type and ``kind``. Otherwise one is made.

        Args:
            person: The person.
            kind: The type to give, from ``Affiliation.MembershipType``.

        Returns:
            The affiliation.
        """
        affiliation, made = Affiliation.objects.get_or_create(
            person=person, organization=self.organization, defaults={"type": kind}
        )
        if not made:
            affiliation.end_date = None
            affiliation.type = max(affiliation.type, kind)
            affiliation.save()
        return affiliation
