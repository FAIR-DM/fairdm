"""The reference pages for the people services quote what the code does.

Crediting, Managing, Affiliating, Identifying, profile claiming, the onboarding steps,
review requests, legal documents, transforms and the ORCID and ROR lookups.
"""

import uuid

import pytest
from allauth.account.models import EmailAddress
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.urls import reverse
from loans.credits import ARCHIVIST
from mvp_compliance.exceptions import PublishError
from mvp_compliance.models import Document
from sediments.factories import SedimentSampleFactory

from fairdm.contrib.contributors import signals
from fairdm.contrib.contributors.access import RecordAccess
from fairdm.contrib.contributors.adapters import (
    credited_profile,
    profile_to_take_over,
)
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.exceptions import ClaimingError
from fairdm.contrib.contributors.models import (
    Affiliation,
    ClaimingAuditLog,
    ClaimMethod,
    Contribution,
    OrganizationRequest,
    Person,
)
from fairdm.contrib.contributors.plugins.shared import level_choices
from fairdm.contrib.contributors.plugins.tab import ContributionList
from fairdm.contrib.contributors.plugins.tab_credits import UNDO_SECONDS
from fairdm.contrib.contributors.plugins.tab_people import split_name
from fairdm.contrib.contributors.services import registries
from fairdm.contrib.contributors.services.affiliating import (
    Affiliating,
    AffiliationRefused,
)
from fairdm.contrib.contributors.services.claiming import (
    claim_via_email,
    claim_via_orcid,
    claim_via_token,
    join_profile,
)
from fairdm.contrib.contributors.services.crediting import UNCHANGED, Crediting
from fairdm.contrib.contributors.services.identifying import Identifying
from fairdm.contrib.contributors.services.managing import (
    Managing,
    ManagingRefused,
    Route,
    Waiting,
)
from fairdm.contrib.contributors.services.matching import (
    EXACT,
    LOOSE,
    Candidate,
    find_duplicate_candidates,
    name_match,
)
from fairdm.contrib.contributors.services.merge import (
    ACCOUNT_MERGE_REFUSAL,
    REQUEST_MERGE_REFUSAL,
    ROLE_MERGE_REFUSAL,
    may_merge_away,
    merge_persons,
)
from fairdm.contrib.contributors.services.withholding import (
    WITHHELD_NAME,
    Withholding,
    WithholdingRefused,
)
from fairdm.contrib.contributors.utils.audit import log_claiming_event
from fairdm.contrib.contributors.utils.tokens import (
    generate_claim_token,
    validate_claim_token,
)
from fairdm.contrib.contributors.utils.transforms import (
    BaseTransform,
    CSLJSONTransform,
    DataCiteTransform,
    ORCIDTransform,
    RORTransform,
    SchemaOrgTransform,
    contributor_to_csljson,
)
from fairdm.contrib.onboarding import invitations
from fairdm.contrib.onboarding.forms import (
    IdentifierForm,
    InvitationForm,
    NameForm,
    identifier_formset,
    join_names,
    link_formset_class,
)
from fairdm.contrib.onboarding.joining import ask
from fairdm.contrib.onboarding.middleware import OnboardingMiddleware
from fairdm.contrib.onboarding.models import Invitation, Onboarding, ProfileClaim
from fairdm.contrib.onboarding.organization_forms import (
    NewOrganizationForm,
    TakeControlForm,
)
from fairdm.contrib.onboarding.organization_views import OrganizationPeopleView
from fairdm.contrib.onboarding.picker import (
    MANAGE_PICKER,
    ROR_ADDRESS,
    ROR_MIN_CHARACTERS,
    affiliation_results,
    registry_id_of,
)
from fairdm.contrib.onboarding.review_views import ReviewRequestsView
from fairdm.contrib.onboarding.reviewing import (
    OWN_CLAIM_REFUSAL,
    Reviewing,
    ReviewRefused,
)
from fairdm.contrib.onboarding.steps import STEPS, Step
from fairdm.core.vocabularies import (
    CONTRIBUTOR_ROLES,
    ISNI,
    ORCID,
    PERSON_IDENTIFIER_TYPES,
    RESEARCHER_ID,
)
from fairdm.factories import (
    ContributorIdentifierFactory,
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.portal_roles import PortalRoles
from fairdm.utils.choices import Visibility

pytestmark = pytest.mark.django_db

STORAGE = f"{CONTRIBUTOR_ROLES}/storage"
Type = Affiliation.MembershipType
LOCMEM = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}


@pytest.fixture
def sample():
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


def account(**given):
    """A person who can sign in."""
    return PersonFactory(is_claimed=True, password="x", **given)


def community_manager():
    person = account()
    person.groups.add(Group.objects.get(name=PortalRoles.COMMUNITY_MANAGER.name))
    return person


def refusal(error):
    return [(e.code, e.messages[0]) for e in error.value.error_list]


def own(organization, person):
    return Affiliation.objects.create(
        person=person, organization=organization, type=Type.OWNER
    )


# Crediting -------------------------------------------------------------------


def test_every_crediting_error_code_and_message(sample):
    crediting = Crediting(sample)
    ada, grace = account(name="Ada Byron"), PersonFactory()
    crediting.add(grace)
    survey = OrganizationFactory(name="Geological Survey")
    in_survey = crediting.add(PersonFactory(), organization=survey)
    org_credit = Contribution.objects.get(contributor=survey, object_id=sample.pk)

    with pytest.raises(ValidationError) as duplicate:
        crediting.add(grace)
    with pytest.raises(ValidationError) as superuser:
        crediting.add(PersonFactory(is_superuser=True, name="Root"))
    with pytest.raises(ValidationError) as role:
        crediting.credit(ada, roles=["https://example.org/not-a-role"])
    with pytest.raises(ValidationError) as direction:
        crediting.move(in_survey, "sideways")
    with pytest.raises(ValidationError) as not_listed:
        crediting.move(
            Contribution.objects.create(
                contributor=ada,
                content_type=in_survey.content_type,
                object_id=DatasetFactory().pk,
                level=ContributionLevel.VIEW,
            ),
            "up",
        )
    with pytest.raises(ValidationError) as credited_from:
        crediting.remove(org_credit)

    assert refusal(duplicate) == [
        ("duplicate", f"{grace} is already a contributor on this record.")
    ]
    assert refusal(superuser) == [
        ("superuser", "Root is a superuser, and a superuser cannot be a contributor.")
    ]
    assert refusal(role) == [
        ("role_not_offered", "Choose from the roles offered for this kind of record.")
    ]
    assert refusal(direction) == [("direction", "Choose to move earlier or later.")]
    assert refusal(not_listed) == [
        ("not_listed", "This contributor is not listed on this record.")
    ]
    [(code, message)] = refusal(credited_from)
    assert code == "credited_from"
    assert message.endswith(
        "cannot be removed while "
        + str(in_survey.contributor)
        + " are credited from it."
    )
    assert [p.pk for p in credited_from.value.error_list[0].params["people"]] == [
        in_survey.contributor.pk
    ]


def test_the_visitor_account_and_the_last_manager_messages(sample):
    from guardian.conf import settings as guardian_settings

    placeholder = guardian_settings.ANONYMOUS_USER_NAME
    crediting = Crediting(sample)
    if placeholder:
        visitor = Person.objects.filter(**{Person.USERNAME_FIELD: placeholder}).first()
        if visitor is not None:
            with pytest.raises(ValidationError) as anonymous:
                crediting.add(visitor)
            assert refusal(anonymous) == [
                (
                    "anonymous",
                    "The account that stands for visitors cannot be a contributor.",
                )
            ]
    manager = account(name="Ada Byron")
    contribution = crediting.add(manager)
    crediting.update(contribution, roles=[], level=ContributionLevel.MANAGE)

    with pytest.raises(ValidationError) as removed:
        crediting.remove(contribution)
    with pytest.raises(ValidationError) as lowered:
        crediting.update(contribution, roles=[], level=ContributionLevel.EDIT)

    message = (
        "Ada Byron is the only person who can manage this sample. "
        "Give someone else “Can manage” first."
    )
    assert refusal(removed) == [("last_manager", message)]
    assert refusal(lowered) == [("last_manager", message)]
    assert crediting.would_leave_no_manager(contribution)
    assert (
        crediting.would_leave_no_manager(contribution, ContributionLevel.MANAGE)
        is False
    )
    assert crediting.last_manager_refusal(contribution).code == "last_manager"


