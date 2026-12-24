from crispy_forms.layout import Fieldset, Layout
from django import forms

from fairdm.core.measurement.forms import MeasurementFormMixin
from fairdm.core.sample.forms import SampleFormMixin

from .models import GrainSizeMeasurement, SedimentSample


class SedimentSampleForm(SampleFormMixin, forms.ModelForm):
    class Meta:
        model = SedimentSample
        fields = [
            "name",
            "dataset",
            "local_id",
            "core_number",
            "depth",
            "collected_on",
            "texture",
            "status",
            "location",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # The mixin withholds `dataset` from someone who can't manage a saved sample.
        first = [
            name for name in ("name", "dataset", "local_id") if name in self.fields
        ]
        self.helper.layout = Layout(
            *first,
            Fieldset("Core", "core_number", "depth", "collected_on", "texture"),
            Fieldset("Where and in what state", "location", "status"),
        )

    def clean_core_number(self):
        return self.cleaned_data["core_number"].strip().upper()


class GrainSizeMeasurementForm(MeasurementFormMixin, forms.ModelForm):
    class Meta:
        model = GrainSizeMeasurement
        fields = ["name", "sample", "dataset", "method", "value", "uncertainty"]

    def clean(self):
        cleaned_data = super().clean()
        value = cleaned_data.get("value")
        uncertainty = cleaned_data.get("uncertainty")
        if value is not None and uncertainty is not None and uncertainty > value:
            self.add_error(
                "uncertainty", "The uncertainty can't be larger than the value."
            )
        return cleaned_data
