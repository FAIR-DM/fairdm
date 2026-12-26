"""Examples for the Organization reference page."""


def university():
    """Read the summary and the owner of an organisation."""
    from fairdm.contrib.contributors.models import Organization

    uni = Organization.objects.get(name="University of Potsdam")
    return (
        uni.summary,  # "Education · Potsdam, Germany"
        uni.owner(),  # the person who manages it
    )


def by_type_and_parent():
    """Filter by type and read a parent."""
    from fairdm.contrib.contributors.choices import OrganizationType
    from fairdm.contrib.contributors.models import Organization

    education = Organization.objects.filter(type=OrganizationType.EDUCATION)
    faculty = Organization.objects.get(name="Faculty of Science")
    return education, faculty.parent  # <Organization: University of Potsdam>


def place():
    """Write an organisation's place."""
    from fairdm.contrib.contributors.models import Organization

    uni = Organization.objects.get(name="University of Potsdam")
    return (
        uni.get_location_display(),  # "Potsdam, Germany"
        uni.summary,  # "Education · Potsdam, Germany"
    )


def hierarchy():
    """Read the parent and the descendants of a faculty."""
    from fairdm.contrib.contributors.models import Organization

    faculty = Organization.objects.get(name="Faculty of Science")
    return (
        faculty.get_hierarchy()["parent"],  # <Organization: University of Potsdam>
        faculty.parent.get_descendant_ids(),  # {faculty.pk, ...}
    )


def hand_over(gfz, ada):
    """Make a member the owner of an organisation."""
    before = gfz.is_managed_by(ada)  # False
    gfz.transfer_ownership(ada)
    return before, gfz.owner()  # <Person: Ada Lovelace>


def manage_permission(gfz):
    """Ask the permission backend whether the owner may manage the organisation."""
    owner = gfz.owner()
    return owner.has_perm("contributors.manage_organization", gfz)  # True


def email_domains():
    """Match addresses against the domains of an organisation."""
    from fairdm.contrib.contributors.models import Organization

    gfz = Organization.objects.get(name="GFZ Helmholtz Centre")
    return (
        gfz.has_email_at("ada@gfz.de", ["gfz.de"]),  # True
        gfz.has_email_at("ada@mail.gfz.de", ["gfz.de"]),  # True
        gfz.has_email_at("ada@evil-gfz.de", ["gfz.de"]),  # False
        gfz.has_email_at("ada@gfz.de.evil.net", ["gfz.de"]),  # False
    )


def public_projects():
    """List the public projects an organisation is credited on or owns."""
    from fairdm.contrib.contributors.models import Organization

    gfz = Organization.objects.get(name="GFZ Helmholtz Centre")
    return gfz.get_public_projects()  # credited and owned, public only


def initials_and_ror():
    """Read initials and fetch an organisation from ROR."""
    from fairdm.contrib.contributors.models import Organization

    gfz = Organization(name="GFZ Helmholtz Centre")
    return (
        gfz.get_initials(),  # "GFZ"
        Organization.from_ror("https://ror.org/04aj4c181"),  # fetches the record
    )


def near_potsdam():
    """Find organisations by where they are."""
    from django.contrib.gis.geos import Point

    from fairdm.contrib.contributors.models import Organization

    inside = Organization.objects.inside((13.0, 52.0, 14.0, 53.0))
    close = Organization.objects.within_distance(Point(13.0, 52.4, srid=4326), 10_000)
    nearest = Organization.objects.nearest(Point(13.0, 52.4, srid=4326))[0].distance.m
    return inside, close, nearest
