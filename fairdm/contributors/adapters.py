"""allauth adapters that gate signup and link ORCID sign-in to contributor profiles."""

import waffle
from allauth.account.adapter import DefaultAccountAdapter
from allauth.account.signals import user_signed_up
from allauth.core.exceptions import ImmediateHttpResponse
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from allauth.socialaccount.helpers import render_authentication_error
from allauth.socialaccount.internal.flows.signup import redirect_to_signup
from allauth.socialaccount.providers.base import AuthProcess
from django.conf import settings
from django.contrib import messages
from django.http import HttpRequest, HttpResponseRedirect
from django.urls import reverse
from django.utils.translation import gettext as _

from fairdm.contributors.models import ContributorIdentifier, Person
from fairdm.contributors.services.identifying import Identifying
from fairdm.contributors.utils.transforms import ORCIDTransform
from fairdm.core.vocabularies import ORCID


def is_provider(name, sociallogin):
    """Check whether a social login came from the named provider.

    Args:
        name: The provider name, such as ``"orcid"``.
        sociallogin: The social login being processed.

    Returns:
        True when the login's provider is ``name``.
    """
    return sociallogin.account.provider == name


def credited_profile(email):
    """Find the profile credited under an email before anyone joined with it.

    A profile that is deactivated, claimed, has signed in or has its name withheld
    is never returned, so a sign-up cannot take it over.

    Args:
        email: The address entered on the sign-up form.

    Returns:
        The profile, or None.
    """
    if not email:
        return None
    return Person.objects.filter(
        email__iexact=email.strip(),
        is_active=True,
        is_claimed=False,
        last_login__isnull=True,
        withheld__isnull=True,
    ).first()


PENDING_SIGN_UP = "fairdm_pending_sign_up"
"""The session key holding a taken-over profile's new password until its address
is confirmed."""


def profile_to_take_over(request, email):
    """Find the profile a sign-up with this email takes over.

    When the session already holds a verified address, as it does after an invitation,
    only that address takes a profile over, so a visitor cannot change the form's email
    to take over another profile. Otherwise a profile is taken over only when
    ``ACCOUNT_EMAIL_VERIFICATION`` is ``mandatory``, so nobody is signed in as it before
    they have proved they hold the address.

    Args:
        request: The sign-up request.
        email: The address entered on the sign-up form.

    Returns:
        The profile, or None.
    """
    verified = request.session.get("account_verified_email")
    if verified:
        if (email or "").strip().lower() != verified.lower():
            return None
        return credited_profile(email)
    if getattr(settings, "ACCOUNT_EMAIL_VERIFICATION", None) != "mandatory":
        return None
    return credited_profile(email)


def apply_pending_password(request, person, email):
    """Give a taken-over profile its sign-up password once its address is confirmed.

    Does nothing unless this session signed up as ``person`` with ``email``.

    Args:
        request: The confirming request, or None.
        person: The person whose address was confirmed.
        email: The confirmed address.
    """
    session = getattr(request, "session", None)
    pending = session.get(PENDING_SIGN_UP) if session is not None else None
    if not pending:
        return
    if pending["pk"] != person.pk or pending["email"].lower() != (email or "").lower():
        return
    del session[PENDING_SIGN_UP]
    person.password = pending["password"]
    person.save(update_fields=["password"])


