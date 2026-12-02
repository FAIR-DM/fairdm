"""The forms of the steps a person goes through to set up their profile."""

from crispy_forms.helper import FormHelper
from crispy_forms.layout import Div, Field, Layout
from django import forms
from django.core.validators import URLValidator
from django.forms import BaseFormSet, formset_factory
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from mvp_forms.fields import PartialDateField
from mvp_forms.widgets import CharactersLeftTextarea, ImageInput, PartialDateInput

from fairdm.contrib.contributors.choices import OrganizationType
from fairdm.contrib.contributors.models import Person
from fairdm.contrib.contributors.plugins.tab_people import split_name

MAX_OTHER_NAMES = 10
MAX_LINKS = 3
"""The most links a profile offers rows for. More already stored are kept."""


def join_names(given, family):
    """Join a given name and a family name with a space, leaving out an empty one.

    Args:
        given: The given names.
        family: The family name.

    Returns:
        The two together, as they are stored.
    """
    return " ".join(part for part in (given.strip(), family.strip()) if part)


class NameForm(forms.Form):
    """The name step: the person's name in parts, and the name others see.

    Args:
        *args: Passed to `Form`.
        person: The person whose stored names fill the form, or None.
        single_name: Whether the person said they have only one name.
        **kwargs: Passed to `Form`.

    Attributes:
        helper: The crispy helper of the names and the single name box, which
            draws no `form` tag.
        public_name_helper: The crispy helper of the public name, drawn after
            the explanation and preview of the names. It draws no `form` tag and
            no second form token.
    """

    given_name = forms.CharField(
        label=_("Given names"),
        max_length=150,
        help_text=_("Your first and any middle names, as you publish them."),
        error_messages={"required": _("Enter your given names")},
        widget=forms.TextInput(
            attrs={
                "autocomplete": "given-name",
                "spellcheck": "false",
                "x-model": "given",
            }
        ),
    )
    family_name = forms.CharField(
        label=_("Family name"),
        max_length=150,
        help_text=_("A citation lists your family name first, then your initials."),
        error_messages={
            "required": _(
                "Enter your family name, or tick that you have only one name."
            )
        },
        widget=forms.TextInput(
            attrs={
                "autocomplete": "family-name",
                "spellcheck": "false",
                "x-model": "family",
            }
        ),
    )
    single_name = forms.BooleanField(
        label=_("I have only one name"),
        required=False,
        widget=forms.CheckboxInput(attrs={"x-model": "single"}),
    )
    public_name = forms.CharField(
        label=_("What should we call you?"),
        max_length=255,
        required=False,
        help_text=_(
            "This is how other people on the portal see you, and how we greet "
            "you. Your citations always use the names above."
        ),
        widget=forms.TextInput(attrs={"x-model": "called", ":placeholder": "plain()"}),
    )

    def __init__(self, *args, person=None, single_name=False, **kwargs):
        if person is not None:
            kwargs.setdefault("initial", self.initial_for(person, single_name))
        super().__init__(*args, **kwargs)
        if self.is_bound and self["single_name"].value():
            self.fields["family_name"].required = False
            self.fields["given_name"].error_messages["required"] = _("Enter your name")
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Div(
                Field("given_name"),
                Div(Field("family_name"), x_show="!single"),
                css_class="ob-grid-2",
            ),
            Field("single_name", css_class="checkbox-sm"),
        )
        self.public_name_helper = FormHelper()
        self.public_name_helper.form_tag = False
        self.public_name_helper.disable_csrf = True
        self.public_name_helper.layout = Layout(Field("public_name"))

    @staticmethod
    def initial_for(person, single_name):
        """Return what the form shows for a person's stored names.

        The public name is empty when it is only the given and family names
        together, so that leaving it empty keeps it derived.

        Args:
            person: The person whose names are stored.
            single_name: Whether the person said they have only one name.

        Returns:
            A dict of initial values.
        """
        given, family = person.first_name or "", person.last_name or ""
        derived = given.strip() if single_name else join_names(given, family)
        stored = person.name or ""
        return {
            "given_name": given,
            "family_name": family,
            "single_name": single_name,
            "public_name": "" if stored in ("", derived) else stored,
        }

    def clean(self):
        """Clear the family name of a single name.

        Returns:
            The cleaned data.
        """
        cleaned = super().clean()
        if cleaned.get("single_name"):
            cleaned["family_name"] = ""
        return cleaned

    def stored_name(self):
        """Return the public name to store: the one given, else the two together.

        Returns:
            The public name.
        """
        data = self.cleaned_data
        return data["public_name"].strip() or join_names(
            data["given_name"], data["family_name"]
        )


class OtherNameForm(forms.Form):
    """One name the person has published under, in parts."""

    given_name = forms.CharField(label=_("Given names"), max_length=150, required=False)
    family_name = forms.CharField(
        label=_("Family name"), max_length=150, required=False
    )

    def joined(self):
        """Return the name as it is stored: the two parts with a space.

        Returns:
            The name, or an empty string when the row is empty or removed.
        """
        data = self.cleaned_data if self.is_bound else self.initial
        if data.get("DELETE"):
            return ""
        return join_names(data.get("given_name", ""), data.get("family_name", ""))


class BaseOtherNameFormSet(BaseFormSet):
    """The rows of the other names a person has published under."""

    @classmethod
    def for_names(cls, names, **kwargs):
        """Build the set with a row for each stored name.

        A stored name is split at its last space, and a single word is a family
        name.

        Args:
            names: The stored names, each a string.
            **kwargs: Passed to the formset.

        Returns:
            An unbound formset.
        """
        initial = []
        for name in names or []:
            parts = split_name(name)
            initial.append(
                {"given_name": parts["first_name"], "family_name": parts["last_name"]}
            )
        return cls(initial=initial, **kwargs)

    def names(self):
        """Return the stored string of every row that is kept and not empty.

        Returns:
            A list of names. Call it on a valid formset.
        """
        joined = (form.joined() for form in self.forms)
        return [name for name in joined if name]


