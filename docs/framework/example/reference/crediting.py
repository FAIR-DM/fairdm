"""Examples for the Crediting reference page."""


def start(archivist):
    from loans.credits import ARCHIVIST
    from sediments.models import SedimentSample

    from fairdm.contrib.contributors.services.crediting import Crediting

    sample = SedimentSample.objects.get(core_number="C-14")
    crediting = Crediting(sample)
    return crediting.credit(archivist, roles=[ARCHIVIST])


def add(crediting, ada, survey):
    return crediting.add(ada, organization=survey)


def credit(crediting, ada):
    from loans.credits import ARCHIVIST

    return crediting.credit(ada, roles=[ARCHIVIST])


def update(crediting, contribution):
    from fairdm.contrib.contributors.choices import ContributionLevel

    crediting.update(contribution, roles=[], level=ContributionLevel.EDIT)


def remove(crediting, contribution):
    crediting.remove(contribution)


def move(crediting, contribution):
    crediting.move(contribution, "up")


def make_creator(crediting, request):
    from fairdm.core.vocabularies import CONTRIBUTOR_ROLES

    collection = f"{CONTRIBUTOR_ROLES}/collection"
    return crediting.make_creator(request.user, roles=[collection])


def offered_roles(crediting):
    return [role.uri for role in crediting.offered_roles()]


def credited_from(crediting, survey):
    return crediting.credited_from()[survey.pk]


def list_organization(crediting, survey):
    return crediting.list_organization(survey)


def would_leave_no_manager(crediting, contribution):
    return crediting.would_leave_no_manager(contribution)


def last_manager_refusal(crediting, contribution):
    raise crediting.last_manager_refusal(contribution)


def locked(crediting, ada, grace):
    with crediting.locked():
        crediting.credit(ada)
        crediting.credit(grace)


def unchanged(crediting, contribution):
    from fairdm.contrib.contributors.services.crediting import UNCHANGED

    crediting.update(contribution, roles=[], organization=UNCHANGED)


def error_codes(crediting, contribution):
    from django.core.exceptions import ValidationError

    try:
        crediting.remove(contribution)
    except ValidationError as refused:
        return [error.code for error in refused.error_list]
    return []


def ordering(sample):
    from fairdm.contrib.contributors.models import Contribution

    people = Contribution.objects.for_entity(sample).people()
    cited = Contribution.objects.for_entity(sample).cited()
    return people, cited


def tab_addresses(sample, contribution):
    from fairdm.contrib.plugins import reverse

    return [
        reverse(sample, "contribution-list"),
        reverse(sample, "contribution-list-add-person"),
        reverse(sample, "contribution-list-edit", pk=contribution.pk),
        reverse(sample, "contribution-list-remove", pk=contribution.pk),
    ]


def level_choices(sample):
    from fairdm.contrib.contributors.choices import ContributionLevel
    from fairdm.contrib.contributors.plugins.shared import level_choices

    return level_choices(sample, floor=ContributionLevel.EDIT)


def role_by_slug():
    from fairdm.contrib.contributors.plugins.tab_base import role_by_slug

    return role_by_slug("storage")


def first_name_of(ada):
    from fairdm.contrib.contributors.plugins.tab_base import first_name_of

    return first_name_of(ada)


def initials_of(record):
    from fairdm.contrib.contributors.plugins.tab_base import initials_of

    return initials_of(record, organization=True)


def affiliation_choices(ada):
    from fairdm.contrib.contributors.plugins.tab_base import affiliation_choices

    theirs, others = affiliation_choices(ada)
    return theirs, others


def split_name():
    from fairdm.contrib.contributors.plugins.tab_people import split_name

    return split_name("Ada Augusta Byron")


def portal_organization(entry):
    from fairdm.contrib.contributors.plugins.tab_people import portal_organization

    return portal_organization(entry)
