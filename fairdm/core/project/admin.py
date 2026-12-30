"""Django admin configuration for projects."""

import json

from django.contrib import admin
from django.db.models import Exists, OuterRef
from django.http import HttpResponse
from django.utils.text import format_lazy
from django.utils.translation import gettext_lazy as _

from fairdm.contrib.formats.writers import jsonld
from fairdm.core.vocabularies import ABSTRACT

from ..choices import ProjectStatus
from ..formsets import date_ordering_formset
from ..inlines import OneRowPerTypeInline, RecordAdminMixin
from .models import Project, ProjectDate, ProjectDescription, ProjectIdentifier
from .transforms import to_datacite


def status_action_description(status):
    """Return the description of the bulk action that sets a status, in the status's words.

    Args:
        status: The status the action sets.

    Returns:
        A lazily translated description.
    """
    return format_lazy(_("Mark selected projects as {status}"), status=status.label)


class DescriptionInline(OneRowPerTypeInline):
    """Inline admin for project descriptions, one row per description type."""

    model = ProjectDescription


DateInlineFormSet = date_ordering_formset(
    ProjectDate.START_TYPE,
    ProjectDate.END_TYPE,
    ProjectDate.END_BEFORE_START_MESSAGE,
)


class DateInline(OneRowPerTypeInline):
    """Inline admin for project dates, limited to one row per date type."""

    model = ProjectDate
    formset = DateInlineFormSet


class IdentifierInline(OneRowPerTypeInline):
    """Inline admin for project identifiers, limited to one row per identifier type."""

    model = ProjectIdentifier


@admin.register(Project)
class ProjectAdmin(RecordAdminMixin, admin.ModelAdmin):
    """Admin for projects, with bulk status changes and JSON and DataCite export."""

    search_fields = ("uuid", "name", "owner__name", "identifiers__value")

    inlines = (DescriptionInline, DateInline, IdentifierInline)

    list_display = (
        "name",
        "status",
        "visibility",
        "owner",
        "has_abstract",
        "has_start_date",
        "added",
    )
    list_filter = ("status", "visibility", "added")
    list_per_page = 50

    def get_queryset(self, request):
        """Annotate the abstract and start-date flags on the queryset itself."""
        # Without the annotations, each display method runs an `.exists()` query per row.
        return (
            super()
            .get_queryset(request)
            .annotate(
                _has_abstract=Exists(
                    ProjectDescription.objects.filter(
                        related=OuterRef("pk"), type=ABSTRACT
                    )
                ),
                _has_start_date=Exists(
                    ProjectDate.objects.filter(
                        related=OuterRef("pk"), type=ProjectDate.START_TYPE
                    )
                ),
            )
        )

    @admin.display(boolean=True, description=_("Abstract"))
    def has_abstract(self, obj):
        """Return whether the project carries an abstract description."""
        return obj._has_abstract

    @admin.display(boolean=True, description=_("Start date"))
    def has_start_date(self, obj):
        """Return whether the project carries a start date."""
        return obj._has_start_date

    fieldsets = (
        (
            None,
            {
                "fields": ("image", "name", "status"),
                "description": _("Basic project information"),
            },
        ),
        (
            _("Access & Visibility"),
            {
                "fields": ("owner", "visibility"),
                "classes": ("collapse",),
                "description": _("Control who can access this project"),
            },
        ),
        (
            _("Organization"),
            {
                "fields": ("keywords",),
                "classes": ("collapse",),
                "description": _("Keywords for project discovery"),
            },
        ),
        (
            _("Metadata"),
            {
                "fields": ("funding",),
                "classes": ("collapse",),
                "description": _("Additional project metadata (JSON)"),
            },
        ),
    )

    actions = [
        "make_concept",
        "make_active",
        "make_completed",
        "export_json",
        "export_datacite",
    ]

    def set_status(self, request, queryset, status):
        """Set the selected projects to a status and report how many changed.

        Args:
            request: The current request.
            queryset: The selected projects.
            status: The status to set.
        """
        updated = queryset.update(status=status)
        self.message_user(
            request,
            _("%(count)d project(s) marked as %(status)s.")
            % {"count": updated, "status": status.label},
        )

    @admin.action(description=status_action_description(ProjectStatus.CONCEPT))
    def make_concept(self, request, queryset):
        """Set the selected projects to Concept."""
        self.set_status(request, queryset, ProjectStatus.CONCEPT)

    @admin.action(description=status_action_description(ProjectStatus.IN_PROGRESS))
    def make_active(self, request, queryset):
        """Set the selected projects to In progress."""
        self.set_status(request, queryset, ProjectStatus.IN_PROGRESS)

    @admin.action(description=status_action_description(ProjectStatus.COMPLETE))
    def make_completed(self, request, queryset):
        """Set the selected projects to Complete."""
        self.set_status(request, queryset, ProjectStatus.COMPLETE)

    @admin.action(description=_("Export selected projects as JSON"))
    def export_json(self, request, queryset):
        """Export the selected projects as schema.org JSON-LD."""
        # `project_data` does no prefetching of its own, and an action can cover the
        # whole changelist.
        queryset = queryset.prefetch_related(
            "descriptions",
            "dates",
            "identifiers",
            "contributors__contributor",
            "contributors__roles",
        )
        projects_data = [jsonld.project_data(project, request) for project in queryset]

        response = HttpResponse(
            json.dumps(projects_data, indent=2), content_type="application/json"
        )
        response["Content-Disposition"] = 'attachment; filename="projects_export.json"'
        return response

    @admin.action(description=_("Export selected projects as DataCite JSON"))
    def export_datacite(self, request, queryset):
        """Export the selected projects as DataCite JSON."""
        queryset = queryset.prefetch_related(
            "descriptions",
            "dates",
            "identifiers",
            "contributors__contributor",
            "contributors__roles",
        )
        datacite_records = [to_datacite(project) for project in queryset]

        response = HttpResponse(
            json.dumps(datacite_records, indent=2), content_type="application/json"
        )
        response["Content-Disposition"] = (
            'attachment; filename="projects_datacite.json"'
        )
        return response
