"""Tests for the views that manage an organization, through the test client."""

import json
from pathlib import Path
from unittest import mock

import pytest
from allauth.account.models import EmailAddress
from bs4 import BeautifulSoup
from django.contrib.auth.models import Group
from django.contrib.messages import get_messages
from django.test import RequestFactory
from django.urls import resolve, reverse
from django_cotton import render_component

from fairdm.contrib.contributors.models import (
    Affiliation,
    Organization,
    OrganizationRequest,
)
from fairdm.contrib.contributors.services.affiliating import Affiliating
from fairdm.contrib.contributors.services.managing import (
    Managing,
    ManagingRefused,
    Route,
)
from fairdm.contrib.contributors.services.registries import (
    RegistryUnavailable,
    Ror,
    SearchLimitReached,
)
from fairdm.contrib.onboarding import organization_views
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


class TestPeoplePageCards:
    def test_the_waiting_card_offers_an_answer_for_each_waiting_person_and_request(
        self, client, organization, owner
    ):
        waiting = join(organization, Type.PENDING)
        asking = OrganizationRequestFactory(organization=organization)

        page = soup_of(signed_in(client, owner).get(people_url(organization)))

        def posted(action, field):
            button = page.select_one(f"#waiting button[name=action][value={action}]")
            assert button, action
            return button.find_parent("form").select_one(f"input[name={field}]")

        assert posted("list-join", "aff")["value"] == str(waiting.pk)
        assert posted("decline-join", "aff")["value"] == str(waiting.pk)
        assert posted("approve-manage", "req")["value"] == str(asking.pk)
        assert posted("decline-manage", "req")["value"] == str(asking.pk)

    def test_with_nobody_waiting_there_is_no_waiting_card(
        self, client, organization, owner
    ):
        page = soup_of(signed_in(client, owner).get(people_url(organization)))

        assert not page.select("#waiting")

    def test_each_member_has_a_button_that_removes_them(
        self, client, organization, owner
    ):
        member = join(organization, Type.MEMBER)

        page = soup_of(signed_in(client, owner).get(people_url(organization)))

        button = page.select_one("#members button[name=action][value=remove]")
        assert button
        assert button.find_parent("form").select_one("input[name=aff]")["value"] == (
            str(member.pk)
        )


class TestOverviewLink:
    def test_a_manager_sees_the_manage_members_item_as_a_link_to_the_page(
        self, client, organization, owner
    ):
        response = signed_in(client, owner).get(organization.get_absolute_url())

        from bs4 import BeautifulSoup

        page = BeautifulSoup(response.content.decode(), "html.parser")
        assert page.select(f"a[href='{people_url(organization)}']")


GFZ = "04z8jg394"
RECORDED_ROR = (
    Path(__file__).parents[1] / "test_contributors" / "recorded" / "ror-record.json"
)
HTMX = {"HX-Request": "true"}
MANAGE_URL = "onboarding:organization-manage"


def pick_url():
    return reverse("onboarding:organization-pick")


def new_url():
    return reverse("onboarding:organization-new")


def take_control_url(organization):
    return reverse(
        "onboarding:organization-take-control", kwargs={"uuid": organization.uuid}
    )


def confirm(person, address, verified=True):
    return EmailAddress.objects.create(
        user=person, email=address, verified=verified, primary=False
    )


def soup_of(response):
    return BeautifulSoup(response.content, "html.parser")


@pytest.fixture
def person():
    return person_who_can_sign_in()


@pytest.fixture
def ror_says(monkeypatch):
    """Make ROR answer a request for a record with the recorded one, or fail."""
    asked = []

    def say(outcome="recorded"):
        def data(self, identifier):
            asked.append(identifier)
            if outcome == "unavailable":
                raise RegistryUnavailable("down")
            if self.identifier_in(identifier) is None or outcome is None:
                return None
            return json.loads(RECORDED_ROR.read_text())

        monkeypatch.setattr(Ror, "data", data)
        return asked

    say()
    return say


