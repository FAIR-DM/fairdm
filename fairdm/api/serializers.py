"""Serializer base classes for projects, datasets, samples, measurements and contributors."""

import copy
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast
from urllib.parse import urlencode

from controlled_vocabularies.models import Record
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import ImproperlyConfigured
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import F, Model, Prefetch, Q
from django.db.models.manager import BaseManager
from django.urls import NoReverseMatch
from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import extend_schema_field
from pint import Quantity
from quantityfield.fields import QuantityFieldMixin
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied
from rest_framework.fields import get_error_detail
from rest_framework.reverse import reverse
from rest_framework.utils.field_mapping import ClassLookupDict

from fairdm.api.filters import FairDMVisibilityFilter, get_public_filter
from fairdm.contrib.contributors.access import RecordAccess
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.contrib.contributors.models import (
    Affiliation,
    Contribution,
    Contributor,
    Organization,
    Person,
)
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.core.models import Dataset, Measurement, Project, Sample
from fairdm.core.vocabularies import ROR, notation

if TYPE_CHECKING:
    from rest_framework.request import Request
    from rest_framework.views import APIView


class CreatorCreditMixin:
    """Credit the person who creates a record through the API, and hold back what needs manage.

    Visibility and the record a record sits under decide who can get in, so changing either needs
    the manage level on the record, as on the update forms.

    Attributes:
        manager_only_fields: The names of the fields only someone who can manage the record may
            change.
    """

    manager_only_fields = ("visibility", "owner", "project", "dataset", "sample")

    def get_fields(self):
        """Offer as a parent only the records the requesting user holds the edit level on.

        The same choices the forms give for a project, dataset or sample field, so a record can
        only be created or moved into a parent the user may edit. A record being updated also
        keeps its current parent as a choice, so a request that repeats it is not refused.

        Returns:
            The serializer's fields.
        """
        from fairdm.core.models import Dataset, Project, Sample

        fields = super().get_fields()
        request = self.context.get("request")
        user = getattr(request, "user", None)
        stored = self.instance if isinstance(self.instance, Model) else None
        for name, manager in (
            ("project", Project.objects),
            ("dataset", Dataset.all_objects),
            ("sample", Sample.objects),
        ):
            field = fields.get(name)
            if not isinstance(field, serializers.RelatedField) or field.read_only:
                continue
            choices = manager.accessible_to(user, ContributionLevel.EDIT)
            current = getattr(stored, f"{name}_id", None)
            if current is not None:
                choices = manager.filter(Q(pk__in=choices.values("pk")) | Q(pk=current))
            field.queryset = choices
        return fields

    @staticmethod
    def differs(instance, name, value) -> bool:
        """Say whether a value sent for a field is not what the record already holds.

        A parent is compared by primary key: the field offers a sample as its base class and
        the record holds it as its own type, which Django does not call equal.

        Args:
            instance: The record being updated.
            name: The name of the field.
            value: The validated value sent for it.

        Returns:
            True when the value would change the record.
        """
        if isinstance(value, Model):
            return bool(value.pk != getattr(instance, f"{name}_id", None))
        return bool(value != getattr(instance, name, None))

    def create(self, validated_data):
        """Create the record, then list the requesting user on it at the manage level.

        Args:
            validated_data: The validated fields of the new record.

        Returns:
            The new record.
        """
        record = super().create(validated_data)
        Crediting(record).make_creator(self.context["request"].user)
        return record

    def update(self, instance, validated_data):
        """Update the record, refusing what only a manager may change, or a move that strands it.

        Args:
            instance: The record to update.
            validated_data: The validated fields to set.

        Returns:
            The updated record.

        Raises:
            PermissionDenied: When a manager-only field would change and the requesting user
                cannot manage the record.
            serializers.ValidationError: When the new project or dataset would leave nobody who
                can sign in able to manage the record.
        """
        changed = [
            name
            for name in self.manager_only_fields
            if name in validated_data
            and self.differs(instance, name, validated_data[name])
        ]
        if changed and not RecordAccess(instance).can_manage(
            self.context["request"].user
        ):
            raise PermissionDenied(
                _("Changing %(fields)s needs the manage level on this record.")
                % {"fields": ", ".join(changed)},
                code="manage_level_required",
            )
        for name in ("project", "dataset"):
            if name in changed:
                moved = copy.copy(instance)
                setattr(moved, name, validated_data[name])
                try:
                    RecordAccess(moved).refuse_move_without_manager(name)
                except DjangoValidationError as error:
                    raise serializers.ValidationError(
                        get_error_detail(error)
                    ) from error
        return super().update(instance, validated_data)


