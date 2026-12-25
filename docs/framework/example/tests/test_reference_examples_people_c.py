"""The examples on the onboarding, review, legal, lookup and transform reference pages run."""

from pathlib import Path
from unittest import mock

import pytest
from django.contrib.auth.models import Group, Permission
from django.utils.module_loading import import_string
from django.views.generic import TemplateView
from reference import (
    legal_documents,
    onboarding_steps,
    orcid_and_ror_lookups,
    review_requests,
    transforms,
)

from fairdm.contrib.contributors.models import (
    Affiliation,
    OrganizationRequest,
    Person,
)
from fairdm.contrib.contributors.services import registries
from fairdm.contrib.contributors.services.matching import Candidate
from fairdm.contrib.onboarding.joining import ask
from fairdm.contrib.onboarding.models import Invitation, Onboarding, ProfileClaim
from fairdm.contrib.onboarding.reviewing import OWN_CLAIM_REFUSAL
from fairdm.contrib.onboarding.views import StepView
from fairdm.core.vocabularies import ORCID, RESEARCHER_ID
from fairdm.factories import (
    ContributorIdentifierFactory,
    OrganizationFactory,
    PersonFactory,
)
from fairdm.portal_roles import PortalRoles

pytestmark = pytest.mark.django_db

EXAMPLE = Path(__file__).resolve().parents[1]
LOCMEM = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}


def account(**given):
    """A person who can sign in."""
    return PersonFactory(is_claimed=True, password="x", **given)


def community_manager():
    person = account()
    person.groups.add(Group.objects.get(name=PortalRoles.COMMUNITY_MANAGER.name))
    return person


def ghost():
    return Person.objects.create_unclaimed(first_name="Jane", last_name="Doe")


def asked(person, profile):
    return ask(person, Candidate(profile=profile, evidence=Candidate.NAME), "me")


class TestOnboardingStepsExamples:
    def test_the_steps_are_listed_in_order(self):
        assert onboarding_steps.step_keys() == [
            "name",
            "affiliations",
            "identifiers",
            "profiles",
            "about",
            "confirm",
        ]

    def test_a_step_of_your_own_has_the_defaults(self):
        step = onboarding_steps.declare_step()

        assert (step.key, str(step.label), step.url_name) == (
            "loans",
            "Lending",
            "onboarding:loans",
        )
        assert (step.required, step.skippable, step.citable) == (False, True, False)

    def test_every_step_has_the_address_the_page_lists(self):
        assert onboarding_steps.step_addresses() == {
            "name": "/welcome/name/",
            "affiliations": "/welcome/where-you-work/",
            "identifiers": "/welcome/personal-identifiers/",
            "profiles": "/welcome/is-this-you/",
            "about": "/welcome/about-you/",
            "confirm": "/welcome/confirm/",
        }
        assert onboarding_steps.step_address() == "/welcome/name/"

    def test_a_step_view_extends_step_view(self):
        view = onboarding_steps.LoansStepView()

        assert issubclass(onboarding_steps.LoansStepView, StepView)
        assert (view.step_key, view.needs_name) == ("loans", True)
        assert view.position() is None

    def test_the_identity_context_comes_before_the_view_it_extends(self):
        mro = onboarding_steps.LoansIdentityView.__mro__

        assert mro.index(onboarding_steps.views.IdentityContext) < mro.index(
            TemplateView
        )

    def test_skipping_a_step_records_it_in_both_lists(self):
        record = onboarding_steps.skip_identifiers(account(name="Ada Byron"))

        assert (record.done, record.skipped) == (["identifiers"], ["identifiers"])

    def test_progress_lists_what_is_left(self):
        ada = account(name="Ada Byron")
        Onboarding.objects.start(ada).mark("name")

        status = onboarding_steps.progress(ada)

        assert (status["done"], status["total"], status["waiting"]) == (1, 4, 0)
        assert [part["label"] for part in status["parts"]] == [
            "Link your ORCID iD",
            "Add where you work",
            "Confirm your profile",
        ]

    def test_an_invitation_has_its_address(self):
        invitation = Invitation.objects.create(profile=ghost(), email="j@x.example")

        assert onboarding_steps.invitation_address(invitation) == (
            f"/invitation/{invitation.token}/"
        )

    def test_the_route_is_read_from_the_record(self):
        ada = account()
        record = Onboarding.objects.start(ada)
        record.route = Onboarding.Route.ORCID
        record.save()

        assert onboarding_steps.how_the_person_joined(
            Person.objects.get(pk=ada.pk)
        ) == ("orcid")

    def test_the_identifier_form_cleans_the_value(self):
        value = onboarding_steps.identifier_value(account(), RESEARCHER_ID)

        assert value == "A-1234-2008"

    def test_the_picker_offers_a_typed_name_as_a_new_organization(self):
        row = onboarding_steps.new_organization_row(account(name="Ada Byron"))

        assert row["name"] == "Geological"

    def test_the_middleware_setting_names_classes_that_import(self):
        assert [import_string(path) for path in onboarding_steps.MIDDLEWARE]


