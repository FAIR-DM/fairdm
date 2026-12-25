"""Tests for FairDM API serializer generation (FS-020 US-10)."""

import json

import pytest
from rest_framework import serializers


@pytest.mark.django_db
class TestRecordReferenceField:
    @pytest.fixture
    def serializer_class(self):
        from fairdm.api.serializers import RecordReferenceField
        from fairdm.core.project.models import Project

        class DatasetReference(serializers.Serializer):
            project = RecordReferenceField(
                queryset=Project.objects.all(), allow_null=True
            )

        return DatasetReference

    @staticmethod
    def context_for(user=None):
        from django.contrib.auth.models import AnonymousUser
        from rest_framework.test import APIRequestFactory

        request = APIRequestFactory().get("/")
        request.user = user or AnonymousUser()
        return {"request": request}

    def test_a_related_record_is_returned_as_its_identifier_and_address(
        self, serializer_class
    ):
        from django.urls import reverse

        from fairdm.factories import DatasetFactory, ProjectFactory
        from fairdm.utils.choices import Visibility

        project = ProjectFactory(visibility=Visibility.PUBLIC)
        dataset = DatasetFactory(
            project=project, visibility=Visibility.PUBLIC, published=True
        )

        data = serializer_class(dataset, context=self.context_for()).data

        assert data["project"]["uuid"] == project.uuid
        assert data["project"]["url"].endswith(
            reverse("api:project-detail", kwargs={"uuid": project.uuid})
        )

    def test_a_bare_identifier_is_accepted(self, serializer_class):
        from fairdm.factories import ProjectFactory

        project = ProjectFactory()
        serializer = serializer_class(
            data={"project": project.uuid}, context=self.context_for()
        )

        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["project"] == project

    def test_the_returned_object_is_accepted(self, serializer_class):
        from fairdm.factories import ProjectFactory

        project = ProjectFactory()
        serializer = serializer_class(
            data={"project": {"uuid": project.uuid, "url": "http://testserver/x/"}},
            context=self.context_for(),
        )

        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["project"] == project

    def test_an_unknown_identifier_is_refused(self, serializer_class):
        serializer = serializer_class(
            data={"project": "pNoSuchProject"}, context=self.context_for()
        )

        assert not serializer.is_valid()
        assert serializer.errors["project"][0].code == "does_not_exist"

    @pytest.mark.parametrize("as_text", [False, True])
    def test_a_database_number_is_refused(self, serializer_class, as_text):
        from fairdm.factories import ProjectFactory

        project = ProjectFactory()
        number = str(project.pk) if as_text else project.pk
        serializer = serializer_class(
            data={"project": number}, context=self.context_for()
        )

        assert not serializer.is_valid()
        assert "project" in serializer.errors

    def test_a_record_the_caller_may_not_see_is_returned_as_null(
        self, serializer_class
    ):
        from fairdm.factories import DatasetFactory, ProjectFactory
        from fairdm.utils.choices import Visibility

        project = ProjectFactory(visibility=Visibility.PRIVATE)
        dataset = DatasetFactory(
            project=project, visibility=Visibility.PUBLIC, published=True
        )

        data = serializer_class(dataset, context=self.context_for()).data

        assert data["project"] is None

    def test_a_record_the_caller_holds_the_view_level_on_is_returned(
        self, serializer_class
    ):
        from fairdm.contrib.contributors.choices import ContributionLevel
        from fairdm.factories import (
            ContributionFactory,
            DatasetFactory,
            PersonFactory,
            ProjectFactory,
        )
        from fairdm.utils.choices import Visibility

        project = ProjectFactory(visibility=Visibility.PRIVATE)
        dataset = DatasetFactory(
            project=project, visibility=Visibility.PUBLIC, published=True
        )
        viewer = PersonFactory(is_active=True, is_claimed=True)
        ContributionFactory(
            content_object=project, contributor=viewer, level=ContributionLevel.VIEW
        )

        data = serializer_class(dataset, context=self.context_for(viewer)).data

        assert data["project"]["uuid"] == project.uuid