@extend_schema_field(
    {
        "type": "object",
        "nullable": True,
        "properties": {
            "uuid": {"type": "string"},
            "url": {"type": "string", "format": "uri", "nullable": True},
        },
    }
)
class RecordReferenceField(serializers.SlugRelatedField):
    """Refer to a record by its short identifier and its address in the API.

    A record is returned as ``{"uuid": ..., "url": ...}``, or as ``None`` when the requesting
    user may not see it, by the rule :class:`~fairdm.api.filters.FairDMVisibilityFilter` applies
    to a list. A bare identifier or the returned object is accepted. A database number is
    refused, like any identifier that names no record.

    A page of records is checked in one query: :class:`RecordListSerializer` calls
    :meth:`prime` with the page before it is serialized.
    """

    def __init__(self, **kwargs):
        """Look records up by ``uuid`` unless told otherwise.

        Args:
            **kwargs: Passed to ``SlugRelatedField``. A ``queryset`` makes the field writable.
        """
        kwargs.setdefault("slug_field", "uuid")
        super().__init__(**kwargs)
        self.checked = frozenset()
        self.visible = frozenset()

    @staticmethod
    def route_name(record) -> str:
        """Return the name of the route that serves one record.

        Args:
            record: A project, dataset, sample, measurement or contributor.

        Returns:
            The route name in the ``api`` namespace.
        """
        from fairdm.api.viewsets import model_to_slug

        real_class = getattr(record, "get_real_instance_class", None)
        model = (real_class() if real_class else None) or type(record)
        if issubclass(model, Organization):
            return "api:organization-detail"
        if issubclass(model, Contributor):
            return "api:person-detail"
        if issubclass(model, Sample):
            return f"api:samples-{model_to_slug(model)}-detail"
        if issubclass(model, Measurement):
            return f"api:measurements-{model_to_slug(model)}-detail"
        return f"api:{model._meta.model_name}-detail"

    @staticmethod
    def hidden_contributor_pks(context) -> set:
        """Say which contributors the people list leaves out, asking once per request.

        Args:
            context: The serializer context of the request, which keeps the answer.

        Returns:
            The primary keys of superusers and of the anonymous account.
        """
        if "hidden_contributors" not in context:
            hidden = FairDMVisibilityFilter.hidden_contributors()
            context["hidden_contributors"] = set(hidden.values_list("pk", flat=True))
        pks: set = context["hidden_contributors"]
        return pks

    def visible_pks(self, model, pks) -> set:
        """Say which of the records the requesting user may see.

        Args:
            model: The model, or a subclass of it, the records belong to.
            pks: The primary keys to check.

        Returns:
            The primary keys the user may see.
        """
        core = getattr(model, "type_of", None) or model
        if issubclass(core, Contributor):
            context = cast("dict[str, Any]", self.context)
            return set(pks) - self.hidden_contributor_pks(context)
        if not get_public_filter(core):
            return set(pks)
        manager = getattr(core, "all_objects", core._default_manager)
        queryset = manager.filter(pk__in=pks)
        if hasattr(queryset, "non_polymorphic"):
            queryset = queryset.non_polymorphic()
        request = self.context.get("request") or SimpleNamespace(user=AnonymousUser())
        visible = FairDMVisibilityFilter().filter_queryset(
            cast("Request", request), queryset, cast("APIView", None)
        )
        return set(visible.values_list("pk", flat=True))

    def prime(self, records, many: str | None = None) -> None:
        """Check the records this field refers to in a page of records, in one query.

        Args:
            records: The page of records about to be serialized.
            many: The name of the many-to-many relation this field is the child of, if it is.
        """
        if many:
            name = many
            pks = {
                related.pk
                for record in records
                for related in getattr(record, name).all()
            }
        elif len(self.source_attrs) == 1 and records:
            name = self.source_attrs[0]
            pks = {getattr(record, f"{name}_id", None) for record in records} - {None}
        else:
            return
        if not pks:
            return
        self.checked = frozenset(pks)
        self.visible = frozenset(
            self.visible_pks(records[0]._meta.get_field(name).related_model, pks)
        )

    def is_visible(self, record) -> bool:
        """Say whether the requesting user may see a record.

        Args:
            record: The record referred to.

        Returns:
            True when the user may see it.
        """
        if record.pk in self.checked:
            return record.pk in self.visible
        return record.pk in self.visible_pks(type(record), [record.pk])

    def to_internal_value(self, data):
        """Accept an identifier, or an object carrying one as ``uuid``."""
        if isinstance(data, dict):
            data = data.get("uuid")
        if not isinstance(data, str):
            self.fail("invalid")
        return super().to_internal_value(data)

    def to_representation(self, record):
        """Return the record's identifier and address, or ``None`` when it is hidden."""
        if not self.is_visible(record):
            return None
        try:
            url = reverse(
                self.route_name(record),
                kwargs={"uuid": record.uuid},
                request=self.context.get("request"),
            )
        except NoReverseMatch:
            url = None
        return {"uuid": record.uuid, "url": url}

    def get_choices(self, cutoff=None):
        """Key the choices by identifier, as the browsable pages need a hashable key."""
        queryset = self.get_queryset()
        if queryset is None:
            return {}
        if cutoff is not None:
            queryset = queryset[:cutoff]
        return {record.uuid: self.display_value(record) for record in queryset}


@extend_schema_field({"type": "string", "format": "uri"})
class RecordURLField(serializers.HyperlinkedIdentityField):
    """The address of a record in the API, whatever type the record is."""

    def __init__(self, **kwargs):
        """Look the record up by ``uuid``; the route comes from the record itself.

        Args:
            **kwargs: Passed to ``HyperlinkedIdentityField``.
        """
        kwargs.setdefault("lookup_field", "uuid")
        super().__init__(view_name="", **kwargs)

    def get_url(self, obj, view_name, request, format):  # noqa: A002
        """Build the address from the route that serves this record's type."""
        return reverse(
            RecordReferenceField.route_name(obj),
            kwargs={"uuid": obj.uuid},
            request=request,
            format=format,
        )