@pytest.fixture
def example(db):
    """An organization whose registry record lists the domain example.org."""
    return OrganizationFactory(synced_data={"domains": ["example.org"]})


class TestVisitors:
    """Every route of the organization pages sends a visitor to sign in."""

    @pytest.fixture
    def routes(self, example):
        return [
            reverse(MANAGE_URL),
            pick_url() + f"?ror={GFZ}",
            take_control_url(example),
            people_url(example),
            new_url(),
        ]

    def test_each_route_redirects_a_visitor_to_sign_in(self, client, routes):
        for address in routes:
            for method in (client.get, client.post):
                response = method(address, headers=HTMX)

                assert response.status_code == 302, address
                assert "/login/" in response["Location"], address

    def test_a_visitor_creates_nothing(self, client, routes, ror_says):
        before = (
            Organization.objects.count(),
            OrganizationRequest.objects.count(),
            Affiliation.objects.count(),
        )

        for address in routes:
            client.get(address, headers=HTMX)
            client.post(address, {"position": "Head"}, headers=HTMX)

        assert before == (
            Organization.objects.count(),
            OrganizationRequest.objects.count(),
            Affiliation.objects.count(),
        )


class TestManagePage:
    def test_it_lists_what_the_person_manages_with_what_waits(
        self, client, person, example
    ):
        join(example, Type.OWNER, person)
        AffiliationFactory(organization=example, type=Type.PENDING)
        OrganizationRequestFactory(organization=example)
        OrganizationRequestFactory(
            organization=example, goes_to=OrganizationRequest.GoesTo.COMMUNITY
        )
        join(OrganizationFactory(), Type.ADMIN, person)
        ended = OrganizationFactory()
        join(ended, Type.OWNER, person, end_date="2019")
        join(OrganizationFactory(), Type.MEMBER, person)

        response = signed_in(client, person).get(reverse(MANAGE_URL))

        managed = {row["organization"]: row for row in response.context["managed"]}
        assert len(managed) == 2
        assert managed[example]["waiting"] == 2
        assert managed[example]["affiliation"].type == Type.OWNER
        assert ended not in managed

    def test_it_lists_the_persons_requests_with_their_outcome(self, client, person):
        waiting = OrganizationRequestFactory(person=person)
        decided = OrganizationRequestFactory(
            person=person, status=Status.DECLINED, decision_note="Not yet"
        )
        OrganizationRequestFactory()

        response = signed_in(client, person).get(reverse(MANAGE_URL))

        assert set(response.context["requests"]) == {waiting, decided}

    def test_the_page_draws_each_organization_and_request_with_what_waits(
        self, client, person, example
    ):
        join(example, Type.OWNER, person)
        AffiliationFactory(organization=example, type=Type.PENDING)
        ended = OrganizationFactory()
        join(ended, Type.OWNER, person, end_date="2019")
        asked = OrganizationRequestFactory(person=person)

        page = soup_of(signed_in(client, person).get(reverse(MANAGE_URL)))

        links = [a["href"] for a in page.select("#managed a.ob-row__name")]
        assert links == [people_url(example)]
        assert page.select_one("#managed strong").get_text().strip().startswith("1")
        assert len(page.select("#requests .ob-row__name")) == 1
        assert page.select_one("#requests .ob-row__name").get_text().strip() == (
            asked.organization.name
        )
        assert page.select_one("#find input[name=aq]")

    def test_a_person_who_manages_nothing_and_asked_nothing_sees_neither_card(
        self, client, person
    ):
        page = soup_of(signed_in(client, person).get(reverse(MANAGE_URL)))

        assert not page.select("#managed")
        assert not page.select("#requests")
        assert page.select_one("#find input[name=aq]")

    def test_the_results_stage_answers_with_the_results_alone(
        self, client, person, ror_says
    ):
        OrganizationFactory(name="Alfred Wegener Institute")

        response = signed_in(client, person).get(
            reverse(MANAGE_URL), {"stage": "results", "aq": "wegener"}
        )

        soup = soup_of(response)
        assert soup.select("[data-contrib-portal-organizations] a.ob-result")
        assert not soup.select("html")


