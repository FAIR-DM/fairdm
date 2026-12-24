"""Fixtures for contributor system tests."""

import json
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import pytest
import requests
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from guardian.utils import get_anonymous_user
from PIL import Image

from demo.factories import ExampleMeasurementFactory, RockSampleFactory
from fairdm.contrib.contributors.models import (
    Affiliation,
    ContributorIdentifier,
    Person,
)
from fairdm.core.vocabularies import CONTRIBUTOR_ROLES, IDENTIFIER_TYPES
from fairdm.factories import (
    AffiliationFactory,
    ContributionFactory,
    DatasetFactory,
    OrganizationFactory,
    PersonFactory,
    ProjectFactory,
    UserFactory,
)
from fairdm.portal_roles import PortalRoles
from fairdm.utils.choices import Visibility


@pytest.fixture
def contribution_roles(db):
    from controlled_vocabularies.models import Record

    return Record.objects.filter(
        scheme__uri=CONTRIBUTOR_ROLES, type=Record.Type.CONCEPT
    )


@pytest.fixture
def off_vocabulary_role(db):
    from controlled_vocabularies.models import ConceptScheme, Record

    vocabulary = ConceptScheme.objects.create(
        uri="https://example.com/vocabularies/not-fairdm-roles",
        default_language="en",
        data={"skos:prefLabel": [{"@value": "Not FairDM Roles", "@language": "en"}]},
    )
    return Record.objects.create(
        scheme=vocabulary,
        type=Record.Type.CONCEPT,
        uri="https://example.com/vocabularies/not-fairdm-roles#outsider",
        data={"skos:prefLabel": [{"@value": "Outsider", "@language": "en"}]},
    )


@pytest.fixture
def person(db):
    p = PersonFactory(email="claimed@example.com", is_active=True, is_claimed=True)
    p.set_password("testpass123")
    p.save()
    return p


@pytest.fixture
def unclaimed_person(db):
    return Person.objects.create_unclaimed(
        first_name="Jane",
        last_name="Doe",
    )


@pytest.fixture
def community_manager(db):
    """A person with an active account who holds the Community Manager role."""
    manager = PersonFactory(is_active=True, is_claimed=True, password="x")
    manager.groups.add(Group.objects.get(name=PortalRoles.COMMUNITY_MANAGER.name))
    return manager


@pytest.fixture
def superuser(db):
    return UserFactory(
        email="admin@example.com",
        is_staff=True,
        is_superuser=True,
        is_active=True,
    )


@pytest.fixture
def admin_client(client, superuser):
    client.force_login(superuser)
    return client


@pytest.fixture
def organization(db):
    return OrganizationFactory(name="Test University")


@pytest.fixture
def organization_with_members(db, organization, person, unclaimed_person):
    AffiliationFactory(
        person=person,
        organization=organization,
        type=Affiliation.MembershipType.MEMBER,
        is_primary=True,
    )
    AffiliationFactory(
        person=unclaimed_person,
        organization=organization,
        type=Affiliation.MembershipType.PENDING,
    )
    return organization


@pytest.fixture
def affiliation(db, person, organization):
    return AffiliationFactory(
        person=person,
        organization=organization,
        type=Affiliation.MembershipType.MEMBER,
    )


@pytest.fixture
def owner_affiliation(db, person, organization):
    return AffiliationFactory(
        person=person,
        organization=organization,
        type=Affiliation.MembershipType.OWNER,
        is_primary=True,
    )


@pytest.fixture
def project_for_contributions(db):
    return ProjectFactory()


@pytest.fixture
def contribution(db, person, project_for_contributions):
    return ContributionFactory(
        contributor=person,
        content_object=project_for_contributions,
    )


@pytest.fixture
def orcid_identifier(db, person):
    return ContributorIdentifier.objects.create(
        related=person,
        type_id=f"{IDENTIFIER_TYPES}/orcid",
        value="0000-0001-2345-6789",
    )


@pytest.fixture
def ror_identifier(db, organization):
    return ContributorIdentifier.objects.create(
        related=organization,
        type_id=f"{IDENTIFIER_TYPES}/ror",
        value="https://ror.org/02nr0ka47",
    )


@pytest.fixture
def person_a(db):
    from fairdm.factories import PersonFactory

    return PersonFactory()


@pytest.fixture
def person_b(db):
    from fairdm.factories import PersonFactory

    return PersonFactory()


@pytest.fixture
def audit_log_entry(db, person_a, person_b):
    from fairdm.contrib.contributors.models import ClaimingAuditLog, ClaimMethod

    return ClaimingAuditLog.objects.create(
        method=ClaimMethod.TOKEN,
        source_person=person_a,
        target_person=person_b,
        success=True,
    )


