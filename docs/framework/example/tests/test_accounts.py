"""The Accounts and profiles guide does what it says."""

import pytest
from allauth.socialaccount.models import SocialAccount
from django.contrib.auth.models import Group, Permission
from django.core import checks
from django.db.models.signals import post_save
from django.test import override_settings
from django.urls import reverse
from loans.credits import ARCHIVIST
from loans.merging import keep_the_loans_of_a_merged_profile
from loans.models import Loan
from mvp_compliance.models import Document
from sediments.factories import SedimentSampleFactory

from fairdm.contrib.contributors.choices import AccountState
from fairdm.contrib.contributors.exceptions import ClaimingError
from fairdm.contrib.contributors.models import (
    ClaimingAuditLog,
    ClaimMethod,
    Contribution,
    Person,
)
from fairdm.contrib.contributors.services.claiming import claim_via_email, join_profile
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.contrib.contributors.services.identifying import Identifying
from fairdm.contrib.contributors.services.matching import Candidate, candidates_for
from fairdm.contrib.contributors.services.merge import merge_persons
from fairdm.contrib.onboarding.joining import ask
from fairdm.contrib.onboarding.models import Onboarding, ProfileClaim
from fairdm.contrib.onboarding.reviewing import Reviewing, ReviewRefused
from fairdm.contrib.onboarding.steps import STEPS
from fairdm.core.vocabularies import ISNI, ORCID, RESEARCHER_ID
from fairdm.factories import ContributorIdentifierFactory, PersonFactory
from fairdm.portal_roles import PortalRoles

pytestmark = pytest.mark.django_db


@pytest.fixture
def sample_core():
    return SedimentSampleFactory(core_number="C-14")


def account(**given):
    """A person who can sign in."""
    return PersonFactory(is_claimed=True, password="x", **given)


def community_manager():
    person = account()
    person.groups.add(Group.objects.get(name=PortalRoles.COMMUNITY_MANAGER.name))
    return person


def test_the_steps_run_in_this_order():
    assert [
        (step.key, step.url_name, step.required, step.skippable, step.citable)
        for step in STEPS
    ] == [
        ("name", "onboarding:name", True, False, True),
        ("affiliations", "onboarding:affiliations", False, False, True),
        ("identifiers", "onboarding:identifiers", False, True, True),
        ("profiles", "onboarding:profiles", False, False, False),
        ("about", "onboarding:about", False, True, False),
        ("confirm", "onboarding:confirm", True, False, False),
    ]
    assert [str(step.label) for step in STEPS] == [
        "Your name",
        "Where you work",
        "Personal identifiers",
        "Is this you?",
        "About you",
        "Confirm",
    ]


def test_the_steps_are_served_at_these_addresses():
    assert [reverse(step.url_name) for step in STEPS] == [
        "/welcome/name/",
        "/welcome/where-you-work/",
        "/welcome/personal-identifiers/",
        "/welcome/is-this-you/",
        "/welcome/about-you/",
        "/welcome/confirm/",
    ]
    assert reverse("onboarding:index") == "/welcome/"


def test_an_account_with_no_name_is_held_at_the_name_step(client):
    person = account(first_name="", last_name="", name="")
    client.force_login(person)
    page = {"HTTP_ACCEPT": "text/html"}

    held = client.get("/", **page)
    step = client.get(reverse("onboarding:name"), **page)

    assert Onboarding.objects.is_held(person)
    assert (held.status_code, held["Location"]) == (302, "/welcome/name/")
    assert step.status_code == 200
    assert Onboarding.objects.get(person=person).completed is None


def test_a_person_with_a_name_is_not_held():
    person = account(name="Ada Byron")

    assert not Onboarding.objects.is_held(person)


def test_a_step_is_marked_done_or_skipped():
    person = account()
    onboarding = Onboarding.objects.start(person)

    onboarding.mark("name")
    onboarding.mark("identifiers", skipped=True)

    states = {row["label"]: row["state"] for row in onboarding.run_of_steps("about")}
    assert states["Your name"] == "done"
    assert states["Personal identifiers"] == "skipped"
    assert states["About you"] == "current"
    assert states["Confirm"] == "to_come"


