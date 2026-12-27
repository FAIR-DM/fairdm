"""Helpers for plugin slugs and address resolution."""

from __future__ import annotations

from django import urls
from django.db.models.base import Model as Model
from django.utils.text import camel_case_to_spaces
from django.utils.text import slugify as django_slugify


def slugify(text: str) -> str:
    """Convert a class name or phrase to a URL-safe slug.

    Args:
        text: The class name or phrase.

    Returns:
        The slug.

    Example:
        >>> slugify("URLTestPlugin")
        'url-test-plugin'
        >>> slugify("My Plugin_Name")
        'my-plugin-name'
    """
    return django_slugify(camel_case_to_spaces(text).replace("_", " "))


def reverse(instance, view_name, *args, **kwargs):
    """Resolve a plugin address for a record.

    Args:
        instance: The record.
        view_name: The plugin's URL name.
        *args: Positional URL arguments.
        **kwargs: Keyword URL arguments. Those in the record's declared addressing are filled in.

    Returns:
        The URL.
    """
    from .registration import registry

    # A subtype such as `RockSample` shares its base's namespace ("sample"), so use `type_of` when set.
    model = getattr(instance, "type_of", type(instance))
    namespace = model._meta.model_name.lower()
    for kwarg, field in registry.lookup_for(type(instance)).items():
        kwargs.setdefault(kwarg, getattr(instance, field))
    return urls.reverse(f"{namespace}:{view_name}", args=args, kwargs=kwargs)
