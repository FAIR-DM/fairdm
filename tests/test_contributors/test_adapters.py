"""Integration tests for the ORCID social adapter — pre_social_login and save_user."""

import contextlib
import re
from unittest.mock import MagicMock

import pytest
from allauth.account.models import EmailAddress
from allauth.account.signals import email_confirmed
from allauth.core.context import request_context
from allauth.core.exceptions import ImmediateHttpResponse
from allauth.socialaccount.adapter import get_adapter
from allauth.socialaccount.internal.flows.login import complete_login
from allauth.socialaccount.models import SocialAccount, SocialApp, SocialLogin
from django.contrib.auth.models import AnonymousUser
from django.contrib.messages import ERROR, get_messages
from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib.sessions.backends.db import SessionStore
from django.contrib.sites.models import Site
from django.core import mail
from django.test import RequestFactory
from django.urls import reverse
from django.utils import timezone
from waffle.testutils import override_switch

from fairdm.contributors.adapters import AccountAdapter, SocialAccountAdapter
from fairdm.contributors.forms.account import SocialSignupForm
from fairdm.contributors.models import (
    ClaimingAuditLog,
    ContributorIdentifier,
    Person,
)
from fairdm.contributors.services.identifying import Identifying
from fairdm.contributors.services.withholding import Withholding
from fairdm.core.vocabularies import IDENTIFIER_TYPES, ORCID
from fairdm.factories import PersonFactory

ORCID_UID = "0000-0002-9999-0001"


@pytest.fixture
def adapter():
    return SocialAccountAdapter()


@pytest.fixture
def account_adapter():
    return AccountAdapter()


@pytest.fixture
def request_mock():
    req = MagicMock()
    req.session = {}
    return req


def _make_sociallogin(uid: str, request=None) -> MagicMock:
    sl = MagicMock()
    sl.account.uid = uid
    sl.account.provider = "orcid"
    sl.is_existing = False
    sl.request = request
    return sl


@pytest.fixture
def unclaimed_person_with_orcid(db):
    person = Person.objects.create_unclaimed(first_name="Jim", last_name="Unclaimed")
    ContributorIdentifier.objects.create(
        related=person, value=ORCID_UID, type_id=f"{IDENTIFIER_TYPES}/orcid"
    )
    return person


@pytest.fixture
def claimed_person_with_orcid(db):
    from fairdm.factories import PersonFactory

    person = PersonFactory(
        email="claimed_orcid@example.com", is_active=True, is_claimed=True
    )
    ContributorIdentifier.objects.create(
        related=person, value=ORCID_UID, type_id=f"{IDENTIFIER_TYPES}/orcid"
    )
    return person


class TestPreSocialLoginORCID:
    def test_unclaimed_person_gets_claimed_on_orcid_login(
        self, db, adapter, request_mock, unclaimed_person_with_orcid
    ):
        sl = _make_sociallogin(ORCID_UID, request_mock)

        with pytest.raises(ImmediateHttpResponse):
            adapter.pre_social_login(request_mock, sl)

        unclaimed_person_with_orcid.refresh_from_db()
        assert unclaimed_person_with_orcid.is_claimed is True
        assert unclaimed_person_with_orcid.is_active is True

    def test_no_duplicate_person_created_for_unclaimed_orcid(
        self, db, adapter, request_mock, unclaimed_person_with_orcid
    ):
        sl = _make_sociallogin(ORCID_UID, request_mock)
        count_before = Person.objects.filter(
            identifiers__value=ORCID_UID, identifiers__type=f"{IDENTIFIER_TYPES}/orcid"
        ).count()

        with contextlib.suppress(ImmediateHttpResponse):
            adapter.pre_social_login(request_mock, sl)

        count_after = Person.objects.filter(
            identifiers__value=ORCID_UID, identifiers__type=f"{IDENTIFIER_TYPES}/orcid"
        ).count()
        assert count_after == count_before

    def test_claimed_person_is_not_signed_in_via_identifier_row(
        self, db, adapter, request_mock, claimed_person_with_orcid
    ):
        sl = _make_sociallogin(ORCID_UID, request_mock)
        original_user = sl.user

        result = adapter.pre_social_login(request_mock, sl)

        assert result is None
        assert sl.user is original_user
        sl.connect.assert_not_called()

        claimed_person_with_orcid.refresh_from_db()
        assert claimed_person_with_orcid.is_claimed is True
        assert claimed_person_with_orcid.is_active is True

    def test_new_orcid_with_no_matching_person_falls_through(
        self, db, adapter, request_mock
    ):
        sl = _make_sociallogin("0000-0009-9999-9999", request_mock)

        result = adapter.pre_social_login(request_mock, sl)
        assert result is None