class AccountAdapter(DefaultAccountAdapter):
    """Account adapter that opens signup by switch, invitation and verified email."""

    def is_open_for_signup(self, request: HttpRequest):
        """Allow signup when the ``allow_signup`` switch is on and either the email is verified or signup is not invitation-only."""
        if not waffle.switch_is_active("allow_signup"):
            return False
        if hasattr(request, "session") and request.session.get(
            "account_verified_email",
        ):
            return True
        return not settings.FAIRDM_INVITATION_ONLY_SIGNUP  # type: ignore[misc]

    def new_user(self, request: HttpRequest):
        """Build the person a sign-up creates, or return the profile it takes over.

        A sign-up with the email an unclaimed profile was credited under becomes that
        profile. It stays unclaimed until allauth's code confirms the email, which
        marks it claimed. Any other sign-up is a new person, claimed from the start.
        A profile adopted during an ORCID sign-up already exists, so it never comes
        through here.

        Args:
            request: The sign-up request.

        Returns:
            The profile being taken over, or an unsaved new person.
        """
        credited = profile_to_take_over(request, request.POST.get("email"))
        if credited is not None:
            return credited
        user = super().new_user(request)
        user.is_claimed = True
        return user

    def save_user(self, request, user, form, commit=True):
        """Save a sign-up, leaving a taken-over profile's stored names as they are.

        Nobody has proved they hold the address until the code is entered, so what a
        visitor to the profile sees must not change, and the password chosen is kept
        in the session until then (:func:`apply_pending_password`). A name the profile
        lacks is filled from the form.

        Args:
            request: The sign-up request.
            user: The new person, or the profile being taken over.
            form: The sign-up form.
            commit: Whether to save the person.

        Returns:
            The saved person.
        """
        stored = (
            {
                field: getattr(user, field)
                for field in ("first_name", "last_name", "name")
                if getattr(user, field)
            }
            if user.pk
            else {}
        )
        user = super().save_user(request, user, form, commit=False)
        for field, value in stored.items():
            setattr(user, field, value)
        if user.pk and not request.session.get("account_verified_email"):
            # The profile gets the password once this session confirms the address.
            request.session[PENDING_SIGN_UP] = {
                "pk": user.pk,
                "email": user.email,
                "password": user.password,
            }
            user.set_unusable_password()
        if commit:
            user.save()
        return user

    def get_signup_redirect_url(self, request: HttpRequest):
        """Send a new account to the first step of setting up its profile."""
        return reverse("onboarding:name")

    def get_user_signed_up_signal(self):
        """Return allauth's ``user_signed_up`` signal."""
        return user_signed_up

    def send_password_reset_mail(self, user, email, context):
        """Send the reset mail unless ``can_reset_password`` refuses the person."""
        if user.can_reset_password():
            super().send_password_reset_mail(user, email, context)


