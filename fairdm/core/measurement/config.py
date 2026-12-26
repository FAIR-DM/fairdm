"""Base registry configuration for measurement types.

Do not register the base ``Measurement`` model, only its polymorphic subclasses.
"""

from fairdm.registry.config import COMPONENTS, ModelConfiguration, flatten_fields

#: The fields every measurement has, by component. A generated form, table or filter
#: set carries these followed by the registered type's own. The other components,
#: ``admin`` included, read only the type's ``fields``.
COMMON_FIELDS = {
    "form": ["name", "sample", "dataset", "image"],
    "table": ["name", "sample", "dataset", "added", "modified"],
    "filterset": ["sample", "dataset", "added"],
}


class BaseMeasurementConfiguration(ModelConfiguration):
    """Base registry configuration for measurement types, with the common field lists.

    A subclass sets ``model`` and lists its own ``fields``. Do not register the base
    ``Measurement`` model. See docs/portal-developers/guides/measurement-types.md.

    Attributes:
        fields: Fields for all generated components. A generated form, table and
            filter set carry the fields every measurement has first, then these.

    Example:
        ```python
        from fairdm.core.measurement.config import BaseMeasurementConfiguration
        from fairdm.registry import register


        @register
        class XRFMeasurementConfig(BaseMeasurementConfiguration):
            model = XRFMeasurement
            fields = ["name", "sample", "dataset", "element", "concentration_ppm"]
            display_name = "XRF Measurement"
            description = "X-ray fluorescence elemental analysis"
        ```
    """

    fields = [
        "name",
        "sample",
        "dataset",
        "image",
    ]

    def resolve_fields(self, component: str) -> list[str]:
        """Return the fields every measurement has, followed by this type's own.

        A component whose list the type does not declare starts from
        ``COMMON_FIELDS`` rather than falling back to ``self.fields``. Appending the
        type's own fields lets its form, table and filterset carry them without
        repeating the common list. The common lists are not class attributes, so a
        type that supplies a component's class declares no field list beside it.

        Args:
            component: The component being generated, such as ``form`` or ``table``.

        Returns:
            The field names for the component.
        """
        if component not in COMMON_FIELDS:
            return super().resolve_fields(component)

        excluded = set(self.exclude)
        if getattr(self, COMPONENTS[component].fields_attr) is None:
            common = [name for name in COMMON_FIELDS[component] if name not in excluded]
        else:
            common = super().resolve_fields(component)

        own = flatten_fields(self.fields)
        return common + [
            name for name in own if name not in common and name not in excluded
        ]