class TestPick:
    def test_a_request_without_the_htmx_header_is_refused_and_adds_nothing(
        self, client, person, ror_says
    ):
        response = signed_in(client, person).get(pick_url(), {"ror": GFZ})

        assert response.status_code == 400
        assert not Organization.objects.exists()

    def test_a_portal_organization_leads_to_its_take_control_page(
        self, client, person, example
    ):
        response = signed_in(client, person).get(
            pick_url(), {"org": example.uuid}, headers=HTMX
        )

        assert response.status_code == 200
        assert response["HX-Redirect"] == take_control_url(example)

    def test_an_unknown_portal_organization_is_a_404(self, client, person):
        response = signed_in(client, person).get(
            pick_url(), {"org": "missing"}, headers=HTMX
        )

        assert response.status_code == 404

    def test_a_registry_organization_is_added_once_and_led_to(
        self, client, person, ror_says
    ):
        signed_in(client, person)

        first = client.get(pick_url(), {"ror": GFZ}, headers=HTMX)
        second = client.get(pick_url(), {"ror": GFZ}, headers=HTMX)

        added = Organization.objects.get()
        assert first["HX-Redirect"] == take_control_url(added)
        assert second["HX-Redirect"] == first["HX-Redirect"]

    @pytest.mark.parametrize("given", ["not a ror id", "../etc", ""])
    def test_a_malformed_id_is_a_404_and_adds_nothing(
        self, client, person, ror_says, given
    ):
        response = signed_in(client, person).get(
            pick_url(), {"ror": given}, headers=HTMX
        )

        assert response.status_code == 404
        assert not Organization.objects.exists()

    def test_an_id_the_registry_does_not_hold_is_a_404(self, client, person, ror_says):
        ror_says(None)

        response = signed_in(client, person).get(pick_url(), {"ror": GFZ}, headers=HTMX)

        assert response.status_code == 404
        assert not Organization.objects.exists()

    def test_a_registry_that_does_not_answer_shows_the_picker_again(
        self, client, person, ror_says
    ):
        ror_says("unavailable")

        response = signed_in(client, person).get(pick_url(), {"ror": GFZ}, headers=HTMX)

        assert response.status_code == 200
        assert "HX-Redirect" not in response
        assert response.context["retry"] is True
        assert soup_of(response).select_one("[data-retry]")
        assert not Organization.objects.exists()

    def test_a_person_past_the_search_limit_is_shown_the_picker_again(
        self, client, person, ror_says, monkeypatch
    ):
        def refuse(user):
            raise SearchLimitReached("too many")

        monkeypatch.setattr(organization_views, "count_search", refuse)

        response = signed_in(client, person).get(pick_url(), {"ror": GFZ}, headers=HTMX)

        assert response.context["retry"] is True
        assert not Organization.objects.exists()


