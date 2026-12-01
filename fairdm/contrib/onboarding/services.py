"""The logic of the onboarding prototype: ORCID, ROR, finding a person's credits, claiming them,
and deciding who may take control of an organisation."""

import re
import unicodedata
from functools import lru_cache
from urllib.parse import urlparse

import requests
from allauth.account.models import EmailAddress
from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone
from rapidfuzz.fuzz import ratio, token_sort_ratio

from fairdm.contrib.contributors.models import (
    Affiliation,
    Contribution,
    ContributorIdentifier,
    Organization,
    Person,
)
from fairdm.contrib.contributors.services.merge import merge_persons
from fairdm.core.vocabularies import IDENTIFIER_TYPES, ISNI, ORCID, ROR

RESEARCHER_ID = f"{IDENTIFIER_TYPES}/researcher-id"

from .models import OrganizationRequest, ProfileClaim

# --- ORCID -------------------------------------------------------------------------------


def orcid_check_digit(base):
    """The ISO 7064 11,2 check character of the first fifteen digits of an ORCID iD."""
    total = 0
    for digit in base:
        total = (total + int(digit)) * 2
    result = (12 - total % 11) % 11
    return "X" if result == 10 else str(result)


def orcid_id(base15):
    digits = base15 + orcid_check_digit(base15)
    return "-".join(digits[i : i + 4] for i in range(0, 16, 4))


# FAKED: the ORCID sign-in is simulated. These are fictional people standing in for what the
# ORCID public API returns after an `/authenticate` sign-in: the iD, the public names and the
# public employments. ORCID never gives an email to a public API client.
ORCID_RECORDS = {
    orcid_id("000000027341501"): {
        "given": "Lena",
        "family": "Hoffmann",
        "credit": "Lena M. Hoffmann",
        "other_names": ["L. M. Hoffmann"],
        "employments": [
            {"ror": "04z8jg394", "name": "GFZ Helmholtz Centre for Geosciences",
             "department": "Section 4.8 Geoenergy", "role": "Postdoctoral researcher",
             "start": "2021", "end": ""},
            {"ror": "03v4gjf40", "name": "Technische Universität Berlin",
             "department": "Applied Geosciences", "role": "Doctoral researcher",
             "start": "2016", "end": "2021"},
        ],
        "note": "Credited on two datasets in this portal under this iD.",
    },
    orcid_id("000000019822441"): {
        "given": "Tomás",
        "family": "Ferreira Lopes",
        "credit": "",
        "other_names": [],
        "employments": [
            {"ror": "01c27hj86", "name": "University of Lisbon", "department": "Instituto Dom Luiz",
             "role": "Researcher", "start": "2019", "end": ""},
        ],
        "note": "New to the portal: nothing here is credited to this iD.",
    },
    # The iD the portal's demonstration data already credits Jonas Weber under.
    "0000-0001-5109-3700": {
        "given": "Jonas",
        "family": "Weber",
        "credit": "",
        "other_names": ["J. Weber"],
        "employments": [
            {"ror": "03bnmw459", "name": "University of Potsdam", "department": "Institute of Geosciences",
             "role": "Doctoral researcher", "start": "2023", "end": ""},
        ],
        "note": "The iD regular.user2 links. A profile credited under it is waiting.",
    },
    orcid_id("000000031415926"): {
        "given": "Amara",
        "family": "Okafor",
        "credit": "Amara N. Okafor",
        "other_names": ["A. N. Okafor"],
        "employments": [
            {"ror": "04z8jg394", "name": "GFZ Helmholtz Centre for Geosciences",
             "department": "Geothermal Systems Lab", "role": "Group leader",
             "start": "2018", "end": ""},
        ],
        "note": "Already linked to regular.user.",
    },
}


def orcid_url(value):
    bare = (value or "").strip().removeprefix("https://orcid.org/").removeprefix("http://orcid.org/")
    return f"https://orcid.org/{bare}"


# FAKED: the dev server has no ORCID app credentials, so allauth's test provider ("dummy") stands
# in for ORCID's sign-in. Its account IDs are integers: each one is one of the records above.
TEST_ORCID_IDS = list(ORCID_RECORDS)


