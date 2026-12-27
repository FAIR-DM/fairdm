"""Field inspection and smart defaults for FairDM models.

Provides the FieldInspector class that introspects Django models to find their fields,
resolve field paths and choose the default fields to show.
"""

import difflib
from typing import Any

from django.db import models
from django.db.models import Field
from django.db.models.constants import LOOKUP_SEP


class FieldInspector:
    """Introspects Django models to provide smart field detection and configuration.

    The FieldInspector analyzes a model's fields and provides the defaults the registry
    builds forms, tables and filters from.

    Args:
        model: The Django model class to inspect.

    Attributes:
        ALWAYS_EXCLUDE: Field names always left out of auto-detection.
        EXCLUDE_SUFFIXES: Name suffixes left out of auto-detection.
        NEVER_DEFAULT: Names never included by default, whatever their type.

    Example:
        >>> inspector = FieldInspector(MySampleModel)
        >>> default_fields = inspector.get_default_fields()
        >>> resolves, reason = inspector.resolve_path("dataset__name")
    """

    ALWAYS_EXCLUDE = [
        "id",
        "polymorphic_ctype",
        "polymorphic_ctype_id",
    ]

    # Matched as suffixes, not substrings: a field named `sample_ptr_note` is a real field.
    EXCLUDE_SUFFIXES = (
        "_ptr",
        "_ptr_id",
    )

    # Named rather than inferred from a substring, so `password_hint` is not caught by accident.
    NEVER_DEFAULT = ("password",)

    def __init__(self, model: type[models.Model]):
        self.model = model
        self._fields_cache: list[Field[Any, Any]] | None = None
        self._field_map_cache: dict[str, Field[Any, Any]] | None = None

    def _get_all_fields(self) -> list[Field]:
        """Get all fields from the model including inherited ones.

        Returns:
            The model's Django field instances.
        """
        if self._fields_cache is None:
            self._fields_cache = [
                f for f in self.model._meta.get_fields() if isinstance(f, Field)
            ]
        return self._fields_cache

    def _get_field_map(self) -> dict[str, Field]:
        """Get a mapping of field names to field instances.

        Returns:
            A dictionary mapping field names to Field instances.
        """
        if self._field_map_cache is None:
            self._field_map_cache = {f.name: f for f in self._get_all_fields()}
        return self._field_map_cache

    def get_field(self, field_name: str) -> Field | None:
        """Get a specific field by name.

        Args:
            field_name: Name of the field.

        Returns:
            The field instance, or ``None`` if not found.
        """
        return self._get_field_map().get(field_name)

    def has_field(self, field_name: str) -> bool:
        """Check if the model has a field with the given name.

        Args:
            field_name: Name of the field.

        Returns:
            ``True`` if the field exists, ``False`` otherwise.
        """
        return field_name in self._get_field_map()

    def should_exclude_field(self, field_name: str) -> bool:
        """Return whether a field stays out of the framework's own choice of fields.

        This is the one implementation of that rule: the primary key, polymorphic type columns,
        inheritance pointers, automatic timestamps, anything non-editable, reverse relations,
        many-to-many fields with an explicit through model, and the names in NEVER_DEFAULT.

        A portal that wants an excluded field says so in its own field list. This decides only
        what happens when it says nothing.

        Args:
            field_name: Name of the field.

        Returns:
            ``True`` when the field is left out by default.
        """
        if field_name in self.ALWAYS_EXCLUDE or field_name in self.NEVER_DEFAULT:
            return True

        if field_name.endswith(self.EXCLUDE_SUFFIXES):
            return True

        field = self.get_field(field_name)
        if field is None:
            return True

        if getattr(field, "auto_now", False) or getattr(field, "auto_now_add", False):
            return True

        # Django's admin rejects a many-to-many field with an explicit through model
        # (admin.E013), so a generated admin carrying one fails to load.
        if isinstance(field, models.ManyToManyField):
            through = getattr(field.remote_field, "through", None)
            if isinstance(through, str):
                return True
            if through is not None and not through._meta.auto_created:
                return True

        return not field.editable

    def get_default_fields(self, exclude: list[str] | None = None) -> list[str]:
        """Return the framework's own choice of fields for this model.

        This is what a component is built from when a portal declares no field list of its own.
        There is one implementation of it, here, because two copies disagreeing meant the API and
        the admin could show different default fields for the same model.

        Args:
            exclude: Field names to leave out as well.

        Returns:
            The default field names.
        """
        exclude = exclude or []
        safe_fields = []

        for field in self._get_all_fields():
            if field.name in exclude:
                continue
            if not self.should_exclude_field(field.name):
                safe_fields.append(field.name)

        return safe_fields

    def resolve_path(self, path: str) -> tuple[bool, str | None]:
        """Walk a field path, one segment at a time.

        Used by registration to refuse a path before it becomes a broken page.

        Args:
            path: A field path using double underscores, such as ``"dataset__name"``.

        Returns:
            Whether the whole path resolves and, when it does not, the reason: either the prefix that
            is not a relation, or ``None`` when a segment does not exist.
        """
        model: Any = self.model
        segments = path.split(LOOKUP_SEP)

        for index, segment in enumerate(segments):
            if model is None:
                prefix = LOOKUP_SEP.join(segments[:index])
                return False, (
                    f"{prefix!r} is not a relation, so the rest of the path cannot "
                    f"resolve"
                )

            if segment not in {f.name for f in model._meta.get_fields()}:
                return False, None

            if index < len(segments) - 1:
                model = model._meta.get_field(segment).related_model

        return True, None

    def close_matches(self, name: str, limit: int = 3) -> list[str]:
        """Return field names close enough to ``name`` to be worth suggesting.

        Args:
            name: The misspelled name.
            limit: The most matches to return.

        Returns:
            Up to ``limit`` similar field names.
        """
        return difflib.get_close_matches(
            name, [f.name for f in self._get_all_fields()], n=limit, cutoff=0.6
        )
