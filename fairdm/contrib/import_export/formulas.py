"""Keep a text file's cells from running as formulas when a spreadsheet opens it.

A spreadsheet program reads a cell of a CSV or TSV file that starts with ``=``, ``+``, ``-``,
``@``, a tab or a carriage return as a formula. An export therefore writes such a cell with
a single quote in front, and an import takes exactly that quote off again, so a file the
portal wrote reads back unchanged.
"""

FORMULA_TRIGGERS = ("=", "+", "-", "@", "\t", "\r")
"""The characters that start a cell a spreadsheet may run as a formula."""

GUARD = "'"
"""What an export writes in front of a cell that would run as a formula."""


def guarded(text):
    """Say whether a cell is one an export wrote with the guard in front.

    Args:
        text: The cell's text.

    Returns:
        True when the text is the guard followed by a formula trigger, or by another guard
        that is itself followed by a trigger.
    """
    return text.lstrip(GUARD).startswith(FORMULA_TRIGGERS) and text.startswith(GUARD)


def neutralise(value):
    """Write a cell so a spreadsheet reads it as text.

    A cell that starts with a formula trigger gets the guard in front. So does a cell that
    already starts with the guard in front of a trigger, so an import taking one guard off
    returns the original.

    Args:
        value: The cell as the export writes it.

    Returns:
        The text with the guard in front when it needs one, and any other value unchanged.
    """
    if isinstance(value, str) and (
        value.startswith(FORMULA_TRIGGERS) or guarded(value)
    ):
        return GUARD + value
    return value


def restore(value):
    """Take off the guard an export put in front of a cell.

    Args:
        value: A cell as read from a CSV or TSV file.

    Returns:
        The cell without one leading guard when it is guarded, otherwise unchanged.
    """
    if isinstance(value, str) and guarded(value):
        return value[len(GUARD) :]
    return value