class TestReviewRequestsExamples:
    def test_a_waiting_claim_is_approved(self):
        manager = community_manager()
        claim = asked(account(name="Ada Byron"), ghost())

        assert review_requests.decide_waiting_claim(manager) is None

        claim.refresh_from_db()
        assert (claim.status, claim.decided_by) == (
            ProfileClaim.Status.APPROVED,
            manager,
        )

    def test_a_manager_cannot_decide_their_own_claim(self):
        manager = community_manager()
        asked(manager, ghost())

        message = review_requests.decide_waiting_claim(manager)

        assert message == str(OWN_CLAIM_REFUSAL)
        assert message == (
            "This is your own claim, so another Community Manager decides it."
        )

    def test_the_review_page_has_its_address(self):
        assert review_requests.review_address() == "/review/requests/"

    def test_the_decline_form_keeps_the_reason(self):
        claim = asked(account(name="Ada Byron"), ghost())

        assert review_requests.decline_reason(claim) == "Different person"

    def test_a_request_to_the_community_is_approved(self):
        survey = OrganizationFactory(name="Geological Survey")
        person = account()
        request = OrganizationRequest.objects.create(
            person=person,
            organization=survey,
            goes_to=OrganizationRequest.GoesTo.COMMUNITY,
        )

        decided = review_requests.decide_request(community_manager(), request)

        assert decided.status == OrganizationRequest.Status.APPROVED
        assert person.affiliations.get().type == Affiliation.MembershipType.OWNER

    def test_withholding_a_name_and_restoring_it(self):
        jane = ghost()

        restored = review_requests.withhold_and_restore(jane, community_manager())

        assert restored.name == "Jane Doe"


class TestLegalDocumentsExamples:
    def test_publishing_the_terms_puts_them_in_force(self):
        terms = legal_documents.publish_terms()

        assert terms.current.number.endswith(".1")
        assert terms.current.status == "current"
        assert legal_documents.terms_address() == "/legal/terms-of-use/"

    def test_an_outstanding_document_is_listed_for_a_person(self):
        terms = legal_documents.publish_terms()

        assert list(legal_documents.enforced_outstanding(account())) == [terms]

    def test_a_published_version_is_refused_a_second_time(self):
        terms = legal_documents.publish_terms()
        draft = terms.versions.create(markdown="# Terms of use\n\nChanged.")

        assert legal_documents.publish_refused(draft, account()) is None
        assert legal_documents.publish_refused(draft, account()) == (
            "This version has already been published."
        )

    def test_the_permission_to_skip_the_agreement_is_asked_of_the_user(self):
        person = account()
        assert not legal_documents.may_skip_agreement(person)

        person.user_permissions.add(Permission.objects.get(codename="skip_agreement"))

        assert legal_documents.may_skip_agreement(Person.objects.get(pk=person.pk))

    def test_the_exempt_addresses_keep_the_hijack_entry(self):
        namespace = {"MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS": ["/hijack/"]}

        exec((EXAMPLE / "loans" / "exempt_urls.py").read_text(), namespace)  # noqa: S102

        assert namespace["MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS"] == [
            "/hijack/",
            "/loan-policy/",
        ]


def respond(body, status=200):
    response = mock.Mock(status_code=status)
    response.json.return_value = body
    return response


def search_body():
    return {
        "num-found": 1,
        "expanded-result": [
            {
                "orcid-id": "0000-0002-1825-0097",
                "given-names": "Ada",
                "family-names": "Byron",
                "institution-name": ["Geological Survey"],
            }
        ],
    }


def ror_body():
    return {
        "id": "https://ror.org/02mhbdp94",
        "status": "active",
        "names": [{"value": "Geological Survey", "types": ["ror_display"]}],
        "types": ["government"],
        "locations": [],
        "links": [],
        "domains": [],
    }


