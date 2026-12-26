"""Examples for the Contribution reference page."""


def at_least_edit():
    """Find the credits that let a person edit the record."""
    from fairdm.contrib.contributors.choices import ContributionLevel
    from fairdm.contrib.contributors.models import Contribution

    return Contribution.objects.filter(level__gte=ContributionLevel.EDIT)


def credit_with_affiliation(ada, gfz, core):
    """Credit a person from an organisation, then credit the organisation."""
    from fairdm.contrib.contributors.models import Contribution

    credit = Contribution.add_to(ada, core, affiliation=gfz)
    return (
        credit.level,  # 1
        credit.affiliation,  # <Organization: GFZ Helmholtz Centre>
        Contribution.add_to(gfz, core).level,  # None
    )


def read_a_credit():
    """Ask a credit about its contributor."""
    from fairdm.contrib.contributors.models import Contribution

    credit = Contribution.objects.get(contributor__name="Ada Lovelace")
    return (
        credit.is_person(),  # True
        credit.get_absolute_url(),  # her profile address
    )


def narrow_credits(core):
    """Narrow a record's credits with the manager."""
    from fairdm.contrib.contributors.models import Contribution

    collection = "https://w3id.org/fairdm/vocabularies/contributor-roles/collection"
    return (
        Contribution.objects.for_entity(core).people(),
        core.contributors.cited().people(),
        Contribution.objects.by_role(collection),
    )
