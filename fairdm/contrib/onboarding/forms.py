"""allauth's sign-up form, told that a profile credited under an email is not an account, and the
forms of the onboarding steps."""

from django import forms
from mvp_forms.widgets import CharactersLeftTextarea, ImageInput

from fairdm.contrib.contributors.forms.account import SignupForm as ContributorSignupForm
from fairdm.contrib.contributors.models import Person

from .adapters import credited_profile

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
    default_error_messages = {"invalid": "Enter a web address, such as orcid.org/0000-0002-1825-0097."}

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


class SignupForm(ContributorSignupForm):
    def validate_unique_email(self, value):
        # A profile credited before its person joined holds the email but has never signed in.
        # allauth would count it as an account and refuse the sign-up. The adapter's ``new_user``
        # signs up as that profile instead.
        if credited_profile(value) is not None:
            self.account_already_exists = False
            return value
        return super().validate_unique_email(value)
