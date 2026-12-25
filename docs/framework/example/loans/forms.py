from django import forms
from django.utils.translation import gettext_lazy as _

from fairdm.contrib.autocomplete.fields import DatasetChoiceField, SampleChoiceField

from .models import Loan


class BorrowForm(forms.ModelForm):
    """Choose a sample to borrow by choosing its dataset first."""

    dataset = DatasetChoiceField(label=_("Dataset"))
    sample = SampleChoiceField(depends_on="dataset", label=_("Sample"))

    class Meta:
        model = Loan
        fields = ["dataset", "sample", "purpose"]

    def __init__(self, *args, request, **kwargs):
        # The record fields find the person through the form's request.
        self.request = request
        super().__init__(*args, **kwargs)
