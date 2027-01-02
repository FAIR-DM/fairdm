"""Data transformation utilities for contributors.

This module provides bidirectional transformations between Contributor objects
and various external metadata formats (DataCite, Schema.org, CSL-JSON, ORCID, ROR, etc.).
"""

from typing import Any

from django.contrib.gis.geos import Point

from fairdm.contributors.models import (
    Contributor,
    ContributorIdentifier,
    Organization,
    Person,
)
from fairdm.core.identifiers import normalise_identifier
from fairdm.core.vocabularies import (
    IDENTIFIER_TYPES,
    ORCID,
    ROR,
    collection_members,
    notation,
)


class BaseTransform[ContributorT: Contributor]:
    """Base class for bidirectional contributor data transformations.

    Provides utilities for converting between external data formats and
    Contributor model instances. Subclasses should implement:
    - export(): Convert Contributor → external format
    - import_data(): Convert external format → Contributor
    """

    def dictget(self, data: dict | list, path: list, default: Any = "") -> Any:
        """Navigate nested data structures using a path list.

        Safely retrieves values from deeply nested dictionaries or lists.

        Args:
            data: Nested dictionary or list structure
            path: List of keys/indices to navigate (e.g., ["person", "name", 0])
            default: Value to return if path doesn't exist

        Returns:
            The value at the specified path, or default if not found

        Example:
            >>> data = {"person": {"names": [{"given": "John"}]}}
            >>> self.dictget(data, ["person", "names", 0, "given"])
            'John'
        """
        value = data
        try:
            for key in path:
                value = value[key]
            return value  # noqa: TRY300
        except (KeyError, IndexError, TypeError):
            return default

    def export(self, contributor: Contributor) -> dict:
        """Export a Contributor instance to external format.

        Args:
            contributor: The Contributor instance to export

        Returns:
            dict: Data in the external format

        Raises:
            NotImplementedError: Subclasses must implement this method
        """
        raise NotImplementedError(f"{self.__class__.__name__} must implement export()")

    def import_data(
        self, data: dict, instance: ContributorT | None = None, save: bool = True
    ) -> ContributorT:
        """Import external format data into a Contributor instance.

        Args:
            data: External format data dictionary
            instance: Existing Contributor to update (creates new if None)
            save: Whether to save the instance to the database

        Returns:
            Contributor: The created or updated Contributor instance

        Raises:
            NotImplementedError: Subclasses must implement this method
        """
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement import_data()"
        )

    def validate(self, data: dict) -> bool:
        """Validate that data conforms to the expected format.

        Args:
            data: Data to validate

        Returns:
            bool: True if valid, False otherwise
        """
        return isinstance(data, dict)


