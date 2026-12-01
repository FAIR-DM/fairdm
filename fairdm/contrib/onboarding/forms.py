"""The forms of the steps a person goes through to set up their profile."""

from crispy_forms.helper import FormHelper
from crispy_forms.layout import Field, Layout
from django import forms
from django.forms import BaseFormSet, formset_factory
from django.utils.translation import gettext_lazy as _

from fairdm.contrib.contributors.plugins.tab_people import split_name

MAX_OTHER_NAMES = 10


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
        helper: The crispy helper, which draws no `form` tag.
    """

    given_name = forms.CharField(
        label=_("Given names"),
        max_length=150,
        help_text=_("Your first and any middle names, as you publish them."),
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
        required=False,
        help_text=_("A citation lists your family name first, then your initials."),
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
            "This is how other people on the portal see you. Leave it empty to "
            "use your given and family names. Your citations always use the "
            "names above."
        ),
        widget=forms.TextInput(attrs={"x-model": "called", ":placeholder": "plain()"}),
    )

    def __init__(self, *args, person=None, single_name=False, **kwargs):
        if person is not None:
            kwargs.setdefault("initial", self.initial_for(person, single_name))
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Field("given_name"),
            Field("family_name"),
            Field("single_name"),
            Field("public_name"),
        )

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
        """Clear the family name of a single name and require it otherwise.

        Returns:
            The cleaned data.
        """
        cleaned = super().clean()
        if cleaned.get("single_name"):
            cleaned["family_name"] = ""
        elif "family_name" in cleaned and not cleaned["family_name"]:
            self.add_error(
                "family_name",
                _("Enter your family name, or say that you have only one name."),
            )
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
)