def orcid_from_social(provider, uid):
    """The ORCID iD an allauth social account proves, or None."""
    if provider == "orcid":
        return uid
    if provider == "dummy":
        try:
            return TEST_ORCID_IDS[int(uid) - 1]
        except (ValueError, IndexError):
            return None
    return None


def orcid_social_account(person):
    """The allauth social account that proves the person's ORCID iD, or None."""
    from allauth.socialaccount.models import SocialAccount

    for account in SocialAccount.objects.filter(user=person, provider__in=["orcid", "dummy"]):
        if orcid_from_social(account.provider, account.uid):
            return account
    return None


def orcid_of(person):
    """The person's ORCID iD if they proved it by signing in to ORCID, else None."""
    account = orcid_social_account(person)
    return orcid_from_social(account.provider, account.uid) if account else None


def add_orcid_identifier(person, orcid):
    """Put a proved ORCID iD on the person's profile, where credits read it from."""
    held = ContributorIdentifier.objects.filter(
        type_id=ORCID, value__in=[orcid, orcid_url(orcid)]
    ).first()
    if held is None:
        ContributorIdentifier.objects.create(related=person, type_id=ORCID, value=orcid)
    # An iD already on another, unclaimed profile is left there: the "Is this you?" step
    # offers that profile, and joining it moves the identifier across.


# --- ROR ---------------------------------------------------------------------------------

ROR_API = "https://api.ror.org/v2/organizations"
ROR_TYPES = {
    "education": "Education", "funder": "Funder", "healthcare": "Healthcare",
    "company": "Company", "archive": "Archive", "nonprofit": "Nonprofit",
    "government": "Government", "facility": "Facility", "other": "Other",
}


def shape_ror(item):
    names = item.get("names", [])
    display = next((n["value"] for n in names if "ror_display" in n["types"]), None)
    if not display or item.get("status") != "active":
        return None
    place = (item.get("locations") or [{}])[0].get("geonames_details") or {}
    parent = next((r for r in item.get("relationships", []) if r["type"] == "parent"), None)
    return {
        "ror": item["id"].rsplit("/", 1)[-1],
        "name": display,
        "aliases": [n["value"] for n in names if n["value"] != display][:4],
        "type": ROR_TYPES.get((item.get("types") or ["other"])[0], "Other"),
        "type_key": (item.get("types") or ["other"])[0],
        "city": place.get("name", ""),
        "country": place.get("country_name", ""),
        "domains": item.get("domains") or [],
        "website": next((l["value"] for l in item.get("links", []) if l["type"] == "website"), ""),
        "parent": parent["label"] if parent else "",
    }


@lru_cache(maxsize=256)
def ror_search(term):
    """Active organisations ROR finds for a name, at most eight."""
    try:
        r = requests.get(ROR_API, params={"query": term}, timeout=6)
        r.raise_for_status()
    except requests.RequestException:
        return None
    return [rec for rec in map(shape_ror, r.json().get("items", [])) if rec][:8]


@lru_cache(maxsize=256)
def ror_record(ror_id):
    try:
        r = requests.get(f"{ROR_API}/{ror_id}", timeout=6)
        r.raise_for_status()
    except requests.RequestException:
        return None
    return shape_ror(r.json())


def ror_id_of(org):
    held = org.identifiers.filter(type_id=ROR).first()
    return held.value.rsplit("/", 1)[-1] if held else None


def organization_for_ror(record):
    """The portal's organisation under a ROR ID, made from the ROR record if it isn't there."""
    held = ContributorIdentifier.objects.filter(
        type_id=ROR, value__in=[record["ror"], f"https://ror.org/{record['ror']}"]
    ).select_related("related").first()
    if held:
        return held.related.get_real_instance()
    with transaction.atomic():
        org = Organization.objects.create(
            name=record["name"],
            type=record.get("type_key") or None,
            city=record.get("city", "")[:255],
            links=[record["website"]] if record.get("website") else [],
            alternative_names=record.get("aliases", []),
        )
        ContributorIdentifier.objects.create(related=org, type_id=ROR, value=record["ror"])
    return org