def test_a_level_below_what_a_record_above_gives_is_refused(sample):
    person = account(name="Ada Byron")
    Crediting(sample.dataset.project).add(person)
    contribution = Crediting(sample.dataset.project).add  # keep the project credit
    project_credit = Contribution.objects.get(
        contributor=person, object_id=sample.dataset.project.pk
    )
    Crediting(sample.dataset.project).update(
        project_credit, roles=[], level=ContributionLevel.EDIT
    )
    own_credit = Crediting(sample).add(person)

    with pytest.raises(ValidationError) as refused:
        Crediting(sample).update(own_credit, roles=[], level=ContributionLevel.VIEW)

    assert contribution
    [(code, message)] = refusal(refused)
    assert code == "below_inherited"
    assert message.startswith("They hold “Can edit” from the ")
    assert message.endswith(" above, and it cannot be lowered here.")
    params = refused.value.error_list[0].params
    assert set(params) == {"level", "kind", "source"}


def test_several_update_refusals_come_together(sample):
    person = account()
    crediting = Crediting(sample)
    contribution = crediting.add(person)
    crediting.update(contribution, roles=[], level=ContributionLevel.MANAGE)
    role = crediting.offered_roles()[0]
    other = Crediting(DatasetFactory()).offered_roles()
    foreign = next(
        r for r in other if r.pk not in {o.pk for o in crediting.offered_roles()}
    )

    with pytest.raises(ValidationError) as refused:
        crediting.update(contribution, roles=[foreign], level=ContributionLevel.EDIT)

    assert sorted(code for code, _ in refusal(refused)) == [
        "last_manager",
        "role_not_offered",
    ]
    assert role


def test_update_leaves_the_organization_unless_told(sample):
    crediting = Crediting(sample)
    survey = OrganizationFactory(name="Geological Survey")
    contribution = crediting.add(PersonFactory(), organization=survey)

    crediting.update(contribution, roles=[])
    assert contribution.affiliation == survey
    crediting.update(contribution, roles=[], organization=None)
    assert contribution.affiliation is None
    assert UNCHANGED is not None


def test_make_creator_and_superusers(sample):
    crediting = Crediting(sample)
    creator = account()

    contribution = crediting.make_creator(creator, roles=[STORAGE])

    assert contribution.level == ContributionLevel.MANAGE
    assert crediting.make_creator(PersonFactory(is_superuser=True)) is None


def test_credited_from_and_list_organization(sample):
    crediting = Crediting(sample)
    survey = OrganizationFactory(name="Geological Survey")
    person = PersonFactory()
    crediting.add(person, organization=survey)

    assert {k: [p.pk for p in v] for k, v in crediting.credited_from().items()} == {
        survey.pk: [person.pk]
    }
    crediting.list_organization(survey)
    assert Contribution.objects.for_entity(sample).organizations().count() == 1


def test_move_changes_nothing_at_the_ends(sample):
    crediting = Crediting(sample)
    first, second = crediting.add(PersonFactory()), crediting.add(PersonFactory())

    crediting.move(first, "up")
    crediting.move(first, "down")

    people = Contribution.objects.for_entity(sample).people()
    assert [c.pk for c in people] == [second.pk, first.pk]


def test_locked_runs_in_one_transaction(sample):
    with Crediting(sample).locked():
        Crediting(sample).credit(PersonFactory(), roles=[STORAGE])
    assert Contribution.objects.for_entity(sample).count() == 1


def test_cited_leaves_out_credits_not_in_the_citation(sample):
    crediting = Crediting(sample)
    left_out = crediting.add(PersonFactory())
    crediting.add(PersonFactory())
    left_out.in_citation = False
    left_out.save(update_fields=["in_citation"])

    assert Contribution.objects.for_entity(sample).cited().count() == 1


def test_the_contributors_tab(sample):
    assert (ContributionList.url_path, str(ContributionList.page_title)) == (
        "contributors",
        "Contributors",
    )
    assert ContributionList.template_name == "contributors/tab/page.html"
    assert UNDO_SECONDS == 300
    extra = {
        view.name: (view.url_path, getattr(view, "manager_only", None))
        for view in ContributionList.extra_views
    }
    assert extra == {
        "add-person": ("add-person", True),
        "add-person-step": ("add-person/details", True),
        "add-organization": ("add-organization", True),
        "edit": ("<int:pk>/edit", True),
        "credit-organization": ("organization/<int:pk>/roles", True),
        "remove": ("<int:pk>/remove", True),
        "undo": ("undo", True),
        "reorder": ("reorder", True),
    }
    from fairdm.contrib.plugins import reverse as plugin_reverse

    assert plugin_reverse(sample, "contribution-list").endswith("/contributors/")
    assert plugin_reverse(sample, "contribution-list-add-person").endswith(
        "/contributors/add-person/"
    )
    assert plugin_reverse(sample, "contribution-list-edit", pk=7).endswith(
        "/contributors/7/edit/"
    )


def test_tab_helpers(sample):
    assert split_name("Ada Augusta Byron") == {
        "first_name": "Ada Augusta",
        "last_name": "Byron",
    }
    levels = level_choices(sample, floor=ContributionLevel.EDIT)
    assert [(row["value"], row["disabled"]) for row in levels] == [
        (1, True),
        (2, False),
        (3, False),
    ]
    assert set(levels[0]) == {"value", "label", "hint", "disabled"}


# Managing and Affiliating ----------------------------------------------------


def test_managing_route_and_take_control_on_the_domain_route():
    survey = OrganizationFactory(
        name="Geological Survey", synced_data={"domains": ["survey.example"]}
    )
    ada = account(name="Ada Byron")
    EmailAddress.objects.create(
        user=ada, email="ada@mail.survey.example", verified=True
    )
    managing = Managing(survey, by=ada)

    route = managing.route_for(ada)
    request = managing.take_control(ada, position="Librarian")

    assert isinstance(route, Route)
    assert (route.kind, route.email) == ("domain", "ada@mail.survey.example")
    assert request.status == OrganizationRequest.Status.APPROVED
    assert request.evidence == OrganizationRequest.Evidence.EMAIL_DOMAIN
    assert request.evidence_detail == "ada@mail.survey.example"
    assert request.goes_to == OrganizationRequest.GoesTo.DOMAIN
    assert request.decided_by == ada
    assert Affiliation.objects.get(person=ada, organization=survey).type == Type.OWNER
    with pytest.raises(ManagingRefused) as manager:
        managing.take_control(ada)
    assert str(manager.value) == "You already manage Geological Survey."


def test_take_control_waits_on_the_other_routes_and_refuses_a_second_request():
    survey = OrganizationFactory(name="Geological Survey")
    ada = account()
    managing = Managing(survey, by=ada)

    request = managing.take_control(ada, position="Librarian", note="Staff page")

    assert request.evidence == OrganizationRequest.Evidence.WORD
    assert request.goes_to == OrganizationRequest.GoesTo.COMMUNITY
    assert (request.position, request.note) == ("Librarian", "Staff page")
    assert managing.has_waiting_request(ada)
    with pytest.raises(ManagingRefused) as second:
        managing.take_control(ada)
    assert str(second.value) == (
        "You already have a request to manage Geological Survey waiting."
    )