def test_the_orcid_iD_counts_only_with_its_account():
    person = account()
    ContributorIdentifierFactory(
        related=person, type=ORCID, value="0000-0002-1825-0097"
    )

    assert Identifying(person).orcid() is None

    linked = SocialAccount.objects.create(
        user=person, provider="orcid", uid="0000-0002-1825-0097"
    )

    assert Identifying(person).orcid() == "0000-0002-1825-0097"
    assert Identifying(person).orcid_account() == linked


def test_linking_an_account_puts_its_iD_on_the_profile_and_unlinking_takes_it_off():
    person = account()
    linked = SocialAccount.objects.create(
        user=person, provider="orcid", uid="0000-0002-1825-0097"
    )

    Identifying(person).link_orcid(linked)

    assert person.identifiers.get(type=ORCID).value == "0000-0002-1825-0097"
    assert Identifying(person).orcid() == "0000-0002-1825-0097"

    Identifying(person).unlink_orcid(linked)

    assert not person.identifiers.filter(type=ORCID).exists()


def test_the_identifiers_a_person_types_are_normalised():
    assert set(Identifying.FORMATS) == {RESEARCHER_ID, ISNI}
    assert Identifying.FORMATS[RESEARCHER_ID]["example"] == "A-1234-2008"
    assert Identifying.normalise(RESEARCHER_ID, "a-1234-2008") == "A-1234-2008"
    assert Identifying.normalise(
        ISNI, "0000 0001 2345 678x"
    ) == "00000001234 5678X".replace(" ", "")
    assert Identifying.normalise(ISNI, "not an isni") is None


def test_a_value_another_profile_holds_is_refused():
    holder = PersonFactory()
    ContributorIdentifierFactory(related=holder, type=ISNI, value="0000000123456789")

    found = Identifying.holder_of(ISNI, "0000 0001 2345 6789")

    assert found.related == holder
    assert Identifying.holder_of(ISNI, "0000 0001 2345 6789", exclude=holder) is None


def test_joining_a_ghost_moves_its_credits_to_the_account():
    sample = SedimentSampleFactory(core_number="C-14")
    ghost = Person.objects.create_unclaimed(first_name="Ada", last_name="Byron")
    Crediting(sample).credit(ghost, roles=[ARCHIVIST])
    me = account(name="Ada Byron-King")

    joined = join_profile(me, ghost, ClaimMethod.EMAIL)

    assert joined == me
    assert not Person.objects.filter(pk=ghost.pk).exists()
    credit = Contribution.objects.for_entity(sample).get()
    assert credit.contributor_id == me.pk
    assert [role.uri for role in credit.roles.all()] == [ARCHIVIST]
    assert "Ada Byron" in me.alternative_names
    log = ClaimingAuditLog.objects.get(method="email")
    assert log.success is True
    assert log.target_person == me


def test_a_claimed_profile_cannot_be_joined():
    other = account()
    me = account()

    with pytest.raises(ClaimingError) as refused:
        join_profile(me, other, ClaimMethod.EMAIL)

    assert str(refused.value) == "This profile has already been claimed."
    assert ClaimingAuditLog.objects.failures().filter(method="email").exists()


def test_merging_a_person_with_themself_is_refused():
    me = account()

    with pytest.raises(ClaimingError):
        merge_persons(me, me)


def test_the_claim_methods_have_these_values():
    assert {method.name: method.value for method in ClaimMethod} == {
        "ORCID": "orcid",
        "EMAIL": "email",
        "TOKEN": "token",
        "ADMIN_MERGE": "admin_merge",
        "ADMIN_MANUAL": "admin_manual",
    }


