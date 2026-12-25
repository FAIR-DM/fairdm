"""The examples on the services reference pages run and give what the pages say."""

import pytest
from allauth.account.models import EmailAddress
from django.contrib.auth.models import AnonymousUser, Group
from django.http import Http404
from django.test import RequestFactory
from loans.credits import ARCHIVIST
from reference import affiliating as affiliating_examples
from reference import affiliation as affiliation_examples
from reference import crediting as crediting_examples
from reference import identifying as identifying_examples
from reference import managing as managing_examples
from reference import profile_claiming as claiming_examples
from sediments.factories import SedimentSampleFactory

from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.models import (
    Affiliation,
    Contribution,
    OrganizationRequest,
)
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.contrib.contributors.services.managing import (
    Managing,
    ManagingRefused,
    Route,
    Waiting,
)
from fairdm.core.vocabularies import ORCID
from fairdm.factories import (
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
)
from fairdm.portal_roles import PortalRoles
from fairdm.utils.choices import Visibility

pytestmark = pytest.mark.django_db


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


class TestCreditingExamples:
    @pytest.fixture
    def crediting(self, sample):
        return Crediting(sample)

    def test_start_credits_the_archivist(self, sample):
        archivist = account()

        contribution = crediting_examples.start(archivist)

        assert contribution.contributor == archivist
        assert [r.uri for r in contribution.roles.all()] == [ARCHIVIST]

    def test_add_lists_the_person_from_an_organization(self, crediting, sample):
        ada, survey = account(), OrganizationFactory()

        contribution = crediting_examples.add(crediting, ada, survey)

        assert contribution.level == ContributionLevel.VIEW
        assert contribution.affiliation == survey
        assert Contribution.objects.for_entity(sample).organizations().count() == 1

    def test_credit_gives_roles(self, crediting):
        ada = account()
        first = crediting_examples.credit(crediting, ada)
        second = crediting_examples.credit(crediting, ada)

        assert first.pk == second.pk
        assert [r.uri for r in first.roles.all()] == [ARCHIVIST]

    def test_update_remove_and_move(self, crediting, sample):
        ada, grace = account(), account()
        manager = crediting.add(PersonFactory())
        crediting.update(manager, roles=[], level=ContributionLevel.MANAGE)
        contribution = crediting.add(ada)
        later = crediting.add(grace)

        crediting_examples.update(crediting, contribution)
        contribution.refresh_from_db()
        assert contribution.level == ContributionLevel.EDIT

        crediting_examples.move(crediting, later)
        people = Contribution.objects.for_entity(sample).people()
        assert list(people).index(later) < list(people).index(contribution)

        crediting_examples.remove(crediting, contribution)
        assert not Contribution.objects.filter(pk=contribution.pk).exists()

    def test_make_creator_for_a_request(self, crediting):
        class Request:
            user = account()

        contribution = crediting_examples.make_creator(crediting, Request)

        assert contribution.level == ContributionLevel.MANAGE
        assert [r.uri for r in contribution.roles.all()] == [
            ARCHIVIST.replace("storage", "collection")
        ]

    def test_organization_reads(self, crediting):
        survey = OrganizationFactory()
        ada = crediting.add(account(), organization=survey)

        people = crediting_examples.credited_from(crediting, survey)
        assert [person.pk for person in people] == [ada.contributor.pk]
        crediting_examples.list_organization(crediting, survey)
        assert crediting_examples.offered_roles(crediting)

    def test_the_last_manager_is_kept(self, crediting):
        contribution = crediting.add(account(name="Ada Byron"))
        crediting.update(contribution, roles=[], level=ContributionLevel.MANAGE)

        assert crediting_examples.would_leave_no_manager(crediting, contribution)
        assert crediting_examples.error_codes(crediting, contribution) == [
            "last_manager"
        ]
        with pytest.raises(Exception) as refusal:
            crediting_examples.last_manager_refusal(crediting, contribution)
        assert refusal.value.code == "last_manager"

    def test_locked_and_unchanged(self, crediting):
        ada, grace = account(), account()
        survey = OrganizationFactory()

        crediting_examples.locked(crediting, ada, grace)
        contribution = crediting.add(PersonFactory(), organization=survey)
        crediting_examples.unchanged(crediting, contribution)

        assert Contribution.objects.filter(contributor=ada).exists()
        assert Contribution.objects.filter(contributor=grace).exists()
        assert contribution.affiliation == survey

    def test_ordering_and_citation(self, crediting, sample):
        crediting.add(account())

        people, cited = crediting_examples.ordering(sample)

        assert people.count() == 1
        assert cited.count() == 1

    def test_tab_addresses(self, crediting, sample):
        contribution = crediting.add(account())

        addresses = crediting_examples.tab_addresses(sample, contribution)

        assert addresses[0].endswith("/contributors/")
        assert addresses[2].endswith(f"/contributors/{contribution.pk}/edit/")

    def test_tab_helpers(self, sample):
        ada = account(first_name="Ada Augusta", last_name="Byron")

        levels = crediting_examples.level_choices(sample)
        assert [level["disabled"] for level in levels] == [True, False, False]
        assert crediting_examples.first_name_of(ada) == "Ada"
        assert crediting_examples.split_name() == {
            "first_name": "Ada Augusta",
            "last_name": "Byron",
        }
        assert crediting_examples.initials_of({"name": "Survey Office"}) == "SO"
        theirs = crediting_examples.affiliation_choices(ada)[0]
        assert theirs == []

    def test_role_and_portal_organization(self, sample):
        survey = OrganizationFactory(name="Geological Survey")

        found = crediting_examples.portal_organization(
            {"name": "geological survey", "ror": ""}
        )

        assert found == survey
        assert crediting_examples.role_by_slug().uri == ARCHIVIST