def domains_of(org):
    """The email domains that show someone works at an organisation.

    ROR lists them. An organisation that isn't in ROR, such as a research group, takes the
    domains of the organisation it is part of.
    """
    data = org.synced_data or {}
    domains = list(data.get("domains") or [])
    ror_id = ror_id_of(org)
    if not domains and ror_id:
        record = ror_record(ror_id)
        if record:
            domains = record["domains"]
            org.synced_data = {**data, "domains": domains}
            Organization.objects.filter(pk=org.pk).update(synced_data=org.synced_data)
    if not domains and org.parent_id:
        domains = domains_of(org.parent.get_real_instance())
    return domains


def email_matches(email, domains):
    host = email.rsplit("@", 1)[-1].lower()
    return any(host == d or host.endswith("." + d) for d in domains)


def verified_emails(person):
    emails = set(
        EmailAddress.objects.filter(user=person, verified=True).values_list("email", flat=True)
    )
    if person.email:
        emails.add(person.email)
    return {e.lower() for e in emails}


def domain_email(person, org):
    """A confirmed email of the person's at one of the organisation's domains, or None."""
    domains = domains_of(org)
    return next((e for e in sorted(verified_emails(person)) if email_matches(e, domains)), None)


def managers_of(org):
    return (
        Affiliation.objects.filter(
            organization=org, type__gte=Affiliation.MembershipType.ADMIN, end_date__isnull=True
        )
        .select_related("person")
        .order_by("-type", "person__name")
    )


def role_in(person, org):
    aff = Affiliation.objects.filter(person=person, organization=org).first()
    return aff.type if aff else None


# --- Finding a person's credits ----------------------------------------------------------


def fold(text):
    text = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in text if not unicodedata.combining(c)).lower().strip()


def split_name(name):
    """Given names and family name of a display name: "Weber, Jonas" or "Jonas Weber"."""
    name = (name or "").strip()
    if "," in name:
        family, given = [p.strip() for p in name.split(",", 1)]
        return given, family
    parts = name.split()
    if len(parts) < 2:
        return "", name
    return " ".join(parts[:-1]), parts[-1]


def names_of(person):
    names = {person.name, f"{person.first_name} {person.last_name}".strip()}
    names.update(person.alternative_names or [])
    return [n for n in names if n and n.strip()]


def name_match(mine, theirs):
    """How a name matches another, or None: "same" or "initial"."""
    if token_sort_ratio(fold(mine), fold(theirs)) >= 88:
        return "same"
    g1, f1 = split_name(mine)
    g2, f2 = split_name(theirs)
    if not (f1 and f2 and g1 and g2):
        return None
    # A family name spelt one letter differently (Hoffman, Hoffmann) is still the same name.
    if ratio(fold(f1), fold(f2)) < 85:
        return None
    first1, first2 = fold(g1).split()[0].rstrip("."), fold(g2).split()[0].rstrip(".")
    if len(first1) > 1 and len(first2) > 1:
        # Two written-out given names: Lena is not Lukas, whatever their initials.
        return "same" if first1 == first2 else None
    if first1[0] == first2[0]:
        return "initial"
    return None


def credits_of(ghost):
    """The records a profile is credited on, each with its kind, name, address and roles."""
    rows = []
    for c in Contribution.objects.filter(contributor=ghost).prefetch_related("roles"):
        obj = c.content_object
        if obj is None:
            continue
        rows.append({
            "kind": obj._meta.verbose_name,
            "kind_key": obj._meta.model_name,
            "name": str(obj),
            "url": obj.get_absolute_url() if hasattr(obj, "get_absolute_url") else "",
            "roles": [str(r) for r in c.roles.all()],
            "affiliation": str(c.affiliation) if c.affiliation_id else "",
        })
    return rows


def unclaimed_people():
    return Person.objects.filter(is_claimed=False, last_login__isnull=True).exclude(
        is_superuser=True
    )


