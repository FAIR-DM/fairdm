"""Seed the prototype of adding samples and measurements and publishing a dataset.

Development only. Run after ``create_dev_accounts``, ``seed_overviews`` and ``seed_profiles``.
Safe to run again: it removes what an earlier run made first.

- ``regular.user`` on the team of one project's five datasets:
  - "Baltic Sea sediment cores, 2026": samples and measurements, missing required checklist
    items, so Publish is refused; the dataset to add records to.
  - "Wadden Sea porewater chemistry": every required item in place, ready to publish. Credits a
    person with no active account at the edit level, and one at the view level.
  - "Elbe estuary suspended sediment": in review.
  - "Kiel Bight grain size": returned by the reviewer with reasons.
  - "North Sea surface sediment geochemistry": published through the process, with its history.
- ``regular.user`` manages two organisations with ROR IDs: one whose place follows ROR, one whose
  place was corrected by hand.
- ``regular.user2`` holds nothing.
- ``reviewer.user`` holds the Data Reviewer role.

Every password is ``password``.
"""

import random
from datetime import timedelta

from django.contrib.auth.models import Group
from django.contrib.gis.geos import Point
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from licensing.models import License
from partial_dates import PartialDate

from demo.factories import (
    RockSampleFactory,
    WaterSampleFactory,
    XRFMeasurementFactory,
)
from demo.seed.common import create_accounts, example_accounts, grant_team_rights, lab_name
from fairdm.contrib.contributors.choices import ContributionLevel, OrganizationType
from fairdm.contrib.contributors.models import (
    Affiliation,
    ContributorIdentifier,
    Organization,
    Person,
)
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.core.dataset.models import (
    Dataset,
    DatasetDate,
    DatasetDescription,
    DatasetTransition,
)
from fairdm.core.project.models import Project
from fairdm.core.vocabularies import CONTRIBUTOR_ROLES, DATE_TYPES, DESCRIPTION_TYPES, ROR
from fairdm.portal_roles import PortalRoles
from fairdm.utils.choices import Visibility

PROJECT = "Sediment budgets of the German Bight"
MISSING = "Baltic Sea sediment cores, 2026"
READY = "Wadden Sea porewater chemistry"
IN_REVIEW = "Elbe estuary suspended sediment"
RETURNED = "Kiel Bight grain size"
PUBLISHED = "North Sea surface sediment geochemistry"
ORG_SYNCED = "Leibniz Institute for Baltic Sea Research Warnemünde"
ORG_BY_HAND = "Alfred Wegener Institute, Wadden Sea Station Sylt"

#: Fixed addresses, so every link to the prototype survives a reseed.
FIXED = {
    MISSING: "dArpCoresMissingRecords",
    READY: "dArpPorewaterReady22222",
    IN_REVIEW: "dArpSuspendedUnderRevie",
    RETURNED: "dArpGrainSizeReturned22",
    PUBLISHED: "dArpGeochemPubished2222",
    ORG_SYNCED: "cArpWarnemundeFoowsRor2",
    ORG_BY_HAND: "cArpSyStationByHand2222",
    "sample": "sArpCoreTopSampe2222222",
}

State = Dataset.ReviewState
Action = DatasetTransition.Action


