"""Examples for the record editing pages reference page."""


def page_permission(request, sample):
    """Ask which permission opens a page and whether the viewer holds it."""
    from fairdm.core.editing import EditDetails

    permission = EditDetails.permission_for(sample)
    may_open = EditDetails.may_be_used_by(request, sample)
    return permission, may_open


def key_dates_address(sample):
    """Resolve the address of a record's key dates page."""
    from fairdm.plugins import reverse

    return reverse(sample, "key-dates")


def viewer_edit_links(request, sample):
    """List the editing pages the viewer may open on a sample."""
    from fairdm.core.editing import edit_links

    return edit_links(request, sample)


def project_date_inline():
    """Return the row set of a project's dates."""
    from fairdm.core.project.models import ProjectDate
    from fairdm.core.related_records import RelatedRecordInline

    class ProjectDateInline(RelatedRecordInline):
        model = ProjectDate

    return ProjectDateInline


def project_dates_inline():
    """Return the row set that refuses a project ending before it starts."""
    from fairdm.core.formsets import date_ordering_formset
    from fairdm.core.project.models import ProjectDate
    from fairdm.core.related_records import ProjectDateInline

    class ProjectDatesInline(ProjectDateInline):
        formset = date_ordering_formset(
            ProjectDate.START_TYPE,
            ProjectDate.END_TYPE,
            ProjectDate.END_BEFORE_START_MESSAGE,
        )

    return ProjectDatesInline
