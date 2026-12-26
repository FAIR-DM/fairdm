"""Examples for the Managing reference page."""


def start(survey, ada):
    from fairdm.contrib.contributors.services.managing import (
        Managing,
        ManagingRefused,
    )

    managing = Managing(survey, by=ada)
    try:
        request = managing.take_control(ada, position="Librarian")
    except ManagingRefused as refused:
        return str(refused)
    return request


def route_for(managing, ada):
    return managing.route_for(ada).kind  # "domain"


def has_waiting_request(managing, ada):
    return managing.has_waiting_request(ada)


def take_control(managing, ada):
    return managing.take_control(
        ada, position="Librarian", note="Listed on the staff page"
    )


def people_waiting(managing):
    return managing.people_waiting().count


def list_as_member(managing, affiliation):
    return managing.list_as_member(affiliation)


def decline(managing, affiliation):
    managing.decline(affiliation)


def make_manager(managing, affiliation):
    return managing.make_manager(affiliation)


def make_member(managing, affiliation):
    return managing.make_member(affiliation)


def remove(managing, affiliation):
    managing.remove(affiliation)


def hand_over(managing, affiliation):
    return managing.hand_over(affiliation)


def approve_request(managing, request):
    return managing.approve_request(request)


def decline_request(managing, request):
    from fairdm.contrib.contributors.models import OrganizationRequest

    return managing.decline_request(
        request,
        note="Not on the staff page",
        decider=OrganizationRequest.GoesTo.MANAGERS,
    )


def refused_change(managing, owner_affiliation):
    from fairdm.contrib.contributors.services.managing import ManagingRefused

    try:
        managing.make_member(owner_affiliation)
    except ManagingRefused as refused:
        return str(refused)  # "You cannot change your own standing."


def changing(managing, affiliation):
    with managing.changing(affiliation) as row:
        row.department = "Sediment lab"
        row.save(update_fields=["department"])


def holds(managing, affiliation):
    from fairdm.contrib.contributors.models import Affiliation

    return managing.holds(affiliation, Affiliation.MembershipType.MEMBER)


def awaits(managing, request):
    from fairdm.contrib.contributors.models import OrganizationRequest

    return managing.awaits(request, OrganizationRequest.GoesTo.MANAGERS)


def refuse_unless(managing, allowed):
    managing.refuse_unless(allowed, "That request is decided.")


def raise_affiliation(managing, ada):
    from fairdm.contrib.contributors.models import Affiliation

    return managing.raise_affiliation(ada, Affiliation.MembershipType.ADMIN)


def lock(managing):
    from django.db import transaction

    with transaction.atomic():
        managing.lock()


def route_fields(managing, ada):
    route = managing.route_for(ada)
    return route.kind, route.email, route.managers


def waiting_fields(managing):
    waiting = managing.people_waiting()
    return waiting.affiliations, waiting.requests, waiting.count


def people_page_address(survey):
    from django.urls import reverse

    return reverse("onboarding:organization-people", kwargs={"uuid": survey.uuid})


def take_control_address(survey):
    from django.urls import reverse

    return reverse("onboarding:organization-take-control", kwargs={"uuid": survey.uuid})


def take_control_form():
    from fairdm.contrib.onboarding.organization_forms import TakeControlForm

    return list(TakeControlForm(route="domain").fields)  # ["position"]


def new_organization_form(ada):
    from fairdm.contrib.onboarding.organization_forms import NewOrganizationForm

    return NewOrganizationForm({"name": "Core Library", "type": "other"}, person=ada)


def organization_results(ada):
    from fairdm.contrib.onboarding.picker import organization_results

    return organization_results(ada, "survey", "/manage/organizations/")["portal"]


def new_organization_address():
    from fairdm.contrib.onboarding.picker import new_organization_address

    return new_organization_address()


def registry_id_of(survey):
    from fairdm.contrib.onboarding.picker import registry_id_of

    return registry_id_of(survey)


def picker_facts(ada, survey):
    from fairdm.contrib.onboarding.picker import OrganizationPicker

    picker = OrganizationPicker(ada, "survey")
    return picker.facts_of(survey), picker.has_managers(survey)


def picker_address(ada, survey):
    from fairdm.contrib.onboarding.picker import OrganizationPicker

    picker = OrganizationPicker(ada, "survey", parent=True)
    return picker.address(org=survey.uuid)


def menu_check(request):
    from fairdm.menus import is_signed_in

    return is_signed_in(request)
