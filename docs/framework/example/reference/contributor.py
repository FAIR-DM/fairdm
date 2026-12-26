"""Examples for the Contributor reference page."""


def everyone():
    """Query the base class and get each row as its own class."""
    from fairdm.contrib.contributors.models import Contributor

    return (
        Contributor.objects.get(name="Ada Lovelace"),  # <Person: Ada Lovelace>
        Contributor.objects.get(name="GFZ Helmholtz Centre"),  # <Organization: ...>
    )


def identify(ada):
    """Read a contributor's public identifier and the state of its last fetch."""
    return (
        ada.uuid,  # "c" followed by 22 characters
        ada.sync_status,  # "" until a fetch is tried
    )


def class_attributes():
    """Read the attributes the concrete classes declare."""
    from fairdm.contrib.contributors.models import Organization, Person

    return (
        Person.is_organization,  # False
        Organization.DEFAULT_IDENTIFIER_ICON,  # "ROR"
    )


def addresses(ada):
    """Ask for a contributor's address, type and editing right."""
    return (
        ada.get_absolute_url(),  # "/contributor/<uuid>/"
        ada.type(),  # "person"
        ada.is_editable_by(ada),  # True: it is her own active account
    )


def links_display(ada):
    """Keep only the web links of a contributor."""
    ada.links = ["https://www.github.com/ada", "javascript:alert(1)"]
    return ada.get_links_display()
    # [{"url": "https://www.github.com/ada", "host": "github.com"}]


def default_identifier():
    """Read a person's ORCID identifier without a query per person."""
    from fairdm.contrib.contributors.models import Person

    person = Person.objects.prefetch_related("identifiers").get(name="Ada Lovelace")
    return person.default_identifier  # her ORCID identifier, or None


def failed_fetch(person):
    """Record that the registry did not answer and read it back."""
    person.record_failed_fetch("ORCID did not answer.")
    person.refresh_from_db()
    return person.sync_status  # "failed"


def credit_a_core(ada, core):
    """Credit a person on a core with a role and ask what that makes visible."""
    roles = ["https://w3id.org/fairdm/vocabularies/contributor-roles/collection"]
    ada.add_to(core, roles=roles)
    return (
        ada.has_contribution_to(core),  # True
        ada.samples,  # a queryset holding the core
    )


def credit_summaries(ada):
    """Count what a visitor may see of a person's credits."""
    from django.contrib.auth.models import AnonymousUser

    return (
        ada.get_credit_totals(),
        # [{"singular": "sample", "plural": "samples", "count": 1}]
        ada.get_role_counts(),  # Counter({"Collector": 1})
        ada.get_visible_contributions(AnonymousUser())[0].kind,  # "sample"
    )


def public_schema_org(ada):
    """Check that the public JSON-LD of a person leaves out the email address."""
    return "email" in ada.to_public_schema_org()  # False
