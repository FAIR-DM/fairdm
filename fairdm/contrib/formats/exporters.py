"""Build a record's metadata in each format, from the record itself.

Prototype: written fresh for the formats menu. Where the repo already maps a record
(``fairdm.core.project.transforms``, ``Contributor.to_datacite``), its pieces are reused.
"""

from __future__ import annotations

from collections import OrderedDict

from django.contrib.sites.shortcuts import get_current_site

from fairdm.core.project.transforms import ProjectDataCiteTransform
from fairdm.core.vocabularies import ABSTRACT

from .registry import record_kind

#: DataCite's resourceTypeGeneral for each kind of record.
RESOURCE_TYPE = {
    "project": "Project",
    "dataset": "Dataset",
    # IGSN registers samples as DataCite DOIs of this type. IGSN is being reworked, so check
    # how samples are registered then before relying on it.
    "sample": "PhysicalObject",
    "measurement": "Dataset",
}

#: schema.org's type for each kind of record. schema.org has no type for a physical
#: specimen, so a sample is a ``Thing`` with DataCite's type as its additional type.
SCHEMA_TYPE = {
    "project": "ResearchProject",
    "dataset": "Dataset",
    "sample": "Thing",
    "measurement": "Dataset",
}

DATACITE_PARTS = ProjectDataCiteTransform()


def real_contributor(contributor):
    """The person or organization behind a credit (the relation yields the base class)."""
    if hasattr(contributor, "get_real_instance"):
        return contributor.get_real_instance()
    return contributor


def record_credits(obj):
    """Each credited contributor once, with whether they are a cited creator and their roles."""
    from fairdm.core.vocabularies import CREATOR

    out = []
    for contribution in obj.contributors.all():
        if contribution.contributor is None:
            continue
        roles = list(contribution.roles.all())
        out.append(
            {
                "contributor": real_contributor(contribution.contributor),
                "creator": any(r.uri == CREATOR for r in roles) and contribution.in_citation,
                "roles": [r for r in roles if r.uri != CREATOR],
            }
        )
    return out


def datacite_people(obj):
    from fairdm.core.vocabularies import notation

    creators, contributors = [], []
    for credit in record_credits(obj):
        entry = credit["contributor"].to_datacite()
        if credit["creator"]:
            creators.append(entry)
        for role in credit["roles"]:
            contributors.append({**entry, "contributorType": notation(role)})
    return creators, contributors


def landing_url(obj, request):
    return request.build_absolute_uri(obj.get_absolute_url())


def permalink(obj, request):
    from fairdm.views.permalink import get_permalink

    return get_permalink(obj, request)


def publication_year(obj):
    for attr in ("added", "created", "modified"):
        value = getattr(obj, attr, None)
        if value:
            return value.year
    return None


def record_type_name(obj):
    real = obj.get_real_instance() if hasattr(obj, "get_real_instance") else obj
    name = str(type(real)._meta.verbose_name)
    return name[:1].upper() + name[1:]


def parent_record(obj):
    kind = record_kind(obj)
    if kind == "dataset":
        return obj.project
    if kind in ("sample", "measurement"):
        return obj.dataset
    return None


def record_keywords(obj):
    out = []
    for keyword in obj.keywords.all():
        label = keyword.display_label() if callable(getattr(keyword, "display_label", None)) else str(keyword)
        out.append((label, getattr(keyword, "uri", None)))
    return out


def record_license(obj):
    lic = getattr(obj, "license", None)
    if lic is None:
        return None
    return {
        "name": getattr(lic, "name", str(lic)),
        "url": getattr(lic, "canonical_url", None) or None,
        "id": getattr(lic, "slug", None) or getattr(lic, "short_name", None),
    }


def record_point(obj):
    location = getattr(obj, "location", None)
    if location is None and record_kind(obj) == "measurement" and obj.sample_id:
        location = getattr(obj.sample, "location", None)
    if location is None:
        return None
    return {"latitude": round(location.y, 6), "longitude": round(location.x, 6)}


# --------------------------------------------------------------------------- DataCite


