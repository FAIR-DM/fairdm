"""Factories for the demo models, with examples of common factory patterns.

This module demonstrates best practices for creating test factories in FairDM
portals using factory_boy. These factories are used in tests and for generating
fixture data.

## Factory Patterns

1. **DatasetFactory Usage**: Creating datasets with CC BY 4.0 default license
2. **DatasetIdentifier**: Adding DOIs and other identifiers to datasets
3. **DatasetLiteratureRelation**: Linking datasets with publications
4. **Metadata Creation**: Adding descriptions, dates, and other metadata
5. **Sample/Measurement**: Creating related samples and measurements

## Quick Reference

**Creating a Dataset with License**:
```python
from tests.factories import DatasetFactory
from licensing.models import License

# Uses CC BY 4.0 by default
dataset = DatasetFactory()

# Specify different license
cc0 = License.objects.get(name="CC0 1.0")
dataset = DatasetFactory(license=cc0)
```


**Linking Literature**:
```python
from tests.factories import (
    DatasetFactory,
    DatasetLiteratureRelationFactory,
    LiteratureItemFactory,
)

dataset = DatasetFactory()
paper = LiteratureItemFactory(title="XRF Analysis Methods", year=2024)

# Link with DataCite relationship type
relation = DatasetLiteratureRelationFactory(
    dataset=dataset, literature_item=paper, relationship_type="IsDocumentedBy"
)
```

## See Also

- Developer Guide > Testing > Factory Best Practices
- Developer Guide > Testing > Fixture Generation
- specs/004-core-datasets/quickstart.md
"""

import factory

from fairdm.contrib.contributors.models import Affiliation, Organization, Person
from fairdm.factories import MeasurementFactory, SampleFactory

from .models import (
    CustomParentSample,
    CustomSample,
    ExampleMeasurement,
    ICP_MS_Measurement,
    RockSample,
    SoilSample,
    WaterSample,
    XRFMeasurement,
)


class CustomParentSampleFactory(SampleFactory):
    """Basic sample factory demonstrating minimal configuration.

    This is the simplest factory pattern - just specify fake data for
    your custom fields. The parent SampleFactory handles all base fields
    (name, uuid, dataset, project, etc.).
    """

    char_field = factory.Faker("word")

    class Meta:
        model = CustomParentSample


class CustomSampleFactory(SampleFactory):
    """Comprehensive sample factory showing all common field types.

    This factory demonstrates how to use Faker providers for different
    Django field types. Use this as a reference when creating factories
    for your own sample models.
    """

    char_field = factory.Faker("word")
    text_field = factory.Faker("text")
    integer_field = factory.Faker("random_int")
    big_integer_field = factory.Faker("random_int")
    positive_integer_field = factory.Faker("random_int")
    positive_small_integer_field = factory.Faker("random_int")
    small_integer_field = factory.Faker("random_int")
    boolean_field = factory.Faker("boolean")
    date_field = factory.Faker("date")
    date_time_field = factory.Faker("date_time")
    time_field = factory.Faker("time")
    decimal_field = factory.Faker(
        "pydecimal", left_digits=3, right_digits=2, positive=True
    )
    float_field = factory.Faker("random_int")

    class Meta:
        model = CustomSample


class ExampleMeasurementFactory(MeasurementFactory):
    """Measurement factory demonstrating measurement-specific patterns.

    Measurement factories inherit from MeasurementFactory which provides
    base fields. Always ensure measurements are linked to samples.
    """

    char_field = factory.Faker("word")
    text_field = factory.Faker("text")
    integer_field = factory.Faker("random_int")
    big_integer_field = factory.Faker("random_int")
    positive_integer_field = factory.Faker("random_int")
    positive_small_integer_field = factory.Faker("random_int")
    small_integer_field = factory.Faker("random_int")
    boolean_field = factory.Faker("boolean")
    date_field = factory.Faker("date")
    date_time_field = factory.Faker("date_time")
    time_field = factory.Faker("time")
    decimal_field = factory.Faker(
        "pydecimal", left_digits=3, right_digits=2, positive=True
    )
    float_field = factory.Faker("random_int")

    class Meta:
        model = ExampleMeasurement


class XRFMeasurementFactory(MeasurementFactory):
    """Factory for XRFMeasurement, an X-ray fluorescence (XRF) spectroscopy measurement.

    ``element`` and ``concentration_ppm`` are required (non-null) fields on the model, so the
    factory always supplies them.
    """

    element = factory.Faker(
        "random_element", elements=["Si", "Al", "Fe", "Ca", "Mg", "K"]
    )
    concentration_ppm = factory.Faker(
        "pydecimal", left_digits=8, right_digits=2, positive=True
    )

    class Meta:
        model = XRFMeasurement


class ICP_MS_MeasurementFactory(MeasurementFactory):
    """Factory for ICP_MS_Measurement, an ICP mass spectrometry measurement.

    ``isotope`` and ``counts_per_second`` are required (non-null) fields on the model, so the
    factory always supplies them.
    """

    isotope = factory.Faker(
        "random_element", elements=["207Pb", "206Pb", "238U", "235U", "87Sr"]
    )
    counts_per_second = factory.Faker(
        "pydecimal", left_digits=13, right_digits=2, positive=True
    )

    class Meta:
        model = ICP_MS_Measurement