@pytest.mark.django_db
class TestQuantityValueField:
    """A generated serializer gives and takes a quantity field as its value and unit."""

    @staticmethod
    def serializer_for(model, field):
        """The serializer the registry builds for the model, narrowed to one field."""
        from fairdm.registry.config import ModelConfiguration

        generated = ModelConfiguration(
            model=model, serializer_fields=[field]
        ).get_serializer_class()

        class Meta(generated.Meta):
            fields = [field]

        return type(generated.__name__, (generated,), {"Meta": Meta})

    @staticmethod
    def measured(factory=None, **values):
        """A saved measurement of a sample in a dataset, holding the values given."""
        from fairdm.factories import DatasetFactory
        from tests.factories import ConcreteMeasurementFactory, ConcreteSampleFactory

        dataset = DatasetFactory()
        record = (factory or ConcreteMeasurementFactory)(
            dataset=dataset, sample=ConcreteSampleFactory(dataset=dataset), **values
        )
        # Read back, so each field holds what the model field gives from the database.
        return type(record).objects.get(pk=record.pk)

    @pytest.fixture
    def depth_serializer(self):
        from tests.registry_models.models import ConcreteMeasurement

        return self.serializer_for(ConcreteMeasurement, "depth")

    @pytest.fixture
    def concentration_serializer(self):
        from demo.models import ICP_MS_Measurement

        return self.serializer_for(ICP_MS_Measurement, "value")

    def test_a_quantity_is_given_in_its_base_unit_with_the_unit(self, depth_serializer):
        record = self.measured(depth=35.14)

        data = depth_serializer(record, context={"request": None}).data

        assert data["depth"] == {"value": 35.14, "unit": "m"}

    def test_a_decimal_quantity_is_rendered_as_a_json_number(
        self, concentration_serializer
    ):
        from decimal import Decimal

        from drf_orjson_renderer.renderers import ORJSONRenderer

        from demo.factories import ICP_MS_MeasurementFactory

        record = self.measured(ICP_MS_MeasurementFactory, value=Decimal("12.345"))

        data = concentration_serializer(record, context={"request": None}).data

        assert json.loads(ORJSONRenderer().render(data["value"])) == {
            "value": 12.345,
            "unit": "microgram / liter",
        }

    def test_an_empty_quantity_is_null(self, depth_serializer):
        record = self.measured(depth=None)

        data = depth_serializer(record, context={"request": None}).data

        assert data["depth"] is None

    def test_a_quantity_sent_in_another_allowed_unit_is_stored_in_the_base_unit(
        self, depth_serializer
    ):
        record = self.measured(depth=None)
        serializer = depth_serializer(
            record, data={"depth": {"value": 1.5, "unit": "km"}}, partial=True
        )

        assert serializer.is_valid(), serializer.errors
        record.depth = serializer.validated_data["depth"]
        record.save()
        record.refresh_from_db()
        assert record.depth.to("m").magnitude == pytest.approx(1500)

    def test_a_decimal_quantity_is_taken_exactly(self, concentration_serializer):
        from decimal import Decimal

        from demo.factories import ICP_MS_MeasurementFactory

        record = self.measured(ICP_MS_MeasurementFactory, value=None)
        serializer = concentration_serializer(
            record,
            data={"value": {"value": "12.345", "unit": "microgram / liter"}},
            partial=True,
        )

        assert serializer.is_valid(), serializer.errors
        assert serializer.validated_data["value"].magnitude == Decimal("12.345")

    @pytest.mark.parametrize(
        "sent",
        [
            35.14,
            {"value": 35.14},
            {"value": 35.14, "unit": "kg"},
            {"value": 35.14, "unit": "cm"},
            {"value": "deep", "unit": "m"},
        ],
        ids=[
            "bare number",
            "no unit",
            "other dimension",
            "unit not allowed",
            "not a number",
        ],
    )
    def test_a_quantity_that_is_not_a_value_in_an_allowed_unit_is_refused(
        self, depth_serializer, sent
    ):
        record = self.measured(depth=None)
        serializer = depth_serializer(record, data={"depth": sent}, partial=True)

        assert not serializer.is_valid()
        assert "depth" in serializer.errors

    def test_the_schema_describes_the_value_and_the_units_it_accepts(
        self, depth_serializer
    ):
        from drf_spectacular.openapi import AutoSchema

        field = depth_serializer().fields["depth"]

        request = AutoSchema()._map_serializer_field(field, "request")
        response = AutoSchema()._map_serializer_field(field, "response")

        assert request["type"] == response["type"] == "object"
        assert request["required"] == response["required"] == ["value", "unit"]
        assert request["properties"]["value"]["type"] == "number"
        assert request["properties"]["unit"]["enum"] == ["m", "km"]
        assert response["properties"]["unit"]["enum"] == ["m"]
