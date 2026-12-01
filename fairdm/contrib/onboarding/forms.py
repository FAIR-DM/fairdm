"""allauth's sign-up form, told that a profile credited under an email is not an account, and the
forms of the onboarding steps."""

from django import forms
from django.template.loader import render_to_string
from django.utils import timezone
from django.utils.safestring import mark_safe
from mvp_forms.fields import PartialDateField
from mvp_forms.widgets import (
    CardSelectMultiple,
    CharactersLeftTextarea,
    ImageInput,
    PartialDateInput,
)

from fairdm.contrib.contributors.forms.account import (
    SignupForm as ContributorSignupForm,
)
from fairdm.contrib.contributors.models import Person

from .adapters import credited_profile
from .services import IDENTIFIER_FIELDS, ROR_TYPES

MAX_LINKS = 3


class OtherNameForm(forms.Form):
    """One name the person has published under, in parts, as a citation needs it."""

    given = forms.CharField(label="Given names", max_length=150, required=False)
    family = forms.CharField(label="Family name", max_length=150, required=False)

    def as_text(self):
        d = getattr(self, "cleaned_data", {}) or {}
        if d.get("DELETE"):
            return ""
        return " ".join(p for p in (d.get("given", "").strip(), d.get("family", "").strip()) if p)


OtherNameFormSet = forms.formset_factory(OtherNameForm, extra=0, can_delete=True, max_num=10)


def other_names_initial(names):
    """Stored names are strings. The last word is taken as the family name."""
    out = []
    for n in names or []:
        given, _, family = n.strip().rpartition(" ")
        out.append({"given": given, "family": family} if given else {"given": "", "family": family})
    return out


class HttpsInput(forms.URLInput):
    """A web address input with https:// written in front of it.

    FAKED: belongs in django-mvp-forms as a prefixed input; drawn here for the prototype.
    """

    template_name = "onboarding/widgets/https_input.html"

    def get_context(self, name, value, attrs):
        ctx = super().get_context(name, value, attrs)
        ctx["widget"]["extra_class"] = ctx["widget"]["attrs"].pop("class", "")
        return ctx

    def format_value(self, value):
        value = super().format_value(value) or ""
        return value.removeprefix("https://")


class HttpsField(forms.CharField):
    default_error_messages = {"invalid": "Enter a web address, such as mypersonalwebsite.com."}

    def to_python(self, value):
        value = (super().to_python(value) or "").strip()
        if not value:
            return ""
        if value.startswith("http://"):
            raise forms.ValidationError("Use the https:// address. Links on profiles must be secure.")
        value = "https://" + value.removeprefix("https://")
        forms.URLField().clean(value)
        return value


class LinkForm(forms.Form):
    url = HttpsField(label="Link", required=False, max_length=500, widget=HttpsInput())


LinkFormSet = forms.formset_factory(LinkForm, extra=0, can_delete=True, max_num=MAX_LINKS, validate_max=True)


class AboutForm(forms.ModelForm):
    profile = forms.CharField(
        label="A few lines about you", required=False, max_length=1500,
        widget=CharactersLeftTextarea(attrs={
            "rows": 5, "placeholder": "What you work on, and the methods or regions you know best",
        }, show_from=300),
    )

    class Meta:
        model = Person
        fields = ["image", "profile"]
        labels = {"image": "Profile image"}
        help_texts = {"image": "Shown on your profile and beside your name across the portal."}
        widgets = {"image": ImageInput(aspect_ratio=1, show_input=False, height=9, mask="circle")}


