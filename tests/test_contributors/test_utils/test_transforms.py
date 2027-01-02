"""Tests for the contributor data transforms."""

import pytest

from fairdm.contributors.models import ContributorIdentifier, Organization
from fairdm.contributors.utils.transforms import (
    CSLJSONTransform,
    DataCiteTransform,
    ORCIDTransform,
    RORTransform,
    SchemaOrgTransform,
)
from fairdm.core.vocabularies import IDENTIFIER_TYPES
from fairdm.factories import AffiliationFactory


@pytest.mark.django_db
class TestDataCitePersonExport:
    def test_datacite_export_person_basic(self, person):
        transform = DataCiteTransform()
        datacite_data = transform.export(person)

        assert datacite_data["name"] == person.name
        assert datacite_data["nameType"] == "Personal"

    def test_datacite_export_person_with_orcid(self, person, orcid_identifier):
        transform = DataCiteTransform()
        datacite_data = transform.export(person)

        (orcid_id,) = datacite_data["nameIdentifiers"]
        assert orcid_id["nameIdentifier"] == orcid_identifier.value
        assert orcid_id["nameIdentifierScheme"] == "ORCID"

    def test_datacite_export_person_with_affiliation(
        self, person, organization, ror_identifier
    ):
        AffiliationFactory(person=person, organization=organization, is_primary=True)

        datacite_data = DataCiteTransform().export(person)

        (affiliation,) = datacite_data["affiliation"]
        assert affiliation["name"] == organization.name
        assert affiliation["affiliationIdentifier"] == ror_identifier.value
        assert affiliation["affiliationIdentifierScheme"] == "ROR"

    def test_datacite_import_creates_person(self):
        transform = DataCiteTransform()
        datacite_data = {
            "name": "Doe, Jane",
            "givenName": "Jane",
            "familyName": "Doe",
            "nameType": "Personal",
            "nameIdentifiers": [
                {
                    "nameIdentifier": "0000-0002-1234-5678",
                    "nameIdentifierScheme": "ORCID",
                }
            ],
        }

        person = transform.import_data(datacite_data)

        assert person.first_name == "Jane"
        assert person.last_name == "Doe"
        assert "Doe" in person.name and "Jane" in person.name


@pytest.mark.django_db
class TestSchemaOrgOrganizationExport:
    def test_schema_org_export_organization_basic(self, organization):
        transform = SchemaOrgTransform()
        schema_org_data = transform.export(organization)

        assert schema_org_data["@type"] == "Organization"
        assert schema_org_data["name"] == organization.name

    def test_schema_org_export_organization_with_ror(
        self, organization, ror_identifier
    ):
        transform = SchemaOrgTransform()
        schema_org_data = transform.export(organization)

        assert "@id" in schema_org_data
        assert ror_identifier.value in schema_org_data["@id"]

    def test_schema_org_export_does_not_double_the_address_of_a_stored_link(
        self, organization
    ):
        ContributorIdentifier.objects.create(
            related=organization,
            type_id=f"{IDENTIFIER_TYPES}/ror",
            value="https://ror.org/04z8jg394",
        )

        data = SchemaOrgTransform().export(organization)

        assert data["@id"] == "https://ror.org/04z8jg394"

    def test_schema_org_import_creates_organization(self):
        transform = SchemaOrgTransform()
        schema_org_data = {
            "@type": "Organization",
            "name": "University of Example",
            "identifier": "https://ror.org/02nr0ka47",
        }

        org = transform.import_data(schema_org_data)

        assert org.name == "University of Example"
        assert isinstance(org, Organization)


@pytest.mark.django_db
class TestCSLJSONExport:
    def test_csl_json_export_person(self, person):
        transform = CSLJSONTransform()
        csl_data = transform.export(person)

        assert "family" in csl_data
        assert csl_data["family"] == person.last_name
        assert "given" in csl_data
        assert csl_data["given"] == person.first_name


