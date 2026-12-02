"""The forms of the pages that manage an organization."""

from crispy_forms.bootstrap import PrependedText
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Div, Field, Layout
from django import forms
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.translation import gettext_lazy as _

from fairdm.contrib.contributors.choices import OrganizationType
from fairdm.contrib.contributors.models import Organization
from fairdm.contrib.contributors.services.affiliating import Affiliating
from fairdm.contrib.contributors.services.registries import (
    RegistryUnavailable,
    Ror,
    count_search,
)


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


class NewOrganizationForm(forms.Form):
    """What a person gives to add an organization the portal and the registry lack.

    The parent is a hidden value the parent picker fills: ``org:<uuid>`` for an
    organization the portal holds, ``ror:<id>`` for one the registry lists. Checking it
    adds nothing; ``save`` adds a registry parent together with the organization.

    Args:
        *args: Passed to `Form`.
        person: The signed-in person, who becomes the owner and whose registry
            searches are counted.
        **kwargs: Passed to `Form`.

    Attributes:
        helper: The crispy helper, which draws no ``form`` tag.
    """

    name = forms.CharField(
        label=_("Name"),
        max_length=255,
        help_text=_("As it should be shown in the portal and in publications."),
    )
    parent = forms.CharField(
        label=_("Part of"),
        required=False,
        widget=forms.HiddenInput,
        help_text=_(
            "Its parent's email domains show who works there, so members can be "
            "confirmed by their email."
        ),
    )
    type = forms.ChoiceField(
        label=_("Kind"),
        choices=OrganizationType.choices,
        initial=OrganizationType.OTHER,
        help_text=_("The kind of organization it is."),
    )
    city = forms.CharField(
        label=_("City"),
        max_length=255,
        required=False,
        help_text=_("Where it is based."),
    )
    website = forms.URLField(
        label=_("Website"),
        required=False,
        assume_scheme="https",
        help_text=_("Its web address."),
        widget=forms.TextInput(attrs={"placeholder": "example.org"}),
    )
    profile = forms.CharField(
        label=_("About it"),
        required=False,
        help_text=_("What it does, in a few sentences."),
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def __init__(self, *args, person, **kwargs):
        super().__init__(*args, **kwargs)
        self.person = person
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Field("name"),
            Field("parent", template="onboarding/organizations/parent_field.html"),
            Div(Field("type"), Field("city"), css_class="ob-grid-2"),
            PrependedText("website", "https://"),
            Field("profile"),
        )

    def clean_name(self):
        """Refuse a name the portal already holds.

        Returns:
            The name.

        Raises:
            ValidationError: An organization of that name exists.
        """
        name = self.cleaned_data["name"].strip()
        if Organization.objects.filter(name__iexact=name).exists():
            raise ValidationError(
                _("The portal already holds an organization called %(name)s."),
                code="held",
                params={"name": name},
            )
        return name

    def parent_of(self, value):
        """Read a parent value, asking the registry for one it lists.

        Args:
            value: ``org:<uuid>`` or ``ror:<id>``; an empty value is no parent.

        Returns:
            None for no parent, the organization for a portal parent, or the
            registry's record for a registry parent, which is not added.

        Raises:
            ValidationError: The value is malformed, names no organization, or the
                registry does not hold the record or cannot be asked.
        """
        if not value:
            return None
        kind, held = value.partition(":")[0::2]
        invalid = ValidationError(_("Choose the parent again."), code="invalid")
        if kind == "org":
            found = Organization.objects.filter(uuid=held).first()
            if found is None:
                raise invalid
            return found
        identifier = Ror().identifier_in(held) if kind == "ror" else None
        if identifier is None:
            raise invalid
        try:
            count_search(self.person)
            record = Ror().fetch(identifier)
        except RegistryUnavailable:
            raise ValidationError(
                _("The registry did not answer. Try again in a moment."),
                code="unavailable",
            ) from None
        if record is None:
            raise invalid
        return record

    def clean_parent(self):
        """Check the chosen parent.

        Returns:
            None, the portal's organization, or the registry's record.
        """
        return self.parent_of(self.cleaned_data["parent"])

    def chosen_parent(self, value=None):
        """Describe the parent a value chooses, for showing it.

        Args:
            value: ``org:<uuid>`` or ``ror:<id>``; the form's own parent value when
                omitted.

        Returns:
            ``{"value", "name"}`` of the parent, or None when no parent is chosen or
            the value does not name one the portal or the registry holds.
        """
        value = self.data.get("parent", "") if value is None else value
        try:
            parent = self.parent_of(value)
        except ValidationError:
            return None
        if parent is None:
            return None
        name = parent["name"] if isinstance(parent, dict) else parent.name
        return {"value": value, "name": name}

    def save(self):
        """Add the organization, and its registry parent, with the person as owner.

        Returns:
            The new organization.

        Raises:
            AffiliationRefused: The service refuses; nothing is added.
        """
        data = self.cleaned_data
        with transaction.atomic():
            parent = data["parent"]
            if isinstance(parent, dict):
                parent = Ror().profile(parent)
            return Affiliating(self.person).create_organization(
                data["name"],
                data["type"],
                data["city"],
                parent=parent,
                website=data["website"],
                profile=data["profile"],
            )
