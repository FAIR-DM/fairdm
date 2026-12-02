"""Tests for the page where a community manager reviews what is waiting."""

import pytest
from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount
from bs4 import BeautifulSoup
from django.contrib import messages
from django.contrib.auth.models import AnonymousUser, Group
from django.core import mail
from django.test import RequestFactory
from django.urls import reverse
from mvp.menus import AppMenu

from fairdm.contrib.contributors.models import (
    Affiliation,
    Contribution,
    OrganizationRequest,
    Person,
    WithheldProfile,
)
from fairdm.contrib.onboarding.models import Invitation, ProfileClaim
from fairdm.contrib.onboarding.review_views import ReviewRequestsView
from fairdm.factories import (
    AffiliationFactory,
    ContributorIdentifierFactory,
    DatasetFactory,
    InvitationFactory,
    OrganizationFactory,
    OrganizationRequestFactory,
    PersonFactory,
    ProfileClaimFactory,
)
from fairdm.portal_roles import PortalRoles
from fairdm.utils.choices import Visibility

pytestmark = pytest.mark.django_db

URL = "/review/requests/"


def refusal_levels(response):
    """Return the level of every message the page shows after a post."""
    return [message.level for message in response.context["messages"]]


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

    def test_an_inactive_holder_holds_no_role_and_is_sent_to_sign_in(
        self, client, holder
    ):
        holder.is_active = False
        holder.save()
        assert PortalRoles.is_held_by(holder, PortalRoles.COMMUNITY_MANAGER) is False
        client.force_login(holder)

        response = client.get(URL)

        assert response.status_code == 302
        assert reverse("account_login") in response.url

    def test_a_post_by_a_person_without_the_role_changes_nothing(
        self, client, profile_claim
    ):
        client.force_login(person_in(PortalRoles.DATA_CURATOR))

        response = client.post(URL, {"action": "approve-claim", "pk": profile_claim.pk})

        assert response.status_code == 403
        profile_claim.refresh_from_db()
        assert profile_claim.status == ProfileClaim.Status.PENDING
        assert ProfileClaim.objects.waiting().count() == 1


class TestPageStack:
    def test_the_stack_of_parts_carries_the_page_width_class(self, client, holder):
        client.force_login(holder)

        page = BeautifulSoup(client.get(URL).content, "html.parser")

        stack = page.find(id="claims").parent
        assert "ob-stack--page" in stack["class"]
        assert [part["id"] for part in stack.find_all(id=True, recursive=False)] == [
            "claims",
            "requests",
            "answers",
        ]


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


@pytest.fixture
def waiting_claim(db):
    """A claim by name alone, on a profile credited at one organization."""
    profile = Person.objects.create_unclaimed(first_name="Lena", last_name="Hoffmann")
    claimant = PersonFactory(is_claimed=True, email="claimant@example.com")
    return ProfileClaimFactory(claimant=claimant, profile=profile)


def claims_part(response):
    """Return the claims card of a rendered page."""
    return BeautifulSoup(response.content, "html.parser").find(id="claims")