@pytest.mark.django_db
class TestORCIDRoundTrip:
    def test_orcid_export_person(self, person, orcid_identifier):
        transform = ORCIDTransform()
        orcid_data = transform.export(person)

        assert orcid_data["orcid-identifier"]["path"] == orcid_identifier.value
        assert orcid_data["person"]["name"]["given-names"] == {
            "value": person.first_name
        }
        assert orcid_data["person"]["name"]["family-name"] == {
            "value": person.last_name
        }

    def test_orcid_import_person(self):
        transform = ORCIDTransform()
        orcid_api_data = {
            "person": {
                "name": {
                    "given-names": {"value": "John"},
                    "family-name": {"value": "Smith"},
                },
            },
        }

        person = transform.import_data(orcid_api_data)

        assert person.first_name == "John"
        assert person.last_name == "Smith"


@pytest.mark.django_db
class TestRORRoundTrip:
    def test_ror_export_organization(self, organization):
        ContributorIdentifier.objects.create(
            related=organization,
            type_id=f"{IDENTIFIER_TYPES}/ror",
            value="04z8jg394",
        )

        ror_data = RORTransform().export(organization)

        assert ror_data["name"] == organization.name
        assert ror_data["id"] == "https://ror.org/04z8jg394"

    def test_ror_export_does_not_double_the_address_of_a_stored_link(
        self, organization
    ):
        ContributorIdentifier.objects.create(
            related=organization,
            type_id=f"{IDENTIFIER_TYPES}/ror",
            value="https://ror.org/04z8jg394",
        )

        assert RORTransform().export(organization)["id"] == "https://ror.org/04z8jg394"

    def test_ror_import_organization(self, recorded):
        org = RORTransform().import_data(recorded("ror-record"))

        assert isinstance(org, Organization)
        assert org.name == "GFZ Helmholtz Centre for Geosciences"
        assert org.city == "Potsdam"
        assert org.country.code == "DE"
        assert org.location.y == pytest.approx(52.39886)
        assert org.location.x == pytest.approx(13.06566)
        assert (
            org.identifiers.get(type_id=f"{IDENTIFIER_TYPES}/ror").value == "04z8jg394"
        )

    def test_ror_import_reads_other_names_and_links(self, recorded):
        org = RORTransform().import_data(recorded("ror-record"), save=False)

        assert org.alternative_names == [
            "Helmholtz Centre Potsdam - GFZ German Research Centre for Geosciences",
            "Helmholtz-Zentrum Potsdam - Deutsches GeoForschungsZentrum GFZ",
            "GFZ",
        ]
        assert org.links == [
            "https://www.gfz.de",
            "https://en.wikipedia.org/wiki/GFZ_Helmholtz_Centre_for_Geosciences",
        ]

    def test_ror_import_without_a_location_leaves_it_empty(self, recorded):
        body = recorded("ror-record")
        body["locations"] = []

        org = RORTransform().import_data(body, save=False)

        assert not org.city
        assert not org.country
        assert org.location is None

    def test_ror_import_keeps_links_the_record_does_not_give(self, recorded):
        body = recorded("ror-record")
        body["links"] = []
        org = Organization(links=["https://example.org"])

        RORTransform().import_data(body, instance=org, save=False)

        assert org.links == ["https://example.org"]

    def test_ror_import_of_a_place_without_coordinates_sets_no_location(self, recorded):
        body = recorded("ror-record")
        place = body["locations"][0]["geonames_details"]
        place["lat"] = place["lng"] = None

        org = RORTransform().import_data(body, save=False)

        assert org.city == "Potsdam"
        assert org.country.code == "DE"
        assert org.location is None

    def test_ror_fetch_asks_for_the_version_2_record(self, registry_network, recorded):
        address = "https://api.ror.org/v2/organizations/04z8jg394"
        registry_network.answer(address, recorded("ror-record"))

        RORTransform.fetch_from_api("https://ror.org/04z8jg394")

        assert [call.url for call in registry_network.calls] == [address]


@pytest.mark.django_db
class TestRORUpdateKeepsAPlaceSetByHand:
    # FS-005 US-13: no way of refreshing from ROR overwrites a place set by hand
    def test_an_organization_that_does_not_follow_ror_keeps_its_place_when_forced(
        self, registry_network, recorded, organization
    ):
        ContributorIdentifier.objects.create(
            related=organization,
            type_id=f"{IDENTIFIER_TYPES}/ror",
            value="04z8jg394",
        )
        organization.city = "Hand Town"
        organization.ror_sync = False
        organization.save()
        registry_network.answer(
            "https://api.ror.org/v2/organizations/04z8jg394", recorded("ror-record")
        )

        held, created = RORTransform.update_or_create(
            "https://ror.org/04z8jg394", force=True
        )

        assert created is False
        held.refresh_from_db()
        assert held.city == "Hand Town"
        assert registry_network.calls == []