@pytest.fixture
def deactivated_unclaimed_person_with_orcid(db):
    person = Person.objects.create_unclaimed(first_name="Dana", last_name="Deactivated")
    person.is_active = False
    person.save(update_fields=["is_active"])
    ContributorIdentifier.objects.create(
        related=person, value=ORCID_UID, type_id=f"{IDENTIFIER_TYPES}/orcid"
    )
    return person


def _patch_super_save_user(monkeypatch):
    """Stub out DefaultSocialAccountAdapter.save_user."""

    def fake_save_user(self, request, sociallogin, form=None):
        sociallogin.user.save()
        return sociallogin.user

    monkeypatch.setattr(
        "fairdm.contributors.adapters.DefaultSocialAccountAdapter.save_user",
        fake_save_user,
    )


class TestSaveUserORCID:
    def test_deactivated_person_is_not_reactivated(
        self,
        db,
        adapter,
        request_mock,
        deactivated_unclaimed_person_with_orcid,
        monkeypatch,
    ):
        _patch_super_save_user(monkeypatch)
        sl = _make_sociallogin(ORCID_UID, request_mock)
        sl.user = MagicMock()

        adapter.save_user(request_mock, sl)

        deactivated_unclaimed_person_with_orcid.refresh_from_db()
        assert deactivated_unclaimed_person_with_orcid.is_active is False

    def test_unclaimed_person_is_still_adopted(
        self, db, adapter, request_mock, unclaimed_person_with_orcid, monkeypatch
    ):
        _patch_super_save_user(monkeypatch)
        sl = _make_sociallogin(ORCID_UID, request_mock)
        sl.user = MagicMock()

        adapter.save_user(request_mock, sl)

        assert sl.user == unclaimed_person_with_orcid

    def test_claimed_person_is_not_adopted(
        self, db, adapter, request_mock, claimed_person_with_orcid, monkeypatch
    ):
        _patch_super_save_user(monkeypatch)
        sl = _make_sociallogin(ORCID_UID, request_mock)
        new_user = MagicMock()
        sl.user = new_user

        adapter.save_user(request_mock, sl)

        assert sl.user is new_user
        assert sl.user != claimed_person_with_orcid

        claimed_person_with_orcid.refresh_from_db()
        assert claimed_person_with_orcid.is_claimed is True
        assert claimed_person_with_orcid.is_active is True

    def test_a_new_orcid_sign_up_puts_the_iD_on_the_profile(
        self, db, adapter, request_mock, monkeypatch
    ):
        _patch_super_save_user(monkeypatch)
        sl = _make_sociallogin(ORCID_UID, request_mock)
        sl.user = Person(name="New Signup", first_name="New", last_name="Signup")

        user = adapter.save_user(request_mock, sl)

        assert user.identifiers.filter(
            value=ORCID_UID, type_id=f"{IDENTIFIER_TYPES}/orcid"
        ).exists()

    def test_claimed_persons_orcid_is_not_duplicated_onto_the_new_account(
        self, db, adapter, request_mock, claimed_person_with_orcid, monkeypatch
    ):
        _patch_super_save_user(monkeypatch)
        sl = _make_sociallogin(ORCID_UID, request_mock)
        sl.user = Person(name="New Signup", first_name="New", last_name="Signup")

        user = adapter.save_user(request_mock, sl)

        assert user.pk is not None
        assert user != claimed_person_with_orcid
        assert not user.identifiers.filter(type_id=f"{IDENTIFIER_TYPES}/orcid").exists()
        assert (
            ContributorIdentifier.objects.filter(
                value=ORCID_UID, type_id=f"{IDENTIFIER_TYPES}/orcid"
            ).count()
            == 1
        )


class TestDeactivatedProfileHoldingTheORCID:
    """A deactivated profile is left as it is by an ORCID sign-up."""

    def test_the_sign_in_stops_instead_of_going_on_to_sign_up(
        self, db, adapter, deactivated_unclaimed_person_with_orcid, rf
    ):
        request = rf.get("/")
        request.session = {}
        sl = _make_sociallogin(ORCID_UID, request)

        with pytest.raises(ImmediateHttpResponse) as stopped:
            adapter.pre_social_login(request, sl)

        assert stopped.value.response.status_code != 302
        sl.connect.assert_not_called()

    def test_save_user_does_not_adopt_it_or_replace_its_email(
        self, db, adapter, request_mock, deactivated_unclaimed_person_with_orcid
    ):
        person = deactivated_unclaimed_person_with_orcid
        person.email = "held@example.com"
        person.save(update_fields=["email"])
        sl = _make_sociallogin(ORCID_UID, request_mock)
        sl.user = Person(email="entered@example.com", name="New Signup")
        sl.save = MagicMock()

        adapter.save_user(request_mock, sl)

        person.refresh_from_db()
        assert person.email == "held@example.com"
        assert sl.user != person