@extend_schema_field({"type": "string", "format": "uri"})
class PortalPageField(serializers.ReadOnlyField):
    """The address of a record's own page on the portal's website.

    The address is absolute when the serializer has a request, and the path alone when it has
    none.
    """

    def __init__(self, **kwargs):
        """Read the whole record, as the address comes from its method.

        Args:
            **kwargs: Passed to ``ReadOnlyField``.
        """
        kwargs["source"] = "*"
        super().__init__(**kwargs)

    def to_representation(self, value) -> str:
        """Return the address of the record's page.

        Args:
            value: The record or contributor.

        Returns:
            The absolute address, or the path when there is no request.
        """
        path: str = value.get_absolute_url()
        request = self.context.get("request")
        address: str = request.build_absolute_uri(path) if request else path
        return address


@extend_schema_field(
    {
        "type": "object",
        "nullable": True,
        "description": (
            "A GeoJSON Point in WGS 84: longitude, then latitude, then the elevation in "
            "metres above mean sea level where one is recorded."
        ),
        "properties": {
            "type": {"type": "string", "enum": ["Point"]},
            "coordinates": {
                "type": "array",
                "items": {"type": "number"},
                "minItems": 2,
                "maxItems": 3,
            },
        },
        "required": ["type", "coordinates"],
    }
)
class GeoJSONPointField(serializers.Field):
    """A record's location as a GeoJSON Point, longitude first, in WGS 84.

    The record's elevation is the third coordinate where it holds one. A record with no
    location gives ``None``. The uncertainty is not part of GeoJSON and is a field of its own.
    """

    def __init__(self, **kwargs):
        """Read the whole record, as the elevation sits beside the point, and never write.

        Args:
            **kwargs: Passed to ``Field``.
        """
        kwargs["source"] = "*"
        kwargs["read_only"] = True
        super().__init__(**kwargs)

    def to_representation(self, value) -> dict | None:
        """Give the record's point as a GeoJSON geometry.

        Args:
            value: The sample, measurement or organization.

        Returns:
            The geometry, or None when the record has no location.
        """
        point = value.location
        if point is None:
            return None
        coordinates = [point.x, point.y]
        elevation = getattr(value, "location_elevation", None)
        if elevation is not None:
            coordinates.append(elevation)
        return {"type": "Point", "coordinates": coordinates}


class QuantityValueField(serializers.Field):
    """A quantity field's value with its unit: ``{"value": 35.14, "unit": "m"}``.

    A quantity is given in the field's base unit, spelled as the field declares it, so
    a reader needs nothing else to interpret it. A quantity sent is accepted in any unit
    the field allows and stored in the base unit. The value is always a JSON number.
    """

    default_error_messages = {
        "invalid": _('Send an object with a "value" and a "unit".'),
        "unit": _("The unit must be one of: {units}."),
    }

    #: The keyword arguments DRF builds for a number field, which go to the value.
    number_kwargs = (
        "max_digits",
        "decimal_places",
        "max_value",
        "min_value",
        "validators",
    )

    def __init__(self, *, model_field, **kwargs):
        """Take the units from the model field, the rules from its number type.

        Args:
            model_field: The quantity field this serializes.
            **kwargs: Passed to ``Field``, less the ones that describe the value.
        """
        self.base_units = model_field.base_units
        self.unit_choices = list(model_field.unit_choices)
        self.ureg = model_field.ureg
        number_class = ClassLookupDict(
            serializers.ModelSerializer.serializer_field_mapping
        )[model_field]
        self.number = number_class(
            **{key: kwargs.pop(key) for key in self.number_kwargs if key in kwargs}
        )
        super().__init__(**kwargs)

    def to_representation(self, value) -> dict:
        """Give the quantity's value in the base unit, and the unit.

        Args:
            value: A pint quantity, or a number already in the base unit.

        Returns:
            The value and the unit.
        """
        magnitude = value
        if isinstance(value, Quantity):
            base = self.ureg.Quantity(1, self.base_units).units
            magnitude = value.magnitude if value.units == base else value.m_as(base)
        if isinstance(magnitude, Decimal):
            magnitude = float(magnitude)
        else:
            magnitude = self.number.to_representation(magnitude)
        return {"value": magnitude, "unit": self.base_units}

    def to_internal_value(self, data) -> Quantity:
        """Read a value in one of the allowed units as a quantity in the base unit.

        Args:
            data: The object sent, with ``value`` and ``unit``.

        Returns:
            The quantity in the base unit.
        """
        if not isinstance(data, dict) or not {"value", "unit"} <= data.keys():
            self.fail("invalid")
        unit = data["unit"]
        if unit not in self.unit_choices:
            self.fail("unit", units=", ".join(self.unit_choices))
        # The value's rules and the model's validators apply in the base unit.
        value = self.number.to_internal_value(data["value"])
        if unit != self.base_units:
            exact = isinstance(value, Decimal)
            value = (
                self.ureg.Quantity(float(value) if exact else value, unit)
                .to(self.base_units)
                .magnitude
            )
            if exact:
                value = self.number.quantize(Decimal(str(value)))
        value = self.number.run_validation(value)
        quantity: Quantity = self.ureg.Quantity(value, self.base_units)
        return quantity


