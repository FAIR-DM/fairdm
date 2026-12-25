"""Filter sets for the contributor listings."""

from dataclasses import replace

import django_filters as df
from django import forms
from django.utils.translation import gettext_lazy as _
from django_countries import countries
from mvp.filters import SearchFilter
from mvp_forms.countries import CountrySelect

from fairdm.contrib.autocomplete.fields import OrganizationMultipleChoiceField
from fairdm.contrib.autocomplete.filters import RecordMultipleFilter
from fairdm.core.searching import SearchFields

from .models import Contributor, Organization, Person


class OrganizationByUuidField(OrganizationMultipleChoiceField):
    """Choose organizations by searching, carried in the address by their ``uuid``.

    A filter's choice is part of a public address, which names an organization the
    way its page does, never by its sequential database id. The control itself is
    the search, so the open list carries no second search box.
    """

    search_in_list = False

    def __init__(self, *args, **kwargs):
        kwargs["to_field_name"] = "uuid"
        super().__init__(*args, **kwargs)

    def build_config(self):
        """Return the shared configuration, with the ``uuid`` as each option's value.

        Returns:
            The django-tomselect configuration of the field's widget.
        """
        return replace(super().build_config(), value_field="uuid")


def country_filter(**kwargs):
    """Return a filter on a country, drawn as a searchable list with flags.

    Args:
        **kwargs: Passed to the filter, such as ``field_name``.

    Returns:
        A ``ChoiceFilter`` over django-countries' list, drawn with ``CountrySelect``.
    """
    return df.ChoiceFilter(
        label=_("Country"),
        choices=countries,
        empty_label="",
        widget=CountrySelect(placeholder=_("Search countries"), open_list=True),
        **kwargs,
    )


class PersonFilter(df.FilterSet):
    """Filter people by name, and by the city, country and organisation they belong to.

    A public list, so nothing here narrows by account state: who is staff or
    deactivated is for the administration interface.
    """

    q = SearchFilter(fields=SearchFields.person, label=_("Contributor Name"))
    city = df.CharFilter(
        label=_("City"),
        field_name="affiliations__organization__city",
        lookup_expr="icontains",
        distinct=True,
    )
    country = country_filter(
        field_name="affiliations__organization__country", distinct=True
    )
    affiliation = RecordMultipleFilter(
        OrganizationByUuidField,
        label=_("Affiliation"),
        field_name="affiliations__organization__uuid",
        distinct=True,
    )

    class Meta:
        model = Person
        fields = ["city", "country", "affiliation"]


class OrganizationFilter(df.FilterSet):
    """Filter organisations by name, city and country."""

    q = SearchFilter(fields=SearchFields.organization, label=_("Name"))
    city = df.CharFilter(lookup_expr="icontains", label=_("City"))
    country = country_filter()

    class Meta:
        model = Organization
        fields = ["city", "country"]


class ContributorFilter(df.FilterSet):
    """Filter contributors by name and by type."""

    name = df.CharFilter(
        lookup_expr="icontains",
        widget=forms.TextInput(attrs={"placeholder": "Find a contributor..."}),
    )

    type = df.ChoiceFilter(
        choices=[
            ("active", "Active"),
            ("persons", "Persons"),
            ("organizations", "Organizations"),
        ],
        label=_("Type"),
        method="filter_type",
        widget=forms.Select,
        empty_label=_("Type"),
    )

    class Meta:
        model = Contributor
        fields = ["name", "type"]

    def filter_type(self, queryset, name, value):
        """Narrow to active contributors, people or organisations.

        Args:
            queryset: The contributors to filter.
            name: The filter's field name.
            value: ``active``, ``persons`` or ``organizations``.

        Returns:
            The narrowed queryset, or the original for any other value.
        """
        if value == "active":
            return queryset.active()
        elif value == "persons":
            return queryset.persons()
        elif value == "organizations":
            return queryset.organizations()
        return queryset