@pytest.fixture
def contributor_population(db):
    from controlled_vocabularies.models import Record

    superuser = UserFactory(
        email="population-superuser@example.com",
        is_staff=True,
        is_superuser=True,
        is_active=True,
    )
    anonymous = get_anonymous_user()

    ghost = Person.objects.create_unclaimed(first_name="Ghost", last_name="Population")

    invited = PersonFactory(
        email="population-invited@example.com",
        is_active=True,
        is_claimed=False,
    )

    claimed = PersonFactory(
        email="population-claimed@example.com",
        is_active=True,
        is_claimed=True,
    )
    claimed.set_password("testpass123")
    claimed.save()

    inactive = PersonFactory(
        email="population-inactive@example.com",
        is_active=False,
        is_claimed=True,
    )

    organization = OrganizationFactory(name="Population Organization")
    current_membership = AffiliationFactory(
        person=claimed,
        organization=organization,
        end_date=None,
    )
    ended_membership = AffiliationFactory(
        person=invited,
        organization=organization,
        end_date="2020",
    )

    # Two of the contributor roles vocabulary's own concepts.
    creator_role = Record.objects.get(
        scheme__uri=CONTRIBUTOR_ROLES, uri=f"{CONTRIBUTOR_ROLES}/creator"
    )
    contributor_role = Record.objects.get(
        scheme__uri=CONTRIBUTOR_ROLES, uri=f"{CONTRIBUTOR_ROLES}/contributor"
    )

    project = ProjectFactory()
    creator_credit = ContributionFactory(contributor=claimed, content_object=project)
    creator_credit.roles.add(creator_role)
    contributor_credit = ContributionFactory(
        contributor=invited, content_object=project
    )
    contributor_credit.roles.add(contributor_role)

    return SimpleNamespace(
        superuser=superuser,
        anonymous=anonymous,
        ghost=ghost,
        invited=invited,
        claimed=claimed,
        inactive=inactive,
        organization=organization,
        current_membership=current_membership,
        ended_membership=ended_membership,
        creator_role=creator_role,
        contributor_role=contributor_role,
        creator_credit=creator_credit,
        contributor_credit=contributor_credit,
    )


@pytest.fixture
def credited_world(db):
    """A person credited on public and private records of every kind.

    Each private record has its own mate, credited there under a role held nowhere else,
    so a test can tell a role or a collaborator that is known only through a private
    record.
    """
    person = PersonFactory(
        email="credited@example.com",
        is_active=True,
        is_claimed=True,
        password="testpass123",
    )
    public_project = ProjectFactory(visibility=Visibility.PUBLIC)
    private_project = ProjectFactory(visibility=Visibility.PRIVATE)
    public_dataset = DatasetFactory(
        project=public_project, visibility=Visibility.PUBLIC, published=True
    )
    private_dataset = DatasetFactory(
        project=public_project, visibility=Visibility.PRIVATE, published=False
    )
    dataset_in_private_project = DatasetFactory(
        project=private_project, visibility=Visibility.PUBLIC, published=True
    )
    public_sample = RockSampleFactory(dataset=public_dataset)
    private_sample = RockSampleFactory(dataset=private_dataset)
    sample_in_private_project = RockSampleFactory(dataset=dataset_in_private_project)
    public_measurement = ExampleMeasurementFactory(
        dataset=public_dataset, sample=public_sample
    )
    measurement_in_private_project = ExampleMeasurementFactory(
        dataset=dataset_in_private_project, sample=sample_in_private_project
    )

    open_mate = PersonFactory(email="open-mate@example.com")
    sample_mate = PersonFactory(email="sample-mate@example.com")
    private_mate = PersonFactory(email="private-mate@example.com")
    private_dataset_mate = PersonFactory(email="private-dataset-mate@example.com")

    for record, roles in [
        (public_project, [f"{CONTRIBUTOR_ROLES}/creator"]),
        (private_project, [f"{CONTRIBUTOR_ROLES}/project-manager"]),
        (public_dataset, [f"{CONTRIBUTOR_ROLES}/data-collector"]),
        (private_dataset, [f"{CONTRIBUTOR_ROLES}/editor"]),
        (dataset_in_private_project, [f"{CONTRIBUTOR_ROLES}/producer"]),
        (public_sample, [f"{CONTRIBUTOR_ROLES}/collection"]),
        (sample_in_private_project, [f"{CONTRIBUTOR_ROLES}/preparation"]),
        (public_measurement, [f"{CONTRIBUTOR_ROLES}/support"]),
        (
            measurement_in_private_project,
            [f"{CONTRIBUTOR_ROLES}/measurement-collection"],
        ),
    ]:
        person.add_to(record, roles=roles)
    for record in (public_project, public_dataset):
        open_mate.add_to(record)
    sample_mate.add_to(public_sample)
    for record in (
        private_project,
        dataset_in_private_project,
        sample_in_private_project,
    ):
        private_mate.add_to(record)
    private_dataset_mate.add_to(private_dataset)
    private_dataset_mate.add_to(private_sample)

    return SimpleNamespace(
        person=person,
        public_project=public_project,
        private_project=private_project,
        public_dataset=public_dataset,
        private_dataset=private_dataset,
        dataset_in_private_project=dataset_in_private_project,
        public_sample=public_sample,
        private_sample=private_sample,
        sample_in_private_project=sample_in_private_project,
        public_measurement=public_measurement,
        measurement_in_private_project=measurement_in_private_project,
        open_mate=open_mate,
        sample_mate=sample_mate,
        private_mate=private_mate,
        private_dataset_mate=private_dataset_mate,
    )