def datacite(obj, request):
    """Describe a record in DataCite's JSON form (Metadata Schema 4.6).

    A person or organization is described as DataCite describes a creator.
    """
    kind = record_kind(obj)
    if kind in ("person", "organization"):
        return obj.to_datacite()

    data = OrderedDict()
    primary, alternate = DATACITE_PARTS._identifiers(obj)
    # Without a DOI, the record's permalink stands in: the short address that never changes.
    data["identifiers"] = primary or [
        {"identifier": permalink(obj, request), "identifierType": "URL"}
    ]
    creators, contributors = datacite_people(obj)
    # A sample or measurement with no creators of its own is credited to its dataset's.
    parent = parent_record(obj)
    if not creators and kind in ("sample", "measurement") and parent is not None:
        creators = datacite_people(parent)[0]
    data["creators"] = creators or [
        {"name": get_current_site(request).name, "nameType": "Organizational"}
    ]
    data["titles"] = [{"title": obj.name}]
    data["publisher"] = {"name": get_current_site(request).name}
    if year := publication_year(obj):
        data["publicationYear"] = str(year)
    data["types"] = {
        "resourceTypeGeneral": RESOURCE_TYPE[kind],
        "resourceType": record_type_name(obj),
    }
    if keywords := record_keywords(obj):
        data["subjects"] = [
            {"subject": label, **({"valueUri": uri} if uri else {})}
            for label, uri in keywords
        ]
    if contributors:
        data["contributors"] = contributors
    if dates := DATACITE_PARTS._dates(obj):
        data["dates"] = dates
    if alternate:
        data["alternateIdentifiers"] = alternate
    related = []
    if parent := parent_record(obj):
        related.append(
            {
                "relatedIdentifier": landing_url(parent, request),
                "relatedIdentifierType": "URL",
                "relationType": "IsPartOf",
            }
        )
    if kind == "measurement" and obj.sample_id:
        related.append(
            {
                "relatedIdentifier": landing_url(obj.sample, request),
                "relatedIdentifierType": "URL",
                "relationType": "IsDerivedFrom",
            }
        )
    if related:
        data["relatedIdentifiers"] = related
    if lic := record_license(obj):
        right = {"rights": lic["name"]}
        if lic["url"]:
            right["rightsUri"] = lic["url"]
        data["rightsList"] = [right]
    if descriptions := DATACITE_PARTS._descriptions(obj):
        data["descriptions"] = descriptions
    if point := record_point(obj):
        data["geoLocations"] = [
            {
                "geoLocationPoint": {
                    "pointLatitude": point["latitude"],
                    "pointLongitude": point["longitude"],
                }
            }
        ]
    if getattr(obj, "funding", None):
        data["fundingReferences"] = list(obj.funding)
    data["url"] = landing_url(obj, request)
    data["schemaVersion"] = "http://datacite.org/schema/kernel-4"
    return data


# --------------------------------------------------------------------------- schema.org


def schema_person(contributor):
    return {
        k: v
        for k, v in contributor.to_public_schema_org().items()
        if k not in ("@context",)
    }


def schema_org(obj, request):
    """Describe a record as schema.org JSON-LD."""
    kind = record_kind(obj)
    if kind in ("person", "organization"):
        url = landing_url(obj, request)
        body = {k: v for k, v in obj.to_public_schema_org().items() if k != "@context"}
        return OrderedDict(
            [("@context", "https://schema.org/"), ("@type", body.pop("@type", None)), ("@id", url), ("url", url), *body.items()]
        )

    url = landing_url(obj, request)
    data = OrderedDict(
        [
            ("@context", "https://schema.org/"),
            ("@type", SCHEMA_TYPE[kind]),
            ("@id", url),
            ("name", obj.name),
            ("url", url),
        ]
    )
    if kind == "sample":
        data["additionalType"] = record_type_name(obj)
    elif kind == "measurement":
        data["measurementTechnique"] = record_type_name(obj)
    primary, alternate = DATACITE_PARTS._identifiers(obj)
    identifiers = [f"https://doi.org/{i['identifier']}" for i in primary]
    identifiers += [i["alternateIdentifier"] for i in alternate]
    if identifiers:
        data["identifier"] = identifiers if len(identifiers) > 1 else identifiers[0]
    abstract = next(
        (d.value for d in obj.descriptions.all() if d.type_id == ABSTRACT), None
    )
    if abstract:
        data["description"] = abstract
    if keywords := record_keywords(obj):
        data["keywords"] = [pair[0] for pair in keywords]
    creators, others = [], []
    for credit in record_credits(obj):
        person = schema_person(credit["contributor"])
        (creators if credit["creator"] else others).append(person)
    parent = parent_record(obj)
    if not creators and kind in ("sample", "measurement") and parent is not None:
        creators = [
            schema_person(c["contributor"]) for c in record_credits(parent) if c["creator"]
        ]
    if creators:
        data["creator"] = creators
    if others:
        data["contributor"] = others
    if lic := record_license(obj):
        data["license"] = lic["url"] or lic["name"]
    if parent := parent_record(obj):
        data["isPartOf"] = {
            "@type": SCHEMA_TYPE[record_kind(parent)],
            "@id": landing_url(parent, request),
            "name": parent.name,
        }
    if point := record_point(obj):
        data["spatialCoverage"] = {
            "@type": "Place",
            "geo": {"@type": "GeoCoordinates", **point},
        }
    if getattr(obj, "modified", None):
        data["dateModified"] = obj.modified.date().isoformat()
    data["publisher"] = {"@type": "Organization", "name": get_current_site(request).name}
    return data


# --------------------------------------------------------------------------- DataCite XML


def add_element(parent, name, text=None, **attrs):
    from xml.etree.ElementTree import SubElement

    node = SubElement(parent, name, {k: str(v) for k, v in attrs.items() if v not in (None, "")})
    if text not in (None, ""):
        node.text = str(text)
    return node