class TestTakeControl:
    def go(self, client, organization, **given):
        return client.post(take_control_url(organization), given)

    def test_the_route_is_read_for_the_person(self, client, person, example):
        confirm(person, "me@example.org")

        response = signed_in(client, person).get(take_control_url(example))

        assert response.status_code == 200
        assert response.context["route"].kind == "domain"
        assert response.context["route"].email == "me@example.org"

    @pytest.mark.parametrize("route", ["domain", "managers", "community"])
    def test_the_page_draws_a_posting_form_for_its_route(
        self, client, person, example, route
    ):
        if route == "domain":
            confirm(person, "me@example.org")
        elif route == "managers":
            join(example, Type.OWNER)

        page = soup_of(signed_in(client, person).get(take_control_url(example)))

        form = page.select_one("form[method=post]:has(input[name=position])")
        assert form
        assert form.select_one("input[name=csrfmiddlewaretoken]")
        assert bool(form.select("textarea[name=note]")) is (route != "domain")

    def test_a_pending_request_replaces_the_form(self, client, person, example):
        join(example, Type.OWNER)
        signed_in(client, person)
        self.go(client, example)

        page = soup_of(client.get(take_control_url(example)))

        assert not page.select("input[name=position]")

    def test_a_waiting_request_does_not_hide_the_form_for_the_domain_route(
        self, client, person, example
    ):
        signed_in(client, person)
        self.go(client, example)
        confirm(person, "me@example.org")

        page = soup_of(client.get(take_control_url(example)))

        assert page.select("input[name=position]")

    def test_a_person_with_a_waiting_request_takes_control_by_email(
        self, client, person, example
    ):
        signed_in(client, person)
        self.go(client, example)
        confirm(person, "me@example.org")

        response = self.go(client, example, position="Head")

        assert response["Location"] == people_url(example)
        assert example.affiliations.owners().filter(person=person).exists()
        request = OrganizationRequest.objects.get(person=person)
        assert (request.status, request.goes_to) == (Status.APPROVED, "domain")

    def test_the_outcome_is_worded_from_the_request_the_service_returns(
        self, client, person, example, monkeypatch
    ):
        confirm(person, "me@example.org")
        join(example, Type.OWNER)
        answered = OrganizationRequestFactory(
            organization=example, person=person, goes_to="managers"
        )
        monkeypatch.setattr(
            Managing,
            "route_for",
            lambda self, who: Route("domain", "me@example.org", []),
        )
        monkeypatch.setattr(
            Managing,
            "take_control",
            lambda self, who, **given: answered,
        )

        response = self.go(signed_in(client, person), example)

        assert response["Location"] == take_control_url(example)
        assert [level for level, text in messages_of(response)] == ["success"]
        assert "You now manage" not in messages_of(response)[0][1]

    def test_a_manager_is_not_offered_the_form(self, client, person, example):
        join(example, Type.ADMIN, person)

        page = soup_of(signed_in(client, person).get(take_control_url(example)))

        assert not page.select("input[name=position]")

    def test_an_email_at_the_domain_makes_the_person_owner_at_once(
        self, client, person, example
    ):
        confirm(person, "me@example.org")

        response = self.go(signed_in(client, person), example, position="Head")

        assert response.status_code == 302
        assert response["Location"] == people_url(example)
        assert example.affiliations.owners().filter(person=person).exists()
        decided = OrganizationRequest.objects.get(person=person)
        assert decided.status == Status.APPROVED
        assert decided.position == "Head"
        assert [level for level, text in messages_of(response)] == ["success"]

    def test_an_email_that_is_not_confirmed_does_not_decide(
        self, client, person, example
    ):
        confirm(person, "me@example.org", verified=False)

        response = self.go(signed_in(client, person), example)

        request = OrganizationRequest.objects.get(person=person)
        assert request.goes_to == "community"
        assert not example.affiliations.managers().exists()
        assert response["Location"] == take_control_url(example)

    def test_with_managers_the_request_waits_for_them_and_the_page_says_so(
        self, client, person, example
    ):
        join(example, Type.OWNER)
        confirm(person, "me@example.org")

        response = self.go(signed_in(client, person), example, note="I lead the lab")
        page = client.get(response["Location"])

        request = OrganizationRequest.objects.get(person=person)
        assert (request.status, request.goes_to) == (Status.PENDING, "managers")
        assert request.note == "I lead the lab"
        assert not example.affiliations.managers().filter(person=person).exists()
        assert page.context["pending"] == request

    def test_with_no_managers_and_no_email_it_waits_for_a_community_manager(
        self, client, person
    ):
        organization = OrganizationFactory()

        self.go(signed_in(client, person), organization)

        request = OrganizationRequest.objects.get(person=person)
        assert (request.status, request.goes_to) == (Status.PENDING, "community")

    def test_a_second_submit_sends_no_second_request(self, client, person, example):
        join(example, Type.OWNER)
        signed_in(client, person)

        self.go(client, example)
        response = self.go(client, example)

        assert OrganizationRequest.objects.filter(person=person).count() == 1
        assert messages_of(response)[-1][0] == "error"

    def test_a_manager_who_opens_it_is_led_to_the_people_page(
        self, client, person, example
    ):
        join(example, Type.ADMIN, person)

        response = signed_in(client, person).get(take_control_url(example))

        assert response.context["route"].kind == "manager"
        links = [a["href"] for a in soup_of(response).select("a[href]")]
        assert people_url(example) in links

    def test_a_manager_who_posts_changes_nothing(self, client, person, example):
        join(example, Type.ADMIN, person)

        response = self.go(signed_in(client, person), example)

        assert not OrganizationRequest.objects.exists()
        assert response["Location"] == people_url(example)

    def test_an_ended_manager_is_treated_as_not_managing(self, client, person, example):
        join(example, Type.OWNER, person, end_date="2019")

        response = signed_in(client, person).get(take_control_url(example))

        assert response.context["route"].kind != "manager"

    def test_a_part_with_no_registry_id_uses_its_parents_domains(
        self, client, person, example
    ):
        part = OrganizationFactory(parent=example)
        confirm(person, "me@example.org")

        response = signed_in(client, person).get(take_control_url(part))

        assert response.context["route"].kind == "domain"

    def test_an_unknown_organization_is_a_404(self, client, person):
        response = signed_in(client, person).get("/manage/organizations/missing/")

        assert response.status_code == 404