class RecordListSerializer(serializers.ListSerializer):
    """List serializer that checks every reference on a page of records at once."""

    def to_representation(self, data):
        """Prime each reference field with the whole page, then serialize each record."""
        records = list(data.all() if isinstance(data, BaseManager) else data)
        for name, field in self.child.fields.items():
            if isinstance(field, RecordReferenceField):
                field.prime(records)
            elif isinstance(field, serializers.ManyRelatedField) and isinstance(
                field.child_relation, RecordReferenceField
            ):
                field.child_relation.prime(records, many=name)
        return [self.child.to_representation(record) for record in records]


class DescriptionSerializer(serializers.Serializer):
    """A typed description of a record, its type given by the concept's address."""

    type = serializers.CharField(source="type_id", read_only=True)
    value = serializers.CharField(read_only=True)


class DateSerializer(serializers.Serializer):
    """A typed key date of a record, as a year, a month or a day, its type given by address."""

    type = serializers.CharField(source="type_id", read_only=True)
    value = serializers.CharField(read_only=True)


class IdentifierSerializer(serializers.Serializer):
    """A typed external identifier of a record, its type given by the concept's address."""

    type = serializers.CharField(source="type_id", read_only=True)
    value = serializers.CharField(read_only=True)


class ConceptSerializer(serializers.Serializer):
    """A concept: its address, its notation and its name in the reading language."""

    uri = serializers.CharField(read_only=True)
    name = serializers.SerializerMethodField()
    label = serializers.CharField(source="display_label", read_only=True)  # type: ignore[assignment]

    def get_name(self, concept) -> str:
        """Give the concept's notation, or an empty string when it has none."""
        return notation(concept)


class KeywordSerializer(ConceptSerializer):
    """A controlled keyword of a record and the address of the vocabulary it comes from."""

    vocabulary = serializers.CharField(source="scheme.uri", read_only=True)


class RoleSerializer(ConceptSerializer):
    """A role a contributor holds on a record."""


class NameIdentifierSerializer(serializers.Serializer):
    """An identifier of a credited contributor, as DataCite gives a name identifier."""

    name_identifier = serializers.SerializerMethodField()
    name_identifier_scheme = serializers.SerializerMethodField()
    scheme_uri = serializers.SerializerMethodField()

    def get_name_identifier(self, identifier) -> str:
        """Give the address the identifier resolves to, or its value where it has none."""
        return str(identifier.resolver_url or identifier.value)

    def get_name_identifier_scheme(self, identifier) -> str:
        """Give the identifier type's notation, the scheme name DataCite uses."""
        return notation(identifier.type)

    def get_scheme_uri(self, identifier) -> str | None:
        """Give the address of the scheme's resolver, or nothing for an unknown scheme."""
        root: str | None = identifier.get_root_url()
        return root


class OrganizationReferenceSerializer(serializers.Serializer):
    """An organization named by its short identifier, its address in the API and its name."""

    uuid = serializers.CharField(read_only=True)
    url = RecordURLField(read_only=True)
    name = serializers.CharField(read_only=True)


class CreditAffiliationSerializer(OrganizationReferenceSerializer):
    """The organization a contributor is credited from, as DataCite gives an affiliation.

    The identifier is the organization's ROR ID where it has one, and otherwise its first.
    """

    affiliation_identifier = serializers.SerializerMethodField()
    affiliation_identifier_scheme = serializers.SerializerMethodField()
    scheme_uri = serializers.SerializerMethodField()

    @staticmethod
    def identifier_of(organization):
        """Pick the identifier to give: its ROR ID, else the first it holds.

        Args:
            organization: The organization credited from.

        Returns:
            The identifier, or None when the organization holds none.
        """
        held = sorted(organization.identifiers.all(), key=lambda held: held.pk)
        return next((i for i in held if i.type_id == ROR), held[0] if held else None)

    def get_affiliation_identifier(self, organization) -> str | None:
        """Give the address the identifier resolves to, or its value where it has none."""
        identifier = self.identifier_of(organization)
        if identifier is None:
            return None
        return str(identifier.resolver_url or identifier.value)

    def get_affiliation_identifier_scheme(self, organization) -> str | None:
        """Give the kind of the identifier, as its type's notation."""
        identifier = self.identifier_of(organization)
        return notation(identifier.type) if identifier else None

    def get_scheme_uri(self, organization) -> str | None:
        """Give the address of the identifier's scheme, or nothing for an unknown scheme."""
        identifier = self.identifier_of(organization)
        root: str | None = identifier.get_root_url() if identifier else None
        return root