class TestClaimsPart:
    def test_a_waiting_claim_shows_both_sides_with_what_each_has(
        self, client, holder, waiting_claim
    ):
        profile, claimant = waiting_claim.profile, waiting_claim.claimant
        ContributorIdentifierFactory(related=profile, value="0000-0001-5109-3700")
        SocialAccount.objects.create(
            user=profile, provider="orcid", uid="0000-0001-5109-3700"
        )
        AffiliationFactory(
            person=profile, organization=OrganizationFactory(name="Gamma Institute")
        )
        public = DatasetFactory(visibility=Visibility.PUBLIC, published=True)
        Contribution.add_to(profile, public)
        client.force_login(holder)

        response = client.get(URL)

        (entry,) = response.context["claims"]
        assert entry["claim"] == waiting_claim
        assert entry["sides"]["profile"]["orcid"] == "0000-0001-5109-3700"
        text = claims_part(response).get_text(" ")
        for shown in (
            claimant.name,
            waiting_claim.profile_name,
            "0000-0001-5109-3700",
            "Gamma Institute",
            public.name,
        ):
            assert shown in text

    def test_a_credit_on_a_record_that_is_not_public_is_not_named(
        self, client, holder, waiting_claim
    ):
        private = DatasetFactory(visibility=Visibility.PRIVATE, name="Secret survey")
        Contribution.add_to(waiting_claim.profile, private)
        client.force_login(holder)

        response = client.get(URL)

        assert private.name not in response.content.decode()
        (entry,) = response.context["claims"]
        assert entry["sides"]["credits"]["hidden"] == 1
        listed = claims_part(response).select("ul.ob-credit-list li")
        assert len(listed) == 1
        assert "ob-muted" in listed[0]["class"]

    def test_an_email_at_an_organization_the_profile_is_credited_at_is_evidence(
        self, client, holder, waiting_claim
    ):
        organization = OrganizationFactory(
            name="Alpha Institute", synced_data={"domains": ["alpha.org"]}
        )
        Contribution.add_to(
            waiting_claim.profile, DatasetFactory(), affiliation=organization
        )
        EmailAddress.objects.create(
            user=waiting_claim.claimant,
            email="me@alpha.org",
            verified=True,
            primary=False,
        )
        client.force_login(holder)

        response = client.get(URL)

        (alert,) = claims_part(response).select('[role="status"]')
        assert "me@alpha.org" in alert.get_text()
        assert "Alpha Institute" in alert.get_text()

    def test_a_claim_with_no_matching_email_has_no_evidence_alert(
        self, client, holder, waiting_claim
    ):
        organization = OrganizationFactory(
            name="Alpha Institute", synced_data={"domains": ["alpha.org"]}
        )
        Contribution.add_to(
            waiting_claim.profile, DatasetFactory(), affiliation=organization
        )
        EmailAddress.objects.create(
            user=waiting_claim.claimant,
            email="me@elsewhere.org",
            verified=True,
            primary=False,
        )
        client.force_login(holder)

        response = client.get(URL)

        assert claims_part(response).select('[role="status"]') == []

    def test_an_empty_value_shows_a_dash_and_never_none(
        self, client, holder, waiting_claim
    ):
        client.force_login(holder)

        part = claims_part(client.get(URL))

        profile_side = part.select(".ob-grid-2 > div")[1]
        assert [dd.get_text(strip=True) for dd in profile_side.select("dd")] == [
            "\u2014"
        ] * 3
        assert profile_side.select("ul.ob-credit-list") == []
        assert profile_side.select("p.ob-muted")[-1].get_text(strip=True) == "\u2014"
        assert "None" not in part.get_text(" ")


class TestDecideClaim:
    def test_approving_joins_the_profile_and_emails_the_claimant(
        self, client, holder, waiting_claim, django_capture_on_commit_callbacks
    ):
        profile, claimant = waiting_claim.profile, waiting_claim.claimant
        Contribution.add_to(profile, DatasetFactory())
        client.force_login(holder)

        with django_capture_on_commit_callbacks(execute=True):
            response = client.post(
                URL, {"action": "approve-claim", "pk": waiting_claim.pk}
            )

        assert response.status_code == 302
        waiting_claim.refresh_from_db()
        assert waiting_claim.status == ProfileClaim.Status.APPROVED
        assert not Person.objects.filter(pk=profile.pk).exists()
        assert claimant.contributions.count() == 1
        assert [message.to for message in mail.outbox] == [[claimant.email]]

    def test_declining_with_a_reason_emails_the_reason(
        self, client, holder, waiting_claim, django_capture_on_commit_callbacks
    ):
        client.force_login(holder)

        with django_capture_on_commit_callbacks(execute=True):
            client.post(
                URL,
                {
                    "action": "decline-claim",
                    "pk": waiting_claim.pk,
                    "reason": "The names only look alike.",
                },
            )

        waiting_claim.refresh_from_db()
        assert waiting_claim.status == ProfileClaim.Status.DECLINED
        assert Person.objects.filter(pk=waiting_claim.profile.pk).exists()
        assert "The names only look alike." in mail.outbox[0].body

    def test_a_claim_that_was_decided_is_refused_and_changes_nothing(
        self, client, holder, waiting_claim
    ):
        waiting_claim.status = ProfileClaim.Status.DECLINED
        waiting_claim.save()
        client.force_login(holder)

        response = client.post(
            URL, {"action": "approve-claim", "pk": waiting_claim.pk}, follow=True
        )

        waiting_claim.refresh_from_db()
        assert waiting_claim.status == ProfileClaim.Status.DECLINED
        assert Person.objects.filter(pk=waiting_claim.profile.pk).exists()
        assert refusal_levels(response) == [messages.ERROR]
        assert mail.outbox == []


def requests_part(response):
    """Return the requests card of a rendered page."""
    return BeautifulSoup(response.content, "html.parser").find(id="requests")


@pytest.fixture
def asked(db):
    """A request to manage an organization nobody manages, for the community."""
    return OrganizationRequestFactory(
        goes_to=OrganizationRequest.GoesTo.COMMUNITY,
        position="Head of data",
        note="I run the data office.",
    )


