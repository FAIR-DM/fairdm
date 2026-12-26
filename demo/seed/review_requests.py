"""Seed every state of the page where a community manager reviews requests.

Development only. Signs in through ``community-manager.user`` at ``example.com``,
password ``password``. Safe to run twice: it removes what it created before creating
it again.

- A claim on a profile by name alone, where the claimant has a verified address at
  the domain of an organization the profile is credited at, so the page shows that
  evidence.
- A claim on a profile by name alone, where the claimant has no such address.
- A request to manage an organization nobody manages, with no domains to check an
  address against, so it goes to the community.
- Two answers to an invitation: one asking not to be listed and one saying it
  isn't them.

Every claimed or invited profile is credited on a public dataset.
"""

from allauth.account.models import EmailAddress
from django.contrib.auth.models import Group
from django.db import transaction
from django.utils import timezone

from demo.seed.common import create_accounts
from fairdm.contrib.contributors.choices import OrganizationType
from fairdm.contrib.contributors.models import Contribution, Organization, Person
from fairdm.contrib.contributors.services.managing import Managing
from fairdm.contrib.onboarding.models import Invitation
from fairdm.core.dataset.models import Dataset
from fairdm.core.project.models import Project
from fairdm.factories import (
    DatasetFactory,
    InvitationFactory,
    OrganizationFactory,
    PersonFactory,
    ProfileClaimFactory,
    ProjectFactory,
)
from fairdm.management.commands.create_dev_accounts import PROFILE_ACCOUNTS
from fairdm.portal_roles import PortalRoles
from fairdm.utils.choices import Visibility

MANAGER_EMAIL = "community-manager.user@example.com"
CLAIMED_WITH_EVIDENCE = "Ilse Brandvold"
CLAIMED_WITHOUT_EVIDENCE = "Tomasz Wieczorek"
LISTED_OBJECTOR = "Marit Solheim"
NOT_THEM = "Anselm Dorfer"

FENNMARK = "Fennmark Institute for Earth Sciences"
LAKESIDE = "Lakeside Geophysics Group"
ARCHIVE = "Northern Cores Archive"
ORGANIZATIONS = [FENNMARK, LAKESIDE, ARCHIVE]
PROJECT = "Fennmark core archive"
DATASETS = [
    "Fennmark borehole temperatures",
    "Lakeside seismic stations",
    "Sediment core logs",
]
FENNMARK_ADDRESS = "tomas.aaltonen@fennmark.example"
LAKESIDE_DOMAIN = "lakeside.example"

PEOPLE = {
    "claimant_with": ("Tomas", "Aaltonen"),
    "claimant_without": ("Paula", "Vestergaard"),
    "profile_with": ("Ilse", "Brandvold"),
    "profile_without": ("Tomasz", "Wieczorek"),
    "requester": ("Nils", "Haugen"),
    "objector": ("Marit", "Solheim"),
    "not_them": ("Anselm", "Dorfer"),
}


def address(key):
    """Return the address of one of the people the seed makes.

    Args:
        key: A key of ``PEOPLE``.

    Returns:
        The person's email address.
    """
    return f"{key.replace('_', '-')}.review@example.org"


class ReviewRequestsSeed:
    """Create the people, organizations, records and requests behind each state."""

    def __init__(self, stdout):
        """Keep the stream the manager's sign-in is written to.

        Args:
            stdout: The command's output stream.
        """
        self.stdout = stdout

    @transaction.atomic
    def run(self):
        """Remove what an earlier run created, then create every state."""
        self.remove()
        manager = self.community_manager()
        people = {
            key: PersonFactory(
                email=address(key),
                first_name=first,
                last_name=last,
                name=f"{first} {last}",
                is_claimed=key.startswith("claimant") or key == "requester",
            )
            for key, (first, last) in PEOPLE.items()
        }
        fennmark = OrganizationFactory(
            name=FENNMARK,
            type=OrganizationType.EDUCATION,
            city="Tromsø",
            synced_data={"name": FENNMARK, "domains": ["fennmark.example"]},
        )
        lakeside = OrganizationFactory(
            name=LAKESIDE,
            type=OrganizationType.EDUCATION,
            city="Oslo",
            synced_data={"name": LAKESIDE, "domains": [LAKESIDE_DOMAIN]},
        )
        archive = OrganizationFactory(
            name=ARCHIVE, type=OrganizationType.NONPROFIT, city="Bergen"
        )
        EmailAddress.objects.create(
            user=people["claimant_with"], email=FENNMARK_ADDRESS, verified=True
        )

        project = ProjectFactory(
            name=PROJECT, visibility=Visibility.PUBLIC, owner=fennmark
        )
        fennmark_data, lakeside_data, cores = (
            DatasetFactory(
                name=name,
                project=project,
                visibility=Visibility.PUBLIC,
                published=True,
            )
            for name in DATASETS
        )
        Contribution.add_to(people["profile_with"], fennmark_data, affiliation=fennmark)
        Contribution.add_to(
            people["profile_without"], lakeside_data, affiliation=lakeside
        )
        Contribution.add_to(people["objector"], cores)
        Contribution.add_to(people["not_them"], cores)

        ProfileClaimFactory(
            claimant=people["claimant_with"],
            profile=people["profile_with"],
            note="That is my profile from the borehole work.",
        )
        ProfileClaimFactory(
            claimant=people["claimant_without"], profile=people["profile_without"]
        )
        Managing(archive).take_control(
            people["requester"],
            position="Archivist",
            note="I look after the archive's cores and would like to manage its page.",
        )
        InvitationFactory(
            profile=people["objector"],
            invited_by=manager,
            email=address("objector"),
            answer=Invitation.Answer.OBJECTED,
            objection=Invitation.Objection.NO_NAME,
            answered=timezone.now(),
            note="I took part, but I would rather my name was not shown.",
        )
        InvitationFactory(
            profile=people["not_them"],
            invited_by=manager,
            email=address("not_them"),
            answer=Invitation.Answer.NOT_ME,
            answered=timezone.now(),
        )
        self.stdout.write(f"Sign in as {MANAGER_EMAIL} and open the review page.")

    @staticmethod
    def community_manager():
        """Return the community manager account, created with its role if missing.

        Returns:
            The person who signs in to review requests.
        """
        entry = next(a for a in PROFILE_ACCOUNTS if a[0] == MANAGER_EMAIL)
        manager = create_accounts([entry])[MANAGER_EMAIL.split("@")[0]]
        manager.is_claimed = True
        manager.save(update_fields=["is_claimed"])
        manager.groups.add(Group.objects.get(name=PortalRoles.COMMUNITY_MANAGER.name))
        return manager

    @staticmethod
    def remove():
        """Delete what an earlier run created.

        That is the people, organizations, records and addresses.

        The community manager's account stays.
        """
        # A published dataset is never deleted, so a re-run unpublishes its own first.
        datasets = Dataset.all_objects.filter(name__in=DATASETS)
        datasets.update(published=False)
        datasets.delete()
        Project.objects.filter(name=PROJECT).delete()
        Organization.objects.filter(name__in=ORGANIZATIONS).delete()
        Person.objects.filter(email__in=[address(key) for key in PEOPLE]).delete()
