"""The one place a person's name and personal details are withheld and restored."""

from django.db import transaction
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy

from ..models import ContributorIdentifier, Person, WithheldProfile

WITHHELD_NAME = gettext_lazy("Name withheld")
"""The name a withheld profile shows to every reader."""


class WithholdingRefused(Exception):
    """Signal that a name cannot be withheld or restored.

    The message is the sentence the person reads, in their language, so a page shows it
    as it is.
    """


class Withholding:
    """Withhold a person's name and personal details, or give them back.

    Withholding moves the details into a ``WithheldProfile`` and leaves the profile
    with the placeholder name, so every reader of the person, whether a page, a list,
    a search, a citation, the API or a metadata export, gives the placeholder. The
    credits, the email and the affiliations stay.

    Args:
        person: The person whose name is withheld or restored.
    """

    def __init__(self, person: Person):
        self.person = person

    def withhold(self, by: Person | None) -> WithheldProfile:
        """Move the person's name and personal details out of the profile.

        Everything happens in one transaction. The person is locked, so a decision made
        twice at once is made once. The image file stays on disk and only the reference
        goes.

        Args:
            by: The person who decides.

        Returns:
            The record that now holds the details.

        Raises:
            WithholdingRefused: Somebody can sign in to the profile, or its name is
                already withheld.
        """
        with transaction.atomic():
            locked = Person.objects.select_for_update().get(pk=self.person.pk)
            if WithheldProfile.objects.filter(person=locked).exists():
                raise WithholdingRefused(_("This profile's name is already withheld."))
            if locked.can_sign_in():
                raise WithholdingRefused(
                    _(
                        "Somebody can sign in to this profile, so its name cannot be "
                        "withheld."
                    )
                )
            identifiers = ContributorIdentifier.objects.filter(related=locked)
            kept = WithheldProfile.objects.create(
                person=locked,
                withheld_by=by,
                details={
                    "name": locked.name,
                    "first_name": locked.first_name,
                    "last_name": locked.last_name,
                    "alternative_names": locked.alternative_names,
                    "profile": locked.profile,
                    "links": locked.links,
                    "image": locked.image.name if locked.image else "",
                    "synced_data": locked.synced_data,
                    "identifiers": [
                        {"type": identifier.type_id, "value": identifier.value}
                        for identifier in identifiers
                    ],
                },
            )
            identifiers.delete()
            locked.name = str(WITHHELD_NAME)
            locked.first_name = ""
            locked.last_name = ""
            locked.alternative_names = []
            locked.profile = None
            locked.links = []
            locked.image = None
            locked.synced_data = {}
            locked.save()
        self.person.refresh_from_db()
        return kept

    def restore(self) -> Person:
        """Give the person back the name and details that were withheld.

        Nothing changes when it is refused.

        Returns:
            The person, with their details back and no withheld record.

        Raises:
            WithholdingRefused: The name is not withheld, an identifier's value is
                now held by another profile, or the person holds an identifier
                of its type.
        """
        with transaction.atomic():
            locked = Person.objects.select_for_update().get(pk=self.person.pk)
            kept = WithheldProfile.objects.filter(person=locked).first()
            if kept is None:
                raise WithholdingRefused(_("This profile's name is not withheld."))
            details = kept.details
            identifiers = details.get("identifiers", [])
            held_by_another = ContributorIdentifier.objects.filter(
                value__in=[identifier["value"] for identifier in identifiers]
            ).exclude(related=locked)
            held_by_person = ContributorIdentifier.objects.filter(
                related=locked,
                type__in=[identifier["type"] for identifier in identifiers],
            )
            if held_by_another.exists() or held_by_person.exists():
                raise WithholdingRefused(
                    _(
                        "An identifier of this profile is now held by another profile, "
                        "so its name cannot be restored."
                    )
                )
            locked.name = details["name"]
            locked.first_name = details["first_name"]
            locked.last_name = details["last_name"]
            locked.alternative_names = details["alternative_names"]
            locked.profile = details["profile"]
            locked.links = details["links"]
            locked.image = details["image"] or None
            locked.synced_data = details["synced_data"]
            locked.save()
            for identifier in identifiers:
                ContributorIdentifier.objects.create(
                    related=locked,
                    type_id=identifier["type"],
                    value=identifier["value"],
                )
            kept.delete()
        self.person.refresh_from_db()
        return self.person