Type = Affiliation.MembershipType


def own(organization, person, kind=Type.OWNER):
    return Affiliation.objects.create(
        person=person, organization=organization, type=kind
    )


class TestManagingExamples:
    @pytest.fixture
    def survey(self):
        return OrganizationFactory(
            name="Geological Survey", synced_data={"domains": ["survey.example"]}
        )

    @pytest.fixture
    def owner(self, survey):
        person = account(name="Owner")
        own(survey, person)
        return person

    @pytest.fixture
    def managing(self, survey, owner):
        return Managing(survey, by=owner)

    def waiting_request(self, survey, person=None):
        return OrganizationRequest.objects.create(
            person=person or PersonFactory(),
            organization=survey,
            goes_to=OrganizationRequest.GoesTo.MANAGERS,
        )

    def test_start_takes_control_by_the_domain(self, survey):
        ada = account(name="Ada Byron")
        EmailAddress.objects.create(
            user=ada, email="ada@mail.survey.example", verified=True
        )

        request = managing_examples.start(survey, ada)

        assert request.status == OrganizationRequest.Status.APPROVED
        again = managing_examples.start(survey, ada)
        assert again == "You already manage Geological Survey."

    def test_the_route_and_the_request(self, survey):
        ada = account(name="Ada Byron")
        EmailAddress.objects.create(
            user=ada, email="ada@mail.survey.example", verified=True
        )
        managing = Managing(survey, by=ada)

        assert managing_examples.route_for(managing, ada) == "domain"
        assert managing_examples.route_fields(managing, ada)[1] == (
            "ada@mail.survey.example"
        )
        assert not managing_examples.has_waiting_request(managing, ada)
        request = managing_examples.take_control(managing, ada)
        assert request.position == "Librarian"
        assert isinstance(managing.route_for(ada), Route)

    def test_a_waiting_request_is_counted_and_decided(self, survey, managing):
        request = self.waiting_request(survey)
        declined = self.waiting_request(survey)

        assert managing_examples.people_waiting(managing) == 2
        assert isinstance(managing.people_waiting(), Waiting)
        assert managing_examples.waiting_fields(managing)[2] == 2
        assert managing_examples.approve_request(managing, request).status == (
            OrganizationRequest.Status.APPROVED
        )
        result = managing_examples.decline_request(managing, declined)
        assert result.decision_note == "Not on the staff page"

    def test_changing_people(self, survey, managing):
        pending = own(survey, account(), Type.PENDING)
        declined = own(survey, account(), Type.PENDING)
        removed = own(survey, account(), Type.MEMBER)
        promoted = own(survey, account(), Type.MEMBER)

        assert managing_examples.list_as_member(managing, pending).type == Type.MEMBER
        managing_examples.decline(managing, declined)
        managing_examples.remove(managing, removed)
        assert managing_examples.make_manager(managing, promoted).type == Type.ADMIN
        assert managing_examples.make_member(managing, promoted).type == Type.MEMBER
        assert not Affiliation.objects.filter(pk__in=[declined.pk, removed.pk])

    def test_handing_over_ownership(self, survey, owner, managing):
        administrator = own(survey, account(), Type.ADMIN)

        managing_examples.hand_over(managing, administrator)

        administrator.refresh_from_db()
        assert administrator.type == Type.OWNER

    def test_the_owner_cannot_be_changed_by_themselves(self, survey, owner):
        affiliation = Affiliation.objects.get(organization=survey, person=owner)

        refused = managing_examples.refused_change(
            Managing(survey, by=owner), affiliation
        )

        assert refused == "You cannot change your own standing."

    def test_helpers(self, survey, managing):
        member = own(survey, account(), Type.MEMBER)
        request = self.waiting_request(survey)

        managing_examples.changing(managing, member)
        assert Affiliation.objects.get(pk=member.pk).department == "Sediment lab"
        assert managing_examples.holds(managing, member)
        assert managing_examples.awaits(managing, request)
        managing_examples.refuse_unless(managing, True)
        with pytest.raises(ManagingRefused) as refused:
            managing_examples.refuse_unless(managing, False)
        assert str(refused.value) == "That request is decided."
        managing_examples.lock(managing)
        person = account()
        raised = managing_examples.raise_affiliation(managing, person)
        assert raised.type == Type.ADMIN

    def test_addresses_and_forms(self, survey):
        ada = account()

        address = managing_examples.people_page_address(survey)
        assert address.endswith(f"/manage/organizations/{survey.uuid}/people/")
        assert managing_examples.take_control_address(survey).endswith(
            f"/manage/organizations/{survey.uuid}/"
        )
        assert managing_examples.take_control_form() == ["position"]
        form = managing_examples.new_organization_form(ada)
        assert form.is_valid()
        assert form.save().name == "Core Library"
        assert managing_examples.new_organization_address().endswith(
            "/manage/organizations/new/"
        )

    def test_the_picker(self, survey, owner):
        ada = account()

        rows = managing_examples.organization_results(ada)
        assert [row["organization"] for row in rows] == [survey]
        facts, managed = managing_examples.picker_facts(ada, survey)
        assert managed is True
        assert facts.endswith("has managers")
        address = managing_examples.picker_address(ada, survey)
        assert address.endswith(f"parent=org%3A{survey.uuid}")
        assert managing_examples.registry_id_of(survey) is None

    def test_the_menu_entry_is_for_signed_in_people(self):
        request = RequestFactory().get("/")
        request.user = account()

        assert managing_examples.menu_check(request)


