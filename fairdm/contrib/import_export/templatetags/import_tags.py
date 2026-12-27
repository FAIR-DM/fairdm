"""Template tags for offering an import on a dataset's pages."""

from django import template

from fairdm.contrib.import_export import plugins

register = template.Library()


@register.simple_tag(takes_context=True)
def import_chooser(context, dataset):
    """Return the dialog of import types for a viewer who may import into the dataset.

    Args:
        context: The template context, which holds the ``request``.
        dataset: The dataset, or None.

    Returns:
        The dialog's data, as
        :func:`~fairdm.contrib.import_export.plugins.import_chooser` builds it for
        every type, or None when there is no dataset or the viewer may not import
        into it.

    Raises:
        KeyError: When the context holds no ``request``.
    """
    if not plugins.can_import(context["request"], dataset):
        return None
    return plugins.import_chooser(dataset)