def test_people_waiting_and_changing_people():
    survey = OrganizationFactory(name="Geological Survey")
    owner, member, waiting, admin = (account(name=n) for n in ("O", "M", "W", "A"))
    own(survey, owner)
    Affiliation.objects.create(person=member, organization=survey, type=Type.MEMBER)
    pending = Affiliation.objects.create(
        person=waiting, organization=survey, type=Type.PENDING
    )
    admin_row = Affiliation.objects.create(
        person=admin, organization=survey, type=Type.ADMIN
    )
    request = OrganizationRequest.objects.create(
        person=PersonFactory(),
        organization=survey,
        goes_to=OrganizationRequest.GoesTo.MANAGERS,
    )
    managing = Managing(survey, by=owner)

    people = managing.people_waiting()
    assert isinstance(people, Waiting)
    assert (list(people.affiliations), list(people.requests), people.count) == (
        [pending],
        [request],
        2,
    )
    assert managing.list_as_member(pending).type == Type.MEMBER
    with pytest.raises(ManagingRefused) as not_waiting:
        managing.list_as_member(pending)
    with pytest.raises(ManagingRefused) as not_member:
        managing.make_manager(admin_row)
    with pytest.raises(ManagingRefused) as not_admin:
        managing.make_member(pending)
    with pytest.raises(ManagingRefused) as admin_removed:
        managing.remove(admin_row)
    with pytest.raises(ManagingRefused) as own_row:
        managing.make_member(owner.affiliations.get())
    with pytest.raises(ManagingRefused) as other_org:
        managing.remove(
            Affiliation.objects.create(
                person=PersonFactory(),
                organization=OrganizationFactory(),
                type=Type.MEMBER,
            )
        )
    with pytest.raises(ManagingRefused) as decided:
        managing.approve_request(request, decider=OrganizationRequest.GoesTo.COMMUNITY)

    assert str(not_waiting.value) == "That person is not waiting."
    assert str(not_member.value) == "Only a member can be made a manager."
    assert str(not_admin.value) == "Only a manager can be made a member."
    assert str(admin_removed.value) == (
        "Only a member can be removed. Make a manager a member first."
    )
    assert str(own_row.value) == "You cannot change your own standing."
    assert str(other_org.value) == "That does not belong to Geological Survey."
    assert str(decided.value) == "That request is decided."
    assert managing.approve_request(request).status == (
        OrganizationRequest.Status.APPROVED
    )
    assert request.person.affiliations.get().type == Type.ADMIN


def test_make_manager_needs_a_person_who_has_joined_and_hand_over_needs_the_owner():
    survey = OrganizationFactory(name="Geological Survey")
    owner = account()
    own(survey, owner)
    ghost = Person.objects.create_unclaimed(first_name="Jane", last_name="Doe")
    ghost_row = Affiliation.objects.create(
        person=ghost, organization=survey, type=Type.MEMBER
    )
    admin, other_admin = account(), account()
    admin_row = Affiliation.objects.create(
        person=admin, organization=survey, type=Type.ADMIN
    )
    Affiliation.objects.create(person=other_admin, organization=survey, type=Type.ADMIN)

    with pytest.raises(ManagingRefused) as unjoined:
        Managing(survey, by=owner).make_manager(ghost_row)
    with pytest.raises(ManagingRefused) as not_owner:
        Managing(survey, by=other_admin).hand_over(admin_row)
    handed = Managing(survey, by=owner).hand_over(admin_row)

    assert str(unjoined.value) == "Jane Doe has not joined, so cannot manage anything."
    assert str(not_owner.value) == "Only the owner can hand over ownership."
    assert handed.type == Type.OWNER
    assert owner.affiliations.get().type == Type.ADMIN


def test_decline_and_decline_request_and_changing_messages():
    survey = OrganizationFactory(name="Geological Survey")
    owner = account()
    own(survey, owner)
    waiting = Affiliation.objects.create(
        person=PersonFactory(), organization=survey, type=Type.PENDING
    )
    request = OrganizationRequest.objects.create(
        person=PersonFactory(),
        organization=survey,
        goes_to=OrganizationRequest.GoesTo.MANAGERS,
    )
    managing = Managing(survey, by=owner)

    managing.decline(waiting)
    declined = managing.decline_request(request, note="No")

    assert not Affiliation.objects.filter(pk=waiting.pk).exists()
    assert declined.status == OrganizationRequest.Status.DECLINED
    assert declined.decision_note == "No"
    with pytest.raises(ManagingRefused) as gone:
        managing.decline(waiting)
    assert str(gone.value) == "That change was already made by someone else."


def test_the_people_page_actions_and_urls():
    assert {
        action: method
        for action, (method, _) in OrganizationPeopleView.row_actions.items()
    } == {
        "list-join": "list_as_member",
        "decline-join": "decline",
        "make-member": "make_member",
        "make-manager": "make_manager",
        "transfer": "hand_over",
        "remove": "remove",
    }
    assert {
        action: method
        for action, (method, _) in OrganizationPeopleView.request_actions.items()
    } == {"approve-manage": "approve_request", "decline-manage": "decline_request"}
    assert {
        action: str(done)
        for action, (_, done) in OrganizationPeopleView.row_actions.items()
    }["transfer"] == "%(person)s now owns the page."
    assert reverse("onboarding:organization-manage") == "/manage/organizations/"
    assert reverse("onboarding:organization-pick") == "/manage/organizations/pick/"
    assert reverse("onboarding:organization-new") == "/manage/organizations/new/"
    assert (
        reverse("onboarding:organization-take-control", kwargs={"uuid": "u"})
        == "/manage/organizations/u/"
    )


def test_people_page_posts_and_visibility(client):
    survey = OrganizationFactory(name="Geological Survey")
    owner = account()
    own(survey, owner)
    pending = Affiliation.objects.create(
        person=PersonFactory(), organization=survey, type=Type.PENDING
    )
    url = reverse("onboarding:organization-people", kwargs={"uuid": survey.uuid})

    assert client.get(url).status_code == 302
    client.force_login(account())
    assert client.get(url).status_code == 403
    client.force_login(owner)
    assert client.post(url, {"action": "unknown", "aff": pending.pk}).status_code == 302
    assert client.post(url, {"action": "list-join", "aff": 0}).status_code == 404
    client.post(url, {"action": "list-join", "aff": pending.pk})
    pending.refresh_from_db()
    assert pending.type == Type.MEMBER


def test_take_control_and_new_organization_forms(sample):
    assert list(TakeControlForm(route="domain").fields) == ["position"]
    assert list(TakeControlForm(route="community").fields) == ["position", "note"]
    ada = account()
    OrganizationFactory(name="Geological Survey")

    taken = NewOrganizationForm(
        {"name": "geological survey", "type": "other"}, person=ada
    )
    assert not taken.is_valid()
    assert list(NewOrganizationForm(person=ada).fields) == [
        "name",
        "parent",
        "type",
        "city",
        "website",
        "profile",
    ]
    form = NewOrganizationForm(
        {"name": "Core Library", "type": "other", "website": "core.example"},
        person=ada,
    )
    assert form.is_valid(), form.errors
    organization = form.save()
    assert organization.links == ["https://core.example"]
    assert ada.affiliations.get().type == Type.OWNER
    bad = NewOrganizationForm({"name": "X"}, person=ada)
    with pytest.raises(ValidationError) as invalid:
        bad.parent_of("org:nope")
    with pytest.raises(ValidationError) as malformed:
        bad.parent_of("what")
    assert invalid.value.code == malformed.value.code == "invalid"
    assert invalid.value.message == "Choose the parent again."
    assert bad.parent_of("") is None
    assert bad.parent_of(f"org:{organization.uuid}") == organization
    assert bad.chosen_parent(f"org:{organization.uuid}") == {
        "value": f"org:{organization.uuid}",
        "name": "Core Library",
    }
    assert bad.chosen_parent("what") is None


def test_picker_constants_and_new_row():
    ada = account()
    assert (ROR_MIN_CHARACTERS, ROR_ADDRESS) == (3, "https://ror.org/{}")
    assert MANAGE_PICKER["organizations"] is True
    results = affiliation_results(ada, "Brand New Lab", "/welcome/where-you-work/?x=1")
    assert results["orcid_label"] == "From your ORCID record"
    assert results["pick_icon"] == "plus"
    assert results["new_row"]["name"] == "Brand New Lab"
    assert registry_id_of(OrganizationFactory()) is None