class TestGroupsWithin:
    def test_the_people_page_lists_each_group_with_a_link_to_its_page(
        self, client, example, owner_of_example
    ):
        part = OrganizationFactory(parent=example)

        response = signed_in(client, owner_of_example).get(people_url(example))

        links = [a["href"] for a in soup_of(response).select("a[href]")]
        assert take_control_url(part) in links

    def test_an_organization_with_no_groups_has_no_such_card(
        self, client, example, owner_of_example
    ):
        response = signed_in(client, owner_of_example).get(people_url(example))

        assert not soup_of(response).select("#groups")


@pytest.fixture
def owner_of_example(example):
    return join(example, Type.OWNER).person


class TestNewOrganizationPage:
    def fields(self, **given):
        return {"name": "Open Water Lab", "type": "other", **given}

    def test_it_is_routed_before_the_uuid_route(self):
        assert new_url() == "/manage/organizations/new/"
        match = resolve(new_url())
        assert match.url_name == "organization-new"
        assert match.func.view_class is organization_views.NewOrganizationView

    def test_it_opens_with_the_searched_name_filled_in(self, client, person):
        response = signed_in(client, person).get(new_url(), {"name": "Open Water Lab"})

        assert response.status_code == 200
        assert response.context["form"].initial["name"] == "Open Water Lab"
        assert soup_of(response).select_one("input[name=name]")["value"] == (
            "Open Water Lab"
        )

    def test_the_form_posts_with_its_token_and_can_be_cancelled(self, client, person):
        page = soup_of(signed_in(client, person).get(new_url()))

        form = page.select_one("form[method=post]:has(input[name=name])")
        assert form
        assert form.select_one("input[name=csrfmiddlewaretoken]")
        assert form.select_one(f"a[href='{reverse(MANAGE_URL)}']")

    def test_the_parent_picker_answers_with_rows_that_choose_a_parent(
        self, client, person, ror_says
    ):
        held = OrganizationFactory(name="Alfred Wegener Institute")

        response = signed_in(client, person).get(
            new_url(), {"stage": "results", "aq": "wegener"}
        )

        rows = soup_of(response).select("[data-contrib-portal-organizations] button")
        assert [row["hx-get"] for row in rows] == [
            f"{new_url()}?stage=parent&parent=org%3A{held.uuid}"
        ]

    def test_a_portal_row_answers_with_the_chosen_parent_and_a_way_to_choose_again(
        self, client, person
    ):
        held = OrganizationFactory(name="Alfred Wegener Institute")

        response = signed_in(client, person).get(
            new_url(), {"stage": "parent", "parent": f"org:{held.uuid}"}
        )

        page = soup_of(response)
        assert page.select_one("input[type=hidden][name=parent]")["value"] == (
            f"org:{held.uuid}"
        )
        assert page.select_one("[data-parent-change]")
        assert not page.select("html")

    def test_a_registry_row_answers_with_the_chosen_parent(
        self, client, person, ror_says
    ):
        response = signed_in(client, person).get(
            new_url(), {"stage": "parent", "parent": f"ror:{GFZ}"}
        )

        page = soup_of(response)
        assert page.select_one("input[type=hidden][name=parent]")["value"] == (
            f"ror:{GFZ}"
        )
        assert page.select_one("[data-parent-change]")

    @pytest.mark.parametrize("outcome", [None, "unavailable"])
    def test_a_parent_the_registry_cannot_give_shows_the_picker_again(
        self, client, person, ror_says, outcome
    ):
        ror_says(outcome)

        response = signed_in(client, person).get(
            new_url(), {"stage": "parent", "parent": f"ror:{GFZ}"}
        )

        page = soup_of(response)
        assert not page.select("input[name=parent]")
        assert page.select_one("[data-retry]")

    def test_posting_adds_the_organization_with_the_person_as_owner(
        self, client, person
    ):
        response = signed_in(client, person).post(
            new_url(), self.fields(website="example.org", city="Bonn")
        )

        organization = Organization.objects.get(name="Open Water Lab")
        assert organization.links == ["https://example.org"]
        assert organization.affiliations.owners().filter(person=person).exists()
        assert response.status_code == 302
        assert response["Location"] == people_url(organization)
        assert [level for level, text in messages_of(response)] == ["success"]

    def test_a_registry_parent_is_added_with_the_organization(
        self, client, person, ror_says
    ):
        response = signed_in(client, person).post(
            new_url(), self.fields(parent=f"ror:{GFZ}")
        )

        organization = Organization.objects.get(name="Open Water Lab")
        assert response.status_code == 302
        assert organization.parent.identifiers.filter(value__contains=GFZ).exists()

    def test_a_failure_after_the_registry_parent_is_added_leaves_nothing(
        self, client, person, ror_says, monkeypatch
    ):
        monkeypatch.setattr(
            Affiliating, "create_organization", mock.Mock(side_effect=ValueError)
        )
        client.raise_request_exception = False

        response = signed_in(client, person).post(
            new_url(), self.fields(parent=f"ror:{GFZ}")
        )

        assert response.status_code == 500
        assert not Organization.objects.exists()

    def test_a_name_the_portal_holds_is_not_added_a_second_time(self, client, person):
        OrganizationFactory(name="Open Water Lab")

        response = signed_in(client, person).post(new_url(), self.fields())

        assert response.status_code == 200
        assert "name" in response.context["form"].errors
        assert Organization.objects.filter(name="Open Water Lab").count() == 1

    def test_an_invalid_post_draws_the_form_again_and_adds_nothing(
        self, client, person
    ):
        response = signed_in(client, person).post(new_url(), self.fields(name=""))

        assert response.status_code == 200
        assert "name" in response.context["form"].errors
        assert not Organization.objects.exists()

    def test_a_chosen_parent_stays_chosen_when_the_form_is_drawn_again(
        self, client, person
    ):
        held = OrganizationFactory(name="Alfred Wegener Institute")

        response = signed_in(client, person).post(
            new_url(), self.fields(name="", parent=f"org:{held.uuid}")
        )

        field = soup_of(response).select_one("input[type=hidden][name=parent]")
        assert field["value"] == f"org:{held.uuid}"

    def test_the_pickers_new_row_leads_to_this_page_with_the_name(
        self, client, person, ror_says
    ):
        response = signed_in(client, person).get(
            reverse(MANAGE_URL), {"stage": "results", "aq": "Open Water Lab"}
        )

        rows = soup_of(response).select("[data-contrib-new-row]")
        assert [row["href"] for row in rows] == [f"{new_url()}?name=Open+Water+Lab"]


