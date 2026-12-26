"""Sync with ROR: put ROR's place back on an organisation and turn synchronisation on (FS-005 US-13).

Prototype. The rebuild fetches ROR's record afresh rather than reading the stored one, and
decides where the action's view lives.
"""

from django.contrib import messages
from django.http import Http404, HttpResponseNotAllowed
from django.shortcuts import redirect
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _
from django.views import View

from fairdm import plugins
from fairdm.contrib.plugins import Plugin, is_instance_of

from ..models import Contributor, Organization
from ..utils.transforms import RORTransform


@plugins.register(Contributor, menu=False)
class OrganizationRorSync(Plugin, View):
    """Answer the Manage menu's Sync with ROR, for a manager of an organisation with a ROR ID."""

    url_path = "ror-sync"
    page_title = _("Sync with ROR")
    check = staticmethod(is_instance_of(Organization))

    def get(self, request, *args, **kwargs):
        """Refuse a plain visit: the action is a form post."""
        return HttpResponseNotAllowed(["POST"])

    def post(self, request, *args, **kwargs):
        """Put ROR's city, country and map point back, and turn synchronisation on."""
        organization = self.base_object.get_real_instance()
        if not organization.is_managed_by(request.user):
            raise Http404
        if organization.default_identifier is None:
            raise Http404
        if organization.synced_data:
            RORTransform().import_location(organization.synced_data, organization)
        organization.ror_sync = True
        organization.save()
        messages.success(
            request, gettext("The place now follows ROR again.")
        )
        return redirect(organization.get_absolute_url())