def test_affiliating_messages_and_email_matching():
    survey = OrganizationFactory(
        name="Geological Survey", synced_data={"domains": ["example.org"]}
    )
    ada = account(name="Ada Byron")
    for address, verified in (
        ("ada@evil-example.org", True),
        ("ada@example.org.evil.net", True),
        ("ada@unverified.example.org", False),
        ("ada@mail.example.org", True),
    ):
        EmailAddress.objects.create(user=ada, email=address, verified=verified)
    affiliating = Affiliating(ada)

    assert affiliating.confirmed_email_at(survey) == "ada@mail.example.org"
    assert affiliating.has_confirmed_email_at(survey)
    assert survey.has_email_at("a@Example.org")
    assert not survey.has_email_at("a@evil-example.org")
    member = affiliating.affiliate(
        survey, department="Lab", start="2024", end="", primary=False
    )
    assert member.type == Type.MEMBER
    assert member.is_primary
    with pytest.raises(AffiliationRefused) as twice:
        affiliating.affiliate(survey, department="", start="", end="", primary=False)
    with pytest.raises(AffiliationRefused) as left:
        affiliating.create_organization("New Lab", "other", "Bern", end="2024")
    assert str(twice.value) == "You are already affiliated with Geological Survey."
    assert str(left.value) == (
        "You cannot have left an organization you have just added. Leave Until empty."
    )
    affiliating.end(member)
    with pytest.raises(AffiliationRefused) as ended:
        affiliating.end(member)
    with pytest.raises(AffiliationRefused) as primary:
        affiliating.make_primary(member)
    with pytest.raises(AffiliationRefused) as theirs:
        affiliating.remove(
            Affiliation.objects.create(
                person=PersonFactory(), organization=survey, type=Type.MEMBER
            )
        )
    assert str(ended.value) == "This affiliation has already ended."
    assert str(primary.value) == (
        "An affiliation that has ended cannot be your primary one."
    )
    assert str(theirs.value) == "That affiliation is not yours to change."
    assert member.end_date is not None
    assert member.is_primary is False


def test_an_owner_cannot_end_or_remove_and_new_organization_links():
    ada = account()
    organization = Affiliating(ada).create_organization(
        "Core Library", "other", "Bremen", website="core.example", profile="Cores"
    )
    owned = ada.affiliations.get()

    with pytest.raises(AffiliationRefused) as ended:
        Affiliating(ada).end(owned)
    with pytest.raises(AffiliationRefused) as removed:
        Affiliating(ada).remove(owned)

    assert str(ended.value) == (
        "You own Core Library. Hand it on to somebody else before you end "
        "your affiliation."
    )
    assert str(removed.value).endswith("before you remove your affiliation.")
    assert (organization.links, organization.profile) == (["core.example"], "Cores")


# Identifying -----------------------------------------------------------------


def test_identifier_formats_and_normalising():
    assert Identifying.FORMATS[RESEARCHER_ID]["example"] == "A-1234-2008"
    assert Identifying.FORMATS[ISNI]["example"] == "0000 0001 2345 6789"
    assert PERSON_IDENTIFIER_TYPES == (RESEARCHER_ID, ISNI)
    assert Identifying.normalise(RESEARCHER_ID, "a-1234-2008") == "A-1234-2008"
    assert Identifying.normalise(RESEARCHER_ID, "A-1234-2008\n") is None
    assert Identifying.normalise(ISNI, "0000 0001 2345 678x") == "000000012345678X"
    assert Identifying.normalise(ISNI, "123") is None
    assert Identifying.shown(ISNI, "0000000123456789") == "0000 0001 2345 6789"
    assert Identifying.shown(RESEARCHER_ID, "A-1234-2008") == "A-1234-2008"


def test_holder_of_and_saving_other_identifiers():
    ada, grace = account(), account()
    ContributorIdentifierFactory(related=grace, type=ISNI, value="0000 0001 2345 6789")
    identifying = Identifying(ada)

    assert identifying.holder_of(ISNI, "0000000123456789").related == grace
    assert identifying.holder_of(ISNI, "0000000123456789", exclude=grace) is None
    with pytest.raises(ValidationError) as held:
        identifying.save_other_identifiers([(ISNI, "0000000123456789")])
    assert held.value.messages == [
        "Another profile in the portal already holds one of these."
    ]
    identifying.save_other_identifiers([(RESEARCHER_ID, "A-1234-2008")])
    assert [row.value for row in identifying.other_identifiers()] == ["A-1234-2008"]
    identifying.save_other_identifiers([])
    assert not identifying.other_identifiers().exists()


def test_orcid_linking_and_unlinking():
    from allauth.socialaccount.models import SocialAccount

    ada = account()
    linked = SocialAccount.objects.create(
        user=ada, provider="orcid", uid="0000-0002-1825-0097"
    )
    identifying = Identifying(ada)

    assert identifying.orcid_account() == linked
    assert identifying.orcid() is None
    identifying.link_orcid(linked)
    assert identifying.orcid() == "0000-0002-1825-0097"
    identifying.unlink_orcid(linked)
    assert identifying.orcid() is None
    assert signals.link_orcid_on_connect.__name__ == "link_orcid_on_connect"


# Profile claiming ------------------------------------------------------------


def test_claiming_messages_and_audit(settings):
    settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"
    ada = account()
    claimed = PersonFactory(is_claimed=True)
    banned = PersonFactory(is_claimed=False, is_active=False)

    with pytest.raises(ClaimingError) as already:
        claim_via_email(claimed)
    with pytest.raises(ClaimingError) as inactive:
        claim_via_email(banned)
    with pytest.raises(ClaimingError) as itself:
        join_profile(ada, ada, ClaimMethod.EMAIL)
    with pytest.raises(ClaimingError) as joined:
        join_profile(ada, claimed, ClaimMethod.EMAIL)
    with pytest.raises(ClaimingError) as joined_banned:
        join_profile(ada, banned, ClaimMethod.EMAIL)

    assert str(already.value) == "This profile has already been claimed."
    assert str(inactive.value) == "This profile is deactivated and cannot be claimed."
    assert str(itself.value) == "A profile cannot be joined to itself."
    assert str(joined.value) == "This profile has already been claimed."
    assert (
        str(joined_banned.value) == "This profile is deactivated and cannot be claimed."
    )
    failure = ClaimingAuditLog.objects.failures().get(
        source_person=claimed, initiated_by=ada
    )
    assert failure.failure_reason == "Person is already claimed."
    assert failure.initiated_by == ada
    assert claim_via_orcid.__name__ == "claim_via_orcid"


def test_join_profile_keeps_the_account_and_the_names(sample):
    ada = account(name="Ada Byron")
    ghost = Person.objects.create_unclaimed(first_name="A.", last_name="Byron")
    Crediting(sample).add(ghost)

    kept = join_profile(ada, ghost, ClaimMethod.EMAIL)

    assert kept == ada
    assert "A. Byron" in ada.alternative_names
    assert ada.has_contribution_to(sample)
    assert not Person.objects.filter(pk=ghost.pk).exists()
    entry = ClaimingAuditLog.objects.get(target_person=ada)
    assert (entry.method, entry.success, entry.initiated_by) == (
        ClaimMethod.EMAIL,
        True,
        ada,
    )
    assert set(entry.details) == {"kept_pk", "discarded_pk"}


def test_tokens():
    ghost = Person.objects.create_unclaimed(first_name="Jane", last_name="Doe")
    token = generate_claim_token(ghost)

    assert validate_claim_token(token) == ghost
    with pytest.raises(ClaimingError) as tampered:
        validate_claim_token(token + "x")
    assert str(tampered.value) == "Claim token is invalid or has been tampered with."
    with pytest.raises(ClaimingError) as bad_user:
        claim_via_token("nonsense", account())
    assert "tampered" in str(bad_user.value)
    assert ClaimingAuditLog.objects.failures().filter(method=ClaimMethod.TOKEN).exists()


def test_merge_refusals_and_may_merge_away():
    keep = account()
    superuser = PersonFactory(is_superuser=True, is_staff=True)
    signed_in = account(name="Grace")
    manager = community_manager()
    waiting = PersonFactory(is_claimed=False)
    OrganizationRequest.objects.create(
        person=waiting,
        organization=OrganizationFactory(),
        goes_to=OrganizationRequest.GoesTo.COMMUNITY,
    )
    ghost = Person.objects.create_unclaimed(first_name="Jane", last_name="Doe")

    with pytest.raises(ClaimingError) as same:
        merge_persons(keep, keep)
    with pytest.raises(ClaimingError) as account_refused:
        merge_persons(keep, signed_in, initiated_by=keep)
    with pytest.raises(ClaimingError) as role:
        merge_persons(keep, manager, initiated_by=superuser)
    with pytest.raises(ClaimingError) as request:
        merge_persons(keep, waiting)

    assert str(same.value) == "Cannot merge a Person with itself."
    assert str(account_refused.value) == str(
        ACCOUNT_MERGE_REFUSAL % {"person": signed_in}
    )
    assert str(role.value) == str(ROLE_MERGE_REFUSAL % {"person": manager})
    assert str(request.value) == str(REQUEST_MERGE_REFUSAL % {"person": waiting})
    assert str(ACCOUNT_MERGE_REFUSAL) == (
        "Someone can sign in to %(person)s, so only a superuser may merge it into "
        "another person."
    )
    assert may_merge_away(ghost, None)
    assert may_merge_away(ghost, keep)
    assert not may_merge_away(signed_in, keep)
    assert may_merge_away(signed_in, superuser)
    assert merge_persons(keep, ghost) == keep
    assert ClaimingAuditLog.objects.get(source_person=None).method == (
        ClaimMethod.ADMIN_MERGE
    )


