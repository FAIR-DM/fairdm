"""The fields each kind of record is searched by, wherever it is searched.

A list's search box, the pickers that choose a record, the site search and a registered
type's own search fields all read the fields from here, so a record found on one surface
is found on the others.
"""


class SearchFields:
    """The ORM paths a record of each kind is searched by,

    as case-insensitive substrings.

    A registered sample or measurement type is searched by its kind's paths and by its
    own ``search_fields`` as well.

    Attributes:
        project: A project's name, portal ID and external identifiers.
        dataset: A dataset's name, portal ID, external identifiers, descriptions and
            keywords.
        sample: A sample's name, local ID and portal ID.
        measurement: A measurement's name, local ID and portal ID.
        person: A person's name and alternative names.
        organization: An organisation's name and alternative names.
    """

    project = ("name", "uuid", "identifiers__value")
    dataset = (
        "name",
        "uuid",
        "identifiers__value",
        "descriptions__value",
        "keywords__search_text",
    )
    sample = ("name", "local_id", "uuid")
    measurement = ("name", "local_id", "uuid")
    person = ("name", "alternative_names")
    organization = ("name", "alternative_names")

    @staticmethod
    def icontains(fields):
        """Return the lookups that match each path as a case-insensitive substring.

        Args:
            fields: ORM paths, such as ``("name", "uuid")``.

        Returns:
            A list of lookups, such as ``["name__icontains", "uuid__icontains"]``.
        """
        return [f"{field}__icontains" for field in fields]
