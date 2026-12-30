"""Building the API endpoints of a registered sample or measurement type.

- :func:`model_to_slug` gives the plural name a type is served under.
- :func:`generate_viewset` builds the type's viewset from its registration, with
  the help of :func:`require_base_serializer`, :func:`sortable_fields` and
  :func:`load_relations`.

:mod:`fairdm.api.router` registers each type's viewset under its slug.
"""

from __future__ import annotations

from typing import Any

from django.core.exceptions import FieldDoesNotExist, ImproperlyConfigured
from django.db.models import ForeignKey, ManyToManyField, Prefetch
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.filters import OrderingFilter

from fairdm.api.filters import (
    DatasetFilterSet,
    FairDMFilterBackend,
    FairDMVisibilityFilter,
    SampleFilterSet,
)
from fairdm.api.schema import TypeDescription
from fairdm.api.serializers import BaseMeasurementSerializer, BaseSampleSerializer
from fairdm.api.viewsets import ACTIONS, BaseViewSet
from fairdm.core.models import Measurement, Sample


def require_base_serializer(cls: type, base: type, kind: str) -> None:
    """Require a sample or measurement type's serializer to build on its kind's base.

    Args:
        cls: The serializer the type's registration gives.
        base: The base serializer of the kind, such as ``BaseSampleSerializer``.
        kind: The kind's name for the message, such as ``"Sample"``.

    Raises:
        ImproperlyConfigured: When *cls* is not a subclass of *base*.
    """
    if not (isinstance(cls, type) and issubclass(cls, base)):
        raise ImproperlyConfigured(
            f"Custom serializer_class '{cls.__name__}' for a {kind} type must subclass "
            f"'fairdm.api.serializers.{base.__name__}'."
        )


def sortable_fields(model, serializer_cls) -> list[str]:
    """List the fields a list may be sorted on.

    They are the model's own columns that the serializer returns.

    Args:
        model: The model the list serves.
        serializer_cls: The serializer the list uses.

    Returns:
        The names of the stored, non-relational fields among the serializer's fields.
    """
    declared = serializer_cls.Meta.fields
    if declared == "__all__":
        declared = [field.name for field in model._meta.concrete_fields]
    names = []
    for name in declared:
        try:
            field = model._meta.get_field(name)
        except FieldDoesNotExist:
            continue
        if field.concrete and not field.is_relation:
            names.append(name)
    return names


def load_relations(queryset, serializer_cls):
    """Load the relations a serializer returns, so a list reads no query per record.

    Args:
        queryset: The records about to be serialized, with the serializer's parents
            loaded.
        serializer_cls: The serializer the list uses.

    Returns:
        The queryset with each foreign key and one-to-one among the serializer's fields
        selected and each many-to-many prefetched, apart from the parents it already
        loads. A many-to-many to a project, dataset, sample or measurement holds every
        related record, private ones included.
    """
    model = queryset.model
    declared = serializer_cls.Meta.fields
    if declared == "__all__":
        declared = [
            field.name
            for field in (*model._meta.concrete_fields, *model._meta.many_to_many)
        ]
    selected, prefetched = [], []
    for name in declared:
        if name in getattr(serializer_cls, "parents", ()):
            continue
        try:
            field = model._meta.get_field(name)
        except FieldDoesNotExist:
            continue
        if isinstance(field, ManyToManyField):
            target = field.related_model
            if hasattr(target, "all_objects"):
                # Every related record: a reference decides which ones to show.
                prefetched.append(Prefetch(name, queryset=target.all_objects.all()))
            else:
                prefetched.append(name)
        elif isinstance(field, ForeignKey):
            selected.append(name)
    return queryset.select_related(*selected).prefetch_related(*prefetched)


def generate_viewset(config: Any, base_class: type = BaseViewSet) -> type:
    """Generate a :class:`ModelViewSet` subclass from a registry config.

    The serializer is whatever ``config.get_serializer_class()`` returns: the class
    named in the registration, or one the registry builds from the configured fields.
    A sample or measurement serializer must build on the base serializer of its kind.

    Args:
        config: A :class:`~fairdm.registry.ModelConfiguration` instance from the
            FairDM registry.
        base_class: Base viewset class (default: :class:`BaseViewSet`).

    Returns:
        A ``ModelViewSet`` subclass configured for ``config.model``.

    Raises:
        ImproperlyConfigured: When the serializer of a sample or measurement type
            does not build on the base serializer of its kind.
    """
    model = config.model
    model_name = model.__name__

    serializer_cls = config.get_serializer_class()
    if issubclass(model, Sample):
        require_base_serializer(serializer_cls, BaseSampleSerializer, "Sample")
    elif issubclass(model, Measurement):
        require_base_serializer(
            serializer_cls, BaseMeasurementSerializer, "Measurement"
        )

    # Via the accessor so a configuration overriding get_filterset_class() is honoured.
    filterset_class = config.get_filterset_class()

    queryset = model.all_objects.all()
    if hasattr(queryset, "non_polymorphic"):
        queryset = queryset.non_polymorphic()
    if hasattr(serializer_cls, "load_related"):
        queryset = load_relations(serializer_cls.load_related(queryset), serializer_cls)

    class _GeneratedViewSet(base_class):
        pass

    _GeneratedViewSet.__name__ = f"{model_name}ViewSet"
    _GeneratedViewSet.__qualname__ = f"{model_name}ViewSet"
    _GeneratedViewSet.serializer_class = serializer_cls
    _GeneratedViewSet.queryset = queryset
    _GeneratedViewSet.ordering_fields = sortable_fields(model, serializer_cls)

    if issubclass(model, Sample):
        _GeneratedViewSet.parent_filterset = DatasetFilterSet
    elif issubclass(model, Measurement):
        _GeneratedViewSet.parent_filterset = SampleFilterSet
    _GeneratedViewSet.filter_backends = [
        FairDMVisibilityFilter,
        FairDMFilterBackend,
        OrderingFilter,
    ]

    if filterset_class is not None:
        _GeneratedViewSet.filterset_class = filterset_class

    description = TypeDescription(config)
    _GeneratedViewSet.registration = config
    # drf-spectacular reads this as the operation description, so it is not
    # BaseViewSet's docstring.
    _GeneratedViewSet.__doc__ = description.summary()
    operations = {}
    for action in ACTIONS:
        if action == "list":
            operations[action] = extend_schema(
                tags=[description.heading],
                summary=description.action_title(action),
                description=description.list_description(),
                external_docs=description.repository(),
            )
        else:
            operations[action] = extend_schema(
                tags=[description.heading],
                summary=description.action_title(action),
            )
    extend_schema_view(**operations)(_GeneratedViewSet)

    return _GeneratedViewSet


def model_to_slug(model) -> str:
    """Derive a URL-safe kebab-case slug from ``verbose_name_plural``.

    Portal developers control the slug through the model's ``verbose_name_plural``.
    Renaming it changes the URL prefix and basename of that model's API endpoints,
    which is a breaking change for API consumers.

    Args:
        model: The model class to derive the slug from.

    Returns:
        The lowercased plural name with spaces replaced by hyphens, for example
        ``"rock-samples"`` for ``verbose_name_plural="rock samples"``.
    """
    return str(model._meta.verbose_name_plural).lower().replace(" ", "-")
