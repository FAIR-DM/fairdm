"""Tests for the views that manage an organization, requested through the test client."""

from unittest import mock

import pytest
from django.contrib.auth.models import Group
from django.contrib.messages import get_messages
from django.urls import reverse

from fairdm.contrib.contributors.models import Affiliation, OrganizationRequest
from fairdm.contrib.contributors.services.managing import Managing, ManagingRefused
from fairdm.factories import (
    AffiliationFactory,
    OrganizationFactory,
    OrganizationRequestFactory,
    PersonFactory,
)
from fairdm.portal_roles import PortalRoles

pytestmark = pytest.mark.django_db

Type = Affiliation.MembershipType
Status = OrganizationRequest.Status


def people_url(organization):
    return reverse("onboarding:organization-people", kwargs={"uuid": organization.uuid})


def signed_in(client, person):
    client.force_login(person)
    return client


def person_who_can_sign_in():
    return PersonFactory(is_active=True, is_claimed=True, password="x")


def join(organization, kind, person=None, **given):
    person = person or person_who_can_sign_in()
    return AffiliationFactory(
        organization=organization, person=person, type=kind, **given
    )


@pytest.fixture
def organization():
    return OrganizationFactory()


@pytest.fixture
def owner(organization):
    return join(organization, Type.OWNER).person


@pytest.fixture
def community_manager():
    person = person_who_can_sign_in()
    person.groups.add(Group.objects.get(name=PortalRoles.COMMUNITY_MANAGER.name))
    return person


def messages_of(response):
    return [(m.level_tag, str(m)) for m in get_messages(response.wsgi_request)]


class TestAccess:
    def test_a_visitor_is_sent_to_sign_in(self, client, organization):
        response = client.get(people_url(organization))

        assert response.status_code == 302
        assert reverse("account_login") in response.url

    def test_the_owner_opens_the_page(self, client, organization, owner):
        response = signed_in(client, owner).get(people_url(organization))

        assert response.status_code == 200

    def test_an_administrator_opens_the_page(self, client, organization):
        admin = join(organization, Type.ADMIN).person

        response = signed_in(client, admin).get(people_url(organization))

        assert response.status_code == 200

    def test_a_community_manager_opens_the_page(
        self, client, organization, community_manager
    ):
        response = signed_in(client, community_manager).get(people_url(organization))

        assert response.status_code == 200

    @pytest.mark.parametrize("kind", [Type.MEMBER, Type.PENDING])
    def test_an_ordinary_member_and_a_pending_person_are_refused(
        self, client, organization, kind
    ):
        person = join(organization, kind).person

        response = signed_in(client, person).get(people_url(organization))

        assert response.status_code == 403

    def test_a_signed_in_stranger_is_refused(self, client, organization):
        response = signed_in(client, person_who_can_sign_in()).get(
            people_url(organization)
        )

        assert response.status_code == 403

    def test_a_manager_whose_affiliation_has_ended_is_refused(
        self, client, organization
    ):
        former = join(organization, Type.ADMIN, end_date="2014").person

        response = signed_in(client, former).get(people_url(organization))

        assert response.status_code == 403

    def test_a_stranger_cannot_post(self, client, organization):
        pending = join(organization, Type.PENDING)

        response = signed_in(client, person_who_can_sign_in()).post(
            people_url(organization),
            {"action": "list-join", "aff": pending.pk},
        )

        assert response.status_code == 403
        pending.refresh_from_db()
        assert pending.type == Type.PENDING


class TestRowsOfAnotherOrganization:
    def test_an_affiliation_of_another_organization_is_a_404_and_nothing_changes(
        self, client, organization, owner
    ):
        other = join(OrganizationFactory(), Type.PENDING)

        response = signed_in(client, owner).post(
            people_url(organization), {"action": "list-join", "aff": other.pk}
        )

        assert response.status_code == 404
        other.refresh_from_db()
        assert other.type == Type.PENDING

    def test_a_request_of_another_organization_is_a_404_and_nothing_changes(
        self, client, organization, owner
    ):
        other = OrganizationRequestFactory(organization=OrganizationFactory())

        response = signed_in(client, owner).post(
            people_url(organization), {"action": "approve-manage", "req": other.pk}
        )

        assert response.status_code == 404
        other.refresh_from_db()
        assert other.status == Status.PENDING


