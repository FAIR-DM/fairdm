"""Seed every state of managing an organization, specification 047.

Development only. Signs in through ``regular.user`` at ``example.com``, password
``password``. Safe to run twice: it removes what it created before creating it again.

- An organization ``regular.user`` owns, with an administrator, an ordinary member, a
  person waiting to be listed as a member, a person waiting to manage it and a group
  within it.
- An organization with a registry identifier and domains and no manager, where
  ``regular.user`` has a verified address at its domain, so taking control makes them
  its owner.
- An organization with managers where ``regular.user`` belongs nowhere and has no
  address, so a request goes to its managers.
- An organization with no managers and no domains, so a request goes to a community
  manager.
- Two organizations with managers, where ``regular.user`` has a request waiting at one
  and a declined one at the other.
"""

from allauth.account.models import EmailAddress
from django.db import transaction

from demo.seed.common import example_accounts
from fairdm.contrib.contributors.choices import OrganizationType
from fairdm.contrib.contributors.models import (
    Affiliation,
    ContributorIdentifier,
    Organization,
    Person,
)
from fairdm.contrib.contributors.services.affiliating import Affiliating
from fairdm.contrib.contributors.services.managing import Managing
from fairdm.core.vocabularies import ROR
from fairdm.factories import (
    AffiliationFactory,
    OrganizationFactory,
    PersonFactory,
)

Type = Affiliation.MembershipType

OWNED = "Rhine Graben Research Group"
GROUP = "Rhine Graben Research Group, field team"
GFZ = "GFZ Helmholtz Centre for Geosciences"
MANAGED = "Bavarian Geological Survey"
COMMUNITY = "Independent Geoscience Trust"
ALPINE = "Alpine Geology Office"
COASTAL = "Coastal Research Station"

ORGANIZATIONS = [GROUP, OWNED, GFZ, MANAGED, COMMUNITY, ALPINE, COASTAL]
GFZ_ADDRESS = "regular.user@gfz.de"
PEOPLE = {
    "admin": ("Alma", "Brandt"),
    "member": ("Mateo", "Ruiz"),
    "waiting_member": ("Priya", "Nair"),
    "asking": ("Jonas", "Weber"),
    "managed_owner": ("Greta", "Hoffmann"),
    "alpine_owner": ("Luca", "Bernasconi"),
    "coastal_owner": ("Ines", "Carvalho"),
}


def address(key):
    """Return the sign-in address of one of the people the seed makes.

    Args:
        key: A key of ``PEOPLE``.

    Returns:
        The person's email address.
    """
    return f"{key.replace('_', '-')}.seed@example.org"


class OrganizationManagementSeed:
    """Create the organizations, people, requests and addresses behind each state."""

    def __init__(self, stdout):
        """Keep the stream the addresses are written to.

        Args:
            stdout: The command's output stream.
        """
        self.stdout = stdout

    @transaction.atomic
    def run(self):
        """Remove what an earlier run created, then create every state."""
        regular = example_accounts()["regular.user"]
        self.remove(regular)
        people = {
            key: PersonFactory(
                email=address(key),
                first_name=first,
                last_name=last,
                name=f"{first} {last}",
                is_claimed=True,
            )
            for key, (first, last) in PEOPLE.items()
        }

        owned = Affiliating(regular).create_organization(
            OWNED, OrganizationType.EDUCATION, "Karlsruhe", department="Geothermics"
        )
        Affiliating(regular).create_organization(
            GROUP, OrganizationType.EDUCATION, "Karlsruhe", parent=owned
        )
        AffiliationFactory(person=people["admin"], organization=owned, type=Type.ADMIN)
        AffiliationFactory(person=people["member"], organization=owned)
        Affiliating(people["waiting_member"]).affiliate(
            owned, department="", start="", end="", primary=False
        )
        Managing(owned).take_control(
            people["asking"],
            position="Postdoctoral researcher",
            note="I run the field team's data and would like to help look after it.",
        )

        gfz = OrganizationFactory(
            name=GFZ,
            type=OrganizationType.EDUCATION,
            city="Potsdam",
            synced_data={
                "id": "https://ror.org/04z8jg394",
                "name": GFZ,
                "domains": ["gfz.de"],
            },
        )
        ContributorIdentifier.objects.create(
            related=gfz, type_id=ROR, value="04z8jg394"
        )
        EmailAddress.objects.create(user=regular, email=GFZ_ADDRESS, verified=True)

        managed = self.with_owner(MANAGED, "Munich", people["managed_owner"])
        community = OrganizationFactory(
            name=COMMUNITY, type=OrganizationType.NONPROFIT, city="Bremen"
        )
        alpine = self.with_owner(ALPINE, "Innsbruck", people["alpine_owner"])
        coastal = self.with_owner(COASTAL, "Kiel", people["coastal_owner"])

        Managing(alpine).take_control(regular, note="I coordinate the Alpine cores.")
        declined = Managing(coastal).take_control(regular)
        Managing(coastal, by=people["coastal_owner"]).decline_request(
            declined, note="We could not find you on our staff list."
        )

        for label, organization in [
            ("Organization you own", owned),
            ("Take control by email", gfz),
            ("Request goes to its managers", managed),
            ("Request goes to a community manager", community),
            ("Request waiting", alpine),
            ("Request declined", coastal),
        ]:
            self.stdout.write(f"{label}: {organization.get_absolute_url()}")

    @staticmethod
    def with_owner(name, city, owner):
        """Create an organization that has an owner.

        Args:
            name: The organization's name.
            city: The city it is in.
            owner: The person who owns it.

        Returns:
            The organization.
        """
        organization = OrganizationFactory(
            name=name, type=OrganizationType.EDUCATION, city=city
        )
        AffiliationFactory(person=owner, organization=organization, type=Type.OWNER)
        return organization

    @staticmethod
    def remove(regular):
        """Delete what an earlier run created: organizations, people and the address.

        Args:
            regular: The ``regular.user`` account, whose request and affiliations go
                with the organizations and whose own account stays.
        """
        Organization.objects.filter(name__in=ORGANIZATIONS).delete()
        EmailAddress.objects.filter(user=regular, email=GFZ_ADDRESS).delete()
        Person.objects.filter(email__in=[address(key) for key in PEOPLE]).delete()