class Command(BaseCommand):
    help = "Seed the prototype of adding records and publishing a dataset (development only)."

    @transaction.atomic
    def handle(self, *args, **options):
        random.seed(20261226)
        call_command("seed_licenses", verbosity=0)
        PortalRoles.reconcile()
        users = example_accounts()
        users.update(
            create_accounts(
                [
                    ("regular.user2@example.com", "Regular", "User Two", False, False),
                    ("reviewer.user@example.com", "Rhea", "Reviewer", False, False),
                ]
            )
        )
        reviewer = users["reviewer.user"]
        reviewer.groups.add(Group.objects.get(name=PortalRoles.DATA_REVIEWER.name))
        self.clean(users)

        regular = users["regular.user"]
        project = Project.objects.create(
            name=PROJECT, visibility=Visibility.PUBLIC, created_by=users["super.user"]
        )
        grant_team_rights(regular, project)
        licence = License.objects.filter(name__icontains="CC BY 4.0").first()
        people = {
            "jansen": self.person("Maren", "Jansen"),
            "okafor": self.person("Chidi", "Okafor"),
            "lindqvist": self.person("Sofia", "Lindqvist"),
            "vogel": self.person("Hanna", "Vogel"),
            "petersen": self.person("Ole", "Petersen"),
        }

        missing = self.dataset(project, MISSING, regular, people, complete=False)
        self.records(missing, 6, 9)

        ready = self.dataset(project, READY, regular, people, licence=licence)
        self.records(ready, 5, 8)
        crediting = Crediting(ready)
        for key, level in (("vogel", ContributionLevel.EDIT), ("petersen", ContributionLevel.VIEW)):
            credit = ready.contributors.filter(contributor=people[key]).first() or crediting.add(
                people[key]
            )
            credit.level = level
            credit.save(update_fields=["level"])

        now = timezone.now()
        in_review = self.dataset(project, IN_REVIEW, regular, people, licence=licence)
        self.records(in_review, 4, 6)
        self.move(in_review, State.IN_REVIEW, [(Action.SUBMITTED, regular, now - timedelta(days=2), "")])

        returned = self.dataset(project, RETURNED, regular, people, licence=licence)
        self.records(returned, 4, 5)
        self.move(
            returned,
            State.WORKING,
            [
                (Action.SUBMITTED, regular, now - timedelta(days=6), ""),
                (
                    Action.RETURNED,
                    reviewer,
                    now - timedelta(days=3),
                    "The methods say grain size was measured by laser diffraction but don't "
                    "name the instrument or the dispersant. Please add both, and say how "
                    "samples with shell fragments were treated.",
                ),
            ],
        )

        published = self.dataset(project, PUBLISHED, regular, people, licence=licence)
        self.records(published, 6, 10)
        self.move(
            published,
            State.PUBLISHED,
            [
                (Action.SUBMITTED, regular, now - timedelta(days=40), ""),
                (
                    Action.RETURNED,
                    reviewer,
                    now - timedelta(days=37),
                    "Two samples have no location. Every sample needs one before release.",
                ),
                (Action.SUBMITTED, regular, now - timedelta(days=30), ""),
                (Action.APPROVED, reviewer, now - timedelta(days=28), ""),
            ],
        )
        Dataset.all_objects.filter(pk=published.pk).update(
            published=True, visibility=Visibility.PUBLIC
        )
        DatasetDate.objects.create(
            related=published,
            type_id=f"{DATE_TYPES}/published",
            value=PartialDate.fromisoformat((now - timedelta(days=28)).date().isoformat()),
        )

        synced = self.organization(
            ORG_SYNCED, "Rostock", "DE", (12.0817, 54.1797), "03xh9nq73", regular, sync=True
        )
        by_hand = self.organization(
            ORG_BY_HAND, "Westerland", "DE", (8.3075, 54.9077), "032e6b942", regular, sync=False,
            ror_place=("List", (8.4365, 55.0217)),
        )

        for record in (missing, ready, in_review, returned, published):
            Dataset.all_objects.filter(pk=record.pk).update(uuid=FIXED[record.name])
            record.uuid = FIXED[record.name]
        for org in (synced, by_hand):
            Organization.objects.filter(pk=org.pk).update(uuid=FIXED[org.name])
            org.uuid = FIXED[org.name]
        first = missing.samples.order_by("pk").first()
        type(first).objects.filter(pk=first.pk).update(uuid=FIXED["sample"])

        self.stdout.write(self.style.SUCCESS("Seeded the adding-records and publishing prototype."))
        for dataset in (missing, ready, in_review, returned, published):
            self.stdout.write(f"  {dataset.name}: {dataset.get_absolute_url()}")
        for org in (synced, by_hand):
            self.stdout.write(f"  {org.name}: {org.get_absolute_url()}")
        self.stdout.write(f"  sample: /samples/{FIXED['sample']}/")

    def clean(self, users):
        projects = Project.objects.filter(name=PROJECT, created_by=users["super.user"])
        Dataset.all_objects.filter(project__in=projects).delete()
        projects.delete()
        Organization.objects.filter(name__in=[ORG_SYNCED, ORG_BY_HAND]).delete()

    def person(self, first, last):
        """A person added by name: no account anyone signs in to."""
        email = f"{first.lower()}.{last.lower()}@example.org"
        person = Person.objects.filter(email=email).first()
        if person is None:
            person = Person.objects.create_user(email=email, first_name=first, last_name=last)
            person.name = f"{first} {last}"
            person.save()
        return person

    def dataset(self, project, name, regular, people, licence=None, complete=True):
        dataset = Dataset.objects.create(
            name=name,
            project=project,
            visibility=Visibility.PRIVATE,
            license=licence,
        )
        grant_team_rights(regular, dataset)
        DatasetDescription.objects.create(
            related=dataset,
            type_id=f"{DESCRIPTION_TYPES}/abstract",
            value=f"{name}: surface and core samples with their major-element geochemistry.",
        )
        dataset.add_contributor(people["jansen"], with_roles=[f"{CONTRIBUTOR_ROLES}/creator"])
        if complete:
            DatasetDescription.objects.create(
                related=dataset,
                type_id=f"{DESCRIPTION_TYPES}/methods",
                value="Samples were freeze-dried, milled and measured as fused beads by XRF.",
            )
            dataset.add_contributor(
                people["okafor"], with_roles=[f"{CONTRIBUTOR_ROLES}/contact-person"]
            )
            DatasetDate.objects.create(
                related=dataset,
                type_id=f"{DATE_TYPES}/collection-start",
                value=PartialDate.fromisoformat("2025-04-14"),
            )
        return dataset

    def records(self, dataset, samples, measurements):
        made = []
        for n in range(samples):
            factory = RockSampleFactory if n % 3 else WaterSampleFactory
            sample = factory(dataset=dataset)
            sample.location = Point(7.5 + random.random() * 3, 53.8 + random.random(), srid=4326)
            sample.save()
            made.append(sample)
        for _ in range(measurements):
            lab_name(XRFMeasurementFactory(dataset=dataset, sample=random.choice(made)))

    def move(self, dataset, state, steps):
        last = State.WORKING
        for action, actor, at, note in steps:
            to = {
                Action.SUBMITTED: State.IN_REVIEW,
                Action.RETURNED: State.WORKING,
                Action.APPROVED: State.PUBLISHED,
            }[action]
            DatasetTransition.objects.create(
                dataset=dataset, action=action, from_state=last, to_state=to, actor=actor, at=at, note=note
            )
            last = to
        Dataset.all_objects.filter(pk=dataset.pk).update(review_state=state)

    def organization(self, name, city, country, point, ror, owner, sync, ror_place=None):
        ror_city, ror_point = ror_place or (city, point)
        org = Organization.objects.create(
            name=name,
            type=OrganizationType.FACILITY,
            city=city,
            country=country,
            location=Point(*point, srid=4326),
            ror_sync=sync,
            synced_data={
                "id": f"https://ror.org/{ror}",
                "name": name,
                "locations": [
                    {
                        "geonames_details": {
                            "name": ror_city,
                            "country_code": country,
                            "lat": ror_point[1],
                            "lng": ror_point[0],
                        }
                    }
                ],
            },
        )
        ContributorIdentifier.objects.create(related=org, type_id=ROR, value=ror)
        Affiliation.objects.create(person=owner, organization=org, type=Affiliation.MembershipType.OWNER)
        return org