def test_name_matching_and_candidates():
    assert name_match("Ada Byron", "Byron, Ada") == EXACT == "exact"
    assert name_match("A. Byron", "Ada Byron") == LOOSE == "loose"
    assert name_match("Ada Byron", "Grace Byron") is None
    assert name_match("Ada Byrom", "Ada Byron") == EXACT
    name = Candidate(profile=PersonFactory(), evidence=Candidate.NAME, match=LOOSE)
    orcid = Candidate(profile=PersonFactory(), evidence=Candidate.ORCID)
    email = Candidate(profile=PersonFactory(), evidence=Candidate.EMAIL)
    assert (Candidate.ORCID, Candidate.EMAIL, Candidate.NAME) == (
        "orcid",
        "email",
        "name",
    )
    assert [c.rank for c in (orcid, email, name)] == [0, 1, 2]
    assert [c.strong for c in (orcid, email, name)] == [True, True, False]
    assert name.badges == [("Loose match", "warning")]
    assert orcid.badges == [("ORCID iD match", "success")]


def test_find_duplicate_candidates():
    ada = PersonFactory(name="John Smith")
    twin = PersonFactory(name="Smith, John")

    found = find_duplicate_candidates(ada)

    assert [row["person"] for row in found] == [twin]
    assert 0.85 <= found[0]["score"] < 1
    assert find_duplicate_candidates(PersonFactory(name="")) == []


def test_ask_records_a_pending_claim_and_joining_summaries(sample):
    ada = account()
    ghost = Person.objects.create_unclaimed(first_name="A.", last_name="Byron")
    Crediting(sample).add(ghost)

    claim = ask(ada, Candidate(profile=ghost, evidence=Candidate.NAME), "I am A.")

    assert claim.status == ProfileClaim.Status.PENDING
    assert claim.evidence == ProfileClaim.Evidence.NAME
    assert claim.profile_summary == str(sample)
    assert list(ProfileClaim.objects.waiting()) == [claim]


def test_invitations():
    ghost = Person.objects.create_unclaimed(first_name="Jane", last_name="Doe")
    ghost.email = "jane@survey.example"
    ghost.save()
    invitation = Invitation.objects.create(profile=ghost, email=ghost.email)

    assert invitations.masked("jane@survey.example") == "j…@survey.example"
    assert invitations.is_open(invitation)
    assert invitations.can_change_answer(invitation)
    invitations.answer(invitation, Invitation.Answer.NOT_ME)
    assert invitations.can_change_answer(invitation)
    invitation.reviewed = True
    with pytest.raises(invitations.InvitationRefused) as answered:
        invitation.save()
        invitations.answer(invitation, Invitation.Answer.OBJECTED)
    assert str(answered.value) == "This invitation was answered already."
    assert issubclass(invitations.InvitationRefused, ValueError)
    claimed = PersonFactory(is_claimed=True, email="c@x.example")
    with pytest.raises(invitations.InvitationRefused) as refused:
        invitations.invite(claimed, None, None)
    assert str(refused.value) == "This profile already belongs to an account."
    nobody = Person.objects.create_unclaimed(first_name="No", last_name="Mail")
    with pytest.raises(invitations.InvitationRefused) as no_mail:
        invitations.invite(nobody, None, None)
    assert str(no_mail.value) == "This profile has no email address."
    assert [
        Invitation.Answer.JOINED,
        Invitation.Answer.NOT_ME,
        Invitation.Answer.OBJECTED,
    ] == [
        "joined",
        "not-me",
        "objected",
    ]
    assert [o.value for o in Invitation.Objection] == [
        "wrong-credit",
        "no-name",
        "other",
    ]


def test_the_invitation_form_needs_a_reason_to_object():
    assert (InvitationForm.JOIN, InvitationForm.NOT_ME, InvitationForm.OBJECT) == (
        "join",
        "not-me",
        "object",
    )
    form = InvitationForm({"answer": "object"})
    assert not form.is_valid()
    assert form.errors["objection"] == ["Choose why you would like not to be listed."]


def test_adapters_and_receivers(rf, client):
    ghost = Person.objects.create_unclaimed(first_name="Jane", last_name="Doe")
    ghost.email = "Jane@Survey.example"
    ghost.save()
    claimed = PersonFactory(is_claimed=True, email="done@survey.example")

    assert credited_profile("jane@survey.example") == ghost
    assert credited_profile("done@survey.example") is None
    assert credited_profile("") is None
    request = rf.get("/")
    request.session = {"account_verified_email": "other@survey.example"}
    assert profile_to_take_over(request, "jane@survey.example") is None
    request.session = {"account_verified_email": "jane@survey.example"}
    assert profile_to_take_over(request, "jane@survey.example") == ghost
    assert claimed.is_claimed
    assert reverse("onboarding:invitation", kwargs={"token": uuid.UUID(int=0)}) == (
        "/invitation/00000000-0000-0000-0000-000000000000/"
    )
    assert signals.handle_email_confirmed.__name__ == "handle_email_confirmed"
    assert client.get("/account-center/orcid/login/").status_code == 404


def test_log_claiming_event_and_manager():
    ada = account()
    ghost = PersonFactory(is_claimed=False)

    row = log_claiming_event(
        method=ClaimMethod.ADMIN_MANUAL, source=ghost, target=ada, success=True
    )

    assert (row.failure_reason, row.details, row.ip_address) == ("", {}, None)
    with pytest.raises(ValueError):
        row.save()
    assert [(m.name, m.value, str(m.label)) for m in ClaimMethod] == [
        ("ORCID", "orcid", "ORCID Social Login"),
        ("EMAIL", "email", "Email Verification"),
        ("TOKEN", "token", "Claim Token Link"),
        ("ADMIN_MERGE", "admin_merge", "Admin-Initiated Merge"),
        ("ADMIN_MANUAL", "admin_manual", "Admin Manual Activation"),
    ]
    assert list(ClaimingAuditLog.objects.for_person(ghost.pk)) == [row]
    assert list(ClaimingAuditLog.objects.by_method("admin_manual")) == [row]
    assert list(ClaimingAuditLog.objects.recent(days=1)) == [row]
    assert not ClaimingAuditLog.objects.failures().exists()


# Onboarding steps ------------------------------------------------------------


def test_step_defaults_and_the_task_lines():
    step = Step(key="loans", label="Lending", url_name="onboarding:loans")
    assert (step.required, step.skippable, step.citable, step.task, step.why) == (
        False,
        True,
        False,
        "",
        "",
    )
    assert [str(s.task) for s in STEPS if s.task] == [
        "Tell us your name",
        "Add where you work",
        "Link your ORCID iD",
    ]
    assert [str(s.why) for s in STEPS if s.why] == [
        "Every record you're credited on cites it.",
        "It goes into your credits with its ROR ID.",
        "It identifies you on every DOI the portal publishes.",
    ]


def test_the_onboarding_urls():
    assert reverse("onboarding:later") == "/welcome/later/"
    assert reverse("onboarding:identity") == "/account-center/identity/"
    assert reverse("onboarding:review-requests") == "/review/requests/"
    assert (
        reverse("onboarding:invitation-answered", kwargs={"token": uuid.UUID(int=0)})
        == "/invitation/00000000-0000-0000-0000-000000000000/thanks/"
    )