class TestSignUp:
    def submit_signup(self, client, email="new.person@example.com"):
        with override_switch("allow_signup", active=True):
            return client.post(
                reverse("account_signup"),
                {
                    "email": email,
                    "password1": "a-new-Passw0rd!",
                    "password2": "a-new-Passw0rd!",
                    "first_name": "New",
                    "last_name": "Person",
                },
            )

    def invited(self, client, email="invited@example.com"):
        session = client.session
        session["account_verified_email"] = email
        session.save()

    def test_an_invited_sign_up_with_another_address_is_refused_on_the_form(
        self, client, db, settings
    ):
        settings.FAIRDM_INVITATION_ONLY_SIGNUP = True
        PersonFactory(email="taken@example.com")
        self.invited(client)

        response = self.submit_signup(client, email="taken@example.com")

        assert response.status_code == 200
        assert "invited@example.com" in str(response.context["form"].errors["email"])
        assert Person.objects.filter(email="taken@example.com").count() == 1

    def test_an_invited_sign_up_with_the_invited_address_closes_sign_up_after_it(
        self, client, db, settings
    ):
        settings.FAIRDM_INVITATION_ONLY_SIGNUP = True
        self.invited(client)

        self.submit_signup(client, email="invited@example.com")

        assert Person.objects.filter(email="invited@example.com").exists()
        assert not client.session.get("account_verified_email")

    def test_a_person_who_signs_up_is_claimed_from_the_start(
        self, client, db, settings
    ):
        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"

        self.submit_signup(client)

        assert Person.objects.get(email="new.person@example.com").is_claimed is True

    def test_confirming_a_sign_ups_address_records_no_claim(self, client, db, settings):
        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        self.submit_signup(client)
        address = EmailAddress.objects.get(email="new.person@example.com")

        email_confirmed.send(sender=None, request=None, email_address=address)

        assert not ClaimingAuditLog.objects.exists()

    def test_the_code_mailed_confirms_the_address_and_opens_the_name_step(
        self, client, db, settings
    ):
        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        settings.ACCOUNT_EMAIL_VERIFICATION_BY_CODE_ENABLED = True

        response = self.submit_signup(client)
        assert "_auth_user_id" not in client.session
        response = client.post(response.url, {"code": mailed_code()}, follow=False)

        assert response.url == reverse("onboarding:name")
        assert client.session["_auth_user_id"]


def mailed_code():
    """Read the confirmation code out of the last mail sent."""
    return re.search(r"browser window\.\s+(\S+)", mail.outbox[-1].body).group(1)


