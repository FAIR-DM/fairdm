"""The fields guide's claims hold: each value it quotes and each result it promises.

Checks ``docs/portal-developers/guides/fields.md`` against the example's
``guides/fields.py``, its sediment sample and its vocabulary.
"""

import datetime
from decimal import Decimal
from pathlib import Path

import pytest
from django.contrib.auth.models import AnonymousUser
from django.contrib.gis.geos import Point
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import RequestFactory
from guides.fields import (
    A_FULL_DATE,
    A_YEAR,
    A_YEAR_AND_MONTH,
    FieldReadingConfig,
    clay_samples,
    date_the_sample,
    describe_as_clay,
    give_the_depth_in_centimetres,
    grain_sizes_nearest_the_site,
    place_the_sample,
    samples_collected_since_1990,
    samples_in_the_box,
    samples_within_5_km,
)
from quantityfield.units import ureg
from sediments.factories import GrainSizeMeasurementFactory, SedimentSampleFactory
from sediments.models import SEDIMENT_TEXTURE, SedimentSample

from fairdm.core.measurement.config import BaseMeasurementConfiguration
from fairdm.core.sample.config import BaseSampleConfiguration
from fairdm.db import models
from fairdm.factories import DatasetFactory, ProjectFactory
from fairdm.registry import registry
from fairdm.utils.choices import Visibility

Concept = SedimentSample._meta.get_field("texture").related_model
PAGE = (Path(__file__).resolve().parents[2] / "guides" / "fields.md").read_text(
    encoding="utf-8"
)


def public_dataset():
    """A published dataset in a public project, which anyone may open."""
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    return DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=True)


class TestNumbersWithUnits:
    """A depth is stored in metres, whatever unit it is given in."""

    @pytest.mark.django_db
    def test_a_depth_of_120_centimetres_reads_back_as_1_2_metres(self):
        depth = give_the_depth_in_centimetres(SedimentSampleFactory())

        assert depth.magnitude == pytest.approx(1.2)
        assert str(depth.units) == "meter"
        assert "# 1.2 meter" in (
            Path(__file__).resolve().parents[1] / "guides" / "fields.py"
        ).read_text(encoding="utf-8")
        assert "120 centimetres reads back as 1.2 metres" in PAGE

    @pytest.mark.django_db
    def test_a_plain_number_is_taken_to_be_in_metres(self):
        sample = SedimentSampleFactory(depth=2)
        sample.refresh_from_db()

        assert sample.depth == 2 * ureg.meter

    @pytest.mark.django_db
    def test_the_validator_compares_the_number_in_metres(self):
        sample = SedimentSampleFactory.build(depth=-10 * ureg.centimeter)

        with pytest.raises(ValidationError) as error:
            sample.full_clean(exclude=["dataset", "status"])

        assert "depth" in error.value.message_dict

    @pytest.mark.django_db
    def test_the_api_returns_the_depth_as_a_value_and_a_unit(self, client):
        SedimentSampleFactory(dataset=public_dataset(), depth=1.2)

        response = client.get("/api/v1/samples/sediment-samples/")

        assert response.json()["results"][0]["depth"] == {
            "value": 1.2,
            "unit": "meter",
        }
        assert '`{"value": 1.2, "unit": "meter"}`' in PAGE

    def test_fairdm_has_five_quantity_fields(self):
        names = [name for name in models.__all__ if name.endswith("QuantityField")]

        assert sorted(names) == [
            "BigIntegerQuantityField",
            "DecimalQuantityField",
            "IntegerQuantityField",
            "PositiveIntegerQuantityField",
            "QuantityField",
        ]
        assert "[five quantity fields]" in PAGE


class TestDatesKnownInPart:
    """A collection date keeps the precision it was given."""

    @pytest.mark.django_db
    @pytest.mark.parametrize(
        ("given", "parts"),
        [
            (A_YEAR, (1987, None, None, "year")),
            (A_YEAR_AND_MONTH, (1987, 6, None, "month")),
            (A_FULL_DATE, (1987, 6, 14, "day")),
        ],
    )
    def test_a_date_reads_back_at_the_precision_it_was_given(self, given, parts):
        date = date_the_sample(SedimentSampleFactory(), given)

        assert (date.year, date.month, date.day, date.precision) == parts

    @pytest.mark.django_db
    def test_filters_take_the_same_strings(self):
        later = SedimentSampleFactory(collected_on="1994-02")
        SedimentSampleFactory(collected_on="1987")

        assert list(samples_collected_since_1990()) == [later]

    @pytest.mark.django_db
    def test_a_python_date_is_refused(self):
        with pytest.raises((TypeError, ValueError)), transaction.atomic():
            SedimentSampleFactory(collected_on=datetime.date(1987, 6, 14))