class ContributionListSerializer(serializers.ListSerializer):
    """The credits of a record: those that still name a contributor, each with its names.

    A person's given and family name come from an annotation on the credit queryset when the
    record was loaded for a read. A credit without them, as in the body that answers a create
    or an update, has them read for the whole list with one query.
    """

    def to_representation(self, data):
        """Leave out a credit whose contributor was deleted, then serialize the rest."""
        credits_ = list(data.all() if isinstance(data, BaseManager) else data)
        credits_ = [credit for credit in credits_ if credit.contributor_id is not None]
        unnamed = [credit for credit in credits_ if not hasattr(credit, "given_name")]
        if unnamed:
            people = Person.objects.in_bulk(
                {credit.contributor_id for credit in unnamed}
            )
            for credit in unnamed:
                person = people.get(credit.contributor_id)
                credit.given_name = person.first_name if person else None
                credit.family_name = person.last_name if person else None
        return [self.child.to_representation(credit) for credit in credits_]


class ContributionSerializer(serializers.Serializer):
    """A credit on a record, with what DataCite asks of a creator or contributor.

    The credit names the person or organization, their identifiers, the organization recorded
    on the credit and the roles held. The access level a credit carries is not shown, as the
    record's page does not show it. A credit held by an account the people list leaves out has
    no ``uuid`` and no ``url``.
    """

    uuid = serializers.SerializerMethodField()
    url = serializers.SerializerMethodField()
    name = serializers.SerializerMethodField()
    type = serializers.SerializerMethodField()
    given_name = serializers.SerializerMethodField()
    family_name = serializers.SerializerMethodField()
    name_identifiers = NameIdentifierSerializer(
        source="contributor.identifiers", many=True, read_only=True
    )
    affiliation = serializers.SerializerMethodField()
    roles = RoleSerializer(many=True, read_only=True)

    class Meta:
        list_serializer_class = ContributionListSerializer

    @staticmethod
    def is_organization(credit) -> bool:
        """Say whether the credited contributor is an organization, without a query."""
        real_class = credit.contributor.get_real_instance_class()
        return bool(real_class and issubclass(real_class, Organization))

    def is_hidden(self, credit) -> bool:
        """Say whether the people list leaves out the credited contributor."""
        context = cast("dict[str, Any]", self.context)
        return credit.contributor_id in RecordReferenceField.hidden_contributor_pks(
            context
        )

    def get_uuid(self, credit) -> str | None:
        """Give the contributor's short identifier, or nothing for a hidden account."""
        if self.is_hidden(credit):
            return None
        return str(credit.contributor.uuid)

    def get_url(self, credit) -> str | None:
        """Give the contributor's address in the API, or nothing for a hidden account."""
        if self.is_hidden(credit):
            return None
        return reverse(
            RecordReferenceField.route_name(credit.contributor),
            kwargs={"uuid": credit.contributor.uuid},
            request=self.context.get("request"),
        )

    def get_name(self, credit) -> str:
        """Give an organization's name, or a person's as "Family, Given"."""
        contributor = credit.contributor
        if self.is_organization(credit):
            return str(contributor.name)
        parts = [name for name in (credit.family_name, credit.given_name) if name]
        return ", ".join(parts) if parts else str(contributor.name)

    def get_type(self, credit) -> str:
        """Say whether the credit is for a person or an organization."""
        return "Organizational" if self.is_organization(credit) else "Personal"

    def get_given_name(self, credit) -> str | None:
        """Give a person's given name, and nothing for an organization or where unset."""
        if self.is_organization(credit):
            return None
        name: str | None = credit.given_name or None
        return name

    def get_family_name(self, credit) -> str | None:
        """Give a person's family name, and nothing for an organization or where unset."""
        if self.is_organization(credit):
            return None
        name: str | None = credit.family_name or None
        return name

    @extend_schema_field(CreditAffiliationSerializer(allow_null=True))
    def get_affiliation(self, credit) -> dict | None:
        """Give the organization recorded on the credit, or nothing when it records none."""
        if credit.affiliation_id is None:
            return None
        serializer = CreditAffiliationSerializer(
            credit.affiliation, context=self.context
        )
        affiliation: dict = serializer.data
        return affiliation


class LicenseSerializer(serializers.Serializer):
    """The licence a dataset is published under."""

    name = serializers.CharField(read_only=True)
    url = serializers.CharField(source="canonical_url", read_only=True)


class RecordSerializer(CreatorCreditMixin, serializers.ModelSerializer):
    """Serializer for a project, dataset, sample or measurement.

    Adds what every record carries: its address, identifier and dates of change, and the five
    kinds of metadata, which are read-only.

    Attributes:
        metadata_fields: The metadata every record carries.
        parents: The relations to load with the record, so a list costs no query per record.
    """

    metadata_fields = (
        "descriptions",
        "dates",
        "identifiers",
        "keywords",
        "contributors",
    )
    parents: tuple[str, ...] = ()

    url = RecordURLField(read_only=True)
    html_url = PortalPageField()
    descriptions = DescriptionSerializer(many=True, read_only=True)
    dates = DateSerializer(many=True, read_only=True)
    identifiers = IdentifierSerializer(many=True, read_only=True)
    keywords = KeywordSerializer(many=True, read_only=True)
    contributors = ContributionSerializer(many=True, read_only=True)

    class Meta:
        list_serializer_class = RecordListSerializer

    def build_standard_field(self, field_name, model_field):
        """Give a quantity field as its value and unit, and any other field as DRF does.

        Args:
            field_name: The field's name on the serializer.
            model_field: The model field it reads.

        Returns:
            The serializer field class and its keyword arguments.
        """
        field_class, field_kwargs = super().build_standard_field(
            field_name, model_field
        )
        if isinstance(model_field, QuantityFieldMixin):
            return QuantityValueField, {**field_kwargs, "model_field": model_field}
        return field_class, field_kwargs

    @classmethod
    def load_related(cls, queryset):
        """Load the parents and metadata a serialized record reads.

        Args:
            queryset: The records about to be serialized.

        Returns:
            The queryset with its parents selected and its metadata prefetched.
        """
        credits_ = (
            Contribution.objects.select_related("contributor", "affiliation")
            .prefetch_related(
                "roles",
                "contributor__identifiers__type",
                "affiliation__identifiers__type",
            )
            .annotate(
                given_name=F("contributor__person__first_name"),
                family_name=F("contributor__person__last_name"),
            )
        )
        return queryset.select_related(*cls.parents).prefetch_related(
            "descriptions",
            "dates",
            "identifiers",
            Prefetch("keywords", queryset=Record.objects.select_related("scheme")),
            Prefetch("contributors", queryset=credits_),
        )


