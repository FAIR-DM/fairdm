"""Model mixins for FairDM models."""

from django.utils.decorators import classonlymethod


class PolymorphicMixin:
    """A mixin for polymorphic base models that know their own ``type_of`` root."""

    @classonlymethod
    def get_inheritance_chain(cls):
        """Return the model classes from this class up to ``type_of``, inclusive.

        Returns:
            The inheritance chain, most specific class first.
        """
        return [
            base
            for base in cls.__mro__
            if hasattr(base, "_meta") and issubclass(base, cls.type_of)
        ]
