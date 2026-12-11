"""The forms of the steps a person goes through to set up their profile."""

from crispy_forms.helper import FormHelper
from crispy_forms.layout import Div, Field, Layout
from django import forms
from django.forms import BaseFormSet, formset_factory
from django.template.loader import render_to_string
from django.utils import timezone
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _
from mvp_forms.fields import PartialDateField
from mvp_forms.widgets import (
    CardSelectMultiple,
    CharactersLeftTextarea,
    ImageInput,
    PartialDateInput,
)

from fairdm.contrib.contributors.choices import OrganizationType
from fairdm.contrib.contributors.forms.profile import (
    MAX_LINKS,
    link_validator,
)
from fairdm.contrib.contributors.models import Person
from fairdm.contrib.contributors.plugins.tab_people import split_name
from fairdm.contrib.contributors.services.identifying import Identifying
from fairdm.core.vocabularies import PERSON_IDENTIFIER_TYPES

from .models import Invitation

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
        helper: The crispy helper of the names and the single name box, which
            draws no `form` tag.
        public_name_helper: The crispy helper of the public name, drawn after
            the explanation and preview of the names. It draws no `form` tag and
            no second form token.
    """

    given_name = forms.CharField(
        label=_("Given names"),
        max_length=150,
        required=False,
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
        """Ask for the names the person needs, and clear a single name's family name.

        The given and family names are not declared required so that the form draws
        no asterisk on them. This asks for them instead: the given names always, and
        the family name unless the person has only one name.

        Returns:
            The cleaned data.
        """
        cleaned = super().clean()
        single = cleaned.get("single_name")
        if "given_name" not in self.errors and not cleaned.get("given_name"):
            message = _("Enter your name") if single else _("Enter your given names")
            self.add_error("given_name", message)
        if single:
            cleaned["family_name"] = ""
        elif "family_name" not in self.errors and not cleaned.get("family_name"):
            self.add_error(
                "family_name",
                _("Enter your family name, or tick that you have only one name"),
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
        widget=CharactersLeftTextarea(
            attrs={
                "rows": 5,
                "placeholder": _(
                    "What you work on, and the methods or regions you know best"
                ),
            },
            show_from=300,
        ),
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


class HttpsInput(forms.TextInput):
    """A web address box with `https://` joined to the front of its border."""

    template_name = "onboarding/widgets/https_input.html"

    def get_context(self, name, value, attrs):
        """Return the context, with the input's classes set apart from its attributes.

        Args:
            name: The field's name.
            value: The value to show.
            attrs: Attributes to add to the input.

        Returns:
            The widget context, with `extra_class` holding what the form pack
            put in `class`, so the template can put it on the input.
        """
        context = super().get_context(name, value, attrs)
        context["widget"]["extra_class"] = context["widget"]["attrs"].pop("class", "")
        return context


class LinkForm(forms.Form):
    """One link on the person's profile, always a secure web address.

    A bare address is stored with `https://` in front. A stored address shows
    without the `https://` the input draws before it, in a row of a formset as
    well as on its own.

    Attributes:
        helper: The crispy helper, which draws no `form` tag.
    """

    url = forms.URLField(
        label=_("Link"),
        required=False,
        max_length=500,
        assume_scheme="https",
        widget=HttpsInput(
            attrs={
                "inputmode": "url",
                "autocomplete": "url",
                "spellcheck": "false",
                "placeholder": _("mypersonalwebsite.com"),
            }
        ),
        validators=[link_validator()],
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        stored = self.initial.get("url") or ""
        self.initial["url"] = stored.removeprefix("https://")
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.layout = Layout(Field("url"))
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
    more, so none of them is lost. With no link stored it opens with one empty
    row. Otherwise it shows the stored links only, and "Add a link" adds a row
    up to the most rows.

    Args:
        count: The number of links stored on the person.

    Returns:
        A formset class.
    """
    return formset_factory(
        LinkForm,
        formset=BaseLinkFormSet,
        extra=0 if count else 1,
        can_delete=True,
        max_num=max(MAX_LINKS, count),
        validate_max=True,
    )