class TestRequestsPart:
    def test_a_request_for_the_community_shows_who_where_and_what_they_say(
        self, client, holder, asked
    ):
        client.force_login(holder)

        part = requests_part(client.get(URL))

        text = part.get_text(" ")
        assert asked.person.name in text
        assert asked.organization.name in text
        assert asked.position in text
        assert asked.note in text
        (posted,) = part.select('input[name="pk"]')
        assert posted["value"] == str(asked.pk)

    def test_a_request_with_no_email_at_its_domains_says_so(
        self, client, holder, asked
    ):
        asked.evidence = OrganizationRequest.Evidence.WORD
        asked.evidence_detail = ""
        asked.save()
        client.force_login(holder)

        part = requests_part(client.get(URL))

        (evidence,) = part.select("[data-evidence]")
        assert evidence["data-evidence"] == "none"
        assert "None" not in part.get_text(" ")

    def test_an_empty_value_shows_a_dash_and_never_none(self, client, holder, asked):
        asked.position = ""
        asked.note = ""
        asked.save()
        client.force_login(holder)

        part = requests_part(client.get(URL))

        facts = [
            span.get_text(strip=True) for span in part.select(".ob-row__meta span")
        ]
        assert facts[0] == "\u2014"
        assert [n.get_text(strip=True) for n in part.select("span.ob-muted")] == [
            "\u2014"
        ]
        assert "None" not in part.get_text(" ")

    def test_a_request_that_goes_to_the_managers_is_not_listed(self, client, holder):
        OrganizationRequestFactory(goes_to=OrganizationRequest.GoesTo.MANAGERS)
        client.force_login(holder)

        part = requests_part(client.get(URL))

        assert part.select('input[name="pk"]') == []


class TestDecideRequest:
    def test_approving_makes_the_person_a_manager_and_returns_to_the_page(
        self, client, holder, asked
    ):
        client.force_login(holder)

        response = client.post(URL, {"action": "approve-request", "pk": asked.pk})

        assert (response.status_code, response.url) == (302, URL)
        asked.refresh_from_db()
        assert asked.status == OrganizationRequest.Status.APPROVED
        assert asked.organization.affiliations.filter(
            person=asked.person, type__gte=Affiliation.MembershipType.ADMIN
        ).exists()

    def test_declining_grants_nothing_and_returns_to_the_page(
        self, client, holder, asked
    ):
        client.force_login(holder)

        response = client.post(URL, {"action": "decline-request", "pk": asked.pk})

        assert (response.status_code, response.url) == (302, URL)
        asked.refresh_from_db()
        assert asked.status == OrganizationRequest.Status.DECLINED
        assert not asked.organization.affiliations.filter(person=asked.person).exists()

    def test_a_decided_request_leaves_the_list(self, client, holder, asked):
        client.force_login(holder)

        client.post(URL, {"action": "approve-request", "pk": asked.pk})

        assert client.get(URL).context["requests"].count() == 0

    def test_a_request_that_was_decided_is_refused_and_changes_nothing(
        self, client, holder, asked
    ):
        asked.status = OrganizationRequest.Status.DECLINED
        asked.save()
        client.force_login(holder)

        response = client.post(
            URL, {"action": "approve-request", "pk": asked.pk}, follow=True
        )

        asked.refresh_from_db()
        assert asked.status == OrganizationRequest.Status.DECLINED
        assert not asked.organization.affiliations.filter(person=asked.person).exists()
        assert refusal_levels(response) == [messages.ERROR]

    @pytest.mark.parametrize("action", ["approve-request", "decline-request"])
    def test_a_request_for_the_managers_is_refused_and_changes_nothing(
        self, client, holder, action
    ):
        request = OrganizationRequestFactory(
            goes_to=OrganizationRequest.GoesTo.MANAGERS
        )
        client.force_login(holder)

        client.post(URL, {"action": action, "pk": request.pk})

        request.refresh_from_db()
        assert request.status == OrganizationRequest.Status.PENDING

    @pytest.mark.parametrize("action", ["approve-request", "decline-request"])
    def test_a_pk_that_is_no_number_or_no_request_is_a_404(
        self, client, holder, action
    ):
        client.force_login(holder)

        assert client.post(URL, {"action": action, "pk": "x"}).status_code == 404
        assert client.post(URL, {"action": action, "pk": "999999"}).status_code == 404


def answers_part(response):
    """Return the answers card of a rendered page."""
    return BeautifulSoup(response.content, "html.parser").find(id="answers")


def actions_of(response, invitation):
    """Return the action names offered for one answer on the page."""
    form = answers_part(response).find(
        "input", {"name": "pk", "value": str(invitation.pk)}
    )
    return [button["value"] for button in form.parent.select("button[name=action]")]


