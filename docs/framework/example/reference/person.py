"""Examples for the Person reference page."""


def sign_in_field():
    """Show that a person signs in by email and has no username."""
    from fairdm.contrib.contributors.models import Person

    return Person.USERNAME_FIELD, Person.username  # ("email", None)


def ghost_account():
    """Make a profile for credit alone and ask what its account can do."""
    from fairdm.contrib.contributors.models import Person

    ghost = Person.objects.create_unclaimed("Ada", "Lovelace")
    return (
        ghost.account_state,  # AccountState.GHOST
        ghost.can_sign_in(),  # False
        ghost.can_reset_password(),  # False
    )


def who_may_edit(ghost, community_manager, ada):
    """Ask who may open the profile editing page of a ghost and of a person."""
    from django.contrib.auth.models import AnonymousUser

    return (
        ghost.is_editable_by(AnonymousUser()),  # False
        ghost.is_editable_by(community_manager),  # True
        ada.is_editable_by(community_manager),  # False, because she can sign in
    )


def claimed_without_email(ada):
    """Clear the email of a claimed person and read the error."""
    from django.core.exceptions import ValidationError

    ada.email = None
    try:
        ada.clean()
    except ValidationError as error:
        return error.message_dict  # {"email": ["Claimed users cannot remove ..."]}


def name_forms():
    """Write one person's name in the three other forms."""
    from fairdm.contrib.contributors.models import Person

    ada = Person(name="Ada L.", first_name="Ada", last_name="Lovelace")
    return (
        ada.get_full_name_display("family_given"),  # "Lovelace, Ada"
        ada.get_full_name_display("family_initial"),  # "Lovelace, A."
        ada.get_full_name_display("initials_family"),  # "A. Lovelace"
    )


def affiliations():
    """Read the primary organisation of a person without a query per person."""
    from fairdm.contrib.contributors.models import Person

    ada = Person.objects.prefetch_related("affiliations__organization").get(
        name="Ada Lovelace"
    )
    return (
        ada.primary_organization,  # <Organization: GFZ Helmholtz Centre>
        ada.get_location_display(),  # "Potsdam, Germany"
    )


def profile_completeness(ada):
    """Ask which parts of a profile are filled in."""
    return ada.get_profile_completeness()
    # {"image": False, "orcid": False, "profile": True,
    #  "primary_affiliation": True, "links": False}


def queries():
    """Narrow people with the manager and make a ghost."""
    from fairdm.contrib.contributors.models import Person

    ghosts = Person.objects.real().ghost()  # profiles made for credit alone
    cards = Person.objects.for_cards()  # a listing that costs no query per person
    grace = Person.objects.create_unclaimed("Grace", "Hopper")
    return ghosts, cards, grace.name  # "Grace Hopper"
