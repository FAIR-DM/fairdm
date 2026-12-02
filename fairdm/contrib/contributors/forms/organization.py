"""Forms for editing organisations."""

from django import forms
from django.utils.translation import gettext_lazy as _
from django_countries import countries

from fairdm.contrib.contributors.models import Organization
from fairdm.forms import ModelForm
from fairdm.utils.location.forms import LocationField


class OrganizationProfileForm(ModelForm):
    """Edit an organisation's logo, name, country, location and profile.

    Args:
        *args: Passed to ``ModelForm``.
        **kwargs: Passed to ``ModelForm``.

    Attributes:
        country: The organisation's country.
        location: The organisation's point in WGS 84, typed as a latitude and a longitude.
    """

    country = forms.ChoiceField(
        choices=countries,
        widget=forms.Select,
    )
    location = LocationField(
        full=False,
        label=_("Coordinates"),
        help_text=_(
            "Where the organization is based. Organizations added from ROR get the "
            "coordinates ROR publishes."
        ),
    )

    class Meta:
        model = Organization
        fields = ["image", "name", "country", "location", "profile"]
        labels = {
            "image": _("Logo"),
            "profile": _("About"),
        }
        help_texts = {
            "image": _("Upload an organization logo or representative image."),
            "name": _("Official name of the organization."),
            "country": _("Country where the organization is headquartered."),
            "profile": _(
                "Brief description of the organization's purpose and activities."
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper.form_id = "organization-profile-form"

    def clean_location(self):
        """Keep the point of the cleaned location, which the model field takes."""
        location = self.cleaned_data["location"]
        return location.point if location is not None else None
