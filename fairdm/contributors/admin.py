"""Admin for contributors, affiliations, claiming and the claiming audit log."""

from smtplib import SMTPException

from allauth.account.models import EmailAddress
from django import forms
from django.contrib import admin, messages
from django.contrib.admin import helpers
from django.contrib.admin.helpers import ActionForm
from django.contrib.admin.utils import flatten_fieldsets
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.utils.translation import gettext_lazy as _
from django.utils.translation import ngettext
from hijack.contrib.admin import HijackUserAdminMixin
from import_export.admin import ImportExportModelAdmin

from fairdm.autocomplete.fields import PersonChoiceField
from fairdm.core.vocabularies import ROR
from fairdm.portal_roles import PortalRoles

from .exceptions import AccountCareNotRecorded
from .models import (
    Affiliation,
    ClaimingAuditLog,
    Contributor,
    ContributorIdentifier,
    Organization,
    Person,
    WithheldProfile,
)
from .resources import PersonResource
from .services.withholding import Withholding
from .signals import AccountCare


class AffiliationForm(forms.ModelForm):
    """Gate writing an Admin or Owner affiliation on ``manage_organization``.

    Setting a type to ADMIN or OWNER, or changing an affiliation that already has one, is a
    management act, so it needs ``manage_organization`` on the organisation. Superusers hold
    that permission already. The admin and both inlines bind the acting user through
    ``bind_affiliation_form_user``, so every route that writes a type reaches this rule.

    Args:
        *args: Passed to ``ModelForm``.
        user: The user submitting the form.
        **kwargs: Passed to ``ModelForm``.
    """

    class Meta:
        model = Affiliation
        fields = "__all__"

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def _user_can_manage(self, organization):
        return bool(self.user) and self.user.has_perm(
            "contributors.manage_organization", organization
        )

    def clean(self):
        """Refuse setting or changing an Admin or Owner affiliation without ``manage_organization``."""
        cleaned_data = super().clean()

        management_types = (
            Affiliation.MembershipType.ADMIN,
            Affiliation.MembershipType.OWNER,
        )
        new_type = cleaned_data.get("type")
        target_organization = cleaned_data.get("organization") or getattr(
            self.instance, "organization", None
        )

        if (
            new_type in management_types
            and target_organization is not None
            and not self._user_can_manage(target_organization)
        ):
            self.add_error(
                "type",
                _(
                    "You do not have permission to set this affiliation to Admin "
                    "or Owner for %(organization)s."
                )
                % {"organization": target_organization},
            )

        if self.instance.pk:
            original_type = self.instance.type
            original_organization = self.instance.organization
            if (
                original_type in management_types
                and original_organization is not None
                and not self._user_can_manage(original_organization)
            ):
                self.add_error(
                    None,
                    _(
                        "You do not have permission to change this Admin or Owner "
                        "affiliation with %(organization)s."
                    )
                    % {"organization": original_organization},
                )

        return cleaned_data


def bind_affiliation_form_user(form_class, user):
    """Return a subclass of ``form_class`` with ``user`` bound as its default.

    Built per request so the permission check runs against whoever submitted the form.

    Args:
        form_class: The affiliation form class.
        user: The requesting user.

    Returns:
        The bound form class.
    """

    class BoundAffiliationForm(form_class):
        """Affiliation form with the requesting user preset."""

        def __init__(self, *args, **kwargs):
            kwargs.setdefault("user", user)
            super().__init__(*args, **kwargs)

    return BoundAffiliationForm


class ClaimedStatusFilter(admin.SimpleListFilter):
    """Filter people by claimed or unclaimed status.

    Reads ``is_claimed`` rather than the email, since an invited person has an email but
    has not claimed. A deactivated account no longer counts as claimed.
    """

    title = _("Claimed Status")
    parameter_name = "is_claimed"

    def lookups(self, request, model_admin):
        """Offer claimed and unclaimed."""
        return (
            ("claimed", _("Claimed")),
            ("unclaimed", _("Unclaimed")),
        )

    def queryset(self, request, queryset):
        """Narrow to claimed or unclaimed people."""
        if self.value() == "claimed":
            return queryset.filter(is_active=True, is_claimed=True)
        elif self.value() == "unclaimed":
            return queryset.exclude(is_active=True, is_claimed=True)
        return queryset


