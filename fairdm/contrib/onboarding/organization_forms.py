"""The forms of the pages that manage an organization."""

from crispy_forms.helper import FormHelper
from crispy_forms.layout import Field, Layout
from django import forms
from django.utils.translation import gettext_lazy as _


class TakeControlForm(forms.Form):
    """What a person adds when they ask to manage an organization.

    The position is asked on every route. The note is for whoever decides, so the
    route in which the person's email decides leaves it out.

    Args:
        *args: Passed to `Form`.
        route: The route the request takes: ``domain``, ``managers`` or ``community``.
        **kwargs: Passed to `Form`.

    Attributes:
        helper: The crispy helper, which draws no ``form`` tag.
    """

    position = forms.CharField(
        label=_("Your position there"),
        max_length=255,
        required=False,
        help_text=_("Shown to whoever decides, and to the other managers."),
        widget=forms.TextInput(
            attrs={"placeholder": _("Head of the data management group")}
        ),
    )
    note = forms.CharField(
        label=_("Anything that helps them decide"),
        required=False,
        help_text=_("For example, a staff page that lists you."),
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def __init__(self, *args, route, **kwargs):
        super().__init__(*args, **kwargs)
        if route == "domain":
            del self.fields["note"]
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.layout = Layout(*[Field(name) for name in self.fields])