class TestSigningUpAsACreditedProfile:
    address = "invited@example.com"

    @pytest.fixture(autouse=True)
    def verification_by_code(self, settings):
        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
        settings.ACCOUNT_EMAIL_VERIFICATION_BY_CODE_ENABLED = True

    def sign_up(self, client):
        return TestSignUp().submit_signup(client, email=self.address)

    def test_the_sign_up_becomes_the_profile_instead_of_a_second_account(
        self, client, db
    ):
        invited = PersonFactory(email=self.address, is_claimed=False)
        people_before = Person.objects.count()

        self.sign_up(client)

        assert Person.objects.count() == people_before

    def test_the_profile_gets_the_password_only_once_the_code_is_confirmed(
        self, client, db
    ):
        invited = PersonFactory(email=self.address, is_claimed=False)

        response = self.sign_up(client)
        invited.refresh_from_db()
        assert not invited.has_usable_password()

        client.post(response.url, {"code": mailed_code()})

        invited.refresh_from_db()
        assert invited.check_password("a-new-Passw0rd!")

    @pytest.mark.parametrize("verification", ["optional", "none"])
    def test_without_mandatory_verification_the_profile_is_not_taken_over(
        self, client, db, settings, verification
    ):
        settings.ACCOUNT_EMAIL_VERIFICATION = verification
        invited = PersonFactory(email=self.address, is_claimed=False)

        self.sign_up(client)

        invited.refresh_from_db()
        assert not invited.has_usable_password()
        assert client.session.get("_auth_user_id") != str(invited.pk)

    def test_the_profile_is_claimed_only_once_the_code_is_confirmed(self, client, db):
        invited = PersonFactory(email=self.address, is_claimed=False)

        response = self.sign_up(client)
        invited.refresh_from_db()
        assert invited.is_claimed is False

        client.post(response.url, {"code": mailed_code()})

        invited.refresh_from_db()
        assert invited.is_claimed is True

    def test_the_take_over_is_kept_in_the_claiming_log(self, client, db):
        invited = PersonFactory(email=self.address, is_claimed=False)

        response = self.sign_up(client)
        client.post(response.url, {"code": mailed_code()})

        entry = ClaimingAuditLog.objects.get(target_person=invited)
        assert entry.method == "email"
        assert entry.success is True

    def test_an_unconfirmed_take_over_changes_nothing_a_visitor_sees(self, client, db):
        invited = PersonFactory(
            email=self.address,
            is_claimed=False,
            first_name="Carla",
            last_name="Credited",
        )
        shown = invited.name

        TestSignUp().submit_signup(client, email=self.address)

        invited.refresh_from_db()
        assert (invited.first_name, invited.last_name) == ("Carla", "Credited")
        assert invited.name == shown

    def test_a_name_missing_from_the_profile_is_filled_from_the_form(self, client, db):
        invited = PersonFactory(
            email=self.address, is_claimed=False, first_name="", last_name=""
        )

        TestSignUp().submit_signup(client, email=self.address)

        invited.refresh_from_db()
        assert (invited.first_name, invited.last_name) == ("New", "Person")

    def test_the_orcid_sign_up_form_treats_a_credited_address_as_taken(self, db):
        PersonFactory(email=self.address, is_claimed=False)
        form = SocialSignupForm(
            data={
                "email": self.address,
                "first_name": "Some",
                "last_name": "One",
            },
            sociallogin=_make_sociallogin(ORCID_UID),
        )

        assert form.is_valid()
        assert form.account_already_exists is True

    def test_the_orcid_sign_up_form_refuses_an_address_other_than_the_invited_one(
        self, db
    ):
        request = RequestFactory().post("/")
        request.session = {"account_verified_email": "someone.else@example.com"}
        with request_context(request):
            form = SocialSignupForm(
                data={"email": self.address, "first_name": "Some", "last_name": "One"},
                sociallogin=_make_sociallogin(ORCID_UID),
            )

            assert not form.is_valid()
        assert "someone.else@example.com" in str(form.errors["email"])

    def test_a_deactivated_profile_is_not_taken_over(self, client, db):
        banned = PersonFactory(email=self.address, is_claimed=False, is_active=False)
        banned_password = banned.password
        people_before = Person.objects.count()

        self.sign_up(client)

        banned.refresh_from_db()
        assert banned.password == banned_password
        assert banned.is_active is False
        assert banned.is_claimed is False
        assert Person.objects.count() == people_before

    def test_a_withheld_profile_is_not_taken_over(self, client, db):
        withheld = PersonFactory(
            email=self.address,
            is_claimed=False,
            first_name="Zelda",
            last_name="Quill",
        )
        Withholding(withheld).withhold(by=PersonFactory())

        self.sign_up(client)

        withheld.refresh_from_db()
        assert (withheld.first_name, withheld.last_name) == ("", "")
        assert withheld.is_claimed is False

    def test_a_profile_that_has_signed_in_is_not_taken_over(self, client, db):
        member = PersonFactory(
            email=self.address, is_claimed=False, last_login=timezone.now()
        )
        password = member.password

        self.sign_up(client)

        member.refresh_from_db()
        assert member.password == password


class TestIsOpenForSignup:
    def test_signup_open_when_switch_active_and_not_invitation_only(
        self, db, settings, account_adapter, request_mock
    ):
        settings.FAIRDM_INVITATION_ONLY_SIGNUP = False
        with override_switch("allow_signup", active=True):
            assert account_adapter.is_open_for_signup(request_mock) is True

    def test_signup_closed_when_invitation_only_even_if_switch_active(
        self, db, settings, account_adapter, request_mock
    ):
        settings.FAIRDM_INVITATION_ONLY_SIGNUP = True
        with override_switch("allow_signup", active=True):
            assert account_adapter.is_open_for_signup(request_mock) is False

    def test_signup_closed_when_switch_inactive_even_if_not_invitation_only(
        self, db, settings, account_adapter, request_mock
    ):
        settings.FAIRDM_INVITATION_ONLY_SIGNUP = False
        with override_switch("allow_signup", active=False):
            assert account_adapter.is_open_for_signup(request_mock) is False

    def test_session_verified_email_bypasses_invitation_only(
        self, db, settings, account_adapter, request_mock
    ):
        settings.FAIRDM_INVITATION_ONLY_SIGNUP = True
        request_mock.session = {"account_verified_email": "person@example.com"}
        with override_switch("allow_signup", active=True):
            assert account_adapter.is_open_for_signup(request_mock) is True