def test_onboarding_record_and_status():
    ada = account(name="Ada Byron")
    record = Onboarding.objects.start(ada)

    assert Onboarding.objects.start(ada) == record
    assert [route.value for route in Onboarding.Route] == ["email", "orcid"]
    assert (record.completed, record.done, record.skipped) == (None, [], [])
    assert (record.single_name, record.independent) == (False, False)
    assert not record.has_name
    record.mark("name")
    assert record.has_name
    record.mark("about", skipped=True)
    record.mark("about")
    assert record.skipped == []
    status = Onboarding.objects.status_for(ada)
    assert status["total"] == 4
    assert status["waiting"] == 0
    assert [part["label"] for part in status["parts"]] == [
        "Link your ORCID iD",
        "Add where you work",
        "Confirm your profile",
    ]
    assert status["parts"][-1]["why"] == "Your profile goes live when you confirm it."
    assert status["done"] == 1
    assert Onboarding.objects.status_for(account()) is None


def test_step_view_return_values(client):
    ada = account(name="Ada Byron")
    Onboarding.objects.start(ada).mark("name")
    client.force_login(ada)

    page = client.get("/welcome/about-you/?next=confirm")
    ignored = client.get("/welcome/about-you/?next=//evil.example")

    assert page.context["return_query"] == "?next=confirm"
    assert page.context["back_url"] == "/welcome/is-this-you/?next=confirm"
    assert ignored.context["return_query"] == ""
    skip = client.post("/welcome/about-you/?next=confirm", {"action": "skip"})
    assert skip["Location"] == "/welcome/confirm/"
    index = client.get("/welcome/")
    assert index["Location"] == "/welcome/where-you-work/"


def test_affiliations_step_actions(client):
    ada = account(name="Ada Byron")
    Onboarding.objects.start(ada).mark("name")
    client.force_login(ada)

    nothing = client.post("/welcome/where-you-work/", {"action": "continue"})
    independent = client.post("/welcome/where-you-work/", {"action": "independent"})

    assert nothing.status_code == 400
    assert (
        "Add where you work, or choose that you&#x27;re not affiliated with an "
        "organization."
    ) in nothing.content.decode().replace("&#39;", "&#x27;")
    assert independent["Location"] == "/welcome/personal-identifiers/"
    assert Onboarding.objects.get(person=ada).independent


def test_confirm_and_finish_later(client):
    ada = account(name="Ada Byron")
    nameless = account(first_name="", last_name="", name="")
    Onboarding.objects.start(ada).mark("name")
    client.force_login(ada)

    done = client.post("/welcome/confirm/", follow=False)
    later = client.post("/welcome/later/")
    stored = Onboarding.objects.get(person=ada)

    assert stored.completed is not None
    assert (done.status_code, later.status_code) == (302, 302)
    assert client.get("/welcome/later/").status_code == 405
    client.force_login(nameless)
    assert client.post("/welcome/later/")["Location"] == "/welcome/name/"


def test_identifier_form_messages():
    ada = account()
    cases = {
        ("", ""): None,
        (RESEARCHER_ID, ""): "Enter the identifier, or remove this row.",
        ("", "A-1234-2008"): "Choose what kind of identifier this is.",
        (
            RESEARCHER_ID,
            "nonsense",
        ): "That is not in the ResearcherID format, such as A-1234-2008.",
    }
    for (kind, value), message in cases.items():
        form = IdentifierForm({"type": kind, "value": value}, person=ada)
        assert form.is_valid() == (message is None), (kind, value)
        if message:
            assert message in [m for errs in form.errors.values() for m in errs]
    ContributorIdentifierFactory(
        related=account(), type=RESEARCHER_ID, value="B-1234-2008"
    )
    held = IdentifierForm({"type": RESEARCHER_ID, "value": "b-1234-2008"}, person=ada)
    assert held.errors["value"] == [
        "Another profile in the portal already holds that ResearcherID."
    ]
    formset = identifier_formset(
        ada,
        {
            "ids-TOTAL_FORMS": "2",
            "ids-INITIAL_FORMS": "0",
            "ids-0-type": RESEARCHER_ID,
            "ids-0-value": "A-1234-2008",
            "ids-1-type": RESEARCHER_ID,
            "ids-1-value": "A-1234-2009",
        },
    )
    assert not formset.is_valid()
    assert "You have already given an identifier of this type." in str(formset.errors)


def test_name_form_rules_and_link_rows():
    assert join_names(" Ada ", "") == "Ada"
    required = NameForm({})
    assert not required.is_valid()
    assert required.errors["given_name"] == ["Enter your given names"]
    assert required.errors["family_name"] == [
        "Enter your family name, or tick that you have only one name"
    ]
    single = NameForm({"given_name": "Plato", "single_name": "on"})
    assert single.is_valid()
    assert single.stored_name() == "Plato"
    assert NameForm({"single_name": "on"}).errors["given_name"] == ["Enter your name"]
    assert link_formset_class(0)().max_num == 3
    assert link_formset_class(5)().max_num == 5


# Middleware ------------------------------------------------------------------


def test_middleware_open_addresses():
    assert OnboardingMiddleware.open_namespaces == {
        "mvp_compliance",
        "admin",
        "api",
        "hijack",
    }
    assert OnboardingMiddleware.open_onboarding_names == {
        "name",
        "affiliations",
        "identifiers",
        "profiles",
        "about",
        "confirm",
        "index",
        "later",
        "invitation",
        "invitation-answered",
        "identity",
    }
    assert OnboardingMiddleware.open_url_names == {"set_language", "javascript-catalog"}
    assert OnboardingMiddleware.open_url_name_prefixes == ("account_", "socialaccount_")


# Review requests and withholding ---------------------------------------------


def test_review_page_handlers_and_access(client):
    assert ReviewRequestsView.handlers == {
        "approve-claim": "approve_claim",
        "decline-claim": "decline_claim",
        "approve-request": "approve_request",
        "decline-request": "decline_request",
        "withhold-name": "withhold_name",
        "keep-profile": "keep_profile",
        "deal-with": "deal_with",
    }
    assert client.get("/review/requests/").status_code == 302
    client.force_login(account())
    assert client.get("/review/requests/").status_code == 403
    client.force_login(PersonFactory(is_superuser=True, is_claimed=True))
    assert client.get("/review/requests/").status_code == 403
    client.force_login(community_manager())
    assert client.get("/review/requests/").status_code == 200
    assert (
        client.post("/review/requests/", {"action": "nope", "pk": "1"}).status_code
        == 404
    )
    assert (
        client.post("/review/requests/", {"action": "deal-with", "pk": "x"}).status_code
        == 404
    )
    assert (
        client.post(
            "/review/requests/", {"action": "deal-with", "pk": "999"}
        ).status_code
        == 404
    )


def test_reviewing_claims():
    manager = community_manager()
    claimant = account(name="Ada Byron")
    ghost = Person.objects.create_unclaimed(first_name="A.", last_name="Byron")
    claim = ask(claimant, Candidate(profile=ghost, evidence=Candidate.NAME), "me")
    own_claim = ask(
        manager,
        Candidate(profile=PersonFactory(is_claimed=False), evidence=Candidate.NAME),
        "",
    )
    sides = Reviewing(manager).claim_sides(claim)

    assert set(sides) == {"claimant", "profile", "credits", "evidence"}
    assert set(sides["claimant"]) == {"orcid", "organizations", "emails"}
    with pytest.raises(ReviewRefused) as own:
        Reviewing(manager).approve_claim(own_claim)
    Reviewing(manager).decline_claim(claim, reason="No")
    with pytest.raises(ReviewRefused) as twice:
        Reviewing(manager).approve_claim(claim)
    claim.refresh_from_db()

    assert str(own.value) == str(OWN_CLAIM_REFUSAL)
    assert str(OWN_CLAIM_REFUSAL) == (
        "This is your own claim, so another Community Manager decides it."
    )
    assert str(twice.value) == "That claim is already decided."
    assert (claim.status, claim.decision_note, claim.decided_by) == (
        ProfileClaim.Status.DECLINED,
        "No",
        manager,
    )