class ProfilesForm(forms.Form):
    """The profiles that may be the person's, one selectable card each, and one comment for the
    ones that match only by name."""

    profiles = forms.MultipleChoiceField(label="Profiles that are you", required=False)
    note = forms.CharField(
        label="How can a community manager tell these are you?", required=False, max_length=1000,
        help_text="We can't let anyone claim a profile, so show a community manager that these are "
                  "truly yours. It stops fraud and abuse.",
        widget=CharactersLeftTextarea(attrs={
            "rows": 3, "placeholder": "For example: I worked on these cruises as a PhD student at Kiel",
        }, show_from=200),
    )

    def __init__(self, *args, candidates=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.candidates = {str(c["profile"].pk): c for c in candidates}
        field = self.fields["profiles"]
        # Each card is the contributor row the portal uses everywhere, with how it matched beneath.
        field.choices = [(pk, "") for pk in self.candidates]
        field.widget = CardSelectMultiple(
            attrs={"class": "checkbox-primary"}, columns=1, mark="start",
            descriptions={pk: mark_safe(render_to_string("onboarding/partials/candidate_card.html", {"c": c}))
                          for pk, c in self.candidates.items()},
        )
        field.widget.choices = field.choices
        self.needs_review = any(not c["strong"] for c in self.candidates.values())

    def chosen(self):
        return [self.candidates[pk] for pk in self.cleaned_data["profiles"]]


class IdentifierForm(forms.Form):
    """One identifier besides ORCID: its type from the vocabulary and its value."""

    type = forms.ChoiceField(label="Type", required=False)
    value = forms.CharField(label="Identifier", required=False, max_length=100)

    def __init__(self, *args, person=None, **kwargs):
        from . import services as s

        super().__init__(*args, **kwargs)
        self.person = person
        self.kinds = {t: (label, pattern, ph) for t, label, pattern, ph, _h in s.IDENTIFIER_FIELDS}
        self.fields["type"].choices = [("", "Choose a type")] + [(t, v[0]) for t, v in self.kinds.items()]
        self.fields["value"].widget.attrs.update({"spellcheck": "false", "autocomplete": "off"})

    def clean(self):
        from fairdm.contrib.contributors.models import ContributorIdentifier

        from . import services as s

        d = super().clean()
        kind, raw = d.get("type"), (d.get("value") or "").strip()
        if d.get("DELETE") or not (kind or raw):
            return d
        if not kind:
            self.add_error("type", "Choose what kind of identifier this is.")
            return d
        if not raw:
            self.add_error("value", "Enter the identifier, or remove this row.")
            return d
        label, pattern, example = self.kinds[kind]
        value = s.clean_identifier(pattern, raw)
        if not value:
            self.add_error("value", f"That isn't in the {label} format, such as {example}.")
            return d
        taken = ContributorIdentifier.objects.filter(type_id=kind, value=value)
        if self.person is not None:
            taken = taken.exclude(related=self.person)
        if taken.exists():
            self.add_error("value", f"Another profile in the portal already holds that {label}.")
        d["value"] = value
        return d


class BaseIdentifierFormSet(forms.BaseFormSet):
    def __init__(self, *args, person=None, **kwargs):
        self.person = person
        super().__init__(*args, **kwargs)

    def get_form_kwargs(self, index):
        return {**super().get_form_kwargs(index), "person": self.person}

    @property
    def empty_form(self):
        form = self.form(auto_id=self.auto_id, prefix=self.add_prefix("__prefix__"),
                         empty_permitted=True, use_required_attribute=False, person=self.person,
                         renderer=self.renderer)
        self.add_fields(form, None)
        return form

    def clean(self):
        seen = set()
        for f in self.forms:
            d = getattr(f, "cleaned_data", {}) or {}
            if d.get("DELETE") or not d.get("type") or not d.get("value"):
                continue
            if (d["type"], d["value"]) in seen:
                f.add_error("value", "You've added this one already.")
            seen.add((d["type"], d["value"]))

    def values(self):
        return [(f.cleaned_data["type"], f.cleaned_data["value"]) for f in self.forms
                if f.cleaned_data.get("type") and f.cleaned_data.get("value") and not f.cleaned_data.get("DELETE")]


# One row per type at most: each type is held once.
IdentifierFormSet = forms.formset_factory(IdentifierForm, formset=BaseIdentifierFormSet, extra=0,
                                          can_delete=True, max_num=len(IDENTIFIER_FIELDS),
                                          validate_max=True)


def identifier_formset(person, data=None):
    """The person's identifiers besides ORCID, as a formset. One empty row when there are none."""
    from . import services as s

    kinds = [t for t, *_ in s.IDENTIFIER_FIELDS]
    if data is not None:
        return IdentifierFormSet(data, prefix="ids", person=person)
    held = [{"type": i.type_id, "value": i.value} for i in person.identifiers.filter(type_id__in=kinds)]
    return IdentifierFormSet(prefix="ids", person=person, initial=held or [{}])


def save_identifiers(person, formset):
    """Replace the person's identifiers of the offered types with the formset's rows."""
    from fairdm.contrib.contributors.models import ContributorIdentifier

    from . import services as s

    kinds = [t for t, *_ in s.IDENTIFIER_FIELDS]
    person.identifiers.filter(type_id__in=kinds).delete()
    for kind, value in formset.values():
        ContributorIdentifier.objects.create(related=person, type_id=kind, value=value)


class AffiliationDetailsForm(forms.Form):
    """The little the portal asks about a place the person works: a department, when they started
    and stopped, and whether it is their main one. A new organisation also asks its kind and city.

    The dates are partial, as ORCID's are: a year, a year and month, or a full date.
    """

    type = forms.ChoiceField(label="Kind", choices=list(ROR_TYPES.items()), initial="other")
    city = forms.CharField(label="City", max_length=255, required=False)
    department = forms.CharField(
        label="Department or group", max_length=255, required=False,
        widget=forms.TextInput(attrs={"placeholder": "Section 4.3, Geochemistry"}),
    )
    start = PartialDateField(
        label="Since", required=False, widget=PartialDateInput,
        help_text="A year is enough. Add the month and day if you know them.",
    )
    end = PartialDateField(
        label="Until", required=False, widget=PartialDateInput,
        help_text="Leave empty if you still work there.",
    )
    main = forms.BooleanField(label="Make it my main organisation", required=False)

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
        d = super().clean()
        start, end = d.get("start"), d.get("end")
        if start and end and PartialDateField.span(end)[1] < PartialDateField.span(start)[0]:
            self.add_error("end", "This is before the date you started.")
        return d


class SignupForm(ContributorSignupForm):
    def validate_unique_email(self, value):
        # A profile credited before its person joined holds the email but has never signed in.
        # allauth would count it as an account and refuse the sign-up. The adapter's ``new_user``
        # signs up as that profile instead.
        if credited_profile(value) is not None:
            self.account_already_exists = False
            return value
        return super().validate_unique_email(value)