class RockSampleFactory(SampleFactory):
    """Factory for RockSample demonstrating geological sample data patterns.

    This factory shows how to create rock samples with realistic test data
    for geological studies. Used in tests and demo data generation.

    See: Developer Guide > Testing > Sample Factories
    """

    rock_type = factory.Faker(
        "random_element", elements=["igneous", "sedimentary", "metamorphic"]
    )
    mineral_content = factory.Faker(
        "random_element",
        elements=[
            "Quartz, Feldspar, Mica",
            "Calcite, Dolomite",
            "Olivine, Pyroxene",
            "Chlorite, Garnet, Staurolite",
        ],
    )
    weight_grams = factory.Faker(
        "pyfloat",
        left_digits=3,
        right_digits=2,
        positive=True,
        min_value=10,
        max_value=999,
    )
    collection_date = factory.Faker("date_between", start_date="-2y", end_date="today")
    hardness_mohs = factory.Faker(
        "pydecimal",
        left_digits=1,
        right_digits=1,
        positive=True,
        min_value=1,
        max_value=10,
    )

    class Meta:
        model = RockSample


class WaterSampleFactory(SampleFactory):
    """Factory for WaterSample demonstrating water quality measurement patterns.

    This factory creates water samples with realistic environmental monitoring
    data. Used in tests and for generating demo datasets.

    See: Developer Guide > Testing > Sample Factories
    """

    water_source = factory.Faker(
        "random_element",
        elements=["river", "lake", "groundwater", "ocean", "stream", "pond"],
    )
    temperature_celsius = factory.Faker(
        "pyfloat", left_digits=2, right_digits=1, min_value=0.1, max_value=35
    )
    ph_level = factory.Faker(
        "pydecimal", left_digits=1, right_digits=2, min_value=4, max_value=10
    )
    turbidity_ntu = factory.Faker(
        "pyfloat", left_digits=2, right_digits=1, min_value=0.1, max_value=100
    )
    dissolved_oxygen_mg_l = factory.Faker(
        "pyfloat", left_digits=2, right_digits=2, min_value=0.1, max_value=15
    )
    conductivity_us_cm = factory.Faker(
        "pyfloat", left_digits=4, right_digits=1, min_value=10, max_value=2000
    )

    class Meta:
        model = WaterSample


class SoilSampleFactory(SampleFactory):
    """Factory for SoilSample demonstrating component-specific field configuration.

    See: Developer Guide > Testing > Sample Factories
    """

    soil_type = factory.Faker(
        "random_element",
        elements=["clay", "sand", "silt", "loam", "peat"],
    )
    # left_digits=2: max_value=14 needs two integer digits or Faker's pydecimal raises.
    ph_level = factory.Faker(
        "pydecimal", left_digits=2, right_digits=2, min_value=0, max_value=14
    )
    organic_matter_percent = factory.Faker(
        "pyfloat", left_digits=2, right_digits=1, min_value=0.1, max_value=25
    )
    texture = factory.Faker("random_element", elements=["fine", "medium", "coarse"])
    moisture_content = factory.Faker(
        "pyfloat", left_digits=2, right_digits=1, min_value=0.1, max_value=100
    )
    depth_cm = factory.Faker("random_int", min=0, max=200)

    class Meta:
        model = SoilSample


class PersonFactory(factory.django.DjangoModelFactory):
    """Factory for Person (AUTH_USER_MODEL) demonstrating claimed/unclaimed patterns.

    FairDM uses Person as AUTH_USER_MODEL. There are two patterns:
    1. Claimed users (email + password) for interactive portal access
    2. Unclaimed contributors (name-only) for provenance tracking

    See: docs/developers/reference/people-and-accounts/contributor-models.md
    """

    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    email = factory.LazyAttribute(
        lambda obj: f"{obj.first_name.lower()}.{obj.last_name.lower()}@example.com"
    )
    is_active = True

    class Meta:
        model = Person

    @factory.post_generation
    def set_password(obj, create, extracted, **kwargs):
        """Set a usable password for claimed users."""
        if not create:
            return
        obj.set_password("password123")
        obj.save()


class UnclaimedPersonFactory(factory.django.DjangoModelFactory):
    """Factory for unclaimed Person instances (provenance-only records).

    Unclaimed persons have:
    - No email address (email=None)
    - No usable password
    - is_active=False

    These are used when attributing work to someone without creating
    their portal account.
    """

    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    email = None
    is_active = False

    class Meta:
        model = Person


class OrganizationFactory(factory.django.DjangoModelFactory):
    """Factory for Organization demonstrating organizational structures.

    Organizations can have:
    - ROR identifiers for institutional lookup
    - Parent-child hierarchies
    - Member affiliations with type-based permissions

    See: docs/developers/reference/people-and-accounts/contributor-models.md
    """

    name = factory.Faker("company")
    location = factory.Faker("city")

    class Meta:
        model = Organization


class AffiliationFactory(factory.django.DjangoModelFactory):
    """Factory for Affiliation demonstrating membership patterns.

    Affiliation type field determines permissions:
    - PENDING (0): Awaiting verification
    - MEMBER (1): Regular member
    - ADMIN (2): Administrative access
    - OWNER (3): Full control + manage_organization permission (derived from OWNER affiliation)

    Example usage:
        # Create regular member
        affiliation = AffiliationFactory(type=Affiliation.MembershipType.MEMBER)

        # Create organization owner
        owner_affiliation = AffiliationFactory(
            type=Affiliation.MembershipType.OWNER,
            is_primary=True
        )
    """

    person = factory.SubFactory(PersonFactory)
    organization = factory.SubFactory(OrganizationFactory)
    type = 1  # Affiliation.MembershipType.MEMBER
    is_primary = False

    class Meta:
        model = Affiliation