def test_approving_a_claim_whose_profile_signed_in_since():
    manager = community_manager()
    claimant = account()
    ghost = Person.objects.create_unclaimed(first_name="A.", last_name="Byron")
    claim = ask(claimant, Candidate(profile=ghost, evidence=Candidate.NAME), "")
    ghost.is_claimed = True
    ghost.save()

    with pytest.raises(ReviewRefused) as refused:
        Reviewing(manager).approve_claim(claim)

    assert str(refused.value) == (
        f"{claim.profile_name} can no longer be joined. You can still decline."
    )


def test_reviewing_requests_and_answers():
    manager = community_manager()
    survey = OrganizationFactory(name="Geological Survey")
    asked = OrganizationRequest.objects.create(
        person=PersonFactory(),
        organization=survey,
        goes_to=OrganizationRequest.GoesTo.MANAGERS,
    )
    ghost = Person.objects.create_unclaimed(first_name="Jane", last_name="Doe")
    answer = Invitation.objects.create(
        profile=ghost, email="j@x.example", answer=Invitation.Answer.OBJECTED
    )
    not_me = Invitation.objects.create(
        profile=ghost, email="j@x.example", answer=Invitation.Answer.NOT_ME
    )

    with pytest.raises(ReviewRefused) as to_managers:
        Reviewing(manager).decide_request(asked, approve=True)
    with pytest.raises(ReviewRefused) as wrong_kind:
        Reviewing(manager).deal_with(answer)
    Reviewing(manager).withhold(answer)
    with pytest.raises(ReviewRefused) as decided:
        Reviewing(manager).keep(answer)
    Reviewing(manager).deal_with(not_me)

    assert str(to_managers.value) == "That request is decided."
    assert str(wrong_kind.value) == "That decision does not apply to this answer."
    assert str(decided.value) == "That answer is already decided."
    ghost.refresh_from_db()
    assert ghost.name == str(WITHHELD_NAME) == "Name withheld"
    answer.refresh_from_db()
    assert (answer.reviewed, answer.reviewed_by) == (True, manager)
    assert issubclass(ReviewRefused, ValueError)


def test_withholding_messages_and_restore():
    ghost = Person.objects.create_unclaimed(first_name="Jane", last_name="Doe")
    signed_in = account()

    Withholding(ghost).withhold(None)
    with pytest.raises(WithholdingRefused) as again:
        Withholding(ghost).withhold(None)
    with pytest.raises(WithholdingRefused) as can_sign_in:
        Withholding(signed_in).withhold(None)
    with pytest.raises(WithholdingRefused) as not_withheld:
        Withholding(signed_in).restore()
    with pytest.raises(ClaimingError):
        join_profile(signed_in, ghost, ClaimMethod.EMAIL)
    assert find_duplicate_candidates(ghost) == []
    restored = Withholding(ghost).restore()

    assert str(again.value) == "This profile's name is already withheld."
    assert str(can_sign_in.value) == (
        "Somebody can sign in to this profile, so its name cannot be withheld."
    )
    assert str(not_withheld.value) == "This profile's name is not withheld."
    assert restored.name == "Jane Doe"


# Legal documents -------------------------------------------------------------


def test_legal_urls_and_reserved_slugs(client):
    assert reverse("mvp_compliance:agree") == "/legal/agree/"
    assert reverse("mvp_compliance:agreed") == "/legal/agreed/"
    assert reverse("mvp_compliance:account-deleted") == "/legal/deleted/"
    assert (
        reverse("mvp_compliance:comparison", args=["terms"]) == "/legal/terms/compare/"
    )
    assert reverse("mvp_compliance:document", args=["terms"]) == "/legal/terms/"
    assert {"agreed", "agree", "data", "delete", "deleted"} == Document.RESERVED_SLUGS
    with pytest.raises(ValidationError):
        Document(name="Agree", slug="agree").full_clean()
    assert client.get("/legal/terms/").status_code == 404


def test_publishing_and_the_agreement_check(client, settings):
    terms = Document.objects.create(name="Terms of use", slug="terms-of-use")
    draft = terms.versions.create(
        markdown="# Terms\n\nLoans are returned within 30 days."
    )
    assert (terms.kind, terms.enforced, draft.status, draft.number) == (
        "agreed",
        True,
        "draft",
        None,
    )
    draft.publish()
    assert terms.current.number.endswith(".1")
    assert [status for status, _ in draft.Status.choices] == [
        "draft",
        "pending",
        "current",
        "superseded",
    ]
    with pytest.raises(PublishError) as again:
        draft.publish()
    same = terms.versions.create(
        markdown="# Terms\n\nLoans are returned within 30 days."
    )
    with pytest.raises(PublishError) as duplicate:
        same.publish()
    blank = terms.versions.create(markdown=" ")
    with pytest.raises(PublishError) as empty:
        blank.publish()
    assert str(again.value) == "This version has already been published."
    assert str(duplicate.value) == (
        "This says exactly what the version in force already says."
    )
    assert str(empty.value) == "Publishing this would produce no output."

    ada = account()
    assert list(Document.objects.outstanding_for(ada)) == [terms]
    assert list(Document.objects.enforced_outstanding_for(ada)) == [terms]
    assert terms.is_outstanding_for(ada)
    assert list(Document.objects.in_force()) == [terms]
    client.force_login(ada)
    held = client.get("/legal/terms-of-use/")
    assert held.status_code == 200
    redirect = client.get("/", HTTP_ACCEPT="text/html")
    assert redirect["Location"] == "/legal/agree/?next=%2F"
    assert client.get("/legal/terms-of-use/?version=9.9").status_code == 404
    assert settings.MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS == ["/hijack/"]
    notice = Document.objects.create(name="Impressum", slug="impressum", kind="notice")
    notice.versions.create(markdown="# Impressum").publish()
    assert not notice.is_outstanding_for(ada)


def test_legal_permissions_and_checks(settings):
    from django.contrib.auth.models import Permission
    from django.core import checks

    names = set(
        Permission.objects.filter(content_type__app_label="mvp_compliance").values_list(
            "codename", flat=True
        )
    )
    assert {
        "add_document",
        "change_document",
        "add_version",
        "change_version",
        "publish_version",
        "publish_translation",
        "skip_agreement",
        "produce_disclosure",
    } <= names
    settings.MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS = "/loan-policy/"
    settings.MVP_COMPLIANCE_AGREEMENT_CHECK_INTERVAL = "often"
    ids = sorted(
        error.id
        for error in checks.run_checks()
        if error.id.startswith("mvp_compliance")
    )
    assert ids == ["mvp_compliance.E003", "mvp_compliance.E004"]


# Transforms ------------------------------------------------------------------


def test_transform_exports():
    ada = account(name="Ada Byron", first_name="Ada", last_name="Byron")
    survey = OrganizationFactory(name="Geological Survey")
    Affiliation.objects.create(
        person=ada, organization=survey, type=Type.OWNER, is_primary=True
    )
    ContributorIdentifierFactory(related=ada, type=ORCID, value="0000-0002-1825-0097")

    datacite = DataCiteTransform().export(ada)
    schema = SchemaOrgTransform().export(ada)
    csl = CSLJSONTransform().export(ada)
    orcid = ORCIDTransform().export(ada)

    assert (datacite["name"], datacite["nameType"]) == ("Ada Byron", "Personal")
    assert datacite["nameIdentifiers"][0]["nameIdentifier"] == "0000-0002-1825-0097"
    assert datacite["affiliation"] == [{"name": "Geological Survey"}]
    assert DataCiteTransform().export(survey)["nameType"] == "Organizational"
    assert schema["@type"] == "Person"
    assert schema["@id"] == "https://orcid.org/0000-0002-1825-0097"
    assert "email" in schema or ada.email in (None, "")
    assert csl["given"] == "Ada"
    assert csl["ORCID"] == "https://orcid.org/0000-0002-1825-0097"
    assert csl["affiliation"] == [{"name": "Geological Survey"}]
    assert contributor_to_csljson(survey) == {"literal": "Geological Survey"}
    assert orcid["orcid-identifier"] == {"path": "0000-0002-1825-0097"}
    assert orcid["person"]["name"]["given-names"] == {"value": "Ada"}