class SocialAccountAdapter(DefaultSocialAccountAdapter):
    """Social account adapter that claims or links a profile on ORCID sign-in."""

    def is_open_for_signup(self, request, socialogin):
        """Also require the ``allow_signup`` switch to be on."""
        return waffle.switch_is_active("allow_signup") and super().is_open_for_signup(
            request, socialogin
        )

    def get_signup_form_initial_data(self, sociallogin):
        """Prefill the signup form's name from the social login."""
        initial = super().get_signup_form_initial_data(sociallogin)
        return {
            **initial,
            "name": getattr(sociallogin.user, "name", ""),
        }

    def get_db_user_by_orcid(self, orcid_id):
        """Find the profile that holds an ORCID iD.

        Args:
            orcid_id: The ORCID iD.

        Returns:
            The profile, or None when no identifier row matches.
        """
        existing = ContributorIdentifier.objects.filter(
            value=orcid_id, type_id=ORCID
        ).first()
        if existing:
            return existing.related

    def refuse_connect(self, request, sociallogin, message):
        """Stop a connect with a message and send the person back where they started.

        Args:
            request: The callback request.
            sociallogin: The social login being connected.
            message: The sentence the person reads.

        Raises:
            ImmediateHttpResponse: Always, with the redirect.
        """
        messages.error(request, message)
        url = sociallogin.get_redirect_url(request) or self.get_connect_redirect_url(
            request, sociallogin.account
        )
        raise ImmediateHttpResponse(HttpResponseRedirect(url))

    def guard_connect(self, request, sociallogin):
        """Keep a signed-in person's ORCID connect from claiming another profile.

        Refuses the connect when a claimed profile of someone else holds the iD, or when
        the person already has an ORCID account of another iD. When the account is the
        person's own, puts its iD on the profile, as allauth sends no signal for an
        account that already exists. Anything else is left to allauth, which links the
        account to the person.

        Args:
            request: The callback request, whose user is the signed-in person.
            sociallogin: The ORCID social login being connected.

        Raises:
            ImmediateHttpResponse: When the connect is refused.
        """
        person = request.user
        identifying = Identifying(person)
        account = sociallogin.account
        linked = identifying.orcid_account()
        if linked is not None and linked.uid != account.uid:
            self.refuse_connect(
                request,
                sociallogin,
                _(
                    "Another ORCID iD is already linked to your account. "
                    "Unlink it before linking this one."
                ),
            )
        holder = identifying.holder_of(ORCID, account.uid)
        profile = getattr(holder, "related", None)
        if (
            isinstance(profile, Person)
            and profile.is_claimed
            and profile.pk != person.pk
        ):
            self.refuse_connect(
                request,
                sociallogin,
                _(
                    "This ORCID iD is already held by another profile on this portal. "
                    "Contact the portal's staff if it is yours."
                ),
            )
        if account.pk is not None and account.user_id == person.pk:
            identifying.link_orcid(account)

    def pre_social_login(self, request, sociallogin):
        """Claim an unclaimed profile that already holds the signing-in ORCID iD.

        A signed-in person connecting ORCID claims nothing: the connect is guarded and
        allauth links the account to them. An ORCID account already connected to a
        person signs that person in and is never moved to another profile.

        Args:
            request: The request.
            sociallogin: allauth's record of the sign-in under way.

        Raises:
            ImmediateHttpResponse: The sign-in stops here, with the page to show
                instead: a refusal, or the sign-up form.
        """
        if (
            is_provider("orcid", sociallogin)
            and sociallogin.state.get("process") == AuthProcess.CONNECT
            and request.user.is_authenticated
        ):
            self.guard_connect(request, sociallogin)
            return
        if sociallogin.is_existing:
            return
        if is_provider("orcid", sociallogin):
            orcid_id = sociallogin.account.uid
            existing_user = self.get_db_user_by_orcid(orcid_id)
            # An identifier row can be written by an administrator or an import, so it does not prove
            # identity: a claimed account is left to allauth's normal flow.
            if existing_user and not existing_user.is_claimed:
                from fairdm.contributors.exceptions import ClaimingError
                from fairdm.contributors.services.claiming import (
                    claim_via_orcid,
                )

                sociallogin.user = existing_user
                try:
                    claim_via_orcid(existing_user, sociallogin)
                except ClaimingError as exc:
                    # A deactivated profile is left as it is: the sign-in stops here
                    # instead of going on to a sign-up that would adopt it.
                    raise ImmediateHttpResponse(
                        render_authentication_error(
                            request, sociallogin.account.provider, exception=exc
                        )
                    ) from exc
                raise ImmediateHttpResponse(redirect_to_signup(request, sociallogin))

    def save_user(self, request, sociallogin, form=None):
        """Adopt an unclaimed profile holding the ORCID iD, or create a new user and attach the iD."""
        if is_provider("orcid", sociallogin):
            orcid_id = sociallogin.account.uid
            existing_user = self.get_db_user_by_orcid(orcid_id)
            # Only an unclaimed, active profile is adopted. A claimed or deactivated one
            # is left alone and signup proceeds as a new account.
            adopted_user = (
                existing_user
                if existing_user
                and not existing_user.is_claimed
                and existing_user.is_active
                else None
            )
            if adopted_user:
                sociallogin.user = adopted_user

            user = super().save_user(request, sociallogin, form=form)
            # The identifier value is unique, so writing it when a claimed profile already holds it
            # would raise an IntegrityError and crash the signup.
            if not adopted_user and existing_user is None:
                user.identifiers.create(
                    value=orcid_id,
                    type_id=ORCID,
                )
            return user

        return super().save_user(request, sociallogin, form=form)

    def populate_user(self, request, sociallogin, data):
        """Fill the user from the ORCID record's extra data."""
        user = super().populate_user(request, sociallogin, data)
        if is_provider("orcid", sociallogin):
            user = ORCIDTransform().import_data(
                sociallogin.account.extra_data, instance=user, save=False
            )
        return user