class DataCiteTransform(BaseTransform[Contributor]):
    """Bidirectional transformation for DataCite Metadata Schema 4.4.

    Converts between Contributor objects and DataCite creator/contributor format.
    See: https://schema.datacite.org/meta/kernel-4.4/
    """

    def export(self, contributor: Contributor) -> dict:
        """Export Contributor to DataCite creator/contributor format.

        Args:
            contributor: Person or Organization instance

        Returns:
            dict: DataCite-formatted contributor metadata
        """
        data: dict[str, Any] = {
            "name": contributor.name,
            "nameType": (
                "Organizational"
                if isinstance(contributor, Organization)
                else "Personal"
            ),
        }

        identifiers = []
        if default_id := contributor.get_default_identifier():
            identifiers.append(
                {
                    "nameIdentifier": default_id.value,
                    "nameIdentifierScheme": notation(default_id.type),
                    "schemeURI": (
                        default_id.get_url() if hasattr(default_id, "get_url") else None
                    ),
                }
            )

        if identifiers:
            data["nameIdentifiers"] = identifiers

        if isinstance(contributor, Person):
            if hasattr(contributor, "given") and contributor.given:
                data["givenName"] = contributor.given
            if hasattr(contributor, "family") and contributor.family:
                data["familyName"] = contributor.family

            if affiliation := contributor.primary_affiliation():
                affiliations = [
                    {
                        "name": affiliation.organization.name,
                    }
                ]
                if ror_id := affiliation.organization.get_default_identifier():
                    affiliations[0]["affiliationIdentifier"] = ror_id.value
                    affiliations[0]["affiliationIdentifierScheme"] = "ROR"
                data["affiliation"] = affiliations

        return data

    def import_data(
        self, data: dict, instance: Contributor | None = None, save: bool = True
    ) -> Contributor:
        """Import DataCite creator/contributor data into a Contributor.

        Args:
            data: DataCite formatted contributor data
            instance: Existing Contributor to update (creates new if None)
            save: Whether to save to database

        Returns:
            Contributor: Created or updated instance
        """
        is_organization = data.get("nameType") == "Organizational"

        identifiers = data.get("nameIdentifiers") or []
        # DataCite names a scheme by its code, which is the identifier type's notation.
        types = (
            {
                notation(concept): concept
                for concept in collection_members(f"{IDENTIFIER_TYPES}/contributor")
            }
            if identifiers
            else {}
        )

        if instance is None:
            from fairdm.contributors.models import ContributorIdentifier

            for id_data in identifiers:
                concept = types.get(id_data.get("nameIdentifierScheme"))
                held = (
                    ContributorIdentifier.objects.filter(
                        type=concept,
                        value=normalise_identifier(
                            concept.uri, id_data.get("nameIdentifier") or ""
                        ),
                    ).first()
                    if concept
                    else None
                )
                if held is not None:
                    holder = held.related.get_real_instance()
                    if isinstance(holder, Organization) == is_organization:
                        instance = holder
                    break

        if instance is None:
            instance = Organization() if is_organization else Person()

        instance.name = data.get("name", "")

        if isinstance(instance, Person):
            instance.first_name = data.get("givenName", "")
            instance.last_name = data.get("familyName", "")

        if save:
            instance.save()

            from fairdm.contributors.models import ContributorIdentifier

            for id_data in identifiers:
                if concept := types.get(id_data.get("nameIdentifierScheme")):
                    ContributorIdentifier.objects.get_or_create(
                        type=concept,
                        value=normalise_identifier(
                            concept.uri, id_data.get("nameIdentifier") or ""
                        ),
                        defaults={"related": instance},
                    )

        return instance


