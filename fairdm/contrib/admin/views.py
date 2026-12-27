"""Superuser-only admin views, including fixture upload."""

import os
import tempfile

from django import forms
from django.conf import settings
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.shortcuts import redirect, render
from django.utils.translation import gettext_lazy as _
from django.views import View

from fairdm.conf.environment import NON_PRODUCTION_ENVIRONMENTS


class FixtureUploadForm(forms.Form):
    """Form with a single field for the fixture file to load."""

    fixture_file = forms.FileField(label=_("Select a fixture file"))


def get_full_extension(filename):
    """Return a filename's extension, keeping a compression suffix with the one before it.

    Args:
        filename: The uploaded file's name.

    Returns:
        The extension, for example ``.json.gz`` for ``data.json.gz``.
    """
    base, ext = os.path.splitext(filename)
    if ext in (".gz", ".zip"):
        _, ext2 = os.path.splitext(base)
        return ext2 + ext if ext2 else ext
    return ext


class FixtureUploadView(View):
    """Upload a fixture file and load it with ``loaddata``.

    Only an active superuser may use it, and never on a production portal: a fixture
    writes past every rule the forms apply and can overwrite accounts and permissions.
    """

    template_name = "admin/fixture_upload_form.html"

    def dispatch(self, request, *args, **kwargs):
        """Answer 403 in production and to anyone who is not an active superuser.

        Args:
            request: The incoming request.
            *args: Positional URL arguments, passed on to the view.
            **kwargs: Keyword URL arguments, passed on to the view.

        Returns:
            The response of the method that handles the request.

        Raises:
            PermissionDenied: The portal runs in production, or the user is not an
                active superuser.
        """
        if (
            getattr(settings, "DJANGO_ENV", "production")
            not in NON_PRODUCTION_ENVIRONMENTS
        ):
            raise PermissionDenied(
                _("Fixtures cannot be loaded on a production portal.")
            )
        user = request.user
        if not (user.is_active and user.is_superuser):
            raise PermissionDenied(_("Only a superuser may load a fixture."))
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        """Render the empty upload form."""
        form = FixtureUploadForm()
        return render(
            request,
            self.template_name,
            {"form": form, "title": _("Upload fixture file")},
        )

    def post(self, request):
        """Load the uploaded fixture and report success or the load error."""
        form = FixtureUploadForm(request.POST, request.FILES)
        if form.is_valid():
            fixture_file = request.FILES["fixture_file"]
            upload_ext = get_full_extension(fixture_file.name)
            with tempfile.NamedTemporaryFile(
                delete=False, suffix=upload_ext
            ) as tmp_file:
                for chunk in fixture_file.chunks():
                    tmp_file.write(chunk)
                tmp_file_path = tmp_file.name

            try:
                call_command("loaddata", tmp_file_path)
                messages.success(request, _("Fixture loaded successfully."))
            except Exception as e:
                messages.error(
                    request, _("Error loading fixture: %(error)s") % {"error": e}
                )
            finally:
                os.remove(tmp_file_path)

            return redirect("admin:index")
        return render(
            request,
            self.template_name,
            {"form": form, "title": _("Upload fixture file")},
        )
