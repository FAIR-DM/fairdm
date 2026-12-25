"""Examples for the Affiliation reference page."""


def start(ada, survey):
    from fairdm.contrib.contributors.models import Affiliation

    return Affiliation.objects.create(
        person=ada,
        organization=survey,
        type=Affiliation.MembershipType.MEMBER,
        is_primary=True,
    )


def fields(ada):
    from fairdm.contrib.contributors.models import Affiliation

    affiliation = Affiliation.objects.get(person=ada)
    return affiliation.type, affiliation.is_primary  # 1, True


def membership_types():
    from fairdm.contrib.contributors.models import Affiliation

    verified = Affiliation.objects.filter(type__gte=Affiliation.MembershipType.MEMBER)
    return verified, Affiliation.MembershipType.OWNER.label  # "Owner"


def display_dates(grace):
    from fairdm.contrib.contributors.models import Affiliation

    past = Affiliation.objects.get(person=grace, end_date__isnull=False)
    return past.start_display, past.end_display  # "2015", "May 2019"


def clean(affiliation):
    affiliation.full_clean()


def save(affiliation):
    affiliation.is_primary = True
    affiliation.save()


def text(affiliation):
    return str(affiliation)  # "Ada Byron - Geological Survey"


def primary(ada):
    from fairdm.contrib.contributors.models import Affiliation

    return Affiliation.objects.filter(person=ada).primary()


def current(survey):
    return survey.affiliations.current()


def past(survey):
    return survey.affiliations.past()


def owners(survey):
    return survey.affiliations.owners()


def managers(survey):
    return survey.affiliations.managers()