def may_change_email_of(request, person) -> bool:
    """Say whether the user may change the email addresses of ``person``.

    A password reset goes to a person's address, so the address of a superuser or
    another role holder is changed only by a superuser. A Community Manager or Portal
    Administrator changes an ordinary member's, and never their own
    (``Person.account_may_be_changed_by``).
    """
    return person is None or person.account_may_be_changed_by(request.user)


class AccountEmailInline(admin.TabularInline):
    """Inline for a person's email addresses, read-only where the address is guarded."""

    model = EmailAddress
    fields = ["email", "primary", "verified"]
    extra = 0

    def has_add_permission(self, request, obj=None):
        """Refuse a new address where the user may not change the addresses."""
        return may_change_email_of(request, obj) and super().has_add_permission(
            request, obj
        )

    def has_change_permission(self, request, obj=None):
        """Refuse a changed address where the user may not change the addresses."""
        return may_change_email_of(request, obj) and super().has_change_permission(
            request, obj
        )

    def has_delete_permission(self, request, obj=None):
        """Refuse a removed address where the user may not change the addresses."""
        return may_change_email_of(request, obj) and super().has_delete_permission(
            request, obj
        )


class ContributionInline(admin.StackedInline):
    """Inline for contributions."""

    extra = 1
    fields = ("profile", "roles")


class ContributorInline(admin.StackedInline):
    """Inline for a contributor's profile."""

    model = Contributor
    fields = ["profile"]
    extra = 0


class AffiliationInline(admin.StackedInline):
    """Inline for a person's affiliations, gated by ``AffiliationForm``."""

    model = Affiliation
    form = AffiliationForm
    fields = [("organization", "type", "is_primary"), "department"]
    extra = 0

    def get_formset(self, request, obj=None, **kwargs):
        """Bind the requesting user into ``AffiliationForm``."""
        kwargs["form"] = bind_affiliation_form_user(self.form, request.user)
        return super().get_formset(request, obj, **kwargs)


class MemberInline(admin.StackedInline):
    """Inline for an organisation's members, gated by ``AffiliationForm``."""

    model = Affiliation
    form = AffiliationForm
    fk_name = "organization"
    fields = [("person", "type", "is_primary")]
    extra = 0
    verbose_name = "Member"
    verbose_name_plural = "Members"

    def get_formset(self, request, obj=None, **kwargs):
        """Bind the requesting user into ``AffiliationForm``."""
        kwargs["form"] = bind_affiliation_form_user(self.form, request.user)
        return super().get_formset(request, obj, **kwargs)


class IdentifierInline(admin.StackedInline):
    """Inline for a contributor's identifiers."""

    model = ContributorIdentifier
    fields = ["type", "value"]
    extra = 0


class SubOrganizationInline(admin.TabularInline):
    """Inline for an organisation's sub-organisations."""

    model = Organization
    fk_name = "parent"
    fields = ["name"]
    extra = 0
    verbose_name = _("Sub-organization")
    verbose_name_plural = _("Sub-organizations")


