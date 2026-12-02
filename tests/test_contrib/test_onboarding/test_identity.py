"""Tests for the Your identity page of the Account Center."""

import pytest
from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount, SocialApp
from bs4 import BeautifulSoup
from django.contrib.messages import get_messages
from django.contrib.sites.models import Site
from django.core.exceptions import ValidationError
from django.urls import reverse

from fairdm.contrib.contributors.models import ContributorIdentifier, Organization
from fairdm.core.vocabularies import ISNI, ORCID, RESEARCHER_ID
from fairdm.factories import (
    AffiliationFactory,
    ContributorIdentifierFactory,
    OrganizationFactory,
    PersonFactory,
)

pytestmark = pytest.mark.django_db

URL = "onboarding:identity"
ORCID_ID = "0000-0002-1825-0097"


@pytest.fixture
def person(client):
    """A signed-in person with a password."""
    person = PersonFactory()
    person.set_password("a-long-passphrase-1")
    person.save()
    client.force_login(person)
    return person


@pytest.fixture
def orcid_app(db):
    """An ORCID application registered for the current site."""
    app = SocialApp.objects.create(
        provider="orcid", name="ORCID", client_id="id", secret="secret"
    )
    app.sites.add(Site.objects.get_current())
    return app


def open_page(client):
    """Return the response of the page and its parsed markup."""
    response = client.get(reverse(URL))
    return response, BeautifulSoup(response.content, "html.parser")


def rows_post(*rows, **changes):
    """Return the identifier rows' data for `rows`, each a (type, value) pair."""
    data = {"ids-TOTAL_FORMS": str(len(rows)), "ids-INITIAL_FORMS": "0"}
    for index, (type_, value) in enumerate(rows):
        data[f"ids-{index}-type"] = type_
        data[f"ids-{index}-value"] = value
    data.update(changes)
    return data


def held_by(person):
    """Return what the person holds of the offered types as a dict."""
    return {
        row.type_id: row.value
        for row in ContributorIdentifier.objects.filter(
            related=person, type_id__in=[RESEARCHER_ID, ISNI]
        )
    }


def confirm(person, address, *, verified=True, primary=False):
    """Give the person an email address."""
    return EmailAddress.objects.create(
        user=person, email=address, verified=verified, primary=primary
    )


class TestIdentityPageOpens:
    def test_a_signed_out_visitor_is_sent_to_sign_in(self, client):
        response = client.get(reverse(URL))

        assert response.status_code == 302
        assert "login" in response.url

    def test_it_sits_at_the_identity_address_of_the_account_center(self):
        assert reverse(URL) == "/account-center/identity/"

    def test_a_person_opens_it_with_the_formset_and_the_context(self, client, person):
        response, soup = open_page(client)

        assert response.status_code == 200
        assert response.context["has_password"] is True
        assert response.context["ids"].prefix == "ids"
        assert soup.select_one("form#identifiers") is not None


class TestIdentityOrcidPanel:
    def test_not_linked_it_offers_to_sign_in_to_orcid(self, client, person, orcid_app):
        response, soup = open_page(client)

        assert response.context["orcid"] is None
        assert soup.select_one("#orcid form[data-orcid-sign-in]") is not None
        assert soup.select_one("#orcid [data-orcid-linked]") is None

    def test_linked_it_shows_the_iD(self, client, person, orcid_app):
        SocialAccount.objects.create(user=person, provider="orcid", uid=ORCID_ID)
        ContributorIdentifierFactory(related=person, type=ORCID, value=ORCID_ID)

        response, soup = open_page(client)

        assert response.context["orcid"] == ORCID_ID
        assert soup.select_one("#orcid [data-orcid-linked]") is not None
        assert soup.select_one(f'#orcid a[href="https://orcid.org/{ORCID_ID}"]')

    def test_without_an_orcid_application_it_says_it_is_unavailable(
        self, client, person
    ):
        response, soup = open_page(client)

        assert response.context["orcid_available"] is False
        assert soup.select_one("#orcid [data-orcid-unavailable]") is not None


class TestWaysToSignIn:
    def test_with_a_password_it_leads_to_change_it(self, client, person):
        soup = open_page(client)[1]

        link = soup.select_one(
            f'#sign-in a[href="{reverse("account_change_password")}"]'
        )
        assert link is not None
        assert (
            soup.select_one(f'#sign-in a[href="{reverse("account_set_password")}"]')
            is None
        )

    def test_without_a_password_it_leads_to_set_one(self, client, person):
        person.set_unusable_password()
        person.save()
        client.force_login(person)

        response, soup = open_page(client)

        assert response.context["has_password"] is False
        assert soup.select_one(f'#sign-in a[href="{reverse("account_set_password")}"]')
        assert (
            soup.select_one(f'#sign-in a[href="{reverse("account_change_password")}"]')
            is None
        )

    def test_another_linked_account_is_listed_with_a_link_to_the_connections_page(
        self, client, person, orcid_app
    ):
        SocialAccount.objects.create(user=person, provider="orcid", uid=ORCID_ID)
        other = SocialAccount.objects.create(user=person, provider="github", uid="42")
        SocialAccount.objects.create(user=PersonFactory(), provider="github", uid="43")

        response, soup = open_page(client)

        assert list(response.context["other_accounts"]) == [other]
        connections = reverse("socialaccount_connections")
        assert soup.select_one(f'#sign-in li a[href="{connections}"]') is not None


