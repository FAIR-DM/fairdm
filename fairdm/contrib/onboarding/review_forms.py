"""The forms on the page where a community manager reviews what is waiting."""

from crispy_forms.helper import FormHelper
from crispy_forms.layout import Field, Layout
from django import forms
from django.utils.translation import gettext_lazy as _


class DeclineForm(forms.Form):
    """What a community manager tells a person whose claim they decline.

    Args:
        *args: Passed to `Form`.
        **kwargs: Passed to `Form`.

    Attributes:
        helper: The crispy helper, which draws no ``form`` tag.
    """

    pk = forms.IntegerField(widget=forms.HiddenInput)
    reason = forms.CharField(
        label=_("Why you decline"),
        required=False,
        help_text=_("The person is emailed this. Leave it empty to send no reason."),
        widget=forms.Textarea(attrs={"rows": 2}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.layout = Layout(Field("pk"), Field("reason"))