class TestIdentifyingExamples:
    ORCID_ID = "0000-0002-1825-0097"

    @pytest.fixture
    def ada(self):
        return account()

    @pytest.fixture
    def orcid_account(self, ada):
        from allauth.socialaccount.models import SocialAccount

        return SocialAccount.objects.create(
            user=ada, provider="orcid", uid=self.ORCID_ID
        )

    def test_start_links_the_id_the_person_signed_in_with(self, ada, orcid_account):
        assert identifying_examples.start(ada) == self.ORCID_ID

    def test_formats_and_the_forms_of_a_value(self):
        assert identifying_examples.formats() == "A-1234-2008"
        assert identifying_examples.normalise() == "A-1234-2008"
        assert identifying_examples.shown() == "0000 0001 2345 6789"
        assert len(identifying_examples.offered_types()) == 2

    def test_linking_and_unlinking(self, ada, orcid_account):
        assert identifying_examples.orcid_account(ada) == orcid_account
        assert identifying_examples.orcid(ada) is None

        identifying_examples.link_orcid(ada, orcid_account)
        assert identifying_examples.orcid(ada) == self.ORCID_ID
        assert identifying_examples.holder_of(account()).related == ada
        assert identifying_examples.holder_of(ada) is None

        identifying_examples.unlink_orcid(ada, orcid_account)
        assert identifying_examples.orcid(ada) is None

    def test_saving_other_identifiers(self, ada):
        identifying_examples.save_other_identifiers(ada)

        rows = identifying_examples.other_identifiers(ada)
        assert [row.value for row in rows] == ["A-1234-2008"]

    def test_the_receivers_do_what_the_signals_do(self, ada, orcid_account):
        from allauth.socialaccount.models import SocialLogin

        login = SocialLogin(user=ada, account=orcid_account)

        identifying_examples.connect_receiver(login)
        assert identifying_examples.orcid(ada) == self.ORCID_ID
        identifying_examples.disconnect_receiver(orcid_account)
        assert identifying_examples.orcid(ada) is None


