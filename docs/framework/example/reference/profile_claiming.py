"""Examples for the profile claiming reference page."""


def start(account, ghost):
    from fairdm.contrib.contributors.models import ClaimMethod
    from fairdm.contrib.contributors.services.claiming import join_profile

    return join_profile(account, ghost, ClaimMethod.EMAIL)


def claim_via_orcid(ghost, sociallogin):
    from fairdm.contrib.contributors.services.claiming import claim_via_orcid

    return claim_via_orcid(ghost, sociallogin)


def claim_via_email(ghost):
    from fairdm.contrib.contributors.services.claiming import claim_via_email

    return claim_via_email(ghost)


def claim_via_token(token, account):
    from fairdm.contrib.contributors.services.claiming import claim_via_token

    return claim_via_token(token, account)


def join_profile(account, ghost):
    from fairdm.contrib.contributors.models import ClaimMethod
    from fairdm.contrib.contributors.services.claiming import join_profile

    return join_profile(account, ghost, ClaimMethod.ORCID)


def generate_claim_token(ghost):
    from fairdm.contrib.contributors.utils.tokens import generate_claim_token

    return generate_claim_token(ghost)


def validate_claim_token(token):
    from fairdm.contrib.contributors.utils.tokens import validate_claim_token

    return validate_claim_token(token)


def claiming_error(ghost):
    from fairdm.contrib.contributors.exceptions import ClaimingError
    from fairdm.contrib.contributors.services.claiming import claim_via_email

    try:
        claim_via_email(ghost)
    except ClaimingError as refused:
        return str(refused)


def merge_persons(account, ghost, superuser):
    from fairdm.contrib.contributors.services.merge import merge_persons

    return merge_persons(account, ghost, initiated_by=superuser)


def may_merge_away(ghost, request):
    from fairdm.contrib.contributors.services.merge import may_merge_away

    return may_merge_away(ghost, request.user)


def merge_refusals():
    from fairdm.contrib.contributors.services.merge import (
        ACCOUNT_MERGE_REFUSAL,
        REQUEST_MERGE_REFUSAL,
        ROLE_MERGE_REFUSAL,
    )

    return ACCOUNT_MERGE_REFUSAL, ROLE_MERGE_REFUSAL, REQUEST_MERGE_REFUSAL


def candidates_for(account):
    from fairdm.contrib.contributors.services.matching import candidates_for

    return [candidate.profile for candidate in candidates_for(account)]


def candidate(candidate):
    return (
        candidate.evidence,
        candidate.match,
        candidate.same_organization,
        candidate.strong,
        candidate.rank,
        candidate.badges,
    )


def name_match():
    from fairdm.contrib.contributors.services.matching import name_match

    return name_match("Ada Byron", "Byron, Ada"), name_match("A. Byron", "Ada Byron")


def fold():
    from fairdm.contrib.contributors.services.matching import fold

    return fold("Ada  Lovelace-Byron")  # "ada lovelace-byron"


def name_parts():
    from fairdm.contrib.contributors.services.matching import name_parts

    return name_parts("Ada Augusta Byron")  # ("ada", "byron")


def names_of(ada):
    from fairdm.contrib.contributors.services.matching import names_of

    return names_of(ada)


def main_organization(ghost):
    from fairdm.contrib.contributors.services.matching import main_organization

    return main_organization(ghost)


def organizations_of(ghost):
    from fairdm.contrib.contributors.services.matching import organizations_of

    return organizations_of(ghost)


def find_duplicate_candidates(ghost):
    from fairdm.contrib.contributors.services.matching import find_duplicate_candidates

    return find_duplicate_candidates(ghost, threshold=0.9)


def credits_of(ghost):
    from fairdm.contrib.onboarding.joining import credits_of

    return credits_of(ghost)


def summary_of(ghost):
    from fairdm.contrib.onboarding.joining import summary_of

    return summary_of(ghost)


def join(account, candidate):
    from fairdm.contrib.onboarding.joining import join

    return join(account, candidate)


def ask(account, candidate):
    from fairdm.contrib.onboarding.joining import ask

    return ask(account, candidate, "I was credited as A. Byron")


def invite(ghost, manager, request):
    from fairdm.contrib.onboarding.invitations import invite

    return invite(ghost, invited_by=manager, request=request)


def send(invitation, request):
    from fairdm.contrib.onboarding.invitations import send

    send(invitation, request)


def answer(invitation):
    from fairdm.contrib.onboarding.invitations import answer
    from fairdm.contrib.onboarding.models import Invitation

    answer(invitation, Invitation.Answer.NOT_ME, note="Not my profile")


def can_change_answer(invitation):
    from fairdm.contrib.onboarding.invitations import can_change_answer

    return can_change_answer(invitation)


def is_open(invitation):
    from fairdm.contrib.onboarding.invitations import is_open

    return is_open(invitation)


def masked():
    from fairdm.contrib.onboarding.invitations import masked

    return masked("ada@survey.example")  # "a…@survey.example"


def invitation_refused(claimed, manager, request):
    from fairdm.contrib.onboarding.invitations import InvitationRefused, invite

    try:
        invite(claimed, invited_by=manager, request=request)
    except InvitationRefused as refused:
        return str(refused)