class SchemaOrgTransform(BaseTransform[Contributor]):
    """Bidirectional transformation for Schema.org JSON-LD format.

    Converts between Contributor objects and Schema.org Person/Organization types.
    See: https://schema.org/Person and https://schema.org/Organization
    """

    def export(self, contributor: Contributor, include_email: bool = False) -> dict:
        """Export Contributor to Schema.org JSON-LD format.

        Args:
            contributor: Person or Organization instance
            include_email: Whether to write a person's email address. Off unless the
                caller asks, so a public page never publishes it by leaving a step out.

        Returns:
            dict: Schema.org formatted data
        """
        if isinstance(contributor, Person):
            data: dict[str, Any] = {
                "@type": "Person",
                "name": contributor.name,
            }

            if contributor.given:
                data["givenName"] = contributor.given
            if contributor.family:
                data["familyName"] = contributor.family

            if orcid := contributor.get_default_identifier():
                data["@id"] = f"https://orcid.org/{orcid.value}"

            if include_email and contributor.email:
                data["email"] = contributor.email

            if affiliation := contributor.primary_affiliation():
                data["affiliation"] = {
                    "@type": "Organization",
                    "name": affiliation.organization.name,
                }
                if ror_id := affiliation.organization.get_default_identifier():
                    data["affiliation"]["@id"] = (
                        f"https://ror.org/{RORTransform.clean_ror_id(ror_id.value)}"
                    )

        else:
            data = {
                "@type": "Organization",
                "name": contributor.name,
            }

            if ror := contributor.get_default_identifier():
                data["@id"] = f"https://ror.org/{RORTransform.clean_ror_id(ror.value)}"

        if getattr(contributor, "location", None) is not None:
            data["address"] = {
                "@type": "PostalAddress",
            }
            if contributor.city:  # type: ignore[attr-defined]
                data["address"]["addressLocality"] = contributor.city  # type: ignore[attr-defined]
            if contributor.country:  # type: ignore[attr-defined]
                data["address"]["addressCountry"] = str(contributor.country.code)  # type: ignore[attr-defined]
        elif hasattr(contributor, "city") and contributor.city:
            data["address"] = {
                "@type": "PostalAddress",
                "addressLocality": contributor.city,
            }
            if contributor.country:  # type: ignore[attr-defined]
                data["address"]["addressCountry"] = str(contributor.country.code)  # type: ignore[attr-defined]

        if contributor.profile:
            data["description"] = contributor.profile

        if contributor.links:
            data["url"] = (
                contributor.links[0]
                if isinstance(contributor.links, list)
                else contributor.links
            )

        return data

    def import_data(
        self, data: dict, instance: Contributor | None = None, save: bool = True
    ) -> Contributor:
        """Import Schema.org Person/Organization data into a Contributor.

        Args:
            data: Schema.org formatted data
            instance: Existing Contributor to update (creates new if None)
            save: Whether to save to database

        Returns:
            Contributor: Created or updated instance
        """
        is_organization = data.get("@type") == "Organization"

        if instance is None and (id_url := data.get("@id")):
            registry = (
                (ORCID, "orcid.org/")
                if "orcid.org/" in id_url
                else (ROR, "ror.org/")
                if "ror.org/" in id_url
                else None
            )
            if registry:
                holder = Contributor.objects.filter(
                    identifiers__type_id=registry[0],
                    identifiers__value=id_url.split(registry[1])[-1],
                ).first()
                if holder is not None:
                    holder = holder.get_real_instance()
                    if isinstance(holder, Organization) == is_organization:
                        instance = holder

        if instance is None:
            instance = Organization() if is_organization else Person()

        instance.name = data.get("name", "")

        if isinstance(instance, Person):
            instance.first_name = data.get("givenName", "")
            instance.last_name = data.get("familyName", "")
            if email := data.get("email"):
                instance.email = email

        if description := data.get("description"):
            instance.profile = description

        if url := data.get("url"):
            instance.links = [url] if isinstance(url, str) else url

        if save:
            instance.save()

            if id_url := data.get("@id"):
                from fairdm.contributors.models import ContributorIdentifier

                if "orcid.org/" in id_url:
                    orcid = id_url.split("orcid.org/")[-1]
                    ContributorIdentifier.objects.get_or_create(
                        type_id=ORCID,
                        value=orcid,
                        defaults={"related": instance},
                    )
                elif "ror.org/" in id_url:
                    ror = id_url.split("ror.org/")[-1]
                    ContributorIdentifier.objects.get_or_create(
                        type_id=ROR,
                        value=ror,
                        defaults={"related": instance},
                    )

        return instance


