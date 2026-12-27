"""Template tags for the Recent activity panel of a project or dataset page."""

from django import template

from fairdm.contrib.activity import lines

register = template.Library()


@register.simple_tag(takes_context=True)
def recent_activity(context, record):
    """Return the context of the record's Recent activity panel.

    Args:
        context: The template context, which holds the ``request``.
        record: The project or dataset.

    Returns:
        ``days``, the newest lines the viewer may see grouped by day, and
        ``more_url``, the address of the full list when there are more lines, and an
        empty string otherwise.

    Raises:
        KeyError: When the context holds no ``request``.
    """
    return lines.recent_activity(record, context["request"])