class TestPickersBeforeTyping:
    def test_the_manage_pickers_results_are_empty_until_a_name_is_typed(
        self, client, person, ror_says
    ):
        OrganizationFactory(name="Alfred Wegener Institute")

        page = soup_of(signed_in(client, person).get(reverse(MANAGE_URL)))

        assert page.select_one("#contrib-affiliation-results")
        assert not page.select(
            "#contrib-affiliation-results li, #contrib-affiliation-results button"
        )
        assert not page.select("[data-contrib-portal-organizations]")

    def test_the_new_pages_parent_picker_is_empty_until_a_name_is_typed(
        self, client, person, ror_says
    ):
        OrganizationFactory(name="Alfred Wegener Institute")

        page = soup_of(signed_in(client, person).get(new_url()))

        assert not page.select("[data-contrib-portal-organizations]")

    def test_a_typed_name_lists_the_portal_rows_and_the_link_to_add_it(
        self, client, person, ror_says
    ):
        OrganizationFactory(name="Alfred Wegener Institute")

        response = signed_in(client, person).get(
            reverse(MANAGE_URL), {"stage": "results", "aq": "wegener"}
        )

        page = soup_of(response)
        assert len(page.select("[data-contrib-portal-organizations] a.ob-result")) == 1
        assert page.select_one("[data-contrib-new-row]")