class TestSendPasswordResetMail:
    def request_reset(self, client, email):
        return client.post(reverse("account_reset_password"), {"email": email})

    def test_invited_profile_gets_no_mail(self, client, db):
        PersonFactory(email="invited@example.com")

        response = self.request_reset(client, "invited@example.com")

        assert response.status_code == 302
        assert response.url == reverse("account_reset_password_done")
        assert mail.outbox == []

    def test_invited_profile_saved_with_a_blank_password_gets_no_mail(self, client, db):
        Person.objects.create(email="imported@example.com")

        self.request_reset(client, "imported@example.com")

        assert mail.outbox == []

    def test_unknown_address_gets_the_same_answer(self, client, db):
        invited = PersonFactory(email="invited@example.com")

        unknown = self.request_reset(client, "nobody@example.com")
        answered = self.request_reset(client, invited.email)

        assert (answered.status_code, answered.url) == (
            unknown.status_code,
            unknown.url,
        )

    def test_claimed_account_gets_the_mail(self, client, db):
        PersonFactory(email="claimed@example.com", is_claimed=True, password="pw")

        self.request_reset(client, "claimed@example.com")

        assert [message.to for message in mail.outbox] == [["claimed@example.com"]]

    def test_claimed_account_with_no_password_gets_the_mail(self, client, db):
        PersonFactory(email="orcid@example.com", is_claimed=True)

        self.request_reset(client, "orcid@example.com")

        assert len(mail.outbox) == 1

    def test_person_who_has_signed_in_gets_the_mail(self, client, db):
        PersonFactory(email="signedin@example.com", last_login=timezone.now())

        self.request_reset(client, "signedin@example.com")

        assert len(mail.outbox) == 1

    def test_account_with_a_password_not_yet_claimed_gets_the_mail(self, client, db):
        PersonFactory(email="superuser@example.com", password="pw")

        self.request_reset(client, "superuser@example.com")

        assert len(mail.outbox) == 1


OTHER_ORCID_UID = "0000-0001-5109-3700"
NEXT_URL = "/account-center/identity/"


@pytest.fixture
def orcid_app(db):
    app = SocialApp.objects.create(
        provider="orcid", name="ORCID", client_id="id", secret="secret"
    )
    app.sites.add(Site.objects.get_current())
    return app


@pytest.fixture
def signed_in(orcid_app):
    return PersonFactory(is_claimed=True, is_active=True, password="x")


def orcid_request(user, path="/accounts/orcid/login/callback/"):
    request = RequestFactory().get(path)
    request.user = user
    request.session = SessionStore()
    request._messages = FallbackStorage(request)
    return request


def orcid_login(uid, process="connect", next_url=NEXT_URL):
    state = {"process": process}
    if next_url:
        state["next"] = next_url
    sociallogin = SocialLogin(
        account=SocialAccount(provider="orcid", uid=uid, extra_data={}),
        provider=get_adapter().get_provider(None, "orcid"),
    )
    sociallogin.state = state
    return sociallogin


def run_login(request, sociallogin):
    with request_context(request):
        return complete_login(request, sociallogin)


def orcid_holders(uid):
    return list(
        ContributorIdentifier.objects.filter(value=uid, type_id=ORCID).values_list(
            "related_id", flat=True
        )
    )


def linked_user_ids(uid):
    return list(
        SocialAccount.objects.filter(provider="orcid", uid=uid).values_list(
            "user_id", flat=True
        )
    )


def error_messages(request):
    return [m for m in get_messages(request) if m.level == ERROR]