def add_name_entry(parent, tag, entry):
    node = add_element(parent, tag, **({"contributorType": entry["contributorType"]} if "contributorType" in entry else {}))
    add_element(node, f"{tag}Name", entry.get("name"), nameType=entry.get("nameType"))
    if entry.get("givenName"):
        add_element(node, "givenName", entry["givenName"])
    if entry.get("familyName"):
        add_element(node, "familyName", entry["familyName"])
    for ident in entry.get("nameIdentifiers", []):
        add_element(node, "nameIdentifier", ident.get("nameIdentifier"), nameIdentifierScheme=ident.get("nameIdentifierScheme"), schemeURI=ident.get("schemeURI"))
    for aff in entry.get("affiliation", []):
        add_element(node, "affiliation", aff.get("name"), affiliationIdentifier=aff.get("affiliationIdentifier"), affiliationIdentifierScheme=aff.get("affiliationIdentifierScheme"))


def datacite_xml(data: dict) -> str:
    """Write DataCite JSON as DataCite XML (kernel-4).

    Covers the properties :func:`datacite` writes.
    """
    from xml.dom import minidom
    from xml.etree.ElementTree import Element, tostring

    ns = "http://datacite.org/schema/kernel-4"
    root = Element(
        "resource",
        {
            "xmlns": ns,
            "xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance",
            "xsi:schemaLocation": f"{ns} http://schema.datacite.org/meta/kernel-4/metadata.xsd",
        },
    )
    for ident in data.get("identifiers", [])[:1]:
        add_element(root, "identifier", ident["identifier"], identifierType=ident["identifierType"])
    creators = add_element(root, "creators")
    for entry in data.get("creators", []):
        add_name_entry(creators, "creator", entry)
    titles = add_element(root, "titles")
    for title in data.get("titles", []):
        add_element(titles, "title", title["title"])
    add_element(root, "publisher", data.get("publisher", {}).get("name"))
    add_element(root, "publicationYear", data.get("publicationYear"))
    types = data.get("types", {})
    add_element(root, "resourceType", types.get("resourceType"), resourceTypeGeneral=types.get("resourceTypeGeneral"))
    if data.get("subjects"):
        subjects = add_element(root, "subjects")
        for s in data["subjects"]:
            add_element(subjects, "subject", s["subject"], valueURI=s.get("valueUri"))
    if data.get("contributors"):
        contributors = add_element(root, "contributors")
        for entry in data["contributors"]:
            add_name_entry(contributors, "contributor", entry)
    if data.get("dates"):
        dates = add_element(root, "dates")
        for d in data["dates"]:
            add_element(dates, "date", d["date"], dateType=d["dateType"], dateInformation=d.get("dateInformation"))
    if data.get("alternateIdentifiers"):
        alts = add_element(root, "alternateIdentifiers")
        for a in data["alternateIdentifiers"]:
            add_element(alts, "alternateIdentifier", a["alternateIdentifier"], alternateIdentifierType=a["alternateIdentifierType"])
    if data.get("relatedIdentifiers"):
        rel = add_element(root, "relatedIdentifiers")
        for r in data["relatedIdentifiers"]:
            add_element(rel, "relatedIdentifier", r["relatedIdentifier"], relatedIdentifierType=r["relatedIdentifierType"], relationType=r["relationType"])
    if data.get("rightsList"):
        rights = add_element(root, "rightsList")
        for r in data["rightsList"]:
            add_element(rights, "rights", r["rights"], rightsURI=r.get("rightsUri"))
    if data.get("descriptions"):
        descs = add_element(root, "descriptions")
        for d in data["descriptions"]:
            add_element(descs, "description", d["description"], descriptionType=d["descriptionType"])
    if data.get("geoLocations"):
        geo = add_element(root, "geoLocations")
        for g in data["geoLocations"]:
            loc = add_element(geo, "geoLocation")
            point = add_element(loc, "geoLocationPoint")
            add_element(point, "pointLongitude", g["geoLocationPoint"]["pointLongitude"])
            add_element(point, "pointLatitude", g["geoLocationPoint"]["pointLatitude"])
    if data.get("fundingReferences"):
        funding = add_element(root, "fundingReferences")
        for f in data["fundingReferences"]:
            ref = add_element(funding, "fundingReference")
            add_element(ref, "funderName", f.get("funderName"))
            if f.get("funderIdentifier"):
                add_element(ref, "funderIdentifier", f["funderIdentifier"], funderIdentifierType=f.get("funderIdentifierType", "Other"))
            if f.get("awardNumber"):
                add_element(ref, "awardNumber", f["awardNumber"], awardURI=f.get("awardURI"))
            if f.get("awardTitle"):
                add_element(ref, "awardTitle", f["awardTitle"])
    return minidom.parseString(tostring(root, encoding="unicode")).toprettyxml(indent="  ", encoding="UTF-8").decode()