class TestAffiliatingExamples:
    @pytest.fixture
    def survey(self):
        return OrganizationFactory(
            name="Geological Survey", synced_data={"domains": ["survey.example"]}
        )

    @pytest.fixture
    def ada(self):
        person = account(name="Ada Byron")
        EmailAddress.objects.create(
            user=person, email="ada@mail.survey.example", verified=True
        )
        return person

    def test_start_affiliates_and_refuses_a_second_time(self, ada, survey):
        first = affiliating_examples.start(ada, survey)

        assert first.type == Type.MEMBER
        assert first.is_primary
        assert first.department == "Sediment lab"
        assert affiliating_examples.start(ada, survey) == (
            "You are already affiliated with Geological Survey."
        )

    def test_the_address_at_an_organization(self, ada, survey):
        assert affiliating_examples.has_confirmed_email_at(ada, survey)
        assert affiliating_examples.confirmed_email_at(ada, survey) == (
            "ada@mail.survey.example"
        )
        assert affiliating_examples.domains(survey) == ["survey.example"]
        assert affiliating_examples.has_email_at(survey)

    def test_a_person_without_a_manager_starts_as_a_member(self, survey):
        grace = account()

        affiliation = affiliating_examples.affiliate(grace, survey)

        assert affiliation.type == Type.MEMBER

    def test_a_managed_organization_holds_a_new_person_pending(self, survey):
        own(survey, account())

        affiliation = affiliating_examples.affiliate(account(), survey)

        assert affiliation.type == Type.PENDING
        assert affiliating_examples.managers(survey).count() == 1

    def test_create_organization_makes_the_person_the_owner(self, ada):
        organization = affiliating_examples.create_organization(ada)

        assert organization.name == "Core Library"
        assert ada.affiliations.get(organization=organization).type == Type.OWNER

    def test_end_make_primary_and_remove(self, ada, survey):
        other = OrganizationFactory()
        first = own(survey, ada, Type.MEMBER)
        second = own(other, ada, Type.MEMBER)

        affiliating_examples.make_primary(ada, second)
        affiliating_examples.require_theirs(ada, second)
        affiliating_examples.require_changeable(ada, second)
        affiliating_examples.end(ada, second)
        affiliating_examples.remove(ada, first)

        second.refresh_from_db()
        assert second.end_date is not None
        assert not second.is_primary
        assert not Affiliation.objects.filter(pk=first.pk).exists()

    def test_an_owner_is_told_to_hand_over(self, ada, survey):
        owned = own(survey, ada)

        refused = affiliating_examples.refused_removal(ada, owned)

        assert refused == (
            "You own Geological Survey. Hand it on to somebody else before you "
            "remove your affiliation."
        )