def candidates_for(person):
    """Profiles in the portal that may be this person's, strongest evidence first.

    Each is ``{"profile", "evidence", "why", "strong", "badges", "shared"}``. ``badges`` are
    (text, variant) pairs naming how the profile matched.
    """
    seen = {}
    decided = set(
        ProfileClaim.objects.filter(claimant=person)
        .exclude(profile__isnull=True)
        .values_list("profile_id", flat=True)
    )
    pool = unclaimed_people().exclude(pk=person.pk).exclude(pk__in=decided)

    orcid = orcid_of(person)
    if orcid:
        ids = ContributorIdentifier.objects.filter(
            type_id=ORCID, value__in=[orcid, orcid_url(orcid)]
        ).values_list("related_id", flat=True)
        for ghost in pool.filter(pk__in=ids):
            seen[ghost.pk] = (ghost, ProfileClaim.Evidence.ORCID, f"Credited under your ORCID iD {orcid}", "ORCID iD match")

    emails = verified_emails(person)
    if emails:
        held = EmailAddress.objects.filter(email__in=emails).values_list("user_id", flat=True)
        for ghost in pool.filter(Q(email__in=emails) | Q(pk__in=held)):
            if ghost.pk not in seen:
                address = ghost.email if ghost.email in emails else sorted(emails)[0]
                seen[ghost.pk] = (ghost, ProfileClaim.Evidence.EMAIL, f"Credited under your email {address}", "Email match")

    mine = names_of(person)
    for ghost in pool.exclude(pk__in=seen.keys()).only("pk", "name", "alternative_names"):
        for theirs in [ghost.name, *(ghost.alternative_names or [])]:
            how = next((name_match(m, theirs) for m in mine if name_match(m, theirs)), None)
            if how:
                why = "The same name as yours" if how == "same" else "Your family name and first initial"
                seen[ghost.pk] = (ghost, ProfileClaim.Evidence.NAME, why, "Exact match" if how == "same" else "Loose match")
                break

    # Within each kind of evidence, profiles credited at one of your organisations come first.
    order = {ProfileClaim.Evidence.ORCID: 0, ProfileClaim.Evidence.EMAIL: 1, ProfileClaim.Evidence.NAME: 2}
    my_orgs = set(person.affiliations.values_list("organization_id", flat=True))
    shared = {}
    for ghost, *_ in seen.values():
        theirs = set(ghost.affiliations.values_list("organization_id", flat=True))
        theirs |= set(Contribution.objects.filter(contributor=ghost, affiliation__isnull=False)
                      .values_list("affiliation_id", flat=True))
        shared[ghost.pk] = len(my_orgs & theirs)
    out = []
    for ghost, evidence, why, match in sorted(seen.values(), key=lambda t: (order[t[1]], -shared[t[0].pk], t[0].name)):
        strong = evidence != ProfileClaim.Evidence.NAME
        badges = [(match, "success" if strong or match == "Exact match" else "warning")]
        if shared[ghost.pk]:
            badges.append(("Same organisation", "info"))
        profile = Person.objects.get(pk=ghost.pk)
        out.append({
            "profile": profile,
            "organisation": organisation_of(profile),
            "evidence": evidence,
            "why": why,
            "strong": strong,
            "badges": badges,
            "shared": shared[ghost.pk],
        })
    return out


def organisation_of(profile):
    """Where a profile works: its main organisation, else the one it is most often credited at."""
    aff = profile.affiliations.select_related("organization").order_by("-is_primary", "end_date").first()
    if aff:
        return aff.organization.name
    top = (Contribution.objects.filter(contributor=profile, affiliation__isnull=False)
           .values("affiliation__name").annotate(n=Count("pk")).order_by("-n").first())
    return top["affiliation__name"] if top else ""


def join_profile(person, ghost, evidence, decided_by=None, note=""):
    """Join an unclaimed profile into the person's account: its credits, identifiers and
    affiliations become theirs, and its name is kept among their other names."""
    with transaction.atomic():
        summary = "; ".join(c["name"] for c in credits_of(ghost))
        others = list(person.alternative_names or [])
        for n in [ghost.name, *(ghost.alternative_names or [])]:
            if n and n not in others and n != person.name:
                others.append(n)
        claim = ProfileClaim.objects.create(
            claimant=person,
            profile=None,
            profile_name=ghost.name,
            profile_summary=summary,
            evidence=evidence,
            note=note,
            status=ProfileClaim.Status.APPROVED,
            decided_by=decided_by,
            decided=timezone.now(),
        )
        # The unclaimed profile's ORCID iD moves across. Drop it first if the person
        # already holds the same one, which the unique value would refuse.
        mine = set(person.identifiers.values_list("value", flat=True))
        ghost.identifiers.filter(value__in=mine).delete()
        merge_persons(person, ghost)
        person.refresh_from_db()
        person.alternative_names = others
        person.save(update_fields=["alternative_names"])
    return claim


