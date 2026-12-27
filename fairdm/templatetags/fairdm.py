"""Template tags and filters used across FairDM templates."""

import logging

from django import template
from django.conf import settings
from django.core.exceptions import FieldDoesNotExist
from django.db import models
from django.template.loader import render_to_string
from django.utils.safestring import mark_safe
from mvp.templatetags.mvp import in_section
from quantityfield import settings as qsettings

from fairdm.core.vocabularies import notation
from fairdm.utils.markdown import markdownify
from fairdm.views.permalink import get_permalink

register = template.Library()
logger = logging.getLogger(__name__)
ureg = qsettings.DJANGO_PINT_UNIT_REGISTER


@register.simple_tag(takes_context=True)
def is_active(context, url):
    """Return ``"active"`` when the current request path starts with ``url``.

    Args:
        context: The template context, which must hold ``request``.
        url: The path prefix to compare against.

    Returns:
        ``"active"`` or an empty string.
    """
    if context["request"].path.startswith(url):
        return "active"
    return ""


@register.filter(name="notation")
def notation_filter(concept):
    """Write a concept as the code it was stored as before it had an address.

    Args:
        concept: A ``controlled_vocabularies.Record``, or ``None``.

    Returns:
        The concept's ``skos:notation``, or an empty string.
    """
    return notation(concept)


@register.filter
def unit(unit):
    """Write a unit in symbols, with powers as superscript digits, such as ``m/s²``.

    The result is plain text, so the template escapes it like any other value.

    Args:
        unit: A unit, or a unit string such as ``"m"`` or ``"m/s"``.

    Returns:
        The unit as text, or the input unchanged when it is neither a string nor a unit.
    """
    if isinstance(unit, str):
        u = ureg.Unit(unit)
    elif isinstance(unit, ureg.Unit):
        u = unit
    else:
        return unit

    return f"{u:~P}"


@register.simple_tag
def get_registry_info(model_or_qs):
    """Return the registry configuration for a model, an instance or a queryset.

    Returns ``None`` when the model is not registered, because a template asking what the
    registry knows about something is asking, not asserting. Python callers use
    `registry.get_for_model()`, which raises.

    Args:
        model_or_qs: A model class, a model instance or a queryset.

    Returns:
        The model's registry configuration, or ``None`` when it is not registered.
    """
    from fairdm.registry import registry
    from fairdm.registry.exceptions import NotRegisteredError

    if isinstance(model_or_qs, models.QuerySet):
        model = model_or_qs.model
    elif isinstance(model_or_qs, type):
        model = model_or_qs
    else:
        model = type(model_or_qs)

    try:
        return registry.get_for_model(model)
    except NotRegisteredError:
        return None


@register.simple_tag
def display_url(url):
    """Return a URL without its scheme and ``www.`` prefix, for display.

    Args:
        url: The URL to shorten.

    Returns:
        The shortened URL.
    """
    return url.replace("https://", "").replace("http://", "").replace("www.", "")


@register.simple_tag
def get_field(obj, fname):
    """Return a model field by name.

    Args:
        obj: A model instance or class.
        fname: The field name.

    Returns:
        The field, or ``None`` when the model has no such field.
    """
    try:
        return obj._meta.get_field(fname)
    except FieldDoesNotExist:
        return None


@register.simple_tag
def get_field_and_value(obj, fname):
    """Return a model field together with its value on an instance.

    Args:
        obj: The model instance.
        fname: The field name.

    Returns:
        A dict with the ``field`` and its ``value``.
    """
    return {
        "field": obj._meta.get_field(fname),
        "value": getattr(obj, fname),
    }


@register.simple_tag
def get_fields(obj, fields):
    """Return the fields named, each paired with its value on an instance.

    Args:
        obj: The model instance.
        fields: The field names.

    Returns:
        A list of ``(field, value)`` tuples in the order of ``fields``.
    """
    return [(obj._meta.get_field(f), getattr(obj, f)) for f in fields]