@admin.register(Person)
class UserAdmin(BaseUserAdmin, HijackUserAdminMixin, ImportExportModelAdmin):
    """Admin for people, with import, invitations, merging and duplicate suggestions."""

    base_model = Contributor
    show_in_index = True
    change_form_template = "contributors/admin/change_form.html"
    resource_classes = [PersonResource]
    skip_import_confirm = True
    inlines = [AccountEmailInline, AffiliationInline, IdentifierInline]
    list_display = [
        "first_name",
        "last_name",
        "email",
        "is_staff",
        "account_state",
    ]
    list_filter = (
        ClaimedStatusFilter,
        "is_staff",
        "is_superuser",
        "is_active",
        "groups",
        "affiliations",
    )
    exclude = ("username",)
    autocomplete_fields = ["groups"]
    readonly_fields = [
        "synced_data",
        "last_synced",
        "sync_status",
        "sync_error",
        "uuid",
        "added",
        "modified",
    ]
    fieldsets = (
        (
            "Basic info",
            {
                "fields": (
                    "image",
                    ("first_name", "last_name"),
                    "name",
                    "email",
                    "profile",
                    "uuid",
                    "last_synced",
                    "sync_status",
                    "sync_error",
                    ("added", "modified"),
                )
            },
        ),
        (
            _("Account"),
            {
                "fields": (
                    "password",
                    "is_active",
                    "is_staff",
                    "is_superuser",
                )
            },
        ),
        (
            "Permissions",
            {"fields": ("groups",)},
        ),
    )

    add_fieldsets = (
        (
            None,
            {
                "fields": (
                    ("first_name", "last_name"),
                    "email",
                    "password1",
                    "password2",
                )
            },
        ),
    )

    search_fields = ("email", "name", "uuid")
    ordering = ("last_name",)
    actions = ["send_invitation_action", "merge_person_action"]

    # Without hiding these, `contributors.change_person` would be a route to superuser.
    _SUPERUSER_ONLY_FIELDS = ("is_superuser", "is_staff", "password")

    def get_fieldsets(self, request, obj=None):
        """Drop the account-escalation fields for a non-superuser.

        ``groups`` is dropped too unless the user holds ``auth.view_group``, as a group
        membership grants a role's rights.
        """
        fieldsets = super().get_fieldsets(request, obj)
        if request.user.is_superuser:
            return fieldsets
        excluded = set(self._SUPERUSER_ONLY_FIELDS)
        if not request.user.has_perm("auth.view_group"):
            excluded.add("groups")
        narrowed = []
        for name, options in fieldsets:
            fields = tuple(
                field for field in options["fields"] if field not in excluded
            )
            if fields:
                narrowed.append((name, {**options, "fields": fields}))
        return narrowed

    def has_change_permission(self, request, obj=None):
        """Refuse a role holder the page of a person they may not act on.

        A Community Manager or Portal Administrator may not act on a superuser or on
        themselves, whatever the field. A Portal Administrator still opens another role
        holder's page to give or take a portal role (``may_change_roles_only``).
        """
        allowed = super().has_change_permission(request, obj)
        user = request.user
        if not allowed or obj is None or user.is_superuser:
            return allowed
        if not PortalRoles.cares_for_accounts(user):
            return allowed
        return obj.may_be_cared_for_by(user) or self.may_change_roles_only(user, obj)

    @staticmethod
    def may_change_roles_only(user, obj) -> bool:
        """Say whether the user may only give or take portal roles on a role holder.

        Args:
            user: The user acting.
            obj: The person whose page is opened.

        Returns:
            True for a Portal Administrator and another role holder who is not a
            superuser.
        """
        return (
            PortalRoles.is_held_by(user, PortalRoles.PORTAL_ADMINISTRATOR)
            and user.pk != obj.pk
            and not obj.is_superuser
        )

    def user_change_password(self, request, id, form_url=""):  # noqa: A002
        """Offer the password route to a superuser only.

        Setting another person's password is taking over their account. Members reset
        their own by email, so no role holder is given this route.

        Raises:
            PermissionDenied: The user is not a superuser.
        """
        if not request.user.is_superuser:
            raise PermissionDenied
        return super().user_change_password(request, id, form_url)

    def changeform_view(self, request, object_id=None, form_url="", extra_context=None):
        """Show an error, saving nothing, when account care could not be recorded."""
        try:
            return super().changeform_view(request, object_id, form_url, extra_context)
        except AccountCareNotRecorded as failure:
            self.message_user(request, str(failure), level=messages.ERROR)
            return redirect(request.get_full_path())

    def save_model(self, request, obj, form, change):
        """Save the person, move a changed sign-in address, and record who did it."""
        super().save_model(request, obj, form, change)
        if not change:
            return
        if "email" in form.changed_data:
            obj.replace_sign_in_address(form.initial["email"])
            AccountCare.record(request.user, AccountCare.EMAIL_CHANGED, obj)
        if "is_active" in form.changed_data:
            AccountCare.record(
                request.user,
                AccountCare.DEACTIVATED
                if not obj.is_active
                else AccountCare.REACTIVATED,
                obj,
            )

    def save_formset(self, request, form, formset, change):
        """Save an inline, and record a changed address against who did it."""
        super().save_formset(request, form, formset, change)
        if formset.model is EmailAddress and formset.has_changed():
            AccountCare.record(request.user, AccountCare.EMAIL_CHANGED, form.instance)

    def get_readonly_fields(self, request, obj=None):
        """Show ``email`` read-only to a user who may not change the address."""
        readonly = list(super().get_readonly_fields(request, obj))
        if (
            obj is not None
            and not request.user.is_superuser
            and PortalRoles.cares_for_accounts(request.user)
            and not obj.may_be_cared_for_by(request.user)
        ):
            # Every field but the roles: the page is open to give or take a portal role.
            return readonly + [
                field
                for field in flatten_fieldsets(self.fieldsets)
                if field != "groups" and field not in readonly
            ]
        if not may_change_email_of(request, obj):
            readonly.append("email")
        return readonly

    def get_form(self, request, obj=None, **kwargs):
        """Drop ``password`` from the built form for a non-superuser."""
        # `password` is a declared form field, which the metaclass re-adds whatever the fieldsets say.
        form = super().get_form(request, obj, **kwargs)
        if not request.user.is_superuser:
            form.base_fields.pop("password", None)
        return form

    def _may_manage_persons(self, request):
        """Check whether the user may invite or merge profiles.

        Both belong to the Community Manager role. ``contributors.change_person``
        is not enough: the Portal Administrator holds it to give people roles. A
        superuser holds everything.

        Args:
            request: The current request.

        Returns:
            True for a superuser or an active holder of the Community Manager role.
        """
        user = request.user
        return (user.is_active and user.is_superuser) or PortalRoles.is_held_by(
            user, PortalRoles.COMMUNITY_MANAGER
        )

    def formfield_for_manytomany(self, db_field, request, **kwargs):
        """Offer only the portal roles in ``groups`` to anyone but a superuser.

        A portal's own groups can hold any permission, so giving one is the
        superuser's call.
        """
        if db_field.name == "groups" and not request.user.is_superuser:
            kwargs["queryset"] = PortalRoles.groups()
        return super().formfield_for_manytomany(db_field, request, **kwargs)

    def save_related(self, request, form, formsets, change):
        """Put back the groups a non-superuser was not offered, so saving keeps them."""
        kept = []
        if change and "groups" in form.fields and not request.user.is_superuser:
            kept = list(
                form.instance.groups.exclude(name__in=PortalRoles.shipped_names())
            )
        super().save_related(request, form, formsets, change)
        if kept:
            form.instance.groups.add(*kept)

    def has_import_permission(self, request):
        """Require the permission to add people, because an import creates them."""
        return self.has_add_permission(request)

    def has_export_permission(self, request):
        """Require the permission to view people, because an export lists them."""
        return self.has_view_permission(request)

    def get_actions(self, request):
        """Drop the merge and invitation actions for users the views would refuse."""
        actions = super().get_actions(request)
        if not self._may_manage_persons(request):
            actions.pop("merge_person_action", None)
            actions.pop("send_invitation_action", None)
        return actions

    @admin.display(description=_("Account state"))
    def account_state(self, obj):
        """Show the person's derived account state."""
        return obj.account_state.label

    @admin.action(description=_("Merge selected Person into another"))
    def merge_person_action(self, request, queryset):
        """Redirect to the merge page for the one selected person."""
        from django.shortcuts import redirect
        from django.urls import reverse

        if queryset.count() != 1:
            self.message_user(
                request,
                _("Please select exactly one Person to merge."),
                level="error",
            )
            return

        person = queryset.first()
        url = reverse("admin:contributors_person_merge", args=[person.pk])
        return redirect(url)

    @admin.action(description=_("Send an invitation to the selected people"))
    def send_invitation_action(self, request, queryset):
        """Email each selected unclaimed person a link to answer for their credits.

        Args:
            request: The current request.
            queryset: The selected people.
        """
        from fairdm.contrib.onboarding.invitations import InvitationRefused, invite

        sent = 0
        for person in queryset:
            try:
                invite(person, request.user, request)
            except (InvitationRefused, SMTPException, OSError) as refusal:
                self.message_user(
                    request, f"{person}: {refusal}", level=messages.WARNING
                )
            else:
                sent += 1
        if sent:
            self.message_user(
                request,
                ngettext(
                    "%(count)d invitation was sent.",
                    "%(count)d invitations were sent.",
                    sent,
                )
                % {"count": sent},
            )

    _DISMISSED_KEY = "contributors_dismissed_candidates"

    def change_view(self, request, object_id, form_url="", extra_context=None):
        """Add possible duplicates, minus those dismissed this session, to the change form."""
        from fairdm.contributors.services.matching import (
            find_duplicate_candidates,
        )

        extra_context = extra_context or {}
        try:
            person = Person.objects.get(pk=object_id)
        except Person.DoesNotExist:
            return super().change_view(request, object_id, form_url, extra_context)

        dismissed: set = set(request.session.get(self._DISMISSED_KEY, []))
        all_candidates = find_duplicate_candidates(person)
        candidates = [
            candidate
            for candidate in all_candidates
            if candidate["person"].pk not in dismissed
        ]
        extra_context["fuzzy_candidates"] = candidates
        return super().change_view(request, object_id, form_url, extra_context)

    def dismiss_candidate_view(self, request, pk, candidate_pk):
        """Dismiss a duplicate candidate for this session and return to the change page.

        Args:
            request: The current request.
            pk: The person being edited.
            candidate_pk: The candidate to dismiss.

        Returns:
            A redirect to the person's change page.
        """
        from django.shortcuts import redirect
        from django.urls import reverse

        dismissed = set(request.session.get(self._DISMISSED_KEY, []))
        dismissed.add(candidate_pk)
        request.session[self._DISMISSED_KEY] = list(dismissed)
        return redirect(reverse("admin:contributors_person_change", args=[pk]))

    def get_urls(self):
        """Add the merge and dismiss-candidate routes."""
        from django.urls import path as url_path

        urls = super().get_urls()
        custom_urls = [
            url_path(
                "<int:pk>/merge/",
                self.admin_site.admin_view(self.merge_view),
                name="contributors_person_merge",
            ),
            url_path(
                "<int:pk>/dismiss-candidate/<int:candidate_pk>/",
                self.admin_site.admin_view(self.dismiss_candidate_view),
                name="contributors_person_dismiss_candidate",
            ),
        ]
        return custom_urls + urls

    def merge_view(self, request, pk):
        """Render the merge page for a person and merge them into the chosen person on POST.

        Merging deletes the discarded person and moves their affiliations, permissions, emails
        and social account, so the permission check comes first. A person the user may
        not merge away (``may_merge_away``) sends the user back to that person's page.

        Args:
            request: The current request.
            pk: The primary key of the person to discard.

        Returns:
            The rendered page, or a redirect to the surviving person after a merge.

        Raises:
            PermissionDenied: The user may not manage people.
        """
        if not self._may_manage_persons(request):
            raise PermissionDenied

        from django.shortcuts import get_object_or_404
        from django.urls import reverse

        from fairdm.contributors.exceptions import ClaimingError
        from fairdm.contributors.forms.person import MergePersonForm
        from fairdm.contributors.services.merge import (
            ACCOUNT_MERGE_REFUSAL,
            may_merge_away,
            merge_persons,
            requests_moving,
        )

        person = get_object_or_404(Person, pk=pk)
        if not may_merge_away(person, request.user):
            messages.error(request, ACCOUNT_MERGE_REFUSAL % {"person": person})
            return redirect(
                reverse("admin:contributors_person_change", args=[person.pk])
            )

        if request.method == "POST":
            form = MergePersonForm(request.POST, exclude_pk=person.pk)
            if form.is_valid():
                keep = form.cleaned_data["merge_into"]
                try:
                    merge_persons(
                        person_keep=keep,
                        person_discard=person,
                        initiated_by=request.user,
                    )
                    messages.success(
                        request,
                        _("Successfully merged %(discard)s into %(keep)s.")
                        % {"discard": person, "keep": keep},
                    )
                    return redirect(
                        reverse("admin:contributors_person_change", args=[keep.pk])
                    )
                except (ClaimingError, AccountCareNotRecorded) as exc:
                    messages.error(request, str(exc))
        else:
            form = MergePersonForm(exclude_pk=person.pk)
            form.choose(request.GET.get("merge_into"))

        claims, invitations = requests_moving(person)
        context = {
            **self.admin_site.each_context(request),
            "person": person,
            "form": form,
            "moving": {"claims": claims.count(), "invitations": invitations.count()},
            "opts": self.model._meta,
            "title": _("Merge Person"),
        }
        return TemplateResponse(
            request,
            "contributors/admin/merge_person.html",
            context,
        )


