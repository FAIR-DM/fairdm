"""Tests for inviting a credited profile and recording its answer."""

from datetime import timedelta

import pytest
from django.core import mail
from django.utils import timezone

from fairdm.contrib.contributors.models import Contribution, Person
from fairdm.contrib.onboarding import invitations
from fairdm.contrib.onboarding.models import Invitation
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.utils.choices import Visibility


@pytest.fixture
def credited(db):
    """An unclaimed profile with an email, credited on one project."""
    profile = Person.objects.create_unclaimed(first_name="Lena", last_name="Hoffmann")
    Person.objects.filter(pk=profile.pk).update(email="lena@example.com")
    profile.refresh_from_db()
    Contribution.add_to(profile, ProjectFactory())
    return profile


@pytest.fixture
def request_from_a_manager(rf):
    """A request to build the portal's address from."""
    return rf.get("/", HTTP_HOST="portal.example.org")


class TestInvite:
    """Sending an invitation."""

    def test_it_mails_the_profiles_address_a_link_to_the_invitation(
        self, credited, request_from_a_manager
    ):
        inviter = PersonFactory()

        invitation = invitations.invite(credited, inviter, request_from_a_manager)

        message = mail.outbox[-1]
        assert message.to == ["lena@example.com"]
        assert str(invitation.token) in message.body
        assert message.body.count("http://portal.example.org/") >= 1
        assert inviter.name in message.subject
        assert invitation.invited_by == inviter

    def test_it_names_public_records_and_never_a_record_that_is_not_public(
        self, credited, request_from_a_manager
    ):
        dataset = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        private = DatasetFactory(visibility=Visibility.PRIVATE)
        Contribution.add_to(credited, dataset)
        Contribution.add_to(credited, private)

        invitations.invite(credited, None, request_from_a_manager)

        body = mail.outbox[-1].body
        assert str(dataset) in body
        assert str(private) not in body

    @pytest.mark.parametrize("change", [{"is_claimed": True}, {"is_active": False}])
    def test_it_refuses_a_profile_that_is_claimed_or_deactivated(
        self, credited, request_from_a_manager, change
    ):
        Person.objects.filter(pk=credited.pk).update(**change)
        credited.refresh_from_db()

        with pytest.raises(invitations.InvitationRefused):
            invitations.invite(credited, None, request_from_a_manager)

        assert not Invitation.objects.exists()

    def test_it_refuses_a_profile_with_no_email(self, db, request_from_a_manager):
        profile = Person.objects.create_unclaimed(first_name="No", last_name="Email")

        with pytest.raises(invitations.InvitationRefused):
            invitations.invite(profile, None, request_from_a_manager)


class TestIsOpen:
    """Whether an invitation can still be answered."""

    @pytest.fixture
    def invitation(self, credited):
        return Invitation.objects.create(profile=credited, email="lena@example.com")

    def test_a_new_invitation_is_open(self, invitation):
        assert invitations.is_open(invitation) is True

    @pytest.mark.parametrize(
        "change",
        [
            {"answer": Invitation.Answer.JOINED},
            {"answer": Invitation.Answer.NOT_ME, "reviewed": True},
            {"is_claimed": True},
            {"is_active": False},
            {"last_login": timezone.now()},
        ],
    )
    def test_it_closes_once_answered_or_the_profile_is_taken(self, invitation, change):
        if "answer" in change:
            Invitation.objects.filter(pk=invitation.pk).update(**change)
        else:
            Person.objects.filter(pk=invitation.profile.pk).update(**change)
        invitation = Invitation.objects.get(pk=invitation.pk)

        assert invitations.is_open(invitation) is False

    @pytest.mark.parametrize(
        "answer", [Invitation.Answer.NOT_ME, Invitation.Answer.OBJECTED]
    )
    def test_an_answer_that_nobody_reviewed_leaves_it_open(self, invitation, answer):
        Invitation.objects.filter(pk=invitation.pk).update(answer=answer)
        invitation.refresh_from_db()

        assert invitations.is_open(invitation) is True

    def test_it_closes_after_the_token_age(self, invitation, settings):
        settings.CLAIM_TOKEN_MAX_AGE = 60
        Invitation.objects.filter(pk=invitation.pk).update(
            created=timezone.now() - timedelta(seconds=61)
        )
        invitation.refresh_from_db()

        assert invitations.is_open(invitation) is False


class TestMasked:
    def test_it_keeps_the_first_letter_and_the_domain(self):
        assert invitations.masked("lena@example.org") == "l…@example.org"


class TestAnswer:
    """Recording what the person chose."""

    def test_it_replaces_an_answer_nobody_reviewed(self, credited):
        invitation = Invitation.objects.create(
            profile=credited,
            email="lena@example.com",
            answer=Invitation.Answer.OBJECTED,
            objection=Invitation.Objection.OTHER,
            note="Remove me.",
        )

        invitations.answer(invitation, Invitation.Answer.NOT_ME)

        invitation.refresh_from_db()
        assert (invitation.answer, invitation.objection, invitation.note) == (
            Invitation.Answer.NOT_ME,
            "",
            "",
        )

    def test_it_refuses_an_invitation_answered_already(self, credited):
        invitation = Invitation.objects.create(
            profile=credited, email="lena@example.com", answer=Invitation.Answer.JOINED
        )

        with pytest.raises(invitations.InvitationRefused):
            invitations.answer(invitation, Invitation.Answer.NOT_ME)

    """Recording what the person chose."""

    def test_it_records_the_answer_the_reason_and_when(self, credited):
        invitation = Invitation.objects.create(
            profile=credited, email="lena@example.com"
        )

        invitations.answer(
            invitation,
            Invitation.Answer.OBJECTED,
            Invitation.Objection.NO_NAME,
            "Please remove me.",
        )

        invitation.refresh_from_db()
        assert invitation.answer == Invitation.Answer.OBJECTED
        assert invitation.objection == Invitation.Objection.NO_NAME
        assert invitation.note == "Please remove me."
        assert invitation.answered is not None