def test_a_ghost_with_the_same_name_is_a_name_match_and_no_more():
    me = account(first_name="Ada", last_name="Byron", name="Ada Byron")
    ghost = Person.objects.create_unclaimed(first_name="Ada", last_name="Byron")

    [found] = candidates_for(me)

    assert found.profile == ghost
    assert found.evidence == Candidate.NAME == "name"
    assert found.strong is False


def test_a_ghost_holding_the_linked_iD_is_a_strong_match():
    me = account(first_name="Ada", last_name="Byron", name="Ada Byron")
    SocialAccount.objects.create(user=me, provider="orcid", uid="0000-0002-1825-0097")
    ghost = Person.objects.create_unclaimed(first_name="A.", last_name="Lovelace")
    ContributorIdentifierFactory(related=ghost, type=ORCID, value="0000-0002-1825-0097")

    [found] = candidates_for(me)

    assert found.profile == ghost
    assert found.evidence == Candidate.ORCID == "orcid"
    assert found.strong is True


def test_a_community_manager_decides_a_claim_by_name():
    sample = SedimentSampleFactory(core_number="C-14")
    me = account(first_name="Ada", last_name="Byron", name="Ada Byron")
    ghost = Person.objects.create_unclaimed(first_name="Ada", last_name="Byron")
    Crediting(sample).add(ghost)
    [found] = candidates_for(me)
    claim = ask(me, found, "I sampled this core in 2019.")
    manager = community_manager()

    assert list(ProfileClaim.objects.waiting()) == [claim]
    Reviewing(manager).approve_claim(claim)

    claim.refresh_from_db()
    assert claim.status == ProfileClaim.Status.APPROVED
    assert claim.decided_by == manager
    assert Contribution.objects.for_entity(sample).get().contributor_id == me.pk
    with pytest.raises(ReviewRefused) as again:
        Reviewing(manager).approve_claim(claim)
    assert str(again.value) == "That claim is already decided."


def test_a_manager_cannot_decide_their_own_claim():
    manager = community_manager()
    ghost = Person.objects.create_unclaimed(first_name="Ada", last_name="Byron")
    claim = ProfileClaim.objects.create(
        claimant=manager,
        profile=ghost,
        profile_name=ghost.name,
        evidence=ProfileClaim.Evidence.NAME,
    )

    with pytest.raises(ReviewRefused):
        Reviewing(manager).decline_claim(claim)

    claim.refresh_from_db()
    assert claim.status == ProfileClaim.Status.PENDING


def test_only_a_community_manager_opens_the_review_page(client):
    assert reverse("onboarding:review-requests") == "/review/requests/"

    assert client.get("/review/requests/").status_code == 302
    client.force_login(account())
    assert client.get("/review/requests/").status_code == 403
    client.force_login(community_manager())
    assert client.get("/review/requests/").status_code == 200


def profile_page(client, person):
    client.force_login(person)
    return client.get(person.get_update_url())


def test_the_shipped_profile_form_offers_the_languages(client):
    person = account(name="Ada Byron")

    page = profile_page(client, person)

    assert page.status_code == 200
    assert "lang" in page.context["form"].fields


def test_the_portals_profile_form_leaves_them_out(client):
    person = account(name="Ada Byron")

    with override_settings(
        FAIRDM_PROFILE_FORMS={"person": "loans.profile.PersonProfileForm"}
    ):
        page = profile_page(client, person)

    assert page.status_code == 200
    assert "lang" not in page.context["form"].fields
    assert "alternative_names" in page.context["form"].fields


def test_nobody_else_edits_a_profile_someone_can_sign_in_to(client):
    person = account(name="Ada Byron")
    client.force_login(account())

    assert client.get(person.get_update_url()).status_code == 403


def test_a_published_document_holds_up_a_person_who_has_not_agreed(client, terms):
    person = account(name="Ada Byron")
    client.force_login(person)

    held = client.get("/")
    open_page = client.get("/legal/terms-of-use/")

    assert reverse("mvp_compliance:agree") == "/legal/agree/"
    assert held.status_code == 302
    assert held["Location"].startswith("/legal/agree/")
    assert open_page.status_code == 200
    assert list(Document.objects.enforced_outstanding_for(person)) == [terms]