@register.simple_tag
def avatar_url(contributor, **kwargs):
    """Return the contributor's image URL, or the default user icon markup when there is none.

    Args:
        contributor: The contributor, or a falsy value for an anonymous user.
        **kwargs: Ignored.

    Returns:
        The image URL, or the rendered default icon.
    """
    if not contributor:
        return render_to_string("icons/user.svg")

    if contributor.image:
        return contributor.image.url
    else:
        return render_to_string("icons/user.svg")


@register.filter
def thumbnail_url(source, alias):
    """Return the address of an image's thumbnail, or nothing when it cannot be made.

    easy-thumbnails' filter of the same name leaves a missing or broken source file out
    without a word, so a portal never learns its media are gone. This one logs a warning
    naming the file. With ``THUMBNAIL_DEBUG`` on, as in development, it raises instead.

    Args:
        source: An image field's file, or anything easy-thumbnails accepts.
        alias: The name of a thumbnail size in ``THUMBNAIL_ALIASES``.

    Returns:
        The thumbnail's address, or an empty string.

    Raises:
        Exception: The thumbnail could not be made and ``THUMBNAIL_DEBUG`` is on.
    """
    from easy_thumbnails.files import get_thumbnailer

    if not source:
        return ""
    try:
        return get_thumbnailer(source)[alias].url
    except Exception:
        if settings.THUMBNAIL_DEBUG:
            raise
        logger.warning(
            "No %r thumbnail for %r: the image is missing or cannot be read.",
            alias,
            getattr(source, "name", source),
            exc_info=True,
        )
        return ""


@register.filter
def safe_markdown(content):
    """Render markdown to sanitised HTML, safe to output without further escaping.

    Args:
        content: The markdown source.

    Returns:
        The sanitised HTML, marked safe.
    """
    return mark_safe(markdownify(content))


@register.simple_tag
def get_related_field(obj, field_name):
    """Drill down an object's attributes using Django-style double-underscore notation.

    Args:
        obj: The root model instance.
        field_name: A path such as ``"reference__publisher__name"``, of any depth.

    Returns:
        A tuple ``(final_obj, final_attr)``: the object holding the last attribute and that
        attribute's name. ``(None, None)`` when an intermediate object is ``None``.

    An attribute missing from the path before the last part raises ``AttributeError``.
    """
    parts = field_name.split("__")
    current = obj

    for part in parts[:-1]:
        current = getattr(current, part)
        if current is None:
            return None, None

    final_attr = parts[-1]
    final_obj = current

    return final_obj, final_attr


@register.simple_tag(takes_context=True)
def permalink(context, record):
    """Return a record's absolute permalink for the current request.

    Args:
        context: The template context, which must hold ``request``.
        record: Any record with a portal ID.

    Returns:
        The absolute permalink, such as ``https://portal.example/p1a2b3c4d5e6f/``.
    """
    return get_permalink(record, context["request"])


@register.simple_tag(takes_context=True)
def on_own_profile(context):
    """Return whether the page shown is the signed-in person's own profile.

    Every page of a profile sits in the ``contributor`` namespace and names the person
    it belongs to by ``uuid``, so someone else's profile is not the signed-in
    person's own.

    Args:
        context: The template context, which must hold ``request``.

    Returns:
        ``True`` on a page of the signed-in person's own profile.
    """
    request = context["request"]
    match = request.resolver_match
    return bool(
        match
        and request.user.is_authenticated
        and match.namespace == "contributor"
        and match.kwargs.get("uuid") == str(request.user.uuid)
    )


@register.simple_tag(takes_context=True)
def on_menu_page(context, *sections):
    """Return whether the page shown is one that only the sidebar reaches.

    The dock's Menu item is current on every page that no other dock item holds.

    Args:
        context: The template context, which must hold ``request``.
        *sections: The ``section`` of each other dock item that holds part of the site.

    Returns:
        ``True`` when the page is in none of the sections and is not the signed-in
        person's own profile.
    """
    return not on_own_profile(context) and not any(
        in_section(context, section) for section in sections
    )
