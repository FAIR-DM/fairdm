"""Filter sets for the contributor listings."""

import django_filters as df
from django import forms
from django.utils.translation import gettext_lazy as _
from django_countries import countries
from mvp.filters import SearchFilter

from .models import Contributor, Person


class PersonFilter(df.FilterSet):
    """Filter people by name, and by the city, country and name of an organisation they belong to.

    A public list, so nothing here narrows by account state: who is staff or deactivated
    is for the administration interface.
    """

    q = SearchFilter(fields=["name"], label=_("Contributor Name"))
    city = df.CharFilter(
        label=_("City"),
        field_name="affiliations__organization__city",
        lookup_expr="icontains",
        distinct=True,
    )
    country = df.ChoiceFilter(
        label=_("Country"),
        field_name="affiliations__organization__country",
        choices=countries,
        distinct=True,
    )
    affiliation = df.CharFilter(
        label=_("Affiliation"),
        field_name="affiliations__organization__name",
        lookup_expr="icontains",
    )

    class Meta:
        model = Person
        fields = ["city", "country"]


class OrganizationFilter(df.FilterSet):
    """Filter organisations by name, city and country."""

    q = SearchFilter(fields=["name"], label=_("Name"))

    city = df.CharFilter(
        lookup_expr="icontains",
        label=_("City"),
    )
    country = df.CharFilter(
        lookup_expr="icontains",
        label=_("Country"),
    )

    class Meta:
        model = Contributor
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