class TestPeoplePageRows:
    def test_a_group_row_shows_no_python_object(
        self, client, example, owner_of_example
    ):
        OrganizationFactory(parent=example)

        response = signed_in(client, owner_of_example).get(people_url(example))

        assert " object at 0x" not in response.content.decode()

    def test_a_request_without_an_email_has_no_email_part(
        self, client, example, owner_of_example
    ):
        OrganizationRequestFactory(
            organization=example, position="Postdoc", evidence_detail=""
        )

        page = soup_of(signed_in(client, owner_of_example).get(people_url(example)))

        facts = page.select("#waiting .ob-row__meta span")
        assert [
            fact.get_text().strip() for fact in facts if "Email" in fact.get_text()
        ] == []
        assert len(facts) == 2

    def test_a_request_with_an_email_has_it_on_its_line(
        self, client, example, owner_of_example
    ):
        OrganizationRequestFactory(
            organization=example, position="Postdoc", evidence_detail="a@example.org"
        )

        page = soup_of(signed_in(client, owner_of_example).get(people_url(example)))

        assert len(page.select("#waiting .ob-row__meta span")) == 3


class TestAffiliationSearchComponent:
    def render(self, **attributes):
        request = RequestFactory().get("/")
        html = render_component(
            request, "onboarding.affiliation-search", here="/x/?x=1", **attributes
        )
        return BeautifulSoup(html, "html.parser")

    def test_without_parameters_it_keeps_its_own_label_and_placeholder(self):
        search = self.render().select_one("input[name=aq]")

        assert search["placeholder"] == "Search organizations"
        assert search["aria-label"] == "Search organizations"

    def test_the_label_and_placeholder_can_be_given(self):
        page = self.render(label="Organisation", placeholder="Institute")

        search = page.select_one("input[name=aq]")
        label = page.select_one(f"label[for={search['id']}]")
        assert search["placeholder"] == "Institute"
        assert label.get_text().strip() == "Organisation"