class CSLJSONTransform(BaseTransform[Contributor]):
    """Bidirectional transformation for CSL-JSON (Citation Style Language) format.

    Converts between Contributor objects and CSL-JSON author/contributor format.
    See: https://citeproc-js.readthedocs.io/en/latest/csl-json/markup.html
    """

    def export(self, contributor: Contributor) -> dict:
        """Export Contributor to CSL-JSON author format.

        Args:
            contributor: Contributor instance

        Returns:
            dict: CSL-JSON formatted author object
        """
        if isinstance(contributor, Person) and (
            contributor.given or contributor.family
        ):
            data = {
                "given": contributor.given or "",
                "family": contributor.family or "",
            }
        else:
            data = {
                "literal": contributor.name,
            }

        if (orcid := contributor.get_default_identifier()) and orcid.type_id == ORCID:
            data["ORCID"] = f"https://orcid.org/{orcid.value}"

        if isinstance(contributor, Person) and (
            affiliation := contributor.primary_affiliation()
        ):
            data["affiliation"] = [{"name": affiliation.organization.name}]

        return data

    def import_data(
        self, data: dict, instance: Contributor | None = None, save: bool = True
    ) -> Contributor:
        """Import CSL-JSON author data into a Contributor.

        Args:
            data: CSL-JSON formatted author data
            instance: Existing Contributor to update (creates new if None)
            save: Whether to save to database

        Returns:
            Contributor: Created or updated instance
        """
        is_person = "given" in data or "family" in data

        if instance is None and (orcid := data.get("ORCID")):
            orcid_value = (
                orcid.split("orcid.org/")[-1] if "orcid.org/" in orcid else orcid
            )
            holder = Contributor.objects.filter(
                identifiers__type_id=ORCID,
                identifiers__value=orcid_value,
            ).first()
            if holder is not None:
                holder = holder.get_real_instance()
                if isinstance(holder, Person) == is_person:
                    instance = holder

        if instance is None:
            instance = Person() if is_person else Organization()

        if isinstance(instance, Person):
            instance.first_name = data.get("given", "")
            instance.last_name = data.get("family", "")
        else:
            instance.name = data.get("literal", "")

        if save:
            instance.save()

            if orcid := data.get("ORCID"):
                from fairdm.contributors.models import ContributorIdentifier

                orcid_value = (
                    orcid.split("orcid.org/")[-1] if "orcid.org/" in orcid else orcid
                )
                ContributorIdentifier.objects.get_or_create(
                    type_id=ORCID,
                    value=orcid_value,
                    defaults={"related": instance},
                )

        return instance


