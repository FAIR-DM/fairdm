"""A community manager's decisions on what people ask the portal for."""

from allauth.account.models import EmailAddress
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.template.loader import render_to_string
from django.utils import timezone
from django.utils.translation import gettext as _

from fairdm.contrib.contributors.exceptions import ClaimingError
from fairdm.contrib.contributors.models import (
    ClaimMethod,
    Organization,
    OrganizationRequest,
)
from fairdm.contrib.contributors.services.affiliating import Affiliating
from fairdm.contrib.contributors.services.claiming import join_profile
from fairdm.contrib.contributors.services.identifying import Identifying
from fairdm.contrib.contributors.services.managing import Managing, ManagingRefused
from fairdm.contrib.identity.models import Identity

from .joining import credits_of
from .models import ProfileClaim


class ReviewRefused(ValueError):
    """Signal that a decision cannot be made.

    The message is the sentence the person reads, in their language, so a page shows it
    as it is.
    """


class Reviewing:
    """Decide the requests that wait for a community manager.

    Each decision runs in one transaction on a locked row, and a refusal is raised
    after the transaction is left, so what the join wrote to the claiming log is kept.

    Args:
        by: The community manager who decides.

    Attributes:
        by: The community manager who decides.
    """

    def __init__(self, by):
        self.by = by

    def side(self, person):
        """Describe one side of a claim for the page.

        Args:
            person: The claimant or the profile.

        Returns:
            A dict with ``orcid``, the iD proved by signing in or None,
            ``organizations``, the names of the organizations the person is affiliated
            with in alphabetical order, and ``emails``, their verified email addresses
            in alphabetical order.
        """
        affiliations = person.affiliations.select_related("organization")
        emails = EmailAddress.objects.filter(user=person, verified=True)
        return {
            "orcid": Identifying(person).orcid(),
            "organizations": list(
                affiliations.order_by("organization__name").values_list(
                    "organization__name", flat=True
                )
            ),
            "emails": list(emails.order_by("email").values_list("email", flat=True)),
        }

    def evidence(self, claimant, profile):
        """List where the claimant has an email address the profile's organizations use.

        Args:
            claimant: The person who made the claim.
            profile: The profile claimed.

        Returns:
            A list of ``(email, organization)`` pairs, one for each organization the
            profile is affiliated with or credited at where the claimant has a verified
            address at one of its domains, ordered by the organization's name.
        """
        organizations = Organization.objects.filter(
            pk__in=[
                *profile.affiliations.values_list("organization_id", flat=True),
                *profile.contributions.exclude(affiliation=None).values_list(
                    "affiliation_id", flat=True
                ),
            ]
        ).order_by("name", "pk")
        affiliating = Affiliating(claimant)
        pairs = []
        for organization in organizations:
            address = affiliating.confirmed_email_at(organization)
            if address is not None:
                pairs.append((address, organization))
        return pairs

    def claim_sides(self, claim):
        """Gather what a community manager weighs when deciding a claim.

        Args:
            claim: The `ProfileClaim`.

        Returns:
            A dict with ``claimant`` and ``profile``, each from ``side``, ``credits``,
            what ``credits_of`` returns for the profile, and ``evidence``, from
            ``evidence``. A claim whose profile is gone has an empty profile side.
        """
        profile = claim.profile
        if profile is None:
            return {
                "claimant": self.side(claim.claimant),
                "profile": {"orcid": None, "organizations": [], "emails": []},
                "credits": {"rows": [], "hidden": 0},
                "evidence": [],
            }
        return {
            "claimant": self.side(claim.claimant),
            "profile": self.side(profile),
            "credits": credits_of(profile),
            "evidence": self.evidence(claim.claimant, profile),
        }

    def lock(self, claim):
        """Read a claim again under a lock, so two managers cannot decide it at once.

        Must be called inside a transaction.

        Args:
            claim: The `ProfileClaim` the manager acted on, however old.

        Returns:
            The claim as it stands now.
        """
        return ProfileClaim.objects.select_for_update().get(pk=claim.pk)

    def approve_claim(self, claim):
        """Join the claimed profile to the claimant's account and approve the claim.

        The profile's records move to the claimant and the profile is deleted. The
        claimant is emailed once the decision is committed, and a mail failure is
        logged and does not undo it.

        Args:
            claim: The `ProfileClaim` to approve.

        Raises:
            ReviewRefused: The claim is decided already, its profile is gone, or the
                join refuses it, for instance because the profile was claimed or has
                signed in since. The claim stays as it was, and a refused join keeps
                its entry in the claiming log.
        """
        refusal = ""
        with transaction.atomic():
            locked = self.lock(claim)
            if locked.status != ProfileClaim.Status.PENDING:
                refusal = _("That claim is already decided.")
            elif locked.profile_id is None:
                refusal = _("That profile no longer exists. You can still decline.")
            else:
                try:
                    join_profile(
                        locked.claimant,
                        locked.profile,
                        ClaimMethod.ADMIN_MERGE,
                        initiated_by=self.by,
                    )
                except ClaimingError as error:
                    refusal = str(error)
                else:
                    locked.status = ProfileClaim.Status.APPROVED
                    locked.decided_by = self.by
                    locked.decided = timezone.now()
                    locked.save(update_fields=["status", "decided", "decided_by"])
                    transaction.on_commit(lambda: self.notify(locked, ""), robust=True)
        if refusal:
            raise ReviewRefused(refusal)

    def decline_claim(self, claim, reason=""):
        """Decline a claim and leave the profile as it is.

        The claimant is emailed once the decision is committed, with the reason when
        one was given. A mail failure is logged and does not undo the decision.

        Args:
            claim: The `ProfileClaim` to decline.
            reason: What the manager tells the claimant, empty for nothing.

        Raises:
            ReviewRefused: The claim is decided already. Nothing is changed.
        """
        refusal = ""
        with transaction.atomic():
            locked = self.lock(claim)
            if locked.status != ProfileClaim.Status.PENDING:
                refusal = _("That claim is already decided.")
            else:
                locked.status = ProfileClaim.Status.DECLINED
                locked.decided_by = self.by
                locked.decided = timezone.now()
                locked.decision_note = reason
                locked.save(
                    update_fields=["status", "decided", "decided_by", "decision_note"]
                )
                transaction.on_commit(lambda: self.notify(locked, reason), robust=True)
        if refusal:
            raise ReviewRefused(refusal)

    def decide_request(self, request, approve):
        """Decide a request to manage an organization that goes to the community.

        Approving makes the person the owner of an organization with no owner and an
        administrator of one with an owner. Declining grants nothing and gives no
        reason. Either way the decision records who decided and when.

        Args:
            request: The `OrganizationRequest` to decide.
            approve: True to approve it, False to decline it.

        Returns:
            The request, now decided.

        Raises:
            ReviewRefused: The request is decided already or goes to the
                organization's managers. Nothing is changed.
        """
        managing = Managing(request.organization, self.by)
        decider = OrganizationRequest.GoesTo.COMMUNITY
        try:
            if approve:
                return managing.approve_request(request, decider=decider)
            return managing.decline_request(request, decider=decider)
        except ManagingRefused as error:
            raise ReviewRefused(str(error)) from error

    def notify(self, claim, reason):
        """Email the claimant what was decided about their claim.

        Args:
            claim: The decided `ProfileClaim`.
            reason: What the manager said, empty for nothing.
        """
        context = {
            "claimant": claim.claimant,
            "profile_name": claim.profile_name,
            "approved": claim.status == ProfileClaim.Status.APPROVED,
            "reason": reason,
            "portal": Identity.get_solo().safe_translation_getter("name")
            or settings.SITE_NAME,
        }
        send_mail(
            render_to_string(
                "onboarding/email/claim_decided_subject.txt", context
            ).strip(),
            render_to_string("onboarding/email/claim_decided.txt", context),
            None,
            [claim.claimant.email],
        )