class OrganizationActionForm(ActionForm):
    """Add a new-owner selector to the organisation changelist's action bar.

    The transfer action reads the value from ``request.POST`` without validating this form.

    Attributes:
        new_owner: The person to become owner.
    """

    new_owner = PersonChoiceField(required=False, label=_("New owner"))


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    """Admin for organisations, with ROR sync and ownership transfer actions."""

    base_model = Contributor
    show_in_index = True
    inlines = [MemberInline, SubOrganizationInline]
    action_form = OrganizationActionForm
    list_display = ["name", "city", "country", "lat", "lon"]
    list_filter = ["country"]
    search_fields = ["name"]
    readonly_fields = [
        "synced_data",
        "last_synced",
        "sync_status",
        "sync_error",
        "uuid",
        "added",
        "modified",
    ]
    # `alternative_names`, `links` and `lang` are JSON arrays that break the widget, so they are left out.
    fieldsets = (
        (
            None,
            {"fields": ("image", "name", "profile", "parent", "uuid")},
        ),
        (
            _("Location"),
            {"fields": ("city", "country", "location")},
        ),
        (
            _("Synchronisation"),
            {
                "fields": (
                    "last_synced",
                    "sync_status",
                    "sync_error",
                    "synced_data",
                    ("added", "modified"),
                )
            },
        ),
    )
    actions = [
        "sync_from_ror",
        "transfer_ownership_action",
    ]

    def get_readonly_fields(self, request, obj: Organization | None = None):
        """Make the synced fields read-only once the organisation has synced data."""
        if obj and obj.synced_data:
            return [
                "name",
                "alternative_names",
                "lang",
                "links",
                "lat",
                "lon",
                "city",
                "country",
                *self.readonly_fields,
            ]

        return self.readonly_fields

    @admin.action(description="Sync from ROR")
    def sync_from_ror(self, request, queryset):
        """Queue a ROR sync for each selected organisation that has a ROR identifier.

        An organisation whose place does not follow ROR is left out.
        """
        from fairdm.contributors.tasks import sync_contributor_identifier

        synced_count = 0
        for org in queryset.filter(ror_sync=True):
            ror_identifier = org.identifiers.filter(type_id=ROR).first()

            if ror_identifier:
                sync_contributor_identifier.delay(ror_identifier.pk)
                synced_count += 1

        if synced_count > 0:
            self.message_user(
                request,
                f"Triggered ROR sync for {synced_count} organization(s).",
                level="success",
            )
        else:
            self.message_user(
                request,
                "No selected organization has a ROR identifier and follows ROR.",
                level="warning",
            )

    @admin.action(description="Transfer Ownership")
    def transfer_ownership_action(self, request, queryset):
        """Transfer the selected organisation to the member chosen in the action bar."""
        from django.core.exceptions import ValidationError

        if queryset.count() != 1:
            self.message_user(
                request,
                "Please select exactly one organization to transfer ownership.",
                level="error",
            )
            return

        org = queryset.first()

        if not org.members.exists():
            self.message_user(
                request,
                f"Organization '{org.name}' has no members. Add members before transferring ownership.",
                level="error",
            )
            return

        # Object-level: the model-level change permission alone would let anyone transfer any organisation.
        if not request.user.has_perm("contributors.manage_organization", org):
            self.message_user(
                request,
                f"You don't have permission to manage organization '{org.name}'.",
                level="error",
            )
            return

        new_owner_uuid = request.POST.get("new_owner")
        new_owner = (
            Person.objects.filter(uuid=new_owner_uuid).first()
            if new_owner_uuid
            else None
        )
        if new_owner is None:
            self.message_user(
                request,
                "Select a new owner from the action bar before running this action.",
                level="error",
            )
            return

        try:
            org.transfer_ownership(new_owner)
        except ValidationError as exc:
            self.message_user(request, "; ".join(exc.messages), level="error")
            return

        self.message_user(
            request,
            f"Transferred ownership of '{org.name}' to {new_owner}. "
            f"The previous owner is now an administrator.",
            level="success",
        )