class IdentifierForm(forms.Form):
    """One identifier besides ORCID: its type and its value.

    A row with neither is ignored. A value is refused when it is not in the format
    of its type, or when another contributor or organization holds it. The cleaned
    value is the one that is stored.

    Args:
        *args: Passed to `Form`.
        person: The person who gives the identifier. Their own identifiers do not
            count as held by another.
        **kwargs: Passed to `Form`.

    Attributes:
        person: The person who gives the identifier.
        helper: The crispy helper, which draws no `form` tag.
    """

    type = forms.ChoiceField(
        label=_("Type"),
        required=False,
        choices=[("", _("Choose a type"))]
        + [
            (type_, Identifying.FORMATS[type_]["label"])
            for type_ in PERSON_IDENTIFIER_TYPES
        ],
    )
    value = forms.CharField(
        label=_("Identifier"),
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={"spellcheck": "false", "autocomplete": "off"}),
    )

    def __init__(self, *args, person=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.person = person
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.label_class = "sm:sr-only"

    def clean(self):
        """Refuse a half-filled row, a value in the wrong format or one already held.

        Returns:
            The cleaned data, with the value in the way it is stored.
        """
        cleaned = super().clean()
        if self.errors.get("type") or cleaned.get("DELETE"):
            return cleaned
        type_, typed = cleaned.get("type"), (cleaned.get("value") or "").strip()
        if not type_ and not typed:
            return cleaned
        if not type_:
            self.add_error("type", _("Choose what kind of identifier this is."))
            return cleaned
        if not typed:
            self.add_error("value", _("Enter the identifier, or remove this row."))
            return cleaned
        known = Identifying.FORMATS[type_]
        stored = Identifying.normalise(type_, typed)
        if stored is None:
            self.add_error(
                "value",
                _("That is not in the %(label)s format, such as %(example)s.") % known,
            )
        elif Identifying.holder_of(type_, stored, exclude=self.person) is not None:
            self.add_error(
                "value",
                _("Another profile in the portal already holds that %(label)s.")
                % known,
            )
        else:
            cleaned["value"] = stored
        return cleaned


class BaseIdentifierFormSet(BaseFormSet):
    """The rows of a person's other identifiers, one at most of each type.

    Args:
        *args: Passed to `BaseFormSet`.
        person: The person whose identifiers the rows are, passed to every row.
        **kwargs: Passed to `BaseFormSet`.

    Attributes:
        person: The person whose identifiers the rows are.
    """

    def __init__(self, *args, person=None, **kwargs):
        self.person = person
        super().__init__(*args, **kwargs)

    def get_form_kwargs(self, index):
        """Pass the person to every row, the empty form included.

        Args:
            index: The position of the row, or None for the empty form.

        Returns:
            The keyword arguments of the row.
        """
        return {**super().get_form_kwargs(index), "person": self.person}

    def clean(self):
        """Refuse a second row of a type, on the second row."""
        seen = set()
        for form in self.forms:
            data = getattr(form, "cleaned_data", {})
            type_ = data.get("type")
            if data.get("DELETE") or not type_ or not data.get("value"):
                continue
            if type_ in seen:
                form.add_error(
                    "type", _("You have already given an identifier of this type.")
                )
            seen.add(type_)

    def rows(self):
        """Return the type and stored value of every row that is kept and not empty.

        Returns:
            A list of ``(type, value)`` pairs. Call it on a valid formset.
        """
        return [
            (data["type"], data["value"])
            for data in (form.cleaned_data for form in self.forms)
            if data.get("type") and data.get("value") and not data.get("DELETE")
        ]


IdentifierFormSet = formset_factory(
    IdentifierForm,
    formset=BaseIdentifierFormSet,
    extra=0,
    can_delete=True,
    max_num=len(PERSON_IDENTIFIER_TYPES),
    absolute_max=len(PERSON_IDENTIFIER_TYPES) + 1,
    validate_max=True,
)


def identifier_formset(person, data=None):
    """Return the rows of the person's other identifiers.

    Args:
        person: The person whose identifiers the rows are.
        data: Posted data, or None for the rows as stored.

    Returns:
        A bound formset when data is given. Otherwise an unbound one with a row for
        each ResearcherID and ISNI the person holds, or one empty row when there
        are none.
    """
    if data is not None:
        return IdentifierFormSet(data, prefix="ids", person=person)
    held = [
        {"type": row.type_id, "value": row.value}
        for row in Identifying(person).other_identifiers()
    ]
    return IdentifierFormSet(prefix="ids", person=person, initial=held or [{}])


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


class ProfilesForm(forms.Form):
    """The profiles that may be the person's, one selectable card each, and one comment.

    The comment is for the community manager who checks the profiles that matched only
    by name.

    Attributes:
        candidates: The `Candidate` of each card, by the profile's primary key as text.
        needs_review: Whether any card matched only by name.
    """

    profiles = forms.MultipleChoiceField(
        label=_("Select every profile that is you"), required=False
    )
    note = forms.CharField(
        label=_("How can a community manager tell these are you?"),
        required=False,
        max_length=1000,
        help_text=_(
            "We can't let anyone claim a profile, so show a community manager "
            "that these are truly yours. It stops fraud and abuse."
        ),
        widget=CharactersLeftTextarea(
            attrs={
                "rows": 3,
                "placeholder": _(
                    "For example: I worked on these cruises as a PhD student at Kiel"
                ),
            },
            show_from=200,
        ),
    )

    def __init__(self, *args, candidates=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.candidates = {str(c.profile.pk): c for c in candidates}
        field = self.fields["profiles"]
        field.choices = [(pk, "") for pk in self.candidates]
        field.widget = CardSelectMultiple(
            attrs={"class": "checkbox-primary"},
            columns=1,
            mark="start",
            descriptions={
                pk: mark_safe(
                    render_to_string(
                        "onboarding/partials/candidate_card.html", {"c": c}
                    )
                )
                for pk, c in self.candidates.items()
            },
        )
        field.widget.choices = field.choices
        self.needs_review = any(not c.strong for c in self.candidates.values())

    def chosen(self):
        """Return the candidates the person selected.

        Returns:
            The `Candidate` of each selected card, in the order of the cards.
        """
        picked = set(self.cleaned_data["profiles"])
        return [c for pk, c in self.candidates.items() if pk in picked]


class InvitationForm(forms.Form):
    """What a person credited before they joined chooses to do about it.

    Attributes:
        JOIN: The answer that opens allauth's sign-up.
    """

    JOIN = "join"
    NOT_ME = "not-me"
    OBJECT = "object"

    answer = forms.ChoiceField(
        choices=[(JOIN, ""), (NOT_ME, ""), (OBJECT, "")],
        label=_("Answer"),
    )
    objection = forms.ChoiceField(
        choices=Invitation.Objection.choices,
        required=False,
        label=_("Why not?"),
    )
    note = forms.CharField(
        required=False,
        max_length=1000,
        label=_("Anything we should know"),
        widget=forms.Textarea(attrs={"rows": 2, "class": "textarea w-full"}),
    )

    def clean(self):
        """Ask for the reason when the person asks not to be listed."""
        cleaned = super().clean()
        if cleaned.get("answer") == self.OBJECT and not cleaned.get("objection"):
            self.add_error(
                "objection", _("Choose why you would like not to be listed.")
            )
        return cleaned