@pytest.fixture
def terms():
    document = Document.objects.create(name="Terms of use", slug="terms-of-use")
    document.versions.create(markdown="# Terms of use\n\nBe kind.").publish()
    return document


def test_an_address_the_portal_exempts_stays_reachable(client, terms, settings):
    client.force_login(account(name="Ada Byron"))

    assert client.get("/loan-policy/").status_code == 302

    settings.MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS = [
        *settings.MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS,
        "/loan-policy/",
    ]

    assert client.get("/loan-policy/").status_code == 404


def test_a_named_account_is_let_through(client, terms, settings):
    person = account(name="Ada Byron")
    settings.MVP_COMPLIANCE_AGREEMENT_EXEMPT_USERS = [person.get_username()]
    client.force_login(person)

    assert client.get("/loan-policy/").status_code == 404


def test_the_skip_permission_lets_an_account_through(client, terms):
    person = account(name="Ada Byron")
    person.user_permissions.add(
        Permission.objects.get(
            content_type__app_label="mvp_compliance", codename="skip_agreement"
        )
    )
    client.force_login(person)

    assert client.get("/loan-policy/").status_code == 404


def test_fairdm_ships_no_documents():
    assert not Document.objects.exists()


def test_the_settings_the_guide_names_are_checked(settings):
    live = settings

    assert "mvp_compliance.middleware.AgreementMiddleware" in live.MIDDLEWARE
    assert "/hijack/" in live.MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS

    with override_settings(
        MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS="/help/",
        MVP_COMPLIANCE_AGREEMENT_CHECK_INTERVAL="soon",
    ):
        found = {message.id for message in checks.run_checks()}

    assert {"mvp_compliance.E003", "mvp_compliance.E004"} <= found


def test_the_loans_of_a_ghost_follow_a_claim(sample_core):
    ghost = Person.objects.create_unclaimed(first_name="Ada", last_name="Byron")
    loan = Loan.objects.create(sample=sample_core, borrower=ghost, purpose="Pollen")
    me = account(name="Ada Byron-King")

    join_profile(me, ghost, ClaimMethod.EMAIL)

    loan.refresh_from_db()
    assert loan.borrower == me


def test_without_the_receiver_the_merge_deletes_the_loans(sample_core):
    post_save.disconnect(keep_the_loans_of_a_merged_profile, sender=ClaimingAuditLog)
    try:
        ghost = Person.objects.create_unclaimed(first_name="Ada", last_name="Byron")
        Loan.objects.create(sample=sample_core, borrower=ghost, purpose="Pollen")
        me = account(name="Ada Byron-King")

        join_profile(me, ghost, ClaimMethod.EMAIL)
    finally:
        post_save.connect(keep_the_loans_of_a_merged_profile, sender=ClaimingAuditLog)

    assert not Loan.objects.exists()


def test_a_claim_by_email_saves_is_claimed_and_a_join_does_not(sample_core, settings):
    heard = []

    def hear(sender, instance, update_fields, **kwargs):
        if update_fields and "is_claimed" in update_fields:
            heard.append(instance.pk)

    post_save.connect(hear, sender=Person)
    try:
        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        invited = PersonFactory()
        claim_via_email(invited)
        ghost = Person.objects.create_unclaimed(first_name="Ada", last_name="Byron")
        join_profile(account(), ghost, ClaimMethod.EMAIL)
    finally:
        post_save.disconnect(hear, sender=Person)

    assert heard == [invited.pk]
    invited.refresh_from_db()
    assert invited.account_state == AccountState.CLAIMED


def test_the_state_of_a_ghost_reads_as_ghost():
    ghost = Person.objects.create_unclaimed(first_name="Jane", last_name="Doe")

    assert ghost.account_state.value == "ghost"
    assert PersonFactory(is_active=False).account_state == AccountState.INACTIVE
    assert PersonFactory().account_state == AccountState.INVITED
    assert account().account_state == AccountState.CLAIMED
