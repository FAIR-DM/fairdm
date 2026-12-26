"""Examples for the ContributorIdentifier reference page."""


def add_orcid(ada):
    """Give a person an ORCID iD, which queues a fetch of the record."""
    from fairdm.contrib.contributors.models import ContributorIdentifier
    from fairdm.core.vocabularies import ORCID

    return ContributorIdentifier.objects.create(
        related=ada, type_id=ORCID, value="0000-0002-1825-0097"
    )


def resolver_address():
    """Ask an identifier for the address it resolves to."""
    from fairdm.contrib.contributors.models import ContributorIdentifier
    from fairdm.core.vocabularies import ORCID

    orcid = ContributorIdentifier.objects.get(
        type_id=ORCID, value="0000-0002-1825-0097"
    )
    return orcid.get_absolute_url()  # "https://orcid.org/0000-0002-1825-0097"


def second_of_a_type(ada):
    """Try to give a person a second identifier of one type."""
    from django.core.exceptions import ValidationError

    from fairdm.contrib.contributors.models import ContributorIdentifier
    from fairdm.core.vocabularies import ORCID

    second = ContributorIdentifier(
        related=ada, type_id=ORCID, value="0000-0002-1825-0098"
    )
    try:
        second.clean()
    except ValidationError as error:
        return error.message_dict["type"]
        # ["This contributor already has an identifier of type ..."]


def refresh():
    """Queue a sync for the identifiers that are due."""
    from fairdm.contrib.contributors.tasks import refresh_all_contributors

    return refresh_all_contributors()  # the number of syncs queued


def fill_a_name(person):
    """Fill the blank name of a person from an ORCID record, without saving."""
    from fairdm.contrib.contributors.tasks import apply_orcid_record

    record = {
        "person": {
            "name": {
                "given-names": {"value": "Ada"},
                "family-name": {"value": "Lovelace"},
            }
        }
    }
    apply_orcid_record(record, person)
    return person.name  # "Ada Lovelace"
