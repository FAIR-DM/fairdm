from django import forms

from fairdm.contrib.contributors.models import Organization
from fairdm.utils.location.forms import LocationField


class RepositoryForm(forms.ModelForm):
    """Edit a repository that keeps cores for the portal, and where it is."""

    location = LocationField(full=False, label="Coordinates")

    class Meta:
        model = Organization
        fields = ["name", "location"]

    def clean_location(self):
        location = self.cleaned_data["location"]
        return location.point if location is not None else None