def ask_to_join(person, ghost, note):
    return ProfileClaim.objects.create(
        claimant=person,
        profile=ghost,
        profile_name=ghost.name,
        profile_summary="; ".join(c["name"] for c in credits_of(ghost)),
        evidence=ProfileClaim.Evidence.NAME,
        note=note,
    )


# --- Organisations -----------------------------------------------------------------------


def control_route(person, org):
    """How the person can take control of an organisation's page, and what it will say.

    Returns ``{"route", "email", "managers"}``, where route is:
    ``manager`` (they already manage it), ``domain`` (their email gives control at once),
    ``managers`` (its managers decide) or ``community`` (a community manager decides).
    """
    managers = list(managers_of(org))
    if any(m.person_id == person.pk for m in managers):
        return {"route": "manager", "email": None, "managers": managers}
    email = domain_email(person, org)
    if managers:
        return {"route": "managers", "email": email, "managers": managers}
    if email:
        return {"route": "domain", "email": email, "managers": managers}
    return {"route": "community", "email": None, "managers": managers}


def make_manager(person, org, kind=Affiliation.MembershipType.ADMIN):
    aff, _created = Affiliation.objects.get_or_create(
        person=person, organization=org, defaults={"type": kind}
    )
    if aff.type < kind:
        aff.type = kind
        aff.save(update_fields=["type"])
    return aff


def approve_request(req, by):
    org = req.organization
    kind = (
        Affiliation.MembershipType.OWNER
        if not managers_of(org).filter(type=Affiliation.MembershipType.OWNER).exists()
        else Affiliation.MembershipType.ADMIN
    )
    make_manager(req.person, org, kind)
    req.status = OrganizationRequest.Status.APPROVED
    req.decided_by = by
    req.decided = timezone.now()
    req.save()


def website_host(url):
    return urlparse(url).hostname or ""


# The identifiers a person can add beside their ORCID iD. ResearcherID is in the vocabulary's
# person identifiers. ISNI (ISO 27729) names people too, and DataCite takes it as a creator's
# name identifier. ORCID is never typed in: it is proved by signing in to ORCID.
IDENTIFIER_FIELDS = [
    (RESEARCHER_ID, "ResearcherID", r"^[A-Z]{1,3}-\d{4}-(19|20)\d{2}$", "A-1234-2008",
     "From Web of Science."),
    (ISNI, "ISNI", r"^\d{4} ?\d{4} ?\d{4} ?\d{3}[\dX]$", "0000 0001 2345 6789",
     "Used by libraries and publishers."),
]


def clean_identifier(pattern, value):
    return value.strip().upper() if re.match(pattern, value.strip().upper()) else None


# --- Invitations -------------------------------------------------------------------------


def send_invitation(invitation, base_url="http://devserver:8000"):
    """Email a person credited before they joined, with a link to answer."""
    from django.conf import settings
    from django.core.mail import send_mail
    from django.urls import reverse

    portal = getattr(settings, "FAIRDM_PORTAL_NAME", None) or "FairDM"
    inviter = invitation.invited_by.name if invitation.invited_by else "Someone"
    credits = credits_of(invitation.profile)
    lines = [f"Hello {invitation.profile.name},", "",
             f"{inviter} has credited you on {len(credits)} record{'s' if len(credits) != 1 else ''} in {portal}, a research data portal:", ""]
    lines += [f"- {c['kind']}: {c['name']}" for c in credits]
    lines += ["", "Your name is shown publicly with these records. This email address is seen only by the portal's staff.", "",
              "See what you're credited on:",
              base_url + reverse("onboarding:invitation", kwargs={"token": invitation.token}), "",
              "From there you can set up an account to look after your profile, tell us it isn't you, or ask not to be listed.", "",
              f"You're getting this because {inviter} gave this address when crediting you. If you do nothing, the credit stays and we won't email you about it again."]
    send_mail(f"{inviter} credited you in {portal}", "\n".join(lines), None, [invitation.email])
