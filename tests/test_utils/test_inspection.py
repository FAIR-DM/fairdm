"""Tests for fairdm/utils/inspection.py."""

import pytest
from django.db import models

from fairdm.utils.inspection import FieldInspector


class TestSampleModel(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    notes = models.TextField(blank=True, null=True)

    collected_at = models.DateField()
    analyzed_at = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("active", "Active"),
        ("archived", "Archived"),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")

    is_published = models.BooleanField(default=False)

    count = models.IntegerField(default=0)
    measurement = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True
    )

    image = models.ImageField(upload_to="test/", blank=True)
    document = models.FileField(upload_to="test/", blank=True)

    website = models.URLField(blank=True)
    contact_email = models.EmailField(blank=True)

    parent = models.ForeignKey(
        "self", on_delete=models.CASCADE, null=True, blank=True, related_name="children"
    )

    internal_id = models.CharField(max_length=50, editable=False)
    password = models.CharField(max_length=128)

    class Meta:
        app_label = "test_inspection"


@pytest.mark.django_db
class TestFieldInspector:
    def test_initialization(self):
        inspector = FieldInspector(TestSampleModel)
        assert inspector.model == TestSampleModel
        assert inspector._fields_cache is None
        assert inspector._field_map_cache is None

    def test_get_all_fields(self):
        inspector = FieldInspector(TestSampleModel)
        fields = inspector._get_all_fields()

        assert len(fields) > 0
        field_names = [f.name for f in fields]
        assert "name" in field_names
        assert "collected_at" in field_names
        assert "status" in field_names

    def test_get_field(self):
        inspector = FieldInspector(TestSampleModel)

        name_field = inspector.get_field("name")
        assert name_field is not None
        assert isinstance(name_field, models.CharField)

        nonexistent = inspector.get_field("nonexistent_field")
        assert nonexistent is None

    def test_should_exclude_field(self):
        inspector = FieldInspector(TestSampleModel)

        assert inspector.should_exclude_field("id")

        assert inspector.should_exclude_field("password")

        assert inspector.should_exclude_field("modified")

        assert inspector.should_exclude_field("internal_id")

        assert not inspector.should_exclude_field("name")
        assert not inspector.should_exclude_field("collected_at")

    def test_get_default_fields(self):
        inspector = FieldInspector(TestSampleModel)
        safe_fields = inspector.get_default_fields()

        assert "name" in safe_fields
        assert "description" in safe_fields
        assert "collected_at" in safe_fields
        assert "status" in safe_fields

        assert "id" not in safe_fields
        assert "password" not in safe_fields
        assert "modified" not in safe_fields  # auto_now
        assert "analyzed_at" not in safe_fields  # auto_now_add
        assert "internal_id" not in safe_fields  # editable=False

    def test_get_default_fields_with_custom_exclude(self):
        inspector = FieldInspector(TestSampleModel)
        safe_fields = inspector.get_default_fields(exclude=["name", "description"])

        assert "name" not in safe_fields
        assert "description" not in safe_fields
        assert "collected_at" in safe_fields

class TestDefaultFields:
    # Two divergent copies of this rule once ran in the same request path, so the API and the admin
    # showed different default fields.
    @pytest.fixture
    def wide_model(self):
        from django.db import models as dj

        class Tag(dj.Model):
            name = dj.CharField(max_length=50)

            class Meta:
                app_label = "test_app"

        class Membership(dj.Model):
            note = dj.CharField(max_length=50)

            class Meta:
                app_label = "test_app"

        class Specimen(dj.Model):
            name = dj.CharField(max_length=100)
            created = dj.DateTimeField(auto_now_add=True)
            updated = dj.DateTimeField(auto_now=True)
            internal = dj.CharField(max_length=10, editable=False)
            password = dj.CharField(max_length=10)
            password_hint = dj.CharField(max_length=10)
            plain_tags = dj.ManyToManyField(Tag, related_name="plain")
            through_tags = dj.ManyToManyField(
                Tag, through=Membership, related_name="via"
            )

            class Meta:
                app_label = "test_app"

        return Specimen

    def test_it_includes_the_model_s_own_editable_fields(self, wide_model):
        fields = FieldInspector(wide_model).get_default_fields()
        assert "name" in fields
        assert "plain_tags" in fields

    def test_it_excludes_the_primary_key(self, wide_model):
        assert "id" not in FieldInspector(wide_model).get_default_fields()

    def test_it_excludes_automatic_timestamps(self, wide_model):
        fields = FieldInspector(wide_model).get_default_fields()
        assert "created" not in fields
        assert "updated" not in fields

    def test_it_excludes_non_editable_fields(self, wide_model):
        assert "internal" not in FieldInspector(wide_model).get_default_fields()

    def test_it_excludes_a_many_to_many_with_an_explicit_through(self, wide_model):
        assert "through_tags" not in FieldInspector(wide_model).get_default_fields()

    def test_it_excludes_password_by_exact_name_not_substring(self, wide_model):
        fields = FieldInspector(wide_model).get_default_fields()
        assert "password" not in fields
        assert "password_hint" in fields

    def test_a_pointer_suffix_is_matched_as_a_suffix(self):
        from django.db import models as dj

        class Odd(dj.Model):
            sample_ptr_note = dj.CharField(max_length=10)

            class Meta:
                app_label = "test_app"

        assert "sample_ptr_note" in FieldInspector(Odd).get_default_fields()

    def test_the_configuration_uses_the_same_implementation(self, wide_model):
        from fairdm.registry.config import ModelConfiguration

        assert (
            ModelConfiguration.get_default_fields(wide_model)
            == FieldInspector(wide_model).get_default_fields()
        )


class TestResolvePath:
    @pytest.fixture
    def linked(self):
        from django.db import models as dj

        class Owner(dj.Model):
            title = dj.CharField(max_length=50)

            class Meta:
                app_label = "test_app"

        class Item(dj.Model):
            name = dj.CharField(max_length=50)
            owner = dj.ForeignKey(Owner, on_delete=dj.CASCADE)

            class Meta:
                app_label = "test_app"

        return Item

    def test_a_single_segment_resolves(self, linked):
        assert FieldInspector(linked).resolve_path("name") == (True, None)

    def test_a_two_segment_path_resolves(self, linked):
        assert FieldInspector(linked).resolve_path("owner__title") == (True, None)

    def test_a_bad_final_segment_does_not_resolve(self, linked):
        resolves, reason = FieldInspector(linked).resolve_path("owner__nope")
        assert resolves is False
        assert reason is None

    def test_a_path_through_a_non_relation_says_so(self, linked):
        resolves, reason = FieldInspector(linked).resolve_path("name__nope")
        assert resolves is False
        assert "not a relation" in reason

    def test_close_matches_suggest_a_correction(self, linked):
        assert "name" in FieldInspector(linked).close_matches("nam")