class TestConnectingOrcidWhileSignedIn:
    def test_an_id_nobody_holds_is_linked_and_put_on_the_profile(self, signed_in):
        request = orcid_request(signed_in)

        response = run_login(request, orcid_login(ORCID_UID))

        assert linked_user_ids(ORCID_UID) == [signed_in.pk]
        assert orcid_holders(ORCID_UID) == [signed_in.pk]
        assert Identifying(signed_in).orcid() == ORCID_UID
        assert request.user == signed_in
        assert response.url == NEXT_URL

    def test_an_unclaimed_profile_holding_the_id_is_never_claimed(
        self, signed_in, unclaimed_person_with_orcid
    ):
        request = orcid_request(signed_in)

        response = run_login(request, orcid_login(ORCID_UID))

        unclaimed_person_with_orcid.refresh_from_db()
        assert unclaimed_person_with_orcid.is_claimed is False
        assert orcid_holders(ORCID_UID) == [unclaimed_person_with_orcid.pk]
        assert linked_user_ids(ORCID_UID) == [signed_in.pk]
        assert Identifying(signed_in).orcid() is None
        assert request.user == signed_in
        assert response.url == NEXT_URL

    def test_a_claimed_profile_holding_the_id_refuses_the_connect(
        self, signed_in, claimed_person_with_orcid
    ):
        request = orcid_request(signed_in)

        response = run_login(request, orcid_login(ORCID_UID))

        assert linked_user_ids(ORCID_UID) == []
        assert orcid_holders(ORCID_UID) == [claimed_person_with_orcid.pk]
        assert len(error_messages(request)) == 1
        assert request.user == signed_in
        assert response.url == NEXT_URL

    def test_a_second_orcid_account_of_another_id_is_refused(self, signed_in):
        run_login(orcid_request(signed_in), orcid_login(ORCID_UID))
        request = orcid_request(signed_in)

        response = run_login(request, orcid_login(OTHER_ORCID_UID))

        assert linked_user_ids(OTHER_ORCID_UID) == []
        assert orcid_holders(ORCID_UID) == [signed_in.pk]
        assert orcid_holders(OTHER_ORCID_UID) == []
        assert len(error_messages(request)) == 1
        assert response.url == NEXT_URL

    def test_connecting_the_same_account_again_puts_its_id_on_the_profile(
        self, signed_in
    ):
        SocialAccount.objects.create(user=signed_in, provider="orcid", uid=ORCID_UID)
        request = orcid_request(signed_in)

        run_login(request, orcid_login(ORCID_UID))

        assert linked_user_ids(ORCID_UID) == [signed_in.pk]
        assert Identifying(signed_in).orcid() == ORCID_UID
        assert error_messages(request) == []

    def test_an_account_linked_to_another_person_is_not_taken(self, signed_in):
        other = PersonFactory(is_claimed=True, is_active=True)
        SocialAccount.objects.create(user=other, provider="orcid", uid=ORCID_UID)
        request = orcid_request(signed_in)

        run_login(request, orcid_login(ORCID_UID))

        assert linked_user_ids(ORCID_UID) == [other.pk]
        assert orcid_holders(ORCID_UID) == []
        assert request.user == signed_in

    def test_a_refusal_never_follows_a_next_from_the_callback(
        self, signed_in, claimed_person_with_orcid
    ):
        request = orcid_request(
            signed_in, "/accounts/orcid/login/callback/?next=https://evil.example/"
        )

        response = run_login(request, orcid_login(ORCID_UID, next_url=None))

        assert response.url == reverse("socialaccount_connections")


class TestSigningInWithOrcid:
    def test_an_unclaimed_profile_is_still_claimed_with_the_receivers_connected(
        self, orcid_app, unclaimed_person_with_orcid
    ):
        request = orcid_request(AnonymousUser())

        run_login(request, orcid_login(ORCID_UID, process="login", next_url=None))

        unclaimed_person_with_orcid.refresh_from_db()
        assert unclaimed_person_with_orcid.is_claimed is True
        assert linked_user_ids(ORCID_UID) == [unclaimed_person_with_orcid.pk]
        assert orcid_holders(ORCID_UID) == [unclaimed_person_with_orcid.pk]

    def test_an_orcid_account_connected_to_someone_stays_with_them(
        self, orcid_app, signed_in, unclaimed_person_with_orcid
    ):
        SocialAccount.objects.create(provider="orcid", uid=ORCID_UID, user=signed_in)
        request = orcid_request(AnonymousUser())

        run_login(request, orcid_login(ORCID_UID, process="login", next_url=None))

        unclaimed_person_with_orcid.refresh_from_db()
        assert unclaimed_person_with_orcid.is_claimed is False
        assert linked_user_ids(ORCID_UID) == [signed_in.pk]
        assert request.user == signed_in