def is_open_for_signup(request):
    from fairdm.contrib.contributors.adapters import AccountAdapter

    return AccountAdapter().is_open_for_signup(request)


def new_user(request):
    from fairdm.contrib.contributors.adapters import AccountAdapter

    return AccountAdapter().new_user(request)


def save_user(request, user, form):
    from fairdm.contrib.contributors.adapters import AccountAdapter

    return AccountAdapter().save_user(request, user, form)


def signup_redirect_url(request):
    from fairdm.contrib.contributors.adapters import AccountAdapter

    return AccountAdapter().get_signup_redirect_url(request)


def signed_up_signal():
    from fairdm.contrib.contributors.adapters import AccountAdapter

    return AccountAdapter().get_user_signed_up_signal()


def send_password_reset_mail(ghost):
    from fairdm.contrib.contributors.adapters import AccountAdapter

    AccountAdapter().send_password_reset_mail(ghost, ghost.email, {})


def social_is_open_for_signup(request, sociallogin):
    from fairdm.contrib.contributors.adapters import SocialAccountAdapter

    return SocialAccountAdapter().is_open_for_signup(request, sociallogin)


def signup_initial_data(sociallogin):
    from fairdm.contrib.contributors.adapters import SocialAccountAdapter

    return SocialAccountAdapter().get_signup_form_initial_data(sociallogin)


def get_db_user_by_orcid():
    from fairdm.contrib.contributors.adapters import SocialAccountAdapter

    return SocialAccountAdapter().get_db_user_by_orcid("0000-0002-1825-0097")


def pre_social_login(request, sociallogin):
    from fairdm.contrib.contributors.adapters import SocialAccountAdapter

    SocialAccountAdapter().pre_social_login(request, sociallogin)


def social_save_user(request, sociallogin):
    from fairdm.contrib.contributors.adapters import SocialAccountAdapter

    return SocialAccountAdapter().save_user(request, sociallogin)


def populate_user(request, sociallogin):
    from fairdm.contrib.contributors.adapters import SocialAccountAdapter

    return SocialAccountAdapter().populate_user(request, sociallogin, {})


def is_provider(sociallogin):
    from fairdm.contrib.contributors.adapters import is_provider

    return is_provider("orcid", sociallogin)


def credited_profile():
    from fairdm.contrib.contributors.adapters import credited_profile

    return credited_profile("Ada@Survey.example")


def profile_to_take_over(request):
    from fairdm.contrib.contributors.adapters import profile_to_take_over

    return profile_to_take_over(request, "ada@survey.example")


def apply_pending_password(request, ghost):
    from fairdm.contrib.contributors.adapters import apply_pending_password

    apply_pending_password(request, ghost, ghost.email)


def validate_unique_email(form):
    return form.validate_unique_email("ada@survey.example")


def handle_email_confirmed(request, email_address):
    from fairdm.contrib.contributors.signals import handle_email_confirmed

    handle_email_confirmed(sender=None, request=request, email_address=email_address)


def claim_verified_sign_up(request, ghost):
    from fairdm.contrib.contributors.signals import claim_verified_sign_up

    claim_verified_sign_up(sender=None, request=request, user=ghost)


def wrapped_orcid_view():
    from fairdm.contrib.contributors.views.orcid import (
        not_found_without_application,
    )

    def view(request):
        raise LookupError

    return not_found_without_application(view)


def orcid_addresses():
    from django.urls import resolve

    return resolve("/account-center/orcid/login/").func


def waiting_claims():
    from fairdm.contrib.onboarding.models import ProfileClaim

    return ProfileClaim.objects.waiting()


def waiting_invitations():
    from fairdm.contrib.onboarding.models import Invitation

    return Invitation.objects.waiting()


def waiting_requests():
    from fairdm.contrib.contributors.models import OrganizationRequest

    managers = OrganizationRequest.GoesTo.MANAGERS
    return OrganizationRequest.objects.waiting_for(managers)


def claim_methods():
    from fairdm.contrib.contributors.models import ClaimMethod

    return ClaimMethod.ORCID.value, ClaimMethod.ORCID.label  # "orcid"


def for_person(ghost):
    from fairdm.contrib.contributors.models import ClaimingAuditLog

    return ClaimingAuditLog.objects.for_person(ghost.pk)


def failures():
    from fairdm.contrib.contributors.models import ClaimingAuditLog

    return ClaimingAuditLog.objects.failures()


def by_method():
    from fairdm.contrib.contributors.models import ClaimingAuditLog, ClaimMethod

    return ClaimingAuditLog.objects.by_method(ClaimMethod.EMAIL)


def recent():
    from fairdm.contrib.contributors.models import ClaimingAuditLog

    return ClaimingAuditLog.objects.recent(days=7)


def log_claiming_event(ghost, account):
    from fairdm.contrib.contributors.models import ClaimMethod
    from fairdm.contrib.contributors.utils.audit import log_claiming_event

    return log_claiming_event(
        method=ClaimMethod.ADMIN_MANUAL, source=ghost, target=account, success=True
    )
