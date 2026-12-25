from fairdm.contrib.contributors.models import (
    Contributor,
    ContributorIdentifier,
    Organization,
    Person,
)
from fairdm.contrib.contributors.utils.transforms import BaseTransform
from fairdm.core.vocabularies import ORCID


class DirectoryTransform(BaseTransform):
    """Convert a contributor to and from the entries of an institute's staff directory."""

    def export(self, contributor: Contributor) -> dict:
        entry = {
            "kind": "organization" if contributor.is_organization else "person",
            "title": contributor.name,
            "websites": list(contributor.links or []),
        }
        if orcid := contributor.identifiers.filter(type_id=ORCID).first():
            entry["orcid"] = orcid.value
        return entry

    def validate(self, data: dict) -> bool:
        return super().validate(data) and "title" in data

    def import_data(
        self, data: dict, instance: Contributor | None = None, save: bool = True
    ) -> Contributor:
        if instance is None:
            if data.get("kind") == "organization":
                instance = Organization()
            else:
                instance = Person()
                instance.set_unusable_password()
        instance.name = data["title"]
        instance.links = self.dictget(data, ["websites"], [])
        if save:
            instance.save()
            if orcid := data.get("orcid"):
                ContributorIdentifier.objects.update_or_create(
                    type_id=ORCID, value=orcid, defaults={"related": instance}
                )
        return instance
