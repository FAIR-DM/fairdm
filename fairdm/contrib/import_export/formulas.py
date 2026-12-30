"""Keep a text file's cells from running as formulas when a spreadsheet opens it."""


class FormulaGuard:
    """Write and read the cells of a CSV or TSV file so none runs as a formula.

    A spreadsheet program reads a cell that starts with ``=``, ``+``, ``-``, ``@``, a tab
    or a carriage return as a formula. An export writes such a cell with a single quote
    in front, and an import takes exactly that quote off again, so a file the portal
    wrote reads back unchanged.

    Attributes:
        GUARD: What an export writes in front of a cell that would run as a formula.
        TRIGGERS: The characters that start a cell a spreadsheet may run as a formula.
    """

    GUARD = "'"
    TRIGGERS = ("=", "+", "-", "@", "\t", "\r")

    @classmethod
    def guarded(cls, text):
        """Say whether a cell is one an export wrote with the guard in front.

        Args:
            text: The cell's text.

        Returns:
            True when the text is one or more guards followed by a trigger.
        """
        return text.startswith(cls.GUARD) and text.lstrip(cls.GUARD).startswith(
            cls.TRIGGERS
        )

    @classmethod
    def neutralise(cls, value):
        """Write a cell so a spreadsheet reads it as text.

        A cell that starts with a trigger gets the guard in front. So does a cell that
        already starts with the guard before a trigger, so taking one guard off returns
        it.

        Args:
            value: The cell as the export writes it.

        Returns:
            The text with the guard in front when it needs one, and any other value
            unchanged.
        """
        if isinstance(value, str) and (
            value.startswith(cls.TRIGGERS) or cls.guarded(value)
        ):
            return cls.GUARD + value
        return value

    @classmethod
    def restore(cls, value):
        """Take off the guard an export put in front of a cell.

        Args:
            value: A cell as read from a CSV or TSV file.

        Returns:
            The cell without one leading guard when it is guarded, otherwise unchanged.
        """
        if isinstance(value, str) and cls.guarded(value):
            return value[len(cls.GUARD) :]
        return value