@pytest.mark.django_db
class TestTransformValidation:
    def test_a_mapping_is_valid_and_anything_else_is_not(self):
        transform = DataCiteTransform()

        assert transform.validate({"name": "Doe, Jane", "nameType": "Personal"}) is True
        assert transform.validate(["Doe, Jane"]) is False


@pytest.mark.django_db
class TestAnIdentifierStaysWithItsHolder:
    """Importing a record never takes an identifier from the contributor holding it."""

    def test_datacite_import_reuses_the_holder(self, person, orcid_identifier):
        data = {
            "name": "Someone Else",
            "nameType": "Personal",
            "nameIdentifiers": [
                {
                    "nameIdentifier": orcid_identifier.value,
                    "nameIdentifierScheme": "ORCID",
                }
            ],
        }

        imported = DataCiteTransform().import_data(data)

        assert imported.pk == person.pk
        orcid_identifier.refresh_from_db()
        assert orcid_identifier.related_id == person.pk

    def test_datacite_import_into_another_contributor_leaves_the_identifier(
        self, person, orcid_identifier
    ):
        from fairdm.factories import PersonFactory

        other = PersonFactory()
        data = {
            "name": other.name,
            "nameType": "Personal",
            "nameIdentifiers": [
                {
                    "nameIdentifier": orcid_identifier.value,
                    "nameIdentifierScheme": "ORCID",
                }
            ],
        }

        DataCiteTransform().import_data(data, instance=other)

        orcid_identifier.refresh_from_db()
        assert orcid_identifier.related_id == person.pk

    def test_schema_org_import_reuses_the_holder(self, person, orcid_identifier):
        data = {
            "@type": "Person",
            "name": "Someone Else",
            "@id": f"https://orcid.org/{orcid_identifier.value}",
        }

        imported = SchemaOrgTransform().import_data(data)

        assert imported.pk == person.pk

    def test_schema_org_import_into_another_contributor_leaves_the_identifier(
        self, person, orcid_identifier
    ):
        from fairdm.factories import PersonFactory

        other = PersonFactory()
        data = {
            "@type": "Person",
            "name": other.name,
            "@id": f"https://orcid.org/{orcid_identifier.value}",
        }

        SchemaOrgTransform().import_data(data, instance=other)

        orcid_identifier.refresh_from_db()
        assert orcid_identifier.related_id == person.pk

    def test_csl_import_into_another_contributor_leaves_the_identifier(
        self, person, orcid_identifier
    ):
        from fairdm.factories import PersonFactory

        other = PersonFactory()
        data = {"given": "A", "family": "B", "ORCID": orcid_identifier.value}

        CSLJSONTransform().import_data(data, instance=other)

        orcid_identifier.refresh_from_db()
        assert orcid_identifier.related_id == person.pk

    def test_datacite_import_finds_a_holder_stored_with_a_bare_ror_id(
        self, organization
    ):
        from fairdm.core.vocabularies import ROR

        ContributorIdentifier.objects.create(
            related=organization, type_id=ROR, value="02nr0ka47"
        )
        data = {
            "name": "Renamed",
            "nameType": "Organizational",
            "nameIdentifiers": [
                {
                    "nameIdentifier": "https://ror.org/02nr0ka47",
                    "nameIdentifierScheme": "ROR",
                }
            ],
        }

        imported = DataCiteTransform().import_data(data)

        assert imported.pk == organization.pk

    def test_a_record_of_the_other_kind_leaves_the_holder_alone(
        self, person, orcid_identifier
    ):
        data = {
            "name": "An Institute",
            "nameType": "Organizational",
            "nameIdentifiers": [
                {
                    "nameIdentifier": orcid_identifier.value,
                    "nameIdentifierScheme": "ORCID",
                }
            ],
        }

        imported = DataCiteTransform().import_data(data)

        assert imported.pk != person.pk
        orcid_identifier.refresh_from_db()
        assert orcid_identifier.related_id == person.pk