@pytest.fixture
def objected(db):
    """An answer asking not to be listed, from a profile nobody can sign in to."""
    profile = Person.objects.create_unclaimed(first_name="Lena", last_name="Hoffmann")
    return InvitationFactory(
        profile=profile,
        answer=Invitation.Answer.OBJECTED,
        objection=Invitation.Objection.NO_NAME,
        note="Please leave my name out.",
    )


@pytest.fixture
def said_not_me(db):
    """An answer saying the credited profile is not the person."""
    return InvitationFactory(answer=Invitation.Answer.NOT_ME)


class TestAnswersPart:
    def test_a_waiting_answer_shows_who_what_and_why(self, client, holder, objected):
        client.force_login(holder)

        part = answers_part(client.get(URL))

        text = part.get_text(" ")
        assert objected.profile.name in text
        assert objected.get_answer_display().lower() in text.lower()
        assert objected.note in text
        (posted,) = part.select('input[name="pk"]')
        assert posted["value"] == str(objected.pk)

    def test_an_empty_value_shows_a_dash_and_never_none(self, client, holder):
        InvitationFactory(answer=Invitation.Answer.NOT_ME, invited_by=None)
        client.force_login(holder)

        part = answers_part(client.get(URL))

        facts = [
            span.get_text(strip=True) for span in part.select(".ob-row__meta span")
        ]
        assert "\u2014" in facts[0]
        assert facts[1:] == ["\u2014", "\u2014"]
        assert [n.get_text(strip=True) for n in part.select("span.ob-muted")] == [
            "\u2014"
        ]
        assert "None" not in part.get_text(" ")

    def test_each_answer_kind_is_offered_only_the_actions_it_allows(
        self, client, holder, objected, said_not_me
    ):
        client.force_login(holder)

        response = client.get(URL)

        assert actions_of(response, objected) == ["withhold-name", "keep-profile"]
        assert actions_of(response, said_not_me) == ["deal-with"]

    def test_an_answer_that_is_reviewed_is_not_listed(self, client, holder, objected):
        objected.reviewed = True
        objected.save()
        client.force_login(holder)

        response = client.get(URL)

        assert answers_part(response).select('input[name="pk"]') == []
        assert len(response.context["answers"]) == 0


class TestDecideAnswer:
    def test_withholding_the_name_withholds_it_and_leaves_the_list(
        self, client, holder, objected
    ):
        client.force_login(holder)

        response = client.post(URL, {"action": "withhold-name", "pk": objected.pk})

        assert (response.status_code, response.url) == (302, URL)
        objected.refresh_from_db()
        assert (objected.reviewed, objected.reviewed_by) == (True, holder)
        assert WithheldProfile.objects.filter(person=objected.profile).exists()
        assert len(client.get(URL).context["answers"]) == 0

    def test_keeping_the_profile_records_the_review_and_changes_nothing_else(
        self, client, holder, objected
    ):
        name = objected.profile.name
        client.force_login(holder)

        response = client.post(URL, {"action": "keep-profile", "pk": objected.pk})

        assert (response.status_code, response.url) == (302, URL)
        objected.refresh_from_db()
        assert (objected.reviewed, objected.reviewed_by) == (True, holder)
        assert Person.objects.get(pk=objected.profile.pk).name == name
        assert not WithheldProfile.objects.exists()

    def test_dealing_with_a_not_me_records_the_review_and_leaves_the_list(
        self, client, holder, said_not_me
    ):
        client.force_login(holder)

        response = client.post(URL, {"action": "deal-with", "pk": said_not_me.pk})

        assert (response.status_code, response.url) == (302, URL)
        said_not_me.refresh_from_db()
        assert (said_not_me.reviewed, said_not_me.reviewed_by) == (True, holder)
        assert len(client.get(URL).context["answers"]) == 0

    @pytest.mark.parametrize("action", ["withhold-name", "keep-profile"])
    def test_a_second_action_shows_already_decided_and_changes_nothing(
        self, client, holder, objected, action
    ):
        client.force_login(holder)
        client.post(URL, {"action": "keep-profile", "pk": objected.pk}, follow=True)

        response = client.post(URL, {"action": action, "pk": objected.pk}, follow=True)

        assert refusal_levels(response) == [messages.ERROR]
        assert not WithheldProfile.objects.exists()

    def test_a_refusal_is_shown_and_changes_nothing(self, client, holder, said_not_me):
        client.force_login(holder)

        response = client.post(
            URL, {"action": "withhold-name", "pk": said_not_me.pk}, follow=True
        )

        said_not_me.refresh_from_db()
        assert said_not_me.reviewed is False
        assert refusal_levels(response) == [messages.ERROR]

    def test_a_pk_that_is_no_answer_is_a_404(self, client, holder):
        client.force_login(holder)

        response = client.post(URL, {"action": "keep-profile", "pk": 99999})

        assert response.status_code == 404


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