@pytest.fixture
def registry_answers(settings):
    settings.CACHES = LOCMEM

    def get(address, **kwargs):
        if "expanded-search" in address:
            return respond(search_body())
        if "ror.org" in address:
            return respond(ror_body())
        return respond({"expanded-result": None, "num-found": 0})

    with mock.patch.object(registries.requests, "get", get):
        yield


class TestOrcidAndRorLookupsExamples:
    def test_a_search_and_a_fetch_make_profiles(self, registry_answers):
        person, organization = orcid_and_ror_lookups.find_and_make_profiles()

        assert (person.name, organization.name) == ("Ada Byron", "Geological Survey")
        assert person.identifiers.get().value == "0000-0002-1825-0097"
        assert organization.identifiers.get().value == "02mhbdp94"

    def test_the_orcid_id_is_read_from_its_address(self):
        assert orcid_and_ror_lookups.orcid_id_in_address() == "0000-0002-1825-0097"

    def test_a_grid_id_is_resolved_through_ror(self, registry_answers):
        body = {"number_of_results": 1, "items": [ror_body()]}

        with mock.patch.object(
            registries.requests, "get", lambda *a, **k: respond(body)
        ):
            assert orcid_and_ror_lookups.resolve_grid_id() == "02mhbdp94"

    def test_the_limits_are_the_ones_the_page_lists(self):
        assert orcid_and_ror_lookups.limits() == (10, 60)

    def test_a_search_is_counted_against_the_person(self, settings):
        from django.core.cache import cache

        settings.CACHES = LOCMEM
        cache.clear()
        ada = account()

        for _ in range(registries.SEARCHES_PER_MINUTE):
            orcid_and_ror_lookups.count_a_search(ada)

        with pytest.raises(registries.SearchLimitReached):
            orcid_and_ror_lookups.count_a_search(ada)
        cache.clear()

    def test_a_registry_that_cannot_be_asked_gives_none(self, registry_answers):
        failing = mock.Mock(side_effect=registries.requests.ConnectionError)

        with mock.patch.object(registries.requests, "get", failing):
            assert orcid_and_ror_lookups.fetch_or_none("02mhbdp94") is None

    def test_a_malformed_identifier_is_refused_before_any_request(self):
        assert orcid_and_ror_lookups.fetch_or_none("not an id") is None


class TestTransformsExamples:
    def make_ada(self):
        ada = account(name="Ada Byron", first_name="Ada", last_name="Byron")
        ContributorIdentifierFactory(
            related=ada, type=ORCID, value="0000-0002-1825-0097"
        )
        return ada

    def test_datacite_names_a_person(self):
        assert transforms.datacite_name_type(self.make_ada()) == "Personal"

    def test_a_nested_value_is_read_by_its_path(self):
        assert transforms.read_nested_value() == "Ada"

    def test_datacite_imports_an_organization(self):
        organization = transforms.import_organization()

        assert organization.is_organization
        assert organization.name == "Geological Survey"

    def test_schema_org_names_an_organization(self):
        survey = OrganizationFactory(name="Geological Survey")

        assert transforms.schema_org_type(survey) == "Organization"

    def test_csl_json_gives_the_names(self):
        author = transforms.csl_json_author(self.make_ada())

        assert (author["given"], author["family"]) == ("Ada", "Byron")

    def test_a_person_is_made_from_an_orcid_record(self):
        body = {
            "orcid-identifier": {"path": "0000-0002-1825-0097"},
            "person": {
                "name": {
                    "given-names": {"value": "Josiah"},
                    "family-name": {"value": "Carberry"},
                    "credit-name": None,
                },
                "biography": None,
                "other-names": {"other-name": []},
                "researcher-urls": {"researcher-url": []},
            },
        }

        with mock.patch.object(
            registries.requests, "get", lambda *a, **k: respond(body)
        ):
            person, created = transforms.get_or_create_person()

        assert (person.name, created) == ("Josiah Carberry", True)

    def test_an_organization_is_made_from_a_ror_record(self):
        record = {
            "id": "https://ror.org/02mhbdp94",
            "names": [{"value": "Geological Survey", "types": ["ror_display"]}],
            "locations": [],
            "links": [],
        }

        with mock.patch.object(
            registries.requests, "get", lambda *a, **k: respond(record)
        ):
            organization, created, bare = transforms.get_or_create_organization()

        assert (organization.name, created, bare) == (
            "Geological Survey",
            True,
            "02mhbdp94",
        )

    def test_the_format_function_wraps_the_transform(self):
        ada = self.make_ada()

        assert transforms.csl_json_of(ada) == transforms.csl_json_author(ada)
