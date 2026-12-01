"""allauth adapters for joining: what happens around allauth's own sign-up and sign-in.

allauth does the authentication: the sign-up form, the email code, ORCID and every other social
sign-in, adding and confirming emails. These adapters only decide where a new account goes next,
and which profile already in the portal a sign-up becomes.
"""

from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.urls import reverse

from fairdm.contrib.contributors.adapters import (
    AccountAdapter as ContributorAccountAdapter,
)
from fairdm.contrib.contributors.adapters import (
    SocialAccountAdapter as ContributorSocialAccountAdapter,
)
from fairdm.contrib.contributors.models import Person

from . import services as s


def credited_profile(email):
    """The profile credited under this email before anyone joined with it, or None."""
    if not email:
        return None
    return (
        Person.objects.filter(email__iexact=email.strip(), is_claimed=False, last_login__isnull=True)
        .exclude(is_active=False)
        .first()
    )


class AccountAdapter(ContributorAccountAdapter):
    def new_user(self, request):
        """Sign up as the profile already credited under the email, when there is one.

        The account can't be used until allauth's code confirms the email, and confirming it
        marks the profile claimed (``claim_via_email``), so nobody takes a profile with an
        address they don't hold.
        """
        held = credited_profile(request.POST.get("email"))
        if held is not None:
            return held
        return super().new_user(request)

    def get_signup_redirect_url(self, request):
        return reverse("onboarding:welcome")


class SocialAccountAdapter(ContributorSocialAccountAdapter):
    """FAKED on the dev server: allauth's test provider signs in as one of the made-up ORCID
    records, because the dev server has no ORCID app credentials. With real credentials the
    ``orcid`` provider is used and nothing here applies."""

    def orcid_id(self, sociallogin):
        if sociallogin.account.provider == "dummy":
            return s.orcid_from_social("dummy", sociallogin.account.uid)
        return super().orcid_id(sociallogin)

    def populate_user(self, request, sociallogin, data):
        if sociallogin.account.provider != "dummy":
            return super().populate_user(request, sociallogin, data)
        user = DefaultSocialAccountAdapter.populate_user(self, request, sociallogin, data)
        record = s.ORCID_RECORDS.get(self.orcid_id(sociallogin) or "")
        if record:
            user.first_name, user.last_name = record["given"], record["family"]
            user.name = record["credit"] or f"{record['given']} {record['family']}"
            user.alternative_names = record["other_names"]
        return user
