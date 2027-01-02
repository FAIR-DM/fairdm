"""What the person and organization overview pages work out from a contributor.

A contributor holds contributions on other records rather than carrying contributions of its own, so these
pages share the record overview skeleton (``overview/page.html``) and its cards but not
``RecordOverviewPlugin``. Everything counted or listed is limited to the records the viewer can
open, so a profile never names a private record.
"""

from django.urls import reverse
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from fairdm import plugins
from fairdm.contrib.formats.negotiation import FormatRedirectMixin
from fairdm.contrib.formats.writers import jsonld
from fairdm.core.overview import json_ld, safe_reverse
from fairdm.core.plugins import OverviewPlugin

from ..models import Contributor
from ..profiles import active_then_recent, checklist, fill_slots, ranked_shares
from .ror_sync import SyncWithRor
from .update import Update


@plugins.register(Contributor, label=_("Overview"), icon="overview", order=0)
class Overview(FormatRedirectMixin, OverviewPlugin):
    """Lays out the person and organization overview pages.

    What a contributor has done, who it works with and what its record is missing are worked out
    by the models. This class picks what each page shows, in what order and how much of it, and
    supplies the page's own wording.

    Attributes:
        collaborators_shown: How many faces the Frequent collaborators card draws.
        records_shown: How many projects, and how many datasets, their cards list.
        member_slots: How many places the Members card has, the "+n" entry included.
    """

    url_path = None
    extra_views = [Update, SyncWithRor]
    collaborators_shown = 18
    records_shown = 5
    member_slots = 10

    # ------------------------------------------------------------------ shared

    def get_template_names(self):
        """Draw the person or the organization page."""
        if self.base_object.is_organization:
            return ["contributors/overview/organization.html"]
        return ["contributors/overview/person.html"]

    def get_context_data(self, **kwargs):
        """Add everything the person or organization page draws."""
        context = super().get_context_data(**kwargs)
        if self.base_object.is_organization:
            context.update(self.get_organization_context())
        else:
            context.update(self.get_person_context())
        return context

    def get_breadcrumbs(self):
        """Lead the trail with the list of people or of organizations."""
        contributor = self.base_object
        if contributor.is_organization:
            first = {
                "text": gettext("Organizations"),
                "href": safe_reverse("organization-list"),
            }
        else:
            first = {"text": gettext("People"), "href": safe_reverse("people-list")}
        return [
            first,
            {"text": str(contributor), "href": contributor.get_absolute_url()},
        ]

    def get_record_card(self, entries, active=None):
        """Shape a Projects or Datasets card: active records first, then the most recent.

        Args:
            entries: ``{"record", "owned"}`` dicts, one per record.
            active: Says whether a record counts as active, or None when the type has no such
                state.

        Returns:
            The entries to show, how many more there are, and the total.
        """
        ordered = active_then_recent(
            entries,
            modified=lambda entry: entry["record"].modified,
            active=(lambda entry: active(entry["record"])) if active else None,
        )
        return fill_slots(ordered, self.records_shown)

    def get_readiness(self, items, title, about, badge):
        """Shape a checklist for ``c-card.readiness``, with the page's wording."""
        readiness = checklist(items)
        readiness.update(
            title=title,
            summary=gettext("%(done)s of %(total)s in place") % readiness,
            about=about,
            badge=badge,
        )
        return readiness

    def get_shared_context(self):
        """The keys both pages and the shared skeleton read."""
        contributor = self.base_object
        identifier = contributor.default_identifier
        return {
            "record": contributor,
            "identifiers": [
                {"type": i.get_type_label(), "value": i.value, "link": i.resolver_url}
                for i in contributor.identifiers.select_related("type")
            ],
            "identifier": identifier,
            "identifier_url": identifier.resolver_url if identifier else None,
            "links": contributor.get_links_display(),
            "languages": ", ".join(contributor.get_language_names()),
            "json_ld": json_ld(jsonld.contributor_data(contributor, self.request)),
            "api_url": contributor.get_api_url(),
            "urls": {
                "projects": safe_reverse(
                    "contributor:contributor-projects", uuid=contributor.uuid
                ),
                "datasets": safe_reverse(
                    "contributor:contributor-datasets", uuid=contributor.uuid
                ),
            },
        }

    # ------------------------------------------------------------------ person

    def get_person_context(self):
        """Everything the person page draws."""
        person = self.base_object
        user = self.request.user
        contributions = person.get_visible_contributions(user)
        context = self.get_shared_context()
        context["roles"] = ranked_shares(person.get_role_counts(contributions))
        is_self = user.is_authenticated and user.pk == person.pk
        update_url = person.get_update_url()
        affiliations = person.get_affiliation_history()
        primary = person.primary_organization
        state = person.account_state
        collaborators = person.get_collaborators(contributions=contributions)
        projects = [{"record": p, "owned": False} for p in person.get_public_projects()]
        datasets = [{"record": d, "owned": False} for d in person.get_public_datasets()]

        context.update(
            {
                "overview_icon": "member",
                "person": person,
                "is_self": is_self,
                "can_edit": person.is_editable_by(user),
                "update_url": update_url,
                "is_unclaimed": state in ("ghost", "invited"),
                "is_inactive": state == "inactive",
                "affiliations": affiliations,
                "primary_organization": primary,
                "location_text": primary.get_location_display() if primary else "",
                "orcid_verified": person.orcid_is_authenticated,
                "portal_roles": person.portal_roles,
                "people": {
                    "shown": list(collaborators[: self.collaborators_shown]),
                    "more": max(collaborators.count() - self.collaborators_shown, 0),
                },
                "counts": {"project": len(projects), "dataset": len(datasets)},
                "projects": self.get_record_card(projects, lambda p: p.is_active),
                "datasets": self.get_record_card(datasets),
                "member_since": person.member_since,
            }
        )
        if is_self:
            complete = person.get_profile_completeness()
            context["readiness"] = self.get_readiness(
                [
                    {
                        "label": gettext("A profile photo"),
                        "done": complete["image"],
                        "url": f"{update_url}#id_image",
                        "required": False,
                    },
                    {
                        "label": gettext("ORCID iD connected by signing in with ORCID"),
                        "done": complete["orcid"],
                        "url": safe_reverse("socialaccount_connections"),
                    },
                    {
                        "label": gettext("A short biography"),
                        "done": complete["profile"],
                        "url": f"{update_url}#id_profile",
                    },
                    {
                        "label": gettext("A primary affiliation"),
                        "done": complete["primary_affiliation"],
                    },
                    {
                        "label": gettext("Links to your other profiles"),
                        "done": complete["links"],
                        "url": f"{update_url}#id_links",
                        "required": False,
                    },
                ],
                title=gettext("Your profile"),
                about=gettext(
                    "A complete profile is how other researchers recognise your work and tell "
                    "you apart from someone with the same name."
                ),
                badge=gettext("Only you can see this"),
            )
        return context

    # ------------------------------------------------------------ organization

    def get_ror_sync(self, organization, can_manage):
        """Say whether the place follows ROR, and where Sync with ROR is posted.

        Args:
            organization: The organization the page is about.
            can_manage: Whether the viewer keeps its record.

        Returns:
            None for anyone but a manager and for an organization with no ROR ID, else
            whether it follows ROR and the address of the action.
        """
        if not can_manage or organization.default_identifier is None:
            return None
        return {
            "on": organization.ror_sync,
            "url": reverse(
                "contributor:overview-sync-with-ror",
                kwargs={"uuid": organization.uuid},
            ),
        }

    def get_organization_context(self):
        """Everything the organization page draws."""
        organization = self.base_object
        user = self.request.user
        context = self.get_shared_context()
        members = organization.get_current_memberships()
        can_manage = organization.is_managed_by(user)
        update_url = organization.get_update_url()

        projects = [
            {"record": p, "owned": p.owner_id == organization.pk}
            for p in organization.get_public_projects()
        ]
        datasets = [
            {"record": d, "owned": False} for d in organization.get_public_datasets()
        ]
        context["urls"]["members"] = safe_reverse(
            "contributor:organization-members", uuid=organization.uuid
        )

        context.update(
            {
                "overview_icon": "organization",
                "organization": organization,
                "can_manage": can_manage,
                "can_edit": organization.is_editable_by(user),
                "update_url": update_url,
                "is_member": organization.has_member(user),
                "members": fill_slots(members, self.member_slots, reserve=True),
                "projects": self.get_record_card(projects, lambda p: p.is_active),
                "datasets": self.get_record_card(datasets),
                "org_counts": {
                    "members": len(members),
                    "projects": len(projects),
                    "datasets": len(datasets),
                },
                "hierarchy": organization.get_hierarchy(),
                "location_text": organization.get_location_display(),
                "has_map": organization.location is not None,
                "ror_sync": self.get_ror_sync(organization, can_manage),
            }
        )
        if can_manage:
            complete = organization.get_record_completeness()
            context["readiness"] = self.get_readiness(
                [
                    {"label": gettext("A ROR identifier"), "done": complete["ror"]},
                    {
                        "label": gettext("A logo"),
                        "done": complete["image"],
                        "url": f"{update_url}#id_image",
                        "required": False,
                    },
                    {
                        "label": gettext("The type of organization"),
                        "done": complete["type"],
                        "url": f"{update_url}#id_type",
                    },
                    {
                        "label": gettext("City and country"),
                        "done": complete["location"],
                        "url": f"{update_url}#id_city",
                    },
                    {
                        "label": gettext("A description"),
                        "done": complete["profile"],
                        "url": f"{update_url}#id_profile",
                    },
                    {
                        "label": gettext("A website"),
                        "done": complete["links"],
                        "url": f"{update_url}#id_website",
                        "required": False,
                    },
                ],
                title=gettext("Organization record"),
                about=gettext(
                    "A ROR identifier lets data repositories match this record to the same "
                    "organization everywhere else."
                ),
                badge=gettext("Only admin can see this"),
            )
        return context