class TestActions:
    ROW_ACTIONS = {
        "list-join": ("list_as_member", Type.PENDING),
        "decline-join": ("decline", Type.PENDING),
        "make-member": ("make_member", Type.ADMIN),
        "make-manager": ("make_manager", Type.MEMBER),
        "transfer": ("hand_over", Type.ADMIN),
        "remove": ("remove", Type.MEMBER),
    }

    @pytest.mark.parametrize("action", sorted(ROW_ACTIONS))
    def test_an_affiliation_action_reaches_exactly_one_managing_method(
        self, client, organization, owner, action
    ):
        method, kind = self.ROW_ACTIONS[action]
        row = join(organization, kind)

        with mock.patch.multiple(
            Managing,
            **{name: mock.DEFAULT for name, _ in self.ROW_ACTIONS.values()},
            approve_request=mock.DEFAULT,
            decline_request=mock.DEFAULT,
        ) as patched:
            response = signed_in(client, owner).post(
                people_url(organization), {"action": action, "aff": row.pk}
            )

        called = [name for name, mocked in patched.items() if mocked.called]
        assert called == [method]
        assert patched[method].call_args.args[0] == row
        assert response.status_code == 302
        assert response.url == people_url(organization)
        assert [level for level, _ in messages_of(response)] == ["success"]

    @pytest.mark.parametrize(
        ("action", "method"),
        [("approve-manage", "approve_request"), ("decline-manage", "decline_request")],
    )
    def test_a_request_action_reaches_exactly_one_managing_method(
        self, client, organization, owner, action, method
    ):
        waiting = OrganizationRequestFactory(organization=organization)

        with mock.patch.multiple(
            Managing,
            **{name: mock.DEFAULT for name, _ in self.ROW_ACTIONS.values()},
            approve_request=mock.DEFAULT,
            decline_request=mock.DEFAULT,
        ) as patched:
            response = signed_in(client, owner).post(
                people_url(organization), {"action": action, "req": waiting.pk}
            )

        called = [name for name, mocked in patched.items() if mocked.called]
        assert called == [method]
        assert patched[method].call_args.args[0] == waiting
        assert response.url == people_url(organization)
        assert [level for level, _ in messages_of(response)] == ["success"]

    def test_a_refusal_is_shown_as_an_error_with_its_sentence(
        self, client, organization, owner
    ):
        member = join(organization, Type.MEMBER)

        with mock.patch.object(
            Managing, "remove", side_effect=ManagingRefused("Not today.")
        ):
            response = signed_in(client, owner).post(
                people_url(organization), {"action": "remove", "aff": member.pk}
            )

        assert response.url == people_url(organization)
        assert messages_of(response) == [("error", "Not today.")]

    def test_an_unknown_action_changes_nothing_and_goes_back_to_the_page(
        self, client, organization, owner
    ):
        member = join(organization, Type.MEMBER)

        response = signed_in(client, owner).post(
            people_url(organization), {"action": "obey", "aff": member.pk}
        )

        assert response.url == people_url(organization)
        member.refresh_from_db()
        assert member.type == Type.MEMBER


class TestThroughManaging:
    def test_the_owner_lists_a_waiting_person_approves_a_request_and_promotes_a_member(
        self, client, organization, owner
    ):
        waiting = join(organization, Type.PENDING)
        member = join(organization, Type.MEMBER)
        asking = OrganizationRequestFactory(organization=organization)
        page = signed_in(client, owner)

        page.post(people_url(organization), {"action": "list-join", "aff": waiting.pk})
        page.post(
            people_url(organization), {"action": "approve-manage", "req": asking.pk}
        )
        page.post(
            people_url(organization), {"action": "make-manager", "aff": member.pk}
        )

        waiting.refresh_from_db()
        member.refresh_from_db()
        asking.refresh_from_db()
        assert waiting.type == Type.MEMBER
        assert member.type == Type.ADMIN
        assert asking.status == Status.APPROVED
        assert organization.affiliations.get(person=asking.person).type == Type.ADMIN

    def test_the_owner_hands_ownership_to_a_manager(self, client, organization, owner):
        admin = join(organization, Type.ADMIN)

        response = signed_in(client, owner).post(
            people_url(organization), {"action": "transfer", "aff": admin.pk}
        )

        admin.refresh_from_db()
        assert admin.type == Type.OWNER
        assert organization.affiliations.get(person=owner).type == Type.ADMIN
        assert [level for level, _ in messages_of(response)] == ["success"]

    def test_a_community_manager_cannot_hand_ownership_over(
        self, client, organization, owner, community_manager
    ):
        admin = join(organization, Type.ADMIN)
        page = signed_in(client, community_manager)

        shown = page.get(people_url(organization))
        response = page.post(
            people_url(organization), {"action": "transfer", "aff": admin.pk}
        )

        assert not any(
            button.get("value") == "transfer"
            for button in self.buttons(shown.content.decode())
        )
        admin.refresh_from_db()
        assert admin.type == Type.ADMIN
        assert [level for level, _ in messages_of(response)] == ["error"]

    def test_the_owner_is_offered_the_hand_over(self, client, organization, owner):
        join(organization, Type.ADMIN)

        shown = signed_in(client, owner).get(people_url(organization))

        assert any(
            button.get("value") == "transfer"
            for button in self.buttons(shown.content.decode())
        )

    @staticmethod
    def buttons(html):
        from bs4 import BeautifulSoup

        return BeautifulSoup(html, "html.parser").select("button[name=action]")


class TestOverviewLink:
    def test_a_manager_sees_the_manage_members_item_as_a_link_to_the_page(
        self, client, organization, owner
    ):
        response = signed_in(client, owner).get(organization.get_absolute_url())

        from bs4 import BeautifulSoup

        page = BeautifulSoup(response.content.decode(), "html.parser")
        assert page.select(f"a[href='{people_url(organization)}']")
