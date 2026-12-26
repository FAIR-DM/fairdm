"""The sort the forms, tables, filters and admin guide adds to a list of cards."""

from django.utils.translation import gettext_lazy as _

from fairdm.core.sorting import record_sort

o = record_sort(
    extra=[("-depth", _("Depth (deepest first)"), ["-depth", "pk"])],
)
