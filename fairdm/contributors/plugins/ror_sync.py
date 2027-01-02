"""The action that puts ROR's place back on an organization."""

from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect
from django.utils.translation import gettext
from django.views import View

from fairdm.plugins import Plugin

from ..services.registries import RegistryUnavailable, Ror
from ..utils.transforms import RORTransform


class SyncWithRor(Plugin, View):
    """Put ROR's place back on an organization and turn following on.

    An additional view of the overview plugin, reached by a form post from the Manage
    menu. ROR's record is fetched again, so the place is ROR's current one. When ROR
    cannot be reached nothing changes. An organization that already follows ROR is left
    as it is.
    """

    url_path = "sync-with-ror"
    http_method_names = ["post"]

    @staticmethod
    def check(request, contributor):  # type: ignore[override]
        """Say whether the request's user keeps the record of an organization.

        Args:
            request: The current request.
            contributor: The contributor, or None when no record has been resolved.

        Returns:
            True when the contributor is an organization whose owner or administrator
            the user is.
        """
        return (
            contributor is not None
            and contributor.is_organization
            and contributor.is_managed_by(request.user)
        )

    def post(self, request, *args, **kwargs):
        """Fetch ROR's record and put its place on the organization.

        Args:
            request: The form post from the Manage menu.
            *args: Passed by the URL configuration.
            **kwargs: Passed by the URL configuration.

        Returns:
            A redirect to the organization's page.

        Raises:
            Http404: The organization has no ROR ID, so there is nothing to follow.
        """
        organization = self.base_object
        identifier = organization.default_identifier
        if identifier is None:
            raise Http404
        if not organization.ror_sync:
            self.put_back(request, organization, identifier.value)
        return redirect(organization.get_absolute_url())

    def put_back(self, request, organization, ror_id):
        """Set the place from ROR's record, turn following on and tell the person.

        Args:
            request: The current request.
            organization: The organization, which does not follow ROR.
            ror_id: Its ROR ID.
        """
        try:
            record = Ror().data(ror_id)
        except RegistryUnavailable:
            record = None
        if record is None:
            messages.error(
                request,
                gettext(
                    "ROR could not be reached, so the place is unchanged. "
                    "Try again in a moment."
                ),
            )
            return
        RORTransform().import_location(record, organization)
        organization.record_fetch(record)
        organization.ror_sync = True
        organization.save()
        messages.success(request, gettext("The place now follows ROR again."))