class ProjectSerializer(RecordSerializer):
    """A project with its owner and its metadata."""

    parents = ("owner",)

    owner = RecordReferenceField(
        queryset=Organization.objects.all(), allow_null=True, required=False
    )

    class Meta(RecordSerializer.Meta):
        model = Project
        fields = [
            "url",
            "html_url",
            "uuid",
            "name",
            "image",
            "status",
            "visibility",
            "funding",
            "owner",
            "added",
            "modified",
            *RecordSerializer.metadata_fields,
        ]
        read_only_fields = ["image"]


class DatasetSerializer(RecordSerializer):
    """A dataset with its project, its licence and its metadata."""

    parents = ("project", "license")

    project = RecordReferenceField(
        queryset=Project.objects.all(), allow_null=True, required=False
    )
    license = LicenseSerializer(read_only=True)

    class Meta(RecordSerializer.Meta):
        model = Dataset
        fields = [
            "url",
            "html_url",
            "uuid",
            "name",
            "image",
            "project",
            "visibility",
            "published",
            "license",
            "added",
            "modified",
            *RecordSerializer.metadata_fields,
        ]
        read_only_fields = ["image", "published"]


class BaseSampleSerializer(RecordSerializer):
    """Base DRF serializer for all Sample subtypes.

    All auto-generated serializers for registered :class:`~fairdm.core.sample.models.Sample`
    subclasses inherit from this class.  When a portal developer provides a custom
    ``serializer_class`` via the registry config it MUST subclass this class; otherwise
    :func:`generate_viewset` raises :exc:`~django.core.exceptions.ImproperlyConfigured`.

    Attributes:
        common_fields: The fields every sample carries, whatever its type declares.
    """

    common_fields = (
        "url",
        "html_url",
        "uuid",
        "name",
        "local_id",
        "status",
        "dataset",
        "location",
        "location_uncertainty",
        "added",
        "modified",
    )
    parents = ("dataset",)

    dataset = RecordReferenceField(queryset=Dataset.all_objects.all())
    location = GeoJSONPointField()

    class Meta(RecordSerializer.Meta):
        model = Sample
        fields = [
            "url",
            "html_url",
            "uuid",
            "name",
            "local_id",
            "status",
            "dataset",
            "location",
            "location_uncertainty",
            "added",
            "modified",
            *RecordSerializer.metadata_fields,
        ]
        read_only_fields = ["location", "location_elevation", "location_uncertainty"]


class BaseMeasurementSerializer(RecordSerializer):
    """Base DRF serializer for all Measurement subtypes.

    All auto-generated serializers for registered
    :class:`~fairdm.core.measurement.models.Measurement` subclasses inherit from this class.
    When a portal developer provides a custom ``serializer_class`` via the registry config
    it MUST subclass this class; otherwise :func:`generate_viewset` raises
    :exc:`~django.core.exceptions.ImproperlyConfigured`.

    Attributes:
        common_fields: The fields every measurement carries, whatever its type declares.
    """

    common_fields = (
        "url",
        "html_url",
        "uuid",
        "name",
        "sample",
        "dataset",
        "location",
        "location_uncertainty",
        "added",
        "modified",
    )
    parents = ("sample", "dataset")

    sample = RecordReferenceField(queryset=Sample.objects.non_polymorphic())
    dataset = RecordReferenceField(queryset=Dataset.all_objects.all())
    location = GeoJSONPointField()

    class Meta(RecordSerializer.Meta):
        model = Measurement
        fields = [
            "url",
            "html_url",
            "uuid",
            "name",
            "sample",
            "dataset",
            "location",
            "location_uncertainty",
            "added",
            "modified",
            *RecordSerializer.metadata_fields,
        ]
        read_only_fields = ["location", "location_elevation", "location_uncertainty"]


class ContributorIdentifierSerializer(serializers.Serializer):
    """An identifier of a contributor, such as an ORCID iD, its type's address and its own."""

    type = serializers.CharField(source="type_id", read_only=True)
    value = serializers.CharField(read_only=True)
    link = serializers.CharField(source="resolver_url", read_only=True)