class TestEmailAddresses:
    def test_the_primary_address_comes_first_with_its_state(self, client, person):
        confirm(person, "b@example.net", verified=False)
        confirm(person, "a@example.net", verified=True, primary=True)

        response, soup = open_page(client)

        rows = response.context["email_rows"]
        assert [row["email"].email for row in rows] == [
            "a@example.net",
            "b@example.net",
        ]
        assert [row["email"].primary for row in rows] == [True, False]
        assert [row["email"].verified for row in rows] == [True, False]
        assert len(soup.select("#emails li")) == 2
        assert soup.select_one(f'#emails a[href="{reverse("account_email")}"]')

    def test_an_address_at_a_current_organization_shows_it(self, client, person):
        organization = OrganizationFactory(synced_data={"domains": ["example.org"]})
        elsewhere = OrganizationFactory(synced_data={"domains": ["other.org"]})
        AffiliationFactory(person=person, organization=organization)
        AffiliationFactory(person=person, organization=elsewhere)
        confirm(person, "me@mail.example.org", primary=True)

        response, soup = open_page(client)

        (row,) = response.context["email_rows"]
        assert row["orgs"] == [organization]
        assert soup.select_one(f'#emails [data-organization="{organization.pk}"]')
        assert soup.select_one(f'#emails [data-organization="{elsewhere.pk}"]') is None

    def test_an_ended_affiliation_shows_nothing(self, client, person):
        organization = OrganizationFactory(synced_data={"domains": ["example.org"]})
        AffiliationFactory(
            person=person, organization=organization, end_date="2020-01-01"
        )
        confirm(person, "me@example.org", primary=True)

        response, _soup = open_page(client)

        assert response.context["email_rows"][0]["orgs"] == []

    def test_two_addresses_and_one_organization_read_the_domains_once(
        self, client, person, monkeypatch
    ):
        organization = OrganizationFactory(synced_data={"domains": ["example.org"]})
        AffiliationFactory(person=person, organization=organization)
        confirm(person, "a@example.org", primary=True)
        confirm(person, "b@example.org")
        reads = []
        real = Organization.domains

        def counted(self):
            reads.append(self.pk)
            return real(self)

        monkeypatch.setattr(Organization, "domains", counted)

        client.get(reverse(URL))

        assert reads == [organization.pk]


class TestIdentifierRowsSave:
    def test_valid_rows_are_saved_with_a_message_and_a_redirect_to_the_rows(
        self, client, person
    ):
        response = client.post(reverse(URL), rows_post((RESEARCHER_ID, "A-1234-2008")))

        assert response.status_code == 302
        assert response.url == reverse(URL) + "#identifiers"
        assert held_by(person) == {RESEARCHER_ID: "A-1234-2008"}
        assert [m.level_tag for m in get_messages(response.wsgi_request)] == ["success"]

    def test_refused_rows_show_the_page_again_with_what_was_typed(self, client, person):
        other = PersonFactory()
        ContributorIdentifierFactory(
            related=other, type_id=RESEARCHER_ID, value="A-1234-2008"
        )

        response = client.post(reverse(URL), rows_post((RESEARCHER_ID, "A-1234-2008")))
        soup = BeautifulSoup(response.content, "html.parser")

        assert response.status_code == 200
        assert held_by(person) == {}
        assert response.context["ids"].is_bound
        assert not response.context["ids"].is_valid()
        typed = soup.select_one('[name="ids-0-value"]')
        assert typed.get("value") == "A-1234-2008"

    def test_a_save_that_is_refused_shows_the_reason(self, client, person, monkeypatch):
        def refuse(self, rows):
            raise ValidationError("Another profile holds one of these.")

        monkeypatch.setattr(
            "fairdm.contrib.contributors.services.identifying.Identifying."
            "save_other_identifiers",
            refuse,
        )

        response = client.post(reverse(URL), rows_post((RESEARCHER_ID, "A-1234-2008")))
        soup = BeautifulSoup(response.content, "html.parser")

        assert response.status_code == 200
        assert held_by(person) == {}
        assert soup.select_one("form#identifiers [data-refused]") is not None

    def test_it_acts_only_on_the_signed_in_person(self, client, person):
        other = PersonFactory()

        client.post(
            reverse(URL), rows_post((ISNI, "0000000121032683"), person=str(other.pk))
        )

        assert held_by(person) == {ISNI: "0000000121032683"}
        assert held_by(other) == {}

    def test_a_signed_out_post_saves_nothing(self, client, db):
        response = client.post(reverse(URL), rows_post((ISNI, "0000000121032683")))

        assert response.status_code == 302
        assert ContributorIdentifier.objects.filter(type_id=ISNI).count() == 0


class TestIdentityMenuEntry:
    def test_the_account_center_page_links_to_it(self, client, person):
        response = client.get(reverse("account-center"))
        soup = BeautifulSoup(response.content, "html.parser")

        assert soup.select_one(f'a[href="{reverse(URL)}"]') is not None
