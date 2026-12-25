"""Examples for the WithheldProfile reference page."""


def withhold_a_name(community_manager):
    from fairdm.contrib.contributors.models import Person
    from fairdm.contrib.contributors.services.withholding import Withholding

    ghost = Person.objects.create_unclaimed("Ada", "Lovelace")
    Withholding(ghost).withhold(by=community_manager)
    return str(ghost)  # "Name withheld"


def read_the_kept_details():
    from fairdm.contrib.contributors.models import Person

    person = Person.objects.get(name="Name withheld")
    return (
        person.withheld.withheld_by,  # the person who decided
        person.withheld.details["name"],  # never shown to a visitor
    )


def withhold(ghost, community_manager):
    from fairdm.contrib.contributors.services.withholding import Withholding

    kept = Withholding(ghost).withhold(by=community_manager)
    return kept.details["name"], ghost.name  # ("Ada Lovelace", "Name withheld")


def restore(ghost):
    from fairdm.contrib.contributors.services.withholding import Withholding

    person = Withholding(ghost).restore()
    return person.name  # "Ada Lovelace"


def refused(claimed_person):
    from fairdm.contrib.contributors.services.withholding import (
        Withholding,
        WithholdingRefused,
    )

    try:
        Withholding(claimed_person).withhold(by=None)
    except WithholdingRefused as refusal:
        return str(refusal)
        # "Somebody can sign in to this profile, so its name cannot be withheld."


def placeholder_name():
    from fairdm.contrib.contributors.services.withholding import WITHHELD_NAME

    return str(WITHHELD_NAME)  # "Name withheld"
