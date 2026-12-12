"""Write a record's citation as the text its citation address serves."""

from fairdm.contrib.formats.writers import overview_of


class CitationWriter:
    """Writes one format of a record's citation, the text the Cite panel shows.

    Attributes:
        key: The citation format's key: ``text``, ``bibtex`` or ``ris``.
    """

    def __init__(self, key: str):
        """Name the citation format this writer gives.

        Args:
            key: The citation format's key.
        """
        self.key = key

    def __call__(self, record, request) -> str:
        """Write the record's citation in this writer's format.

        Args:
            record: A project, dataset, sample or measurement.
            request: The current request.

        Returns:
            The citation as the record's overview works it out for the request.
        """
        citation = overview_of(record, request).get_context_data()["citation"]
        return next(f["value"] for f in citation["formats"] if f["key"] == self.key)
