"""Examples for the OrganizationRequest reference page."""


def ask_to_manage(ada, gfz):
    from fairdm.contrib.contributors.models import OrganizationRequest

    return OrganizationRequest.objects.create(
        person=ada,
        organization=gfz,
        evidence=OrganizationRequest.Evidence.WORD,
        goes_to=OrganizationRequest.GoesTo.MANAGERS,
    )


def pending_requests(ada):
    return ada.organization_requests.filter(status="pending")


def read_the_choices():
    from fairdm.contrib.contributors.models import OrganizationRequest

    return (
        OrganizationRequest.Status.PENDING.value,  # "pending"
        OrganizationRequest.GoesTo.DOMAIN.label,  # "The owner of the email domain"
    )


def ask_twice(ada, gfz):
    from django.db import IntegrityError, transaction

    from fairdm.contrib.contributors.models import OrganizationRequest

    try:
        with transaction.atomic():
            OrganizationRequest.objects.create(
                person=ada,
                organization=gfz,
                evidence=OrganizationRequest.Evidence.WORD,
                goes_to=OrganizationRequest.GoesTo.COMMUNITY,
            )
    except IntegrityError:
        return "refused"
    return "created"


def waiting_for_managers():
    from fairdm.contrib.contributors.models import OrganizationRequest

    return OrganizationRequest.objects.waiting_for(OrganizationRequest.GoesTo.MANAGERS)