@admin.register(Affiliation)
class AffiliationAdmin(admin.ModelAdmin):
    """Administer affiliations directly, gated by ``manage_organization`` on each organisation."""

    form = AffiliationForm
    list_display = ["person", "organization", "type", "is_primary"]
    list_filter = ["type", "is_primary"]
    autocomplete_fields = ["person", "organization"]

    def get_form(self, request, obj=None, **kwargs):
        """Bind the requesting user into ``AffiliationForm``."""
        kwargs["form"] = bind_affiliation_form_user(self.form, request.user)
        return super().get_form(request, obj, **kwargs)

    def get_queryset(self, request):
        """Limit a non-superuser to affiliations of organisations they own."""
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        managed_organization_ids = (
            Affiliation.objects.owners()
            .filter(person=request.user)
            .values_list("organization_id", flat=True)
        )
        return qs.filter(organization_id__in=managed_organization_ids)

    def has_change_permission(self, request, obj=None):
        """Refuse changing an affiliation without ``manage_organization`` on its organisation."""
        if obj is not None and not request.user.has_perm(
            "contributors.manage_organization", obj.organization
        ):
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        """Refuse deleting an affiliation without ``manage_organization`` on its organisation."""
        if obj is not None and not request.user.has_perm(
            "contributors.manage_organization", obj.organization
        ):
            return False
        return super().has_delete_permission(request, obj)


