"""The sorts every list of records offers, defined once.

A list of projects, datasets, people or organisations draws one sort control, built
here, so lists of the same kind of record offer the same sorts in the same order.
Each sort ends with the primary key, so two records that tie are always in the same
order and a page never repeats or skips a record.
"""

from django.utils.translation import gettext_lazy as _
from mvp.filters import SortFilter


def record_sort(*, updated=False, extra=()):
    """Return the sort control of a list of records.

    Args:
        updated: Whether to offer most recently updated first.
        extra: More ``(key, label, columns)`` options for what only this kind of record
            has, such as an organisation's country. Each ends with its own tie-break.

    Returns:
        A ``SortFilter`` offering name and date added each way, then the options asked
        for.
    """
    options = [
        ("name", _("Name (A-Z)"), ["name", "pk"]),
        ("-name", _("Name (Z-A)"), ["-name", "pk"]),
        ("-added", _("Date added (newest first)"), ["-added", "pk"]),
        ("added", _("Date added (oldest first)"), ["added", "pk"]),
    ]
    if updated:
        options.append(("-modified", _("Recently updated"), ["-modified", "pk"]))
    return SortFilter(options=[*options, *extra])