class TestAffiliationExamples:
    def test_start_creates_the_primary_member(self):
        ada, survey = account(name="Ada Byron"), OrganizationFactory()

        affiliation = affiliation_examples.start(ada, survey)

        assert (affiliation.type, affiliation.is_primary) == (Type.MEMBER, True)
        assert affiliation_examples.fields(ada) == (1, True)
        assert affiliation_examples.text(affiliation) == (f"Ada Byron - {survey.name}")

    def test_membership_types_and_dates(self):
        grace = account(name="Grace Hopper")
        survey = OrganizationFactory()
        Affiliation.objects.create(
            person=grace,
            organization=survey,
            type=Type.MEMBER,
            start_date="2015",
            end_date="2019-05",
        )

        verified, label = affiliation_examples.membership_types()

        assert label == "Owner"
        assert list(verified) == [Affiliation.objects.get(person=grace)]
        assert affiliation_examples.display_dates(grace) == ("2015", "May 2019")

    def test_clean_refuses_a_second_affiliation_and_save_keeps_one_primary(self):
        ada, survey, other = account(), OrganizationFactory(), OrganizationFactory()
        first = affiliation_examples.start(ada, survey)
        second = Affiliation(person=ada, organization=other, type=Type.MEMBER)
        duplicate = Affiliation(person=ada, organization=survey, type=Type.MEMBER)

        with pytest.raises(Exception) as refused:
            affiliation_examples.clean(duplicate)
        affiliation_examples.save(second)

        assert "organization" in refused.value.message_dict
        first.refresh_from_db()
        assert not first.is_primary
        assert affiliation_examples.primary(ada) == second

    def test_the_queryset_methods(self):
        survey = OrganizationFactory()
        owner = Affiliation.objects.create(
            person=account(), organization=survey, type=Type.OWNER
        )
        admin = Affiliation.objects.create(
            person=account(), organization=survey, type=Type.ADMIN
        )
        gone = Affiliation.objects.create(
            person=account(),
            organization=survey,
            type=Type.OWNER,
            end_date="2020",
        )

        assert list(affiliation_examples.owners(survey)) == [owner]
        assert set(affiliation_examples.managers(survey)) == {owner, admin}
        assert list(affiliation_examples.past(survey)) == [gone]
        assert gone not in affiliation_examples.current(survey)


def claiming_candidates(person):
    from fairdm.contrib.contributors.services.matching import candidates_for

    return candidates_for(person)