OtherNameFormSet = formset_factory(
    OtherNameForm,
    formset=BaseOtherNameFormSet,
    extra=0,
    can_delete=True,
    max_num=MAX_OTHER_NAMES,
    validate_max=True,
)


class AboutForm(forms.ModelForm):
    """The about you step: the profile image and a few lines about the person.

    Attributes:
        helper: The crispy helper, which draws no `form` tag.
    """

    profile = forms.CharField(
        label=_("A few lines about you"),
        required=False,
        max_length=1500,
        help_text=_(
            "What you work on, and the methods or regions you know best. "
            "Shown on your public profile."
        ),
        widget=CharactersLeftTextarea(attrs={"rows": 5}, show_from=300),
    )

    class Meta:
        model = Person
        fields = ["image", "profile"]
        labels = {"image": _("Profile image")}
        help_texts = {
            "image": _("Shown on your profile and beside your name across the portal.")
        }
        widgets = {
            "image": ImageInput(
                aspect_ratio=1, show_input=False, height=9, mask="circle"
            )
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.layout = Layout(Field("image"), Field("profile"))


class LinkForm(forms.Form):
    """One link on the person's profile, always a secure web address.

    A bare address is stored with `https://` in front. A stored address shows
    without the `https://` the field's template draws before it, in a row of a
    formset as well as on its own.

    Attributes:
        helper: The crispy helper, which draws no `form` tag and draws the field
            with `https://` before it.
    """

    url = forms.URLField(
        label=_("Link"),
        required=False,
        max_length=500,
        assume_scheme="https",
        help_text=_("Your website, lab page or a social account."),
        widget=forms.URLInput(
            attrs={
                "class": "join-item",
                "autocomplete": "url",
                "placeholder": _("mypersonalwebsite.com"),
            }
        ),
        validators=[
            URLValidator(
                schemes=["https"],
                code="insecure",
                message=_(
                    "Use the https:// address. Links on profiles must be secure."
                ),
            )
        ],
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        stored = self.initial.get("url") or ""
        self.initial["url"] = stored.removeprefix("https://")
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.field_template = "onboarding/fields/https_field.html"
        self.helper.label_class = "sm:sr-only"


class BaseLinkFormSet(BaseFormSet):
    """The rows of the links on a person's profile."""

    def links(self):
        """Return the address of every row that is kept and not empty.

        Returns:
            A list of addresses. Call it on a valid formset.
        """
        return [
            form.cleaned_data["url"]
            for form in self.forms
            if form.cleaned_data.get("url") and not form.cleaned_data.get("DELETE")
        ]


def link_formset_class(count):
    """Return the links formset class for a person with `count` links stored.

    The set offers up to three rows, and as many as are stored when there are
    more, so none of them is lost. It opens with one empty row after the stored
    links, as long as that stays within the most rows. No row can be added past
    that.

    Args:
        count: The number of links stored on the person.

    Returns:
        A formset class.
    """
    return formset_factory(
        LinkForm,
        formset=BaseLinkFormSet,
        extra=1,
        can_delete=True,
        max_num=max(MAX_LINKS, count),
        validate_max=True,
    )


class AffiliationDetailsForm(forms.Form):
    """The details of one place the person works.

    A department or group, when the person started and stopped, and whether it is
    their primary organization. An organization added by name also asks its type and
    city. The dates are partial, as ORCID's are, and may not be in the future.

    Args:
        *args: Passed to `Form`.
        new_org: Whether the organization is added by name, which asks its type and
            city.
        first: Whether the person has no current affiliation, which leaves out the
            question of the primary organization.
        **kwargs: Passed to `Form`.
    """

    type = forms.ChoiceField(
        label=_("Kind"),
        choices=OrganizationType.choices,
        initial=OrganizationType.OTHER,
    )
    city = forms.CharField(label=_("City"), max_length=255, required=False)
    department = forms.CharField(
        label=_("Department or group"),
        max_length=255,
        required=False,
        help_text=_("For example, the section or group you work in."),
        widget=forms.TextInput(attrs={"placeholder": _("Section 4.3, Geochemistry")}),
    )
    start = PartialDateField(
        label=_("Since"),
        required=False,
        widget=PartialDateInput,
        help_text=_("A year is enough. Add the month and day if you know them."),
    )
    end = PartialDateField(
        label=_("Until"),
        required=False,
        widget=PartialDateInput,
        help_text=_("Leave empty if you still work there."),
    )
    main = forms.BooleanField(
        label=_("Make it my primary organization"), required=False
    )

    def __init__(self, *args, new_org=False, first=False, **kwargs):
        super().__init__(*args, **kwargs)
        today = timezone.localdate()
        for name in ("start", "end"):
            self.fields[name].max_value = self.fields[name].limit("max_value", today)
        if not new_org:
            del self.fields["type"], self.fields["city"]
        if first:
            del self.fields["main"]

    def clean(self):
        """Refuse an Until that is before Since, at the precision of each date.

        Returns:
            The cleaned data.
        """
        cleaned = super().clean()
        start, end = cleaned.get("start"), cleaned.get("end")
        if (
            start
            and end
            and PartialDateField.span(end)[1] < PartialDateField.span(start)[0]
        ):
            self.add_error("end", _("This is before the date you started."))
        return cleaned