class ContributorRecordsMixin(serializers.Serializer):
    """Gives a contributor the addresses of the project and dataset lists narrowed to them.

    Each address is absolute when the request is known and the path alone when it is not. The
    lists it points to hold the public records the contributor is credited on.
    """

    projects = serializers.SerializerMethodField()
    datasets = serializers.SerializerMethodField()

    def records_address(self, route: str, contributor) -> str:
        """Give the address of a record list narrowed to a contributor.

        Args:
            route: The name of the list route.
            contributor: The person or organization the list is narrowed to.

        Returns:
            The list's address with the contributor's short identifier as a query.
        """
        address = reverse(route, request=self.context.get("request"))
        return f"{address}?{urlencode({'contributor': contributor.uuid})}"

    @extend_schema_field({"type": "string", "format": "uri"})
    def get_projects(self, contributor) -> str:
        """Give the address of the projects the contributor is credited on."""
        return self.records_address("api:project-list", contributor)

    @extend_schema_field({"type": "string", "format": "uri"})
    def get_datasets(self, contributor) -> str:
        """Give the address of the datasets the contributor is credited on."""
        return self.records_address("api:dataset-list", contributor)


class PersonListSerializer(serializers.ModelSerializer):
    """A person as the people list shows them: who they are and where they mainly belong.

    Nothing about the account behind a person is returned: no email address, credential, flag
    or sign-in date.
    """

    url = RecordURLField(read_only=True)
    html_url = PortalPageField()
    given_name = serializers.CharField(source="first_name", read_only=True)
    family_name = serializers.CharField(source="last_name", read_only=True)
    identifiers = ContributorIdentifierSerializer(many=True, read_only=True)
    primary_affiliation = serializers.SerializerMethodField()

    class Meta:
        model = Person
        fields: tuple[str, ...] = (
            "url",
            "html_url",
            "uuid",
            "name",
            "given_name",
            "family_name",
            "identifiers",
            "primary_affiliation",
        )
        read_only_fields = fields

    @extend_schema_field(OrganizationReferenceSerializer(allow_null=True))
    def get_primary_affiliation(self, person) -> dict | None:
        """Refer to the organization of the person's primary affiliation, when it is current.

        A pending or ended affiliation gives none.
        """
        primary = next(
            (
                affiliation
                for affiliation in person.get_affiliation_history()["current"]
                if affiliation.is_primary
            ),
            None,
        )
        if primary is None:
            return None
        serializer = OrganizationReferenceSerializer(
            primary.organization, context=self.context
        )
        reference: dict = serializer.data
        return reference


@extend_schema_field({"type": "string", "enum": ["member", "admin", "owner"]})
class AffiliationTypeField(serializers.Field):
    """The level of an affiliation, given as the lower-case name of its membership type."""

    def __init__(self, **kwargs):
        """Read the affiliation's ``type`` and never write it.

        Args:
            **kwargs: Passed to ``Field``.
        """
        kwargs["read_only"] = True
        super().__init__(**kwargs)

    def to_representation(self, value) -> str:
        """Give the name of the level.

        Args:
            value: The stored membership type.

        Returns:
            ``member``, ``admin`` or ``owner``.
        """
        return str(Affiliation.MembershipType(value).name.lower())


class AffiliationSerializer(serializers.Serializer):
    """A verified affiliation of a person: the organization, the kind, and the dates.

    The dates are given as they were recorded, as a year, a month or a day, and are null when
    none was recorded.
    """

    organization = OrganizationReferenceSerializer(read_only=True)
    type = AffiliationTypeField()
    start = serializers.SerializerMethodField()
    end = serializers.SerializerMethodField()
    is_primary = serializers.BooleanField(read_only=True)

    def get_start(self, affiliation) -> str | None:
        """Give when the affiliation began, or nothing when it is not recorded."""
        return affiliation.start_display or None

    def get_end(self, affiliation) -> str | None:
        """Give when the affiliation ended, or nothing when it has not."""
        return affiliation.end_display or None


class PersonSerializer(ContributorRecordsMixin, PersonListSerializer):
    """A single person, as far as their public profile page shows.

    It carries every field of a list entry together with the person's other names, profile,
    links, languages, image and verified affiliations, and the addresses of the projects and
    datasets they are credited on. Nothing about the account behind a person is returned.
    """

    alternative_names = serializers.ListField(
        child=serializers.CharField(), read_only=True
    )
    image = serializers.ImageField(read_only=True, allow_null=True)
    links = serializers.SerializerMethodField()
    languages = serializers.SerializerMethodField()
    affiliations = serializers.SerializerMethodField()

    class Meta(PersonListSerializer.Meta):
        fields = (
            *PersonListSerializer.Meta.fields,
            "alternative_names",
            "profile",
            "links",
            "languages",
            "image",
            "affiliations",
            "projects",
            "datasets",
        )
        read_only_fields = fields

    def get_links(self, person) -> list[str]:
        """List the web addresses the profile page draws."""
        return [entry["url"] for entry in person.get_links_display()]

    def get_languages(self, person) -> list[str]:
        """Name the person's languages in the active language."""
        return [str(name) for name in person.get_language_names()]

    @extend_schema_field(AffiliationSerializer(many=True))
    def get_affiliations(self, person) -> list[dict]:
        """List the verified affiliations, the current ones first and then the past ones."""
        history = person.get_affiliation_history()
        serializer = AffiliationSerializer(
            [*history["current"], *history["past"]], many=True, context=self.context
        )
        entries: list[dict] = list(serializer.data)
        return entries