class TestTermsFromAVocabulary:
    """The texture holds one term of the sediment texture vocabulary."""

    @pytest.mark.django_db
    def test_a_term_reads_back_as_its_address_and_its_label(self):
        sample = SedimentSampleFactory()

        assert describe_as_clay(sample) == (
            "https://vocab.example.org/sediment-texture/clay",
            "Clay",
        )
        assert list(clay_samples()) == [sample]
        assert SEDIMENT_TEXTURE == "https://vocab.example.org/sediment-texture"

    @pytest.mark.django_db
    def test_a_term_from_another_vocabulary_is_refused(self):
        other = Concept.objects.exclude(uri__startswith=SEDIMENT_TEXTURE).first()
        sample = SedimentSampleFactory.build(texture_id=other.uri)

        with pytest.raises(ValidationError) as error:
            sample.full_clean(exclude=["dataset"])

        assert "texture" in error.value.message_dict

    @pytest.mark.django_db
    def test_a_term_a_sample_holds_cant_be_deleted(self):
        describe_as_clay(SedimentSampleFactory())

        with pytest.raises(ProtectedError):
            Concept.objects.get(uri=f"{SEDIMENT_TEXTURE}/clay").delete()

    def test_the_terms_hold_no_link_back_to_the_samples(self):
        texture = SedimentSample._meta.get_field("texture")

        assert texture.remote_field.related_name == "+"


class TestAPlaceOnTheMap:
    """Every sample has a location, an elevation and an uncertainty."""

    @pytest.mark.django_db
    def test_the_place_is_stored_longitude_first(self):
        sample = SedimentSampleFactory()
        place_the_sample(sample)
        sample.refresh_from_db()

        assert (sample.location.x, sample.location.y) == (8.4115, 49.0094)
        assert sample.location.srid == 4326
        assert (sample.location_elevation, sample.location_uncertainty) == (112, 5)

    @pytest.mark.django_db
    @pytest.mark.parametrize(
        "values",
        [
            {"location_elevation": 112},
            {"location_uncertainty": 5},
            {"location": Point(8.4, 49.0, srid=4326), "location_uncertainty": -1},
        ],
    )
    def test_the_database_refuses_extras_without_a_point_and_a_negative_uncertainty(
        self, values
    ):
        with pytest.raises(IntegrityError), transaction.atomic():
            SedimentSampleFactory(**values)

    def test_the_sample_registration_includes_the_location(self):
        assert "location" in BaseSampleConfiguration.fields
        config = registry.get_for_model(SedimentSample)
        assert "location" in config.resolve_fields("form")
        assert "`BaseSampleConfiguration.fields` includes `location`" in PAGE


class TestWhereAMeasurementIs:
    """A measurement type records a location only when its fields name one."""

    def test_the_location_is_added_to_the_measurement_fields(self):
        assert "location" not in BaseMeasurementConfiguration.fields
        config = FieldReadingConfig()

        assert "location" in config.resolve_fields("form")


class TestFindingRecordsByPlace:
    """The lookups find records within a distance, inside a box and nearest a point."""

    @pytest.mark.django_db
    def test_within_5_km_finds_the_sample_taken_nearby(self):
        near = SedimentSampleFactory(location=Point(8.4115, 49.0094, srid=4326))
        SedimentSampleFactory(location=Point(8.6, 49.2, srid=4326))

        assert list(samples_within_5_km()) == [near]

    @pytest.mark.django_db
    def test_the_box_is_west_south_east_north(self):
        inside = SedimentSampleFactory(location=Point(8.5, 47.5, srid=4326))
        SedimentSampleFactory(location=Point(8.4115, 49.0094, srid=4326))

        assert list(samples_in_the_box()) == [inside]

    @pytest.mark.django_db
    def test_a_box_with_west_greater_than_east_crosses_the_180th_meridian(self):
        across = SedimentSampleFactory(location=Point(179.5, 0, srid=4326))
        SedimentSampleFactory(location=Point(0, 0, srid=4326))

        assert list(SedimentSample.all_objects.inside((170, -10, -170, 10))) == [across]
        assert "give `inside` a `west` greater than its `east`" in PAGE

    @pytest.mark.django_db
    def test_the_nearest_measurements_come_first_for_the_viewer(self):
        dataset = public_dataset()
        far, near = (
            GrainSizeMeasurementFactory(
                dataset=dataset,
                location=Point(lon, 49.0, srid=4326),
                value=Decimal("48.25"),
            )
            for lon in (9.5, 8.41)
        )
        request = RequestFactory().get("/")
        request.user = AnonymousUser()

        assert list(grain_sizes_nearest_the_site(request))[:2] == [near, far]
