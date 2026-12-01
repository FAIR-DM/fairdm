"""Puts the onboarding prototype's accounts and records in a known state. Safe to run again.

- regular.user@example.com: set up, ORCID and institution linked, owns GFZ's page with a
  member and a manager waiting for an answer.
- regular.user2@example.com: a new account that has only confirmed its email.
- community-manager.user@example.com: a community manager with requests to review.
- Profiles credited before their people joined, for "Is this you?" and the invitations.

Accounts made through the join pages while trying the prototype are removed.
"""

from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from fairdm.contrib.contributors.models import (
    Affiliation,
    Contribution,
    ContributorIdentifier,
    Organization,
    Person,
)
from fairdm.contrib.onboarding import services as s
from fairdm.contrib.onboarding.models import (
    Invitation,
    Onboarding,
    OrganizationRequest,
    ProfileClaim,
)
from fairdm.core.vocabularies import ORCID

PASSWORD = "password"
LENA = s.orcid_id("000000027341501")
AMARA = s.orcid_id("000000031415926")
JONAS = "0000-0001-5109-3700"
ALL_STEPS = ["name", "affiliations", "accounts", "profiles", "about", "check"]


def person(email, given="", family="", name=None, claimed=True, login=True):
    p = Person.objects.filter(email__iexact=email).first() or Person(email=email)
    p.first_name, p.last_name = given, family
    p.name = name if name is not None else f"{given} {family}".strip()
    p.is_claimed = claimed
    p.is_active = True
    if login:
        p.set_password(PASSWORD)
        p.last_login = p.last_login or timezone.now()
    else:
        p.set_unusable_password()
        p.last_login = None
    p.save()
    if login:
        EmailAddress.objects.update_or_create(user=p, email=email, defaults={"verified": True, "primary": True})
    return p


def credit(contributor, datasets):
    template = Contribution.objects.exclude(roles=None).first()
    for ds in datasets:
        c, _ = Contribution.objects.get_or_create(
            content_type_id=_ct(ds), object_id=str(ds.pk), contributor=contributor
        )
        if template:
            c.roles.set(template.roles.all()[:1])


def _ct(obj):
    from django.contrib.contenttypes.models import ContentType

    return ContentType.objects.get_for_model(obj).pk


def ror_org(ror_id):
    record = s.ror_record(ror_id)
    if record:
        return s.organization_for_ror(record)
    held = ContributorIdentifier.objects.filter(value__endswith=ror_id).first()
    return held.related.get_real_instance() if held else None


