"""Removing a credit and reading the codes of a refusal, and affiliating a person."""


def refusal_codes(sample, contribution):
    """Remove a credit and list the codes of the refusal, when there is one."""
    from django.core.exceptions import ValidationError

    from fairdm.contrib.contributors.services.crediting import Crediting

    crediting = Crediting(sample)
    try:
        crediting.remove(contribution)
    except ValidationError as refused:
        codes = [error.code for error in refused.error_list]
        return codes


def affiliate(person, organization):
    """Affiliate a person with an organization, as a member or as pending."""
    from fairdm.contrib.contributors.services.affiliating import Affiliating

    affiliation = Affiliating(person).affiliate(
        organization, department="", start="2024", end="", primary=False
    )
    return affiliation