class ORCIDTransform(BaseTransform[Person]):
    """Bidirectional transformation for ORCID Public API v3.0 data.

    Converts between Person objects and ORCID API response format.
    See: https://info.orcid.org/documentation/integration-guide/orcid-record/
    """

    @staticmethod
    def fetch_from_api(orcid_id: str) -> dict:
        """Fetch public data for a given ORCID ID from the ORCID Public API.

        Args:
            orcid_id: The ORCID identifier of the researcher

        Returns:
            dict: The JSON response from the ORCID API

        Raises:
            requests.RequestException: If the API request fails

        Example:
            data = ORCIDTransform.fetch_from_api("0000-0002-1825-0097")
        """
        import requests

        from ..services.registries import fetch_record

        data = fetch_record(
            f"https://pub.orcid.org/v3.0/{orcid_id}",
            headers={"Accept": "application/json"},
        )
        if data is None:
            raise requests.HTTPError(f"ORCID has no record {orcid_id}")
        return data

    def export(self, contributor: Contributor) -> dict:
        """Export Person to ORCID API format.

        Note: This creates a minimal ORCID-compatible structure for Person data.
        The full ORCID record has many more fields.

        Args:
            contributor: Person instance (Organizations not supported)

        Returns:
            dict: ORCID-formatted person data

        Raises:
            TypeError: If contributor is not a Person instance
        """
        if not isinstance(contributor, Person):
            msg = "ORCID export only supports Person instances"
            raise TypeError(msg)

        orcid = contributor.get_default_identifier()
        orcid_value = orcid.value if orcid and orcid.type_id == ORCID else None

        data = {
            "orcid-identifier": {
                "path": orcid_value,
            },
            "person": {
                "name": {
                    "credit-name": (
                        {"value": contributor.name} if contributor.name else None
                    ),
                    "given-names": (
                        {"value": contributor.first_name}
                        if contributor.first_name
                        else None
                    ),
                    "family-name": (
                        {"value": contributor.last_name}
                        if contributor.last_name
                        else None
                    ),
                },
                "biography": (
                    {"content": contributor.profile} if contributor.profile else None
                ),
            },
        }

        if contributor.alternative_names:
            data["person"]["other-names"] = {
                "other-name": [
                    {"content": name} for name in contributor.alternative_names
                ]
            }

        if contributor.links:
            data["person"]["researcher-urls"] = {
                "researcher-url": [
                    {"url": {"value": link}} for link in contributor.links
                ]
            }

        return data

    def import_data(
        self, data: dict, instance: Person | None = None, save: bool = True
    ) -> Person:
        """Import ORCID API data into a Person instance.

        Args:
            data: ORCID API response data
            instance: Existing Person to update (creates new if None)
            save: Whether to save to database

        Returns:
            Person: Created or updated Person instance
        """
        orcid = self.dictget(data, ["orcid-identifier", "path"])

        person = instance or Person()
        person.record_fetch(data)

        person.name = self.dictget(data, ["person", "name", "credit-name", "value"])
        person.first_name = self.dictget(
            data, ["person", "name", "given-names", "value"]
        )
        person.last_name = self.dictget(
            data, ["person", "name", "family-name", "value"]
        )

        if not person.name:
            person.name = f"{person.first_name} {person.last_name}".strip()

        person.profile = self.dictget(data, ["person", "biography", "content"])

        if other_names := self.dictget(
            data, ["person", "other-names", "other-name"], []
        ):
            person.alternative_names = [name["content"] for name in other_names]

        if links := self.dictget(
            data, ["person", "researcher-urls", "researcher-url"], []
        ):
            person.links = [link["url"]["value"] for link in links]

        if save:
            from django.db import transaction

            with transaction.atomic():
                person.save()
                if orcid:
                    ContributorIdentifier.objects.get_or_create(
                        type_id=ORCID,
                        value=orcid,
                        defaults={"related": person},
                    )

        return person

    @classmethod
    def update_or_create(
        cls, orcid: str, force: bool = False, **kwargs
    ) -> tuple[Person, bool]:
        """Update an existing Person or create a new one using ORCID data.

        Attempts to find a Person matching the provided kwargs or with an identifier
        value matching the given ORCID. If found and not recently synced (or force=True),
        updates the Person with latest ORCID API data. If not found, creates a new Person.

        Args:
            orcid: The ORCID identifier to fetch data for
            force: If True, always fetch and update from ORCID API
            **kwargs: Additional lookup parameters for finding an existing Person

        Returns:
            tuple: (Person object, created boolean)

        Example:
            person, created = ORCIDTransform.update_or_create("0000-0002-1825-0097")
        """
        from datetime import timedelta

        from django.db.models import Q
        from django.utils import timezone

        try:
            obj = Person.objects.get(Q(**kwargs) | Q(identifiers__value=orcid))
            if (
                force
                or not obj.last_synced
                or obj.last_synced < timezone.now().date() - timedelta(days=1)
            ):
                orcid_data = cls.fetch_from_api(orcid)
                person = cls().import_data(orcid_data, instance=obj, save=True)
            else:
                person = obj
            created = False
        except Person.DoesNotExist:
            orcid_data = cls.fetch_from_api(orcid)
            person = cls().import_data(orcid_data, save=True)
            created = True
        return person, created

    @classmethod
    def get_or_create(cls, orcid: str) -> tuple[Person, bool]:
        """Retrieve a Person instance matching the given ORCID.

        If no match is found, a Person instance is created by fetching data from
        the ORCID Public API.

        Args:
            orcid: The ORCID identifier to search for or create a Person with

        Returns:
            tuple: (Person instance, created boolean)

        Example:
            person, created = ORCIDTransform.get_or_create("0000-0002-1825-0097")
        """
        try:
            person = Person.objects.get(identifiers__value=orcid)
            created = False
        except Person.DoesNotExist:
            orcid_data = cls.fetch_from_api(orcid)
            person = cls().import_data(orcid_data, save=True)
            created = True
        return person, created