def test_transform_import_and_errors():
    ada = account(name="Ada Byron")
    survey = OrganizationFactory(name="Geological Survey")
    organization = DataCiteTransform().import_data(
        {"name": "Core Library", "nameType": "Organizational"}
    )
    person = SchemaOrgTransform().import_data(
        {
            "@type": "Person",
            "name": "Grace Hopper",
            "givenName": "Grace",
            "@id": "https://orcid.org/0000-0001-0000-0002",
            "url": "https://grace.example",
        }
    )
    csl = CSLJSONTransform().import_data(
        {
            "given": "Grace",
            "family": "Hopper",
            "ORCID": "https://orcid.org/0000-0001-0000-0002",
        }
    )

    assert organization.is_organization
    assert person.identifiers.get().value == "0000-0001-0000-0002"
    assert person.links == ["https://grace.example"]
    assert csl == person
    with pytest.raises(TypeError) as for_org:
        ORCIDTransform().export(survey)
    with pytest.raises(TypeError) as for_person:
        RORTransform().export(ada)
    assert str(for_org.value) == "ORCID export only supports Person instances"
    assert str(for_person.value) == "ROR export only supports Organization instances"
    with pytest.raises(NotImplementedError, match="must implement export"):
        BaseTransform().export(ada)
    with pytest.raises(NotImplementedError, match="must implement import_data"):
        BaseTransform().import_data({})
    base = BaseTransform()
    assert base.validate({}) and not base.validate([])
    assert base.dictget({"a": [{"b": 1}]}, ["a", 0, "b"]) == 1
    assert base.dictget({}, ["a"], default="x") == "x"


def test_ror_transform_helpers():
    record = {
        "id": "https://ror.org/02mhbdp94",
        "names": [
            {"value": "Geological Survey", "types": ["ror_display"]},
            {"value": "GS", "types": ["acronym"]},
            {"value": "The Survey", "types": ["alias"]},
        ],
        "locations": [
            {
                "geonames_details": {
                    "name": "Bern",
                    "country_code": "CH",
                    "lat": 46.9,
                    "lng": 7.4,
                }
            }
        ],
        "links": [{"value": "https://survey.example"}],
    }
    transform = RORTransform()

    organization = transform.import_data(record)

    assert RORTransform.clean_ror_id("https://ror.org/02mhbdp94") == "02mhbdp94"
    assert RORTransform.clean_ror_id(" 02mhbdp94 ") == "02mhbdp94"
    assert transform.display_name(record) == "Geological Survey"
    assert transform.display_name({}) == ""
    assert organization.alternative_names == ["The Survey", "GS"]
    assert (organization.city, str(organization.country)) == ("Bern", "CH")
    assert organization.identifiers.get().value == "02mhbdp94"
    exported = transform.export(organization)
    assert exported["id"] == "https://ror.org/02mhbdp94"
    assert exported["aliases"] == ["The Survey"]
    assert exported["acronyms"] == ["GS"]
    assert exported["addresses"][0]["city"] == "Bern"
    untouched = OrganizationFactory(city="Basel")
    transform.import_location({}, untouched)
    assert untouched.city == "Basel"


def test_split_helpers_for_the_transforms_page():
    assert split_name("Plato") == {"first_name": "", "last_name": "Plato"}


# ORCID and ROR lookups -------------------------------------------------------


def test_registry_limits_and_exceptions(settings):
    assert (
        registries.RESULTS_SHOWN,
        registries.TIMEOUT,
        registries.FETCH_TIMEOUT,
        registries.SEARCHES_PER_MINUTE,
        registries.KEPT,
    ) == (10, 5, 10, 60, 300)
    assert issubclass(registries.SearchLimitReached, registries.RegistryUnavailable)
    assert issubclass(
        registries.RegistryRateLimited, registries.requests.RequestException
    )
    assert registries.RegistryRateLimited("x", retry_after=3).retry_after == 3
    assert registries.seconds_to_wait("12") == 12
    assert registries.seconds_to_wait(None) is None
    assert registries.seconds_to_wait("nonsense") is None


def test_count_search_refuses_past_the_limit(settings):
    settings.CACHES = LOCMEM
    ada = account()
    from django.core.cache import cache

    cache.clear()
    for _ in range(registries.SEARCHES_PER_MINUTE):
        registries.count_search(ada)
    with pytest.raises(registries.SearchLimitReached):
        registries.count_search(ada)
    cache.clear()


def test_identifiers_in_text_and_malformed_fetches():
    orcid, ror = registries.Orcid(), registries.Ror()

    assert orcid.identifier_in("https://orcid.org/0000-0002-1825-0097") == (
        "0000-0002-1825-0097"
    )
    assert orcid.identifier_in("Ada Byron") is None
    assert ror.identifier_in("https://ror.org/02mhbdp94") == "02mhbdp94"
    assert ror.identifier_in("Geological Survey") is None
    assert orcid.fetch("not an iD") is None
    assert ror.fetch("not an id") is None
    assert ror.data("not an id") is None
    assert orcid.queries_for("   ") == []
    assert (
        orcid.date_of(
            {"year": {"value": "2024"}, "month": {"value": "03"}, "day": None}
        )
        == "2024-03"
    )
    assert orcid.date_of(None) == ""


def test_known_and_profile_find_by_identifier(monkeypatch):
    ada = account(name="Ada Byron")
    ContributorIdentifierFactory(related=ada, type=ORCID, value="0000-0002-1825-0097")
    record = {"id": "0000-0002-1825-0097", "name": "Ada Byron"}

    assert registries.Orcid().known(record) == ada
    assert registries.Orcid().profile(record) == ada
    survey = OrganizationFactory(name="Geological Survey")
    ContributorIdentifierFactory(related=survey, type=registries.ROR, value="02mhbdp94")
    assert registries.Ror().known({"id": "https://ror.org/02mhbdp94"}) == survey
    assert registries.ask.__name__ == "ask"


def test_ask_keeps_answers_and_not_failures(monkeypatch, settings):
    from django.core.cache import cache

    settings.CACHES = LOCMEM

    cache.clear()
    calls = []

    class Response:
        def __init__(self, status):
            self.status_code = status

        def json(self):
            return {"v": 1}

    answers = iter([Response(500), Response(200), Response(404)])

    def get(address, params=None, headers=None, timeout=None):
        calls.append(timeout)
        return next(answers)

    monkeypatch.setattr(registries.requests, "get", get)

    with pytest.raises(registries.RegistryUnavailable):
        registries.ask("https://registry.example/a", lambda body: body["v"])
    assert registries.ask("https://registry.example/a", lambda body: body["v"]) == 1
    assert registries.ask("https://registry.example/a", lambda body: body["v"]) == 1
    assert (
        registries.ask("https://registry.example/b", lambda body: body, missing_ok=True)
        is None
    )
    assert calls == [registries.TIMEOUT] * 3
    cache.clear()


def test_fetch_record_reads_a_429(monkeypatch):
    class Response:
        status_code = 429
        headers = {"Retry-After": "7"}

    monkeypatch.setattr(registries.requests, "get", lambda *a, **k: Response())

    with pytest.raises(registries.RegistryRateLimited) as limited:
        registries.fetch_record("https://registry.example/a")
    assert limited.value.retry_after == 7


def test_the_orcid_affiliation_rows_have_dates(monkeypatch):
    from fairdm.contrib.contributors.services import registries as r

    body = {
        "employments": {
            "affiliation-group": [
                {
                    "summaries": [
                        {
                            "employment-summary": {
                                "department-name": "Sediment lab",
                                "start-date": {"year": {"value": "2020"}},
                                "end-date": None,
                                "organization": {
                                    "name": "Geological Survey",
                                    "disambiguated-organization": {
                                        "disambiguation-source": "ROR",
                                        "disambiguated-organization-identifier": "https://ror.org/02mhbdp94",
                                    },
                                },
                            }
                        }
                    ]
                }
            ]
        }
    }
    monkeypatch.setattr(r, "ask", lambda *a, **k: k.get("parse", a[1])(body))

    rows = r.Orcid().affiliations("0000-0002-1825-0097")

    assert rows[0]["name"] == "Geological Survey"
    assert set(rows[0]) >= {"name", "ror", "current", "start", "end", "department"}
    assert rows[0]["start"] == "2020"
    assert rows[0]["department"] == "Sediment lab"


def test_a_role_constant_for_the_examples():
    assert ARCHIVIST == STORAGE
    assert RecordAccess  # the services reference page names it
