"""Tests for the page where a community manager reviews what is waiting."""

import pytest
from django.contrib.auth.models import AnonymousUser, Group
from django.test import RequestFactory
from django.urls import reverse
from mvp.menus import AppMenu

from fairdm.contrib.contributors.models import OrganizationRequest
from fairdm.contrib.onboarding.models import Invitation, ProfileClaim
from fairdm.contrib.onboarding.review_views import ReviewRequestsView
from fairdm.factories import (
    InvitationFactory,
    OrganizationRequestFactory,
    PersonFactory,
    ProfileClaimFactory,
)
from fairdm.portal_roles import PortalRoles

pytestmark = pytest.mark.django_db

URL = "/review/requests/"


def person_in(role=None, **given):
    person = PersonFactory(is_active=True, is_claimed=True, password="x", **given)
    if role is not None:
        person.groups.add(Group.objects.get(name=role.name))
    return person


@pytest.fixture
def holder():
    return person_in(PortalRoles.COMMUNITY_MANAGER)


class TestAddress:
    def test_the_page_is_at_its_address(self):
        assert reverse("onboarding:review-requests") == URL


class TestAccess:
    def test_a_holder_opens_the_page(self, client, holder):
        client.force_login(holder)

        assert client.get(URL).status_code == 200

    def test_a_visitor_is_sent_to_sign_in(self, client):
        response = client.get(URL)

        assert response.status_code == 302
        assert reverse("account_login") in response.url

    def test_a_superuser_in_no_group_is_refused(self, client):
        client.force_login(person_in(is_superuser=True, is_staff=True))

        assert client.get(URL).status_code == 403

    def test_a_holder_of_another_role_is_refused(self, client):
        client.force_login(person_in(PortalRoles.DATA_CURATOR))

        assert client.get(URL).status_code == 403

    def test_an_inactive_holder_is_refused(self, client, holder):
        holder.is_active = False
        holder.save()
        client.force_login(holder)

        assert client.get(URL).status_code != 200

    def test_a_post_by_a_person_without_the_role_changes_nothing(
        self, client, profile_claim
    ):
        client.force_login(person_in(PortalRoles.DATA_CURATOR))

        response = client.post(URL, {"action": "approve-claim", "pk": profile_claim.pk})

        assert response.status_code == 403
        profile_claim.refresh_from_db()
        assert profile_claim.status == ProfileClaim.Status.PENDING
        assert ProfileClaim.objects.waiting().count() == 1


class TestParts:
    def test_each_part_lists_what_waits_and_counts_it(self, client, holder):
        ProfileClaimFactory.create_batch(3)
        OrganizationRequestFactory.create_batch(
            2, goes_to=OrganizationRequest.GoesTo.COMMUNITY
        )
        OrganizationRequestFactory(goes_to=OrganizationRequest.GoesTo.MANAGERS)
        InvitationFactory(answer=Invitation.Answer.OBJECTED)
        InvitationFactory(answer=Invitation.Answer.JOINED)
        client.force_login(holder)

        context = client.get(URL).context

        assert [len(context[name]) for name in ("claims", "requests", "answers")] == [
            3,
            2,
            1,
        ]

    def test_with_nothing_waiting_every_part_is_empty(self, client, holder):
        client.force_login(holder)

        context = client.get(URL).context

        assert [len(context[name]) for name in ("claims", "requests", "answers")] == [
            0,
            0,
            0,
        ]


class TestPost:
    @pytest.mark.parametrize(
        "posted",
        [
            {"action": "approve-claim", "pk": "not-a-number"},
            {"action": "approve-claim", "pk": ""},
            {"action": "approve-claim"},
            {"action": "no-such-action", "pk": "1"},
            {"pk": "1"},
        ],
    )
    def test_a_pk_that_is_no_number_or_an_unknown_action_is_a_404(
        self, client, holder, posted
    ):
        client.force_login(holder)

        assert client.post(URL, posted).status_code == 404

    def test_a_known_action_runs_its_handler_and_returns_to_the_page(
        self, holder, monkeypatch
    ):
        called = []

        def handler(self, request, pk):
            called.append(pk)

        monkeypatch.setattr(ReviewRequestsView, "handlers", {"ping": "ping"})
        monkeypatch.setattr(ReviewRequestsView, "ping", handler, raising=False)
        request = RequestFactory().post(URL, {"action": "ping", "pk": "7"})
        request.user = holder
        request.session = {}
        request._messages = None

        response = ReviewRequestsView.as_view()(request)

        assert called == [7]
        assert response.status_code == 302
        assert response.url == URL


class TestMenuEntry:
    @pytest.fixture
    def entry(self):
        found = [
            child
            for group in AppMenu.children
            for child in getattr(group, "children", [])
            if getattr(child, "view_name", None) == "onboarding:review-requests"
        ]
        assert len(found) == 1
        return found[0]

    def shown_to(self, entry, user):
        request = RequestFactory().get("/")
        request.user = user
        return entry.check(request)

    def test_it_is_shown_to_a_holder(self, entry, holder):
        assert self.shown_to(entry, holder) is True

    def test_it_is_hidden_from_everyone_else(self, entry):
        others = [
            AnonymousUser(),
            person_in(),
            person_in(PortalRoles.DATA_CURATOR),
            person_in(is_superuser=True),
        ]

        assert [self.shown_to(entry, user) for user in others] == [False] * 4