class TestProfileClaimingExamples:
    ORCID_ID = "0000-0002-1825-0097"

    @pytest.fixture(autouse=True)
    def mandatory(self, settings):
        settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"

    @pytest.fixture
    def ghost(self):
        from fairdm.contrib.contributors.models import Person

        ghost = Person.objects.create_unclaimed(first_name="A.", last_name="Byron")
        ghost.email = "ada@survey.example"
        ghost.save(update_fields=["email"])
        return ghost

    @pytest.fixture
    def orcid_app(self):
        from allauth.socialaccount.models import SocialApp
        from django.contrib.sites.models import Site

        app = SocialApp.objects.create(provider="orcid", name="ORCID", client_id="x")
        app.sites.add(Site.objects.get_current())
        return app

    @pytest.fixture
    def ada(self):
        return account(name="Ada Byron")

    @pytest.fixture
    def request_with_session(self):
        request = RequestFactory().post(
            "/accounts/signup/", {"email": "ada@survey.example"}
        )
        request.session = {}
        return request

    def social_login(self, user, uid=None):
        from allauth.socialaccount.models import SocialAccount, SocialLogin

        return SocialLogin(
            user=user,
            account=SocialAccount(
                provider="orcid",
                uid=uid or self.ORCID_ID,
                extra_data={"orcid-identifier": {"path": uid or self.ORCID_ID}},
            ),
        )

    def test_start_joins_the_profile_to_the_account(self, ada, ghost):
        kept = claiming_examples.start(ada, ghost)

        assert kept == ada
        assert "A. Byron" in ada.alternative_names

    def test_the_claim_routes(self, ada, ghost, orcid_app):
        claimed = claiming_examples.claim_via_email(ghost)

        assert claimed.is_claimed
        assert claiming_examples.claiming_error(ghost) == (
            "This profile has already been claimed."
        )
        orcid_ghost = PersonFactory(is_claimed=False)
        login = self.social_login(orcid_ghost, uid="0000-0001-2345-6789")
        assert claiming_examples.claim_via_orcid(orcid_ghost, login).is_claimed

    def test_tokens_and_joining(self, ada, ghost):
        token = claiming_examples.generate_claim_token(ghost)

        assert claiming_examples.validate_claim_token(token) == ghost
        assert claiming_examples.claim_via_token(token, ada) == ada
        other = PersonFactory(is_claimed=False)
        assert claiming_examples.join_profile(ada, other) == ada

    def test_merging(self, ada, ghost):
        superuser = PersonFactory(is_superuser=True, is_staff=True)
        request = RequestFactory().get("/")
        request.user = superuser

        assert claiming_examples.may_merge_away(ghost, request)
        assert claiming_examples.merge_persons(ada, ghost, superuser) == ada
        accounts, roles, requests = claiming_examples.merge_refusals()
        assert "only a superuser" in accounts
        assert "portal role" in roles
        assert "request waiting" in requests

    def test_matching(self, ada, ghost):
        assert claiming_examples.candidates_for(ada) == [ghost]
        assert claiming_examples.name_match() == ("exact", "loose")
        assert claiming_examples.fold() == "ada lovelace-byron"
        assert claiming_examples.name_parts() == ("ada", "byron")
        assert "Ada Byron" in claiming_examples.names_of(ada)
        assert claiming_examples.main_organization(ghost) == ""
        assert claiming_examples.organizations_of(ghost) == set()
        twin = PersonFactory(name=ghost.name)
        found = claiming_examples.find_duplicate_candidates(ghost)
        assert [row["person"] for row in found] == [twin]

    def test_candidate_fields(self, ada, ghost):
        [candidate] = claiming_candidates(ada)

        evidence, match, same, strong, rank, badges = claiming_examples.candidate(
            candidate
        )

        assert (evidence, match, strong, rank) == ("name", "loose", False, 2)
        assert same is False
        assert badges

    def test_joining_and_asking(self, ada, ghost, sample):
        Crediting(sample).add(ghost)
        [candidate] = claiming_candidates(ada)

        assert claiming_examples.credits_of(ghost)["hidden"] == 0
        assert str(sample) in claiming_examples.summary_of(ghost)
        claim = claiming_examples.ask(ada, candidate)
        assert claim.note == "I was credited as A. Byron"

    def test_a_strong_match_joins(self, ada, ghost):
        from fairdm.contrib.contributors.services.matching import Candidate

        strong = Candidate(
            profile=ghost, evidence=Candidate.EMAIL, match=None, same_organization=False
        )

        claim = claiming_examples.join(ada, strong)

        assert claim.status == "approved"

    def test_invitations(self, ghost, ada, request_with_session):
        manager = community_manager()

        invitation = claiming_examples.invite(ghost, manager, request_with_session)

        assert claiming_examples.is_open(invitation)
        assert claiming_examples.can_change_answer(invitation)
        claiming_examples.send(invitation, request_with_session)
        claiming_examples.answer(invitation)
        invitation.refresh_from_db()
        assert invitation.answer == "not-me"
        assert claiming_examples.masked() == "a…@survey.example"
        assert claiming_examples.invitation_refused(
            ada, manager, request_with_session
        ) == ("This profile already belongs to an account.")

    def test_the_account_adapter(self, ghost, request_with_session):
        from waffle.testutils import override_switch

        with override_switch("allow_signup", active=True):
            assert claiming_examples.is_open_for_signup(request_with_session)
        taken = claiming_examples.new_user(request_with_session)
        assert taken == ghost
        assert claiming_examples.credited_profile() == ghost
        assert claiming_examples.profile_to_take_over(request_with_session) == ghost
        assert claiming_examples.signup_redirect_url(request_with_session).endswith(
            "/welcome/name/"
        )
        assert claiming_examples.signed_up_signal() is not None

    def test_the_pending_password_and_the_receivers(self, ghost, request_with_session):
        from fairdm.contrib.contributors.adapters import PENDING_SIGN_UP

        request_with_session.session[PENDING_SIGN_UP] = {
            "pk": ghost.pk,
            "email": ghost.email,
            "password": "pbkdf2_sha256$kept",
        }

        claiming_examples.apply_pending_password(request_with_session, ghost)
        ghost.refresh_from_db()
        assert ghost.password == "pbkdf2_sha256$kept"
        confirmed = EmailAddress.objects.create(
            user=ghost, email=ghost.email, verified=True
        )
        claiming_examples.handle_email_confirmed(request_with_session, confirmed)
        ghost.refresh_from_db()
        assert ghost.is_claimed
        claiming_examples.send_password_reset_mail(ghost)

    def test_a_verified_sign_up_is_claimed(self, ghost, request_with_session):
        EmailAddress.objects.create(user=ghost, email=ghost.email, verified=True)

        claiming_examples.claim_verified_sign_up(request_with_session, ghost)

        ghost.refresh_from_db()
        assert ghost.is_claimed

    def test_the_social_adapter(self, ghost, request_with_session):
        from waffle.testutils import override_switch

        ghost.identifiers.create(type_id=ORCID, value=self.ORCID_ID)
        login = self.social_login(PersonFactory.build(name="Ada Byron"))

        assert claiming_examples.get_db_user_by_orcid() == ghost
        assert claiming_examples.is_provider(login)
        assert claiming_examples.signup_initial_data(login)["name"] == "Ada Byron"
        with override_switch("allow_signup", active=True):
            assert claiming_examples.social_is_open_for_signup(
                request_with_session, login
            )
        populated = claiming_examples.populate_user(request_with_session, login)
        assert populated is not None

    def test_an_orcid_sign_in_claims_the_holder(
        self, ghost, request_with_session, orcid_app
    ):
        from allauth.core.exceptions import ImmediateHttpResponse

        ghost.identifiers.create(type_id=ORCID, value=self.ORCID_ID)
        request_with_session.user = AnonymousUser()
        login = self.social_login(PersonFactory.build())
        login.provider = orcid_app.get_provider(request_with_session)
        login.state = {}

        with pytest.raises(ImmediateHttpResponse):
            claiming_examples.pre_social_login(request_with_session, login)

        ghost.refresh_from_db()
        assert ghost.is_claimed

    def test_the_orcid_addresses_answer_404_without_an_application(self):
        from allauth.socialaccount.models import SocialApp

        def missing(request):
            raise SocialApp.DoesNotExist

        from fairdm.contrib.contributors.views.orcid import (
            not_found_without_application,
        )

        with pytest.raises(Http404):
            not_found_without_application(missing)(RequestFactory().get("/"))
        assert callable(claiming_examples.wrapped_orcid_view())
        assert callable(claiming_examples.orcid_addresses())

    def test_what_waits_and_the_audit_log(self, ada, ghost):
        claiming_examples.log_claiming_event(ghost, ada)

        assert list(claiming_examples.waiting_claims()) == []
        assert list(claiming_examples.waiting_invitations()) == []
        assert list(claiming_examples.waiting_requests()) == []
        assert claiming_examples.claim_methods() == ("orcid", "ORCID Social Login")
        assert claiming_examples.for_person(ghost).count() == 1
        assert claiming_examples.by_method().count() == 0
        assert claiming_examples.recent().count() == 1
        assert claiming_examples.failures().count() == 0
