"""Examples for the Affiliating reference page."""


def start(ada, survey):
    from fairdm.contrib.contributors.services.affiliating import (
        Affiliating,
        AffiliationRefused,
    )

    try:
        affiliation = Affiliating(ada).affiliate(
            survey, department="Sediment lab", start="2024", end="", primary=False
        )
    except AffiliationRefused as refused:
        return str(refused)
    return affiliation


def has_confirmed_email_at(ada, survey):
    from fairdm.contrib.contributors.services.affiliating import Affiliating

    return Affiliating(ada).has_confirmed_email_at(survey)


def confirmed_email_at(ada, survey):
    from fairdm.contrib.contributors.services.affiliating import Affiliating

    return Affiliating(ada).confirmed_email_at(survey)  # "ada@survey.example"


def create_organization(ada):
    from fairdm.contrib.contributors.services.affiliating import Affiliating

    return Affiliating(ada).create_organization("Core Library", "other", "Bern")


def affiliate(grace, survey):
    from fairdm.contrib.contributors.services.affiliating import Affiliating

    return Affiliating(grace).affiliate(
        survey, department="", start="", end="", primary=False
    )


def end(ada, affiliation):
    from fairdm.contrib.contributors.services.affiliating import Affiliating

    Affiliating(ada).end(affiliation)


def remove(ada, affiliation):
    from fairdm.contrib.contributors.services.affiliating import Affiliating

    Affiliating(ada).remove(affiliation)


def make_primary(ada, affiliation):
    from fairdm.contrib.contributors.services.affiliating import Affiliating

    Affiliating(ada).make_primary(affiliation)


def require_theirs(ada, affiliation):
    from fairdm.contrib.contributors.services.affiliating import Affiliating

    Affiliating(ada).require_theirs(affiliation)


def require_changeable(ada, affiliation):
    from fairdm.contrib.contributors.services.affiliating import Affiliating

    Affiliating(ada).require_changeable(affiliation, "end")


def refused_removal(ada, owner_affiliation):
    from fairdm.contrib.contributors.services.affiliating import (
        Affiliating,
        AffiliationRefused,
    )

    try:
        Affiliating(ada).remove(owner_affiliation)
    except AffiliationRefused as refused:
        return str(refused)


def managers(survey):
    from fairdm.contrib.contributors.models import Affiliation

    return Affiliation.objects.filter(organization=survey).managers()


def domains(survey):
    return survey.domains()  # ["survey.example"]


def has_email_at(survey):
    return survey.has_email_at("ada@mail.survey.example")
