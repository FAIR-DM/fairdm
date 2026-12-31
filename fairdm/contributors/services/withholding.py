"""The one place a person's name and personal details are withheld and restored."""

from allauth.account.models import EmailAddress
from django.db import transaction
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from partial_dates import PartialDate

from fairdm.contrib.onboarding.models import Invitation

from ..models import (
    Affiliation,
    ContributorIdentifier,
    Organization,
    Person,
    WithheldProfile,
)
from ..signals import AccountCare

WITHHELD_NAME = gettext_lazy("Name withheld")
"""The name a withheld profile shows to every reader."""


def delete_photo(name):
    """Delete a photo file and the thumbnails made from it, once the change is saved.

    Args:
        name: The photo's name in the image field's storage.
    """

    def delete():
        photo = Person(image=name).image
        photo.delete_thumbnails()
        photo.storage.delete(name)

    transaction.on_commit(delete)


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
    photo file is deleted and the affiliations are kept apart with the other details.
    The credits and the email stay. Erasing removes the kept details for good.

    Args:
        person: The person whose name is withheld or restored.
    """

    def __init__(self, person: Person):
        self.person = person

    def withhold(self, by: Person | None) -> WithheldProfile:
        """Move the person's name and personal details out of the profile.

        Everything happens in one transaction. The person is locked, so a decision made
        twice at once is made once. The photo file is deleted from storage, so
        nothing public serves it, and restoring brings back everything but the photo.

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
            photo = locked.image.name if locked.image else ""
            photo_removable = bool(photo) and locked.image.storage.exists(photo)
            identifiers = ContributorIdentifier.objects.filter(related=locked)
            affiliations = Affiliation.objects.filter(person=locked)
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
                    "image": "" if photo_removable else photo,
                    "synced_data": locked.synced_data,
                    "identifiers": [
                        {"type": identifier.type_id, "value": identifier.value}
                        for identifier in identifiers
                    ],
                    "affiliations": [
                        {
                            "organization": affiliation.organization_id,
                            "type": affiliation.type,
                            "is_primary": affiliation.is_primary,
                            "start_date": affiliation.start_date
                            and affiliation.start_date.isoformat(),
                            "end_date": affiliation.end_date
                            and affiliation.end_date.isoformat(),
                            "department": affiliation.department,
                        }
                        for affiliation in affiliations
                    ],
                },
            )
            identifiers.delete()
            affiliations.delete()
            locked.name = str(WITHHELD_NAME)
            locked.first_name = ""
            locked.last_name = ""
            locked.alternative_names = []
            locked.profile = None
            locked.links = []
            locked.image = None
            locked.synced_data = {}
            locked.save()
            if photo_removable:
                delete_photo(photo)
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
            if not details:
                raise WithholdingRefused(
                    _(
                        "The details of this profile were erased, so its name "
                        "cannot be restored."
                    )
                )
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
            has_primary = Affiliation.objects.filter(
                person=locked, is_primary=True
            ).exists()
            existing = set(
                Organization.objects.filter(
                    pk__in=[a["organization"] for a in details.get("affiliations", [])]
                ).values_list("pk", flat=True)
            )
            for affiliation in details.get("affiliations", []):
                if affiliation["organization"] not in existing:
                    continue
                Affiliation.objects.get_or_create(
                    person=locked,
                    organization_id=affiliation["organization"],
                    defaults={
                        "type": affiliation["type"],
                        "is_primary": affiliation["is_primary"] and not has_primary,
                        "start_date": affiliation["start_date"]
                        and PartialDate.fromisoformat(affiliation["start_date"]),
                        "end_date": affiliation["end_date"]
                        and PartialDate.fromisoformat(affiliation["end_date"]),
                        "department": affiliation["department"],
                    },
                )
            kept.delete()
        self.person.refresh_from_db()
        return self.person

    def erase(self, by: Person | None = None) -> None:
        """Remove the kept details and every email address held for good.

        For a person who asks to be forgotten. The email on the profile, on its
        invitations and among the addresses it signs in with is removed. The profile
        keeps the placeholder name and its credits, and the name can no longer be
        restored.

        Args:
            by: The person who erases. Their act is recorded as account care, and when
                it cannot be recorded nothing is erased.

        Raises:
            WithholdingRefused: The name is not withheld.
            AccountCareNotRecorded: The act could not be recorded, so nothing changed.
        """
        with transaction.atomic():
            locked = Person.objects.select_for_update().get(pk=self.person.pk)
            kept = WithheldProfile.objects.filter(person=locked).first()
            if kept is None:
                raise WithholdingRefused(_("This profile's name is not withheld."))
            photo = kept.details.get("image")
            if photo and Person(image=photo).image.storage.exists(photo):
                delete_photo(photo)
            kept.details = {}
            kept.save(update_fields=["details"])
            Invitation.objects.filter(profile=locked).update(email="")
            EmailAddress.objects.filter(user=locked).delete()
            locked.email = None
            locked.save(update_fields=["email"])
            if by is not None:
                AccountCare.record(by, AccountCare.ERASED, locked)
        self.person.refresh_from_db()