class OrganizationListSerializer(serializers.ModelSerializer):
    """An organization as the organizations list shows it.

    The type and the country are given as the codes that are stored, which are the values the
    lists filter by.
    """

    url = RecordURLField(read_only=True)
    html_url = PortalPageField()
    identifiers = ContributorIdentifierSerializer(many=True, read_only=True)
    country = serializers.SerializerMethodField()
    location = GeoJSONPointField()

    class Meta:
        model = Organization
        fields: tuple[str, ...] = (
            "url",
            "html_url",
            "uuid",
            "name",
            "type",
            "country",
            "location",
            "identifiers",
        )
        read_only_fields = fields

    def get_country(self, organization) -> str | None:
        """Give the two-letter code of the country, or nothing when none is set."""
        code: str | None = getattr(organization.country, "code", None) or None
        return code


class PersonReferenceSerializer(serializers.Serializer):
    """A person named by their short identifier, their address in the API and their name."""

    uuid = serializers.CharField(read_only=True)
    url = RecordURLField(read_only=True)
    name = serializers.CharField(read_only=True)


class MemberSerializer(serializers.Serializer):
    """A person who belongs to an organization, and the kind of affiliation they hold."""

    person = PersonReferenceSerializer(read_only=True)
    type = AffiliationTypeField()


class OrganizationSerializer(ContributorRecordsMixin, OrganizationListSerializer):
    """A single organization, as far as its public profile page shows.

    It carries every field of a list entry together with the organization's other names,
    profile, city, links, image, the organization it is part of, the organizations that are
    part of it, its current members, and the addresses of the projects and datasets it is
    credited on.
    """

    alternative_names = serializers.ListField(
        child=serializers.CharField(), read_only=True
    )
    image = serializers.ImageField(read_only=True, allow_null=True)
    links = serializers.SerializerMethodField()
    parent_organization = OrganizationReferenceSerializer(
        source="parent", read_only=True, allow_null=True
    )
    sub_organizations = OrganizationReferenceSerializer(many=True, read_only=True)
    members = serializers.SerializerMethodField()

    class Meta(OrganizationListSerializer.Meta):
        fields = (
            *OrganizationListSerializer.Meta.fields,
            "alternative_names",
            "profile",
            "city",
            "links",
            "image",
            "parent_organization",
            "sub_organizations",
            "members",
            "projects",
            "datasets",
        )
        read_only_fields = fields

    def get_links(self, organization) -> list[str]:
        """List the web addresses the profile page draws."""
        return [entry["url"] for entry in organization.get_links_display()]

    @extend_schema_field(MemberSerializer(many=True))
    def get_members(self, organization) -> list[dict]:
        """List the verified members whose affiliation has not ended.

        The people who run the organization come first, each group by name. A superuser and the
        anonymous account are left out, as the people list leaves them out.
        """
        hidden = RecordReferenceField.hidden_contributor_pks(self.context)
        current = [
            affiliation
            for affiliation in organization.affiliations.all()
            if affiliation.type >= Affiliation.MembershipType.MEMBER
            and affiliation.end_date is None
            and affiliation.person_id not in hidden
        ]
        current.sort(key=lambda a: (-a.type, a.person.name or ""))
        serializer = MemberSerializer(current, many=True, context=self.context)
        members: list[dict] = list(serializer.data)
        return members


def _validate_sample_serializer(cls: type) -> None:
    """Require a custom Sample serializer to subclass :class:`BaseSampleSerializer`.

    Args:
        cls: The custom serializer class to validate.

    Raises:
        ImproperlyConfigured: When *cls* is not a subclass of ``BaseSampleSerializer``.
    """
    if not (isinstance(cls, type) and issubclass(cls, BaseSampleSerializer)):
        raise ImproperlyConfigured(
            f"Custom serializer_class '{cls.__name__}' for a Sample type must subclass "
            f"'fairdm.api.serializers.BaseSampleSerializer'."
        )


def _validate_measurement_serializer(cls: type) -> None:
    """Require a custom Measurement serializer to subclass its base serializer.

    Args:
        cls: The custom serializer class to validate.

    Raises:
        ImproperlyConfigured: When *cls* is not a subclass of ``BaseMeasurementSerializer``.
    """
    if not (isinstance(cls, type) and issubclass(cls, BaseMeasurementSerializer)):
        raise ImproperlyConfigured(
            f"Custom serializer_class '{cls.__name__}' for a Measurement type must subclass "
            f"'fairdm.api.serializers.BaseMeasurementSerializer'."
        )


class BaseSerializerMixin:
    """Mixin that adds a ``url`` hyperlinked field to a serializer that sets its ``view_name``.

    The ``url`` field uses ``lookup_field="uuid"`` to match the viewset's lookup.
    """

    url = serializers.HyperlinkedIdentityField(
        view_name="",  # Set by the serializer that uses the mixin
        lookup_field="uuid",
        read_only=True,
    )