@pytest.fixture
def image_upload():
    """Build a small valid image upload."""

    def build(name="photo.png"):
        buffer = BytesIO()
        Image.new("RGB", (20, 20), "blue").save(buffer, format="PNG")
        return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")

    return build


@pytest.fixture
def profile_data():
    """Every field of a person's profile form, filled in with valid values."""
    return {
        "first_name": "Ada",
        "last_name": "Lovelace",
        "name": "Dr. Ada Lovelace",
        "alternative_names": "A. Lovelace\nAugusta Ada King",
        "profile": "Mathematician and writer.",
        "links": "https://example.org/ada\nhttps://example.org/notes",
        "lang": ["en", "fr"],
    }


@pytest.fixture
def organization_profile_data():
    """Every field of an organization's profile form, filled in with valid values."""
    return {
        "name": "Potsdam Research Institute",
        "alternative_names": "PRI\nInstitut Potsdam",
        "type": "education",
        "parent": "",
        "city": "Potsdam",
        "country": "DE",
        "profile": "Studies the Earth system.",
        "website": "https://example.org",
        "links": "https://example.net/wiki\nhttps://example.org/news",
    }


@pytest.fixture
def record_chain(db):
    """A project, a dataset in it, a sample in that dataset, and a measurement of the
    sample.

    The measurement belongs to a second dataset of the same project, so it is not in its
    sample's dataset.
    """
    project = ProjectFactory()
    dataset = DatasetFactory(project=project)
    other_dataset = DatasetFactory(project=project)
    sample = RockSampleFactory(dataset=dataset)
    measurement = ExampleMeasurementFactory(dataset=other_dataset, sample=sample)
    return SimpleNamespace(
        project=project,
        dataset=dataset,
        other_dataset=other_dataset,
        sample=sample,
        measurement=measurement,
    )


@pytest.fixture
def grant():
    """Credit a person on a record at a level, and return the contribution."""

    def give(record, person, level):
        return ContributionFactory(
            content_object=record, contributor=person, level=level
        )

    return give


class FakeResponse:
    """The part of ``requests.Response`` the registries and the sync tasks read."""

    def __init__(self, status_code, body, headers=None):
        self.status_code = status_code
        self.body = body
        self.headers = headers or {}

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code} answered")

    def json(self):
        if isinstance(self.body, Exception):
            raise self.body
        return self.body


class RegistryNetwork:
    """Stands in for ``requests.get``: answers the addresses it was told about, records
    each call.

    A request to an address it was not told about fails the test.
    """

    def __init__(self):
        self.answers = {}
        self.conditional = {}
        self.calls = []

    def answer(self, address, body, status=200, headers=None, when=None):
        """Answer a request to the address with a status, a decoded body and headers.

        Args:
            address: The address requested.
            body: The decoded body.
            status: The status code.
            headers: The response headers.
            when: Parameters the request must carry for this answer, each value
                matching. An answer with ``when`` is preferred over one without.
        """
        response = FakeResponse(status, body, headers)
        if when:
            self.conditional.setdefault(address, []).append((when, response))
        else:
            self.answers[address] = response

    def fail(self, address, error):
        """Raise the error when the address is requested, as a dead network would."""
        self.answers[address] = error

    def __call__(self, url, params=None, headers=None, timeout=None, **extra):
        self.calls.append(
            SimpleNamespace(
                url=url,
                params=dict(params or {}),
                headers=dict(headers or {}),
                timeout=timeout,
                extra=extra,
            )
        )
        outcome = next(
            (
                response
                for when, response in self.conditional.get(url, [])
                if all((params or {}).get(key) == value for key, value in when.items())
            ),
            self.answers.get(url),
        )
        if outcome is None:
            raise AssertionError(f"Unexpected request to {url}")
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


@pytest.fixture
def recorded():
    """Load one trimmed copy of a response recorded from ORCID or ROR, by file name."""
    folder = Path(__file__).parent / "recorded"

    def load(name):
        return json.loads((folder / f"{name}.json").read_text())

    return load


@pytest.fixture
def registry_network(monkeypatch):
    """Replace ``requests.get`` so that no test reaches ORCID or ROR."""
    network = RegistryNetwork()
    monkeypatch.setattr(requests, "get", network)
    return network