class RORTransform(BaseTransform[Organization]):
    """Bidirectional transformation for ROR (Research Organization Registry) API data.

    Converts between Organization objects and ROR API response format. Records are read in
    version 2 of ROR's schema.
    See: https://ror.readme.io/v2/docs/data-structure
    """

    @staticmethod
    def clean_ror_id(ror_id_or_link: str) -> str:
        """Extract ROR ID from URL or return as-is.

        Args:
            ror_id_or_link: ROR ID or full URL

        Returns:
            str: Clean ROR ID without URL prefix
        """
        cleaned = ror_id_or_link.strip()
        if cleaned.startswith("https://ror.org/"):
            return cleaned.split("/")[-1]
        return cleaned

    @staticmethod
    def fetch_from_api(ror_id: str) -> dict:
        """Fetch public data for a given ROR ID from the ROR API.

        Args:
            ror_id: The ROR identifier of the organization (URL or ID)

        Returns:
            dict: The JSON response from the ROR API

        Raises:
            requests.RequestException: If the API request fails

        Example:
            data = RORTransform.fetch_from_api("https://ror.org/00x0x0x")
        """
        import requests

        from ..services.registries import fetch_record

        clean_id = RORTransform.clean_ror_id(ror_id)
        data = fetch_record(f"https://api.ror.org/v2/organizations/{clean_id}")
        if data is None:
            raise requests.HTTPError(f"ROR has no record {ror_id}")
        return data

    def export(self, contributor: Contributor) -> dict:
        """Export Organization to ROR API format.

        Note: This creates a minimal ROR-compatible structure for Organization data.
        The full ROR record has many more fields.

        Args:
            contributor: Organization instance (Person not supported)

        Returns:
            dict: ROR-formatted organization data

        Raises:
            TypeError: If contributor is not an Organization instance
        """
        if not isinstance(contributor, Organization):
            msg = "ROR export only supports Organization instances"
            raise TypeError(msg)

        ror = contributor.get_default_identifier()
        ror_value = ror.value if ror and ror.type_id == ROR else None
        # The stored value is a bare identifier or already the full address.
        ror_url = (
            f"https://ror.org/{self.clean_ror_id(ror_value)}" if ror_value else None
        )

        data: dict[str, Any] = {
            "id": ror_url,
            "name": contributor.name,
        }

        if contributor.alternative_names:
            data["aliases"] = [
                name for name in contributor.alternative_names if len(name) > 5
            ]
            data["acronyms"] = [
                name for name in contributor.alternative_names if len(name) <= 5
            ]

        addresses = []
        if hasattr(contributor, "city") and contributor.city:
            address: dict[str, Any] = {"city": contributor.city}

            if (location := getattr(contributor, "location", None)) is not None:
                address["lat"] = location.y
                address["lng"] = location.x

            addresses.append(address)

        if addresses:
            data["addresses"] = addresses

        if hasattr(contributor, "country") and contributor.country:
            data["country"] = {
                "country_code": str(contributor.country.code),
            }

        links = list(contributor.links) if contributor.links else []
        data["links"] = links

        return data

    def import_data(
        self, data: dict, instance: Organization | None = None, save: bool = True
    ) -> Organization:
        """Import ROR API data into an Organization instance.

        Args:
            data: ROR API response data
            instance: Existing Organization to update (creates new if None)
            save: Whether to save to database

        Returns:
            Organization: Created or updated Organization instance
        """
        ror_id = (
            self.dictget(data, ["id"]).split("/")[-1]
            if self.dictget(data, ["id"])
            else None
        )

        org = instance or Organization()
        org.record_fetch(data)
        org.name = self.display_name(data)
        names = self.dictget(data, ["names"], [])
        org.alternative_names = [
            n["value"]
            for kind in ("alias", "acronym")
            for n in names
            if kind in n["types"]
        ]
        self.import_location(data, org)

        if links := [link["value"] for link in self.dictget(data, ["links"], [])]:
            org.links = links

        if save:
            org.save()
            if ror_id:
                ContributorIdentifier.objects.get_or_create(
                    type_id=ROR,
                    value=ror_id,
                    defaults={"related": org},
                )

        return org

    def display_name(self, data: dict) -> str:
        """Return the name ROR displays for the organization in a ROR record.

        Args:
            data: ROR API response data

        Returns:
            str: The display name, or an empty string when the record has none
        """
        names = self.dictget(data, ["names"], [])
        return next((n["value"] for n in names if "ror_display" in n["types"]), "")

    def import_location(self, data: dict, org: Organization) -> None:
        """Set the organization's city, country and location from a ROR record.

        Nothing is changed when the record names no place.

        Args:
            data: ROR API response data
            org: The Organization to update; it is not saved
        """
        place = self.dictget(data, ["locations", 0, "geonames_details"], {})
        if not place:
            return
        org.city = place.get("name") or ""
        org.country = place.get("country_code") or ""
        lat, lng = place.get("lat"), place.get("lng")
        if lat is not None and lng is not None:
            org.location = Point(float(lng), float(lat), srid=4326)

    @classmethod
    def update_or_create(
        cls, ror_id: str, force: bool = False, **kwargs
    ) -> tuple[Organization, bool]:
        """Update an existing Organization or create a new one using ROR data.

        Attempts to find an Organization matching the provided kwargs or with an
        identifier value matching the given ROR ID. If found and not recently synced
        (or force=True), updates the Organization with latest ROR API data. An
        Organization whose place does not follow ROR is returned as it is. If not
        found, creates a new Organization.

        Args:
            ror_id: The ROR identifier to fetch data for
            force: If True, always fetch and update from ROR API
            **kwargs: Additional lookup parameters for finding an existing Organization

        Returns:
            tuple: (Organization object, created boolean)

        Example:
            org, created = RORTransform.update_or_create("https://ror.org/00x0x0x")
        """
        from datetime import timedelta

        from django.db.models import Q
        from django.utils import timezone

        clean_id = cls.clean_ror_id(ror_id)
        try:
            obj = Organization.objects.get(Q(**kwargs) | Q(identifiers__value=clean_id))
            if obj.ror_sync and (
                force
                or not obj.last_synced
                or obj.last_synced < timezone.now().date() - timedelta(days=1)
            ):
                ror_data = cls.fetch_from_api(clean_id)
                org = cls().import_data(ror_data, instance=obj, save=True)
            else:
                org = obj
            created = False
        except Organization.DoesNotExist:
            ror_data = cls.fetch_from_api(clean_id)
            org = cls().import_data(ror_data, save=True)
            created = True
        return org, created

    @classmethod
    def get_or_create(cls, ror_id: str) -> tuple[Organization, bool]:
        """Retrieve an Organization instance matching the given ROR ID.

        If no match is found, an Organization instance is created by fetching data
        from the ROR API.

        Args:
            ror_id: The ROR identifier to search for or create an Organization with

        Returns:
            tuple: (Organization instance, created boolean)

        Example:
            org, created = RORTransform.get_or_create("https://ror.org/00x0x0x")
        """
        clean_id = cls.clean_ror_id(ror_id)

        try:
            org = Organization.objects.get(identifiers__value=clean_id)
            created = False
        except Organization.DoesNotExist:
            ror_data = cls.fetch_from_api(clean_id)
            org = cls().import_data(ror_data, save=True)
            created = True
        return org, created


def contributor_to_datacite(contributor: Contributor) -> dict:
    """Export contributor as DataCite JSON.

    Args:
        contributor: The person or organization.

    Returns:
        The contributor in DataCite JSON.
    """
    return DataCiteTransform().export(contributor)


def contributor_to_schema_org(
    contributor: Contributor, include_email: bool = False
) -> dict:
    """Export contributor as Schema.org JSON-LD.

    Args:
        contributor: The person or organization.
        include_email: Whether to write a person's email address.

    Returns:
        The contributor in Schema.org JSON-LD, without an email address unless asked.
    """
    return SchemaOrgTransform().export(contributor, include_email=include_email)


def contributor_to_csljson(contributor: Contributor) -> dict:
    """Export contributor as CSL-JSON.

    Args:
        contributor: The person or organization.

    Returns:
        The contributor in CSL-JSON.
    """
    return CSLJSONTransform().export(contributor)


def csljson_to_contributor(data: dict, save: bool = True) -> Contributor:
    """Import CSL-JSON data as Contributor.

    Args:
        data: The contributor in CSL-JSON.
        save: Whether to save the contributor.

    Returns:
        The contributor.
    """
    return CSLJSONTransform().import_data(data, save=save)