class Command(BaseCommand):
    help = "Put the onboarding prototype's accounts and records in a known state."

    @transaction.atomic
    def handle(self, *args, **options):
        from fairdm.core.dataset.models import Dataset

        seeded = {
            "regular.user@example.com", "regular.user2@example.com", "community-manager.user@example.com",
            "sofia.rossi-bianchi@example.org", "jan.becker@example.org", "mira.schulz@example.org",
        }
        # Accounts made through the join pages while trying the prototype.
        for ob in Onboarding.objects.select_related("person"):
            if (ob.person.email or "").lower() not in seeded:
                ob.person.delete()
        SocialAccount.objects.filter(provider="dummy").delete()
        for model in (Onboarding, ProfileClaim, OrganizationRequest, Invitation):
            model.objects.all().delete()

        # Signing up is open: the portal's switch for it is on.
        from waffle.models import Switch

        Switch.objects.update_or_create(name="allow_signup", defaults={"active": True})
        # allauth names the portal in its emails from the site record.
        from django.contrib.sites.models import Site

        Site.objects.update_or_create(pk=1, defaults={"domain": "devserver:8000", "name": "FairDM Demo"})

        datasets = list(Dataset.objects.order_by("pk")[:6])
        gfz = ror_org("04z8jg394")
        potsdam = ror_org("03bnmw459")
        tub = ror_org("03v4gjf40")
        ngu = Organization.objects.filter(name="Geological Survey of Norway").first()

        # GFZ has no managers except regular.user.
        Affiliation.objects.filter(organization=gfz, type__gte=Affiliation.MembershipType.ADMIN).update(
            type=Affiliation.MembershipType.MEMBER
        )
        if ngu:
            Affiliation.objects.filter(organization=ngu, type__gte=Affiliation.MembershipType.ADMIN).update(
                type=Affiliation.MembershipType.MEMBER
            )
        if potsdam:
            Affiliation.objects.filter(organization=potsdam, type__gte=Affiliation.MembershipType.ADMIN).delete()

        # --- regular.user: set up -----------------------------------------------------
        amara = person("regular.user@example.com", "Amara", "Okafor", name="Amara Okafor")
        amara.alternative_names = ["A. N. Okafor", "Amara N. Okafor"]
        amara.profile = (
            "I lead the Geothermal Systems Lab at GFZ. We measure heat flow and rock thermal "
            "properties in boreholes across the North German Basin."
        )
        amara.links = ["https://www.gfz.de/en/staff/amara.okafor/"]
        amara.save()
        # The demonstration data has its own Amara Okafor: she is regular.user here.
        from fairdm.contrib.contributors.services.merge import merge_persons

        for twin in Person.objects.filter(name="Amara Okafor").exclude(pk=amara.pk):
            merge_persons(amara, twin)
        amara.refresh_from_db()
        ContributorIdentifier.objects.filter(value__in=[AMARA, s.orcid_url(AMARA)]).exclude(related=amara).delete()
        # Signed in to ORCID through allauth's test provider, which stands in for ORCID here.
        SocialAccount.objects.create(
            user=amara, provider="dummy", uid=str(s.TEST_ORCID_IDS.index(AMARA) + 1),
            extra_data={"id": s.TEST_ORCID_IDS.index(AMARA) + 1},
        )
        s.add_orcid_identifier(amara, AMARA)
        EmailAddress.objects.update_or_create(user=amara, email="aokafor@gfz.de", defaults={"verified": True, "primary": False})
        amara.affiliations.update(is_primary=False)
        aff = s.make_manager(amara, gfz, Affiliation.MembershipType.OWNER)
        aff.type = Affiliation.MembershipType.OWNER
        aff.is_primary, aff.start_date, aff.end_date = True, "2018", None
        aff.save()
        amara.config = {**(amara.config or {}), "departments": {str(gfz.pk): "Geothermal Systems Lab"}}
        amara.save(update_fields=["config"])
        Onboarding.objects.create(person=amara, route="orcid", done=ALL_STEPS, completed=timezone.now())

        # Someone waiting to be listed as a GFZ member, and someone asking to manage it.
        jan = person("jan.becker@example.org", "Jan", "Becker")
        jan.affiliations.all().delete()
        Affiliation.objects.create(person=jan, organization=gfz, type=Affiliation.MembershipType.PENDING, is_primary=True, start_date="2025")
        Onboarding.objects.create(person=jan, done=ALL_STEPS, completed=timezone.now())
        mira = person("mira.schulz@example.org", "Mira", "Schulz")
        EmailAddress.objects.update_or_create(user=mira, email="m.schulz@gfz.de", defaults={"verified": True, "primary": False})
        mira.affiliations.all().delete()
        Affiliation.objects.create(person=mira, organization=gfz, type=Affiliation.MembershipType.MEMBER, is_primary=True, start_date="2022")
        Onboarding.objects.create(person=mira, done=ALL_STEPS, completed=timezone.now())
        OrganizationRequest.objects.create(
            person=mira, organization=gfz, evidence="email-domain", evidence_detail="m.schulz@gfz.de",
            goes_to="managers", position="Data steward, Section 4.8",
            note="I look after the section's data publications and would keep our page up to date.",
        )

        # --- regular.user2: only confirmed their email ---------------------------------
        second = person("regular.user2@example.com", "", "", name="")
        second.alternative_names, second.profile, second.links, second.image = [], "", [], None
        second.config = {}
        second.save()
        second.affiliations.all().delete()
        second.identifiers.all().delete()
        EmailAddress.objects.filter(user=second).exclude(email="regular.user2@example.com").delete()
        Onboarding.objects.create(person=second, route="email")

        # --- Profiles credited before their people joined -----------------------------
        lena = Person.objects.filter(name="Lena M. Hoffmann", is_claimed=False).first() or Person.objects.create(
            name="Lena M. Hoffmann", first_name="Lena", last_name="Hoffmann", is_claimed=False,
            email=None,
        )
        ContributorIdentifier.objects.filter(value__in=[LENA, s.orcid_url(LENA)]).exclude(related=lena).delete()
        ContributorIdentifier.objects.get_or_create(related=lena, type_id=ORCID, value=LENA)
        Affiliation.objects.get_or_create(person=lena, organization=gfz, defaults={"type": Affiliation.MembershipType.MEMBER})
        credit(lena, datasets[:2])

        old = Person.objects.filter(name="L. Hoffmann", is_claimed=False).first() or Person.objects.create(
            name="L. Hoffmann", last_name="Hoffmann", is_claimed=False, email=None,
        )
        if tub:
            Affiliation.objects.get_or_create(person=old, organization=tub, defaults={"type": Affiliation.MembershipType.MEMBER})
        credit(old, datasets[2:3])

        # The demonstration data credits Jonas Weber under an ORCID iD and an email.
        jonas = Person.objects.filter(name="Jonas Weber", is_claimed=False).first()
        if jonas is None:
            jonas = Person.objects.create(name="Jonas Weber", first_name="Jonas", last_name="Weber", is_claimed=False, email="jonas.weber@example.org")
            credit(jonas, datasets[3:5])
        ContributorIdentifier.objects.filter(value__in=[JONAS, s.orcid_url(JONAS)]).exclude(related=jonas).delete()
        ContributorIdentifier.objects.get_or_create(related=jonas, type_id=ORCID, value=JONAS)

        # Invitations: one to answer, one already answered "Don't list me", one "This isn't me".
        chloe = Person.objects.filter(name="Chloé Martin").first()
        if chloe is None:
            chloe = Person.objects.create(name="Chloé Martin", first_name="Chloé", last_name="Martin", is_claimed=False, email="chloe.martin@example.org")
            credit(chloe, datasets[1:3])
        chloe.email = "chloe.martin@example.org"
        chloe.is_claimed, chloe.last_login = False, None
        chloe.save()
        invitation = Invitation.objects.create(profile=chloe, email=chloe.email, invited_by=amara)
        s.send_invitation(invitation)

        # Withholding her name in the review page renames her, so she is found by her names.
        ingrid = Person.objects.filter(first_name="Ingrid", last_name="Lund", is_claimed=False).first()
        if ingrid:
            ingrid.name = "Ingrid Lund"
            ingrid.email = ingrid.email or "ingrid.lund@example.org"
            ingrid.save()
            Invitation.objects.create(
                profile=ingrid, email=ingrid.email, invited_by=amara, answer="objected",
                answered=timezone.now(), objection="no-name",
                note="I sampled the cores but left research in 2021. Please don't show my name.",
            )
        heinrich = Person.objects.filter(name="Heinrich Albrecht", is_claimed=False).first()
        if heinrich:
            heinrich.email = heinrich.email or "h.albrecht@example.org"
            heinrich.save()
            Invitation.objects.create(profile=heinrich, email=heinrich.email, invited_by=amara, answer="not-me", answered=timezone.now())

        # --- A claim and an organisation request for a community manager ---------------
        sofia = person("sofia.rossi-bianchi@example.org", "Sofia", "Rossi-Bianchi")
        sofia.alternative_names = ["Sofia Rossi"]
        sofia.save()
        Onboarding.objects.create(person=sofia, done=ALL_STEPS, completed=timezone.now())
        # Approving her claim joins the profile to hers, so it is put back with its credits.
        ghost = Person.objects.filter(name="Sofia Rossi", is_claimed=False).first()
        if ghost is None:
            ghost = Person.objects.create(
                name="Sofia Rossi", first_name="Sofia", last_name="Rossi", is_claimed=False,
                email="sofia.rossi@example.org",
            )
            moved = Contribution.objects.filter(contributor=sofia)
            if moved.exists():
                moved.update(contributor=ghost)
            else:
                credit(ghost, datasets[5:6])
        sofia.alternative_names = ["Sofia Rossi"]
        sofia.save()
        # The profile is credited at ETH Zurich and she has confirmed an ethz.ch address: the
        # review shows that as evidence, without deciding the claim for the community manager.
        eth = Organization.objects.filter(name="ETH Zurich").first()
        if eth and ghost:
            Affiliation.objects.get_or_create(person=ghost, organization=eth, defaults={"type": Affiliation.MembershipType.MEMBER})
            EmailAddress.objects.update_or_create(user=sofia, email="s.rossi-bianchi@ethz.ch", defaults={"verified": True, "primary": False})
        if ghost:
            ProfileClaim.objects.create(
                claimant=sofia, profile=ghost, profile_name=ghost.name,
                profile_summary="; ".join(c["name"] for c in s.credits_of(ghost)),
                evidence="name",
                note="Rossi is my maiden name. I was a PhD student at ETH Zurich when this was collected.",
            )
        if ngu:
            OrganizationRequest.objects.create(
                person=sofia, organization=ngu, evidence="none", goes_to="community",
                position="Research scientist", note="I coordinate NGU's contributions to this portal.",
            )

        cm = person("community-manager.user@example.com", "Community", "Manager")
        cm.groups.add(Group.objects.get(name="Community Manager"))
        Onboarding.objects.create(person=cm, done=ALL_STEPS, completed=timezone.now())

        self.stdout.write(self.style.SUCCESS("Onboarding prototype seeded."))