@admin.register(ClaimingAuditLog)
class ClaimingAuditLogAdmin(admin.ModelAdmin):
    """Read-only list of claiming audit log entries, which are immutable."""

    list_display = [
        "timestamp",
        "method",
        "source_person",
        "target_person",
        "initiated_by",
        "success",
    ]
    list_filter = ["method", "success"]
    search_fields = ["source_person__name", "target_person__name", "initiated_by__name"]
    date_hierarchy = "timestamp"
    ordering = ["-timestamp"]

    def has_add_permission(self, request):
        """Never allow adding an entry."""
        return False

    def has_view_permission(self, request, obj=None):
        """Allow the list but not an entry's detail page."""
        if obj is not None:
            return False
        return super().has_view_permission(request, obj)

    def has_change_permission(self, request, obj=None):
        """Never allow changing an entry."""
        return False

    def has_delete_permission(self, request, obj=None):
        """Never allow deleting an entry."""
        return False


@admin.register(WithheldProfile)
class WithheldProfileAdmin(admin.ModelAdmin):
    """Read-only list of the profiles whose name is withheld, who decided and when.

    The details name the person, so they are never shown. A superuser can erase the kept
    details of the selected profiles for good, after a confirmation.
    """

    list_display = ["person", "withheld_by", "added"]
    fields = ["person", "withheld_by", "added"]
    readonly_fields = fields  # type: ignore[assignment]
    ordering = ["-added"]
    actions = ["erase_details"]

    def has_erase_permission(self, request):
        """Allow a superuser, or somebody who looks after accounts, to erase details."""
        return request.user.is_superuser or PortalRoles.cares_for_accounts(request.user)

    @admin.action(
        description=_("Erase the kept details and email of the selected profiles"),
        permissions=["erase"],
    )
    def erase_details(self, request, queryset):
        """Ask for confirmation, then erase what was kept of each profile allowed.

        Erasing is account care, so it follows the same rule as the other account care:
        nobody erases for a superuser, another role holder or themselves unless they
        are a superuser. A profile the rule refuses is skipped and named.
        """
        kept_profiles = queryset.select_related("person")
        if "confirm_erase" not in request.POST:
            return TemplateResponse(
                request,
                "contributors/admin/erase_withheld.html",
                {
                    **self.admin_site.each_context(request),
                    "title": _("Erase the kept details?"),
                    "opts": self.model._meta,
                    "profiles": kept_profiles,
                    "action_checkbox_name": helpers.ACTION_CHECKBOX_NAME,
                },
            )
        erased, refused = 0, []
        for kept in kept_profiles:
            if not kept.person.may_be_cared_for_by(request.user):
                refused.append(str(kept.person))
                continue
            try:
                Withholding(kept.person).erase(by=request.user)
            except AccountCareNotRecorded as failure:
                self.message_user(request, str(failure), level=messages.ERROR)
                return
            self.log_change(request, kept, _("Erased the kept details and email."))
            erased += 1
        if erased:
            self.message_user(
                request,
                ngettext(
                    "The kept details of %(count)d profile was erased.",
                    "The kept details of %(count)d profiles were erased.",
                    erased,
                )
                % {"count": erased},
            )
        if refused:
            self.message_user(
                request,
                _(
                    "You may not look after the account of: %(names)s, "
                    "so their details were kept."
                )
                % {"names": ", ".join(refused)},
                level=messages.WARNING,
            )

    def has_add_permission(self, request):
        """Never allow adding a record."""
        return False

    def has_change_permission(self, request, obj=None):
        """Never allow changing a record."""
        return False

    def has_delete_permission(self, request, obj=None):
        """Never allow deleting a record."""
        return False
