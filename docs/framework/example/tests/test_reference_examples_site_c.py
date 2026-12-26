"""The record fields, record editing pages and records export reference pages run."""

from pathlib import Path

import pytest
from django import forms
from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.forms import BaseInlineFormSet
from django.template.loader import get_template
from django.test import RequestFactory, override_settings
from django.urls import resolve
from reference import record_editing_pages, record_fields, records_export
from sediments.factories import SedimentSampleFactory
from sediments.models import SedimentSample

from fairdm.contrib.autocomplete import fields, filters
from fairdm.contrib.autocomplete.views import SampleAutocompleteView
from fairdm.contrib.import_export.definitions import get_definition
from fairdm.core.project.models import ProjectDate
from fairdm.core.related_records import (
    ProjectDateInline,
    ProjectDatesInline,
    RelatedRecordInline,
)
from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.utils.choices import Visibility

EXAMPLE = Path(__file__).resolve().parents[1]


def request_for(user):
    request = RequestFactory().get("/")
    request.user = user
    return request


def with_example_templates():
    """The portal's template settings, with the example's reference templates added."""
    base = settings.TEMPLATES[0]
    folder = EXAMPLE / "reference" / "templates"
    return [{**base, "DIRS": [*base.get("DIRS", []), folder]}]


@pytest.fixture
def sample(db):
    """A sediment sample in a published dataset, which everyone may see."""
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


class TestRecordFieldExamples:
    def test_the_core_form_has_a_field_of_each_kind(self):
        form = record_fields.core_form()

        found = {name: type(field) for name, field in form.base_fields.items()}
        assert found == {
            "dataset": fields.DatasetChoiceField,
            "projects": fields.ProjectMultipleChoiceField,
            "core": fields.SampleChoiceField,
            "person": fields.PersonChoiceField,
            "organizations": fields.OrganizationMultipleChoiceField,
        }
        assert form.base_fields["dataset"].scope == "edit"
        assert form.base_fields["projects"].scope == "public"
        assert form.base_fields["core"].type is SedimentSample
        assert form.base_fields["core"].depends_on == "dataset"
        assert form.base_fields["person"].scope == "public"

    def test_a_scope_the_kind_does_not_offer_is_refused(self):
        with pytest.raises(ValueError) as error:
            record_fields.refused_scope()

        assert (
            str(error.value) == "scope must be one of public, view, edit, not 'owner'"
        )

    def test_each_argument_sets_what_its_entry_says(self, db):
        person = PersonFactory()

        assert record_fields.scope_argument().scope == "edit"
        assert record_fields.owner_argument(person).owner_pk == person.pk
        assert record_fields.owner_argument(person).scope == "profile"
        assert record_fields.type_argument().type is SedimentSample
        assert record_fields.depends_on_argument().depends_on == "dataset"
        assert record_fields.prefer_argument().prefer == "dataset"

    def test_the_defaults_the_class_attributes_name_hold(self):
        field = fields.SampleChoiceField()

        assert field.default_scope == "view"
        assert field.scopes == ("public", "view", "edit")
        assert field.search_in_list is True
        assert field.multiple is False
        assert fields.PersonChoiceField.scopes == ("public",)

    def test_a_field_of_the_portals_own_sets_its_attributes(self):
        field_class = record_fields.core_field_class()

        assert issubclass(field_class, fields.SampleChoiceField)
        assert field_class.placeholder == "Choose a core"
        assert field_class.search_in_list is False
        assert field_class().scope == "view"

    def test_the_other_fields_take_the_labels_the_page_gives(self):
        publication = record_fields.publication_form().base_fields["publication"]
        tags = record_fields.tags_form().base_fields["tags"]
        ror = record_fields.lab_form().base_fields["ror"]

        assert isinstance(publication, fields.PublicationChoiceField)
        assert publication.required is False
        assert str(publication.label) == "Publication"
        assert (tags.scope, tags.allow_new, str(tags.label)) == (
            "public",
            True,
            "Tags",
        )
        assert str(ror.label) == "ROR ID"
        assert ror.clean("") == ""

    def test_a_ror_value_in_no_known_form_is_refused(self):
        ror = record_fields.lab_form().base_fields["ror"]

        with pytest.raises(forms.ValidationError) as error:
            ror.clean("not a ror")

        assert error.value.code == "invalid_choice"
        assert error.value.messages == [
            "Enter a ROR ID, such as https://ror.org/04z8jg394."
        ]

    def test_tags_clean_to_stripped_words_once_each(self):
        tags = record_fields.tags_form().base_fields["tags"]

        assert tags.clean([" cold ", "cold", "", "deep"]) == ["cold", "deep"]

    def test_the_filter_set_draws_the_two_filters(self):
        base = record_fields.core_filter().base_filters

        assert isinstance(base["dataset"], filters.RecordMultipleFilter)
        assert isinstance(base["tags"], filters.TagFilter)
        assert base["dataset"].extra["scope"] == "public"
        assert base["tags"].extra["scope"] == "public"

    def test_the_sample_edit_address_resolves_to_the_path_the_page_gives(self):
        assert record_fields.sample_edit_address() == (
            "/autocomplete/records/sample/edit/"
        )

    def test_a_scoped_view_serves_one_scope_at_an_address(self):
        (pattern,) = record_fields.scoped_urlpatterns()
        view = pattern.callback.view_class

        assert str(pattern.pattern) == "samples/edit/"
        assert issubclass(view, SampleAutocompleteView)
        assert view.scope == "edit"
        assert resolve("/autocomplete/records/sample/edit/").func.view_class.scope == (
            "edit"
        )


class TestRecordEditingPageExamples:
    def test_a_visitor_may_not_open_a_page_and_gets_no_links(self, sample):
        request = request_for(AnonymousUser())

        permission, may_open = record_editing_pages.page_permission(request, sample)

        assert permission == "sample.change_sample"
        assert may_open is False
        assert record_editing_pages.viewer_edit_links(request, sample) == {}

    def test_a_superuser_may_open_every_page(self, sample):
        person = PersonFactory(is_superuser=True)
        request = request_for(person)

        permission, may_open = record_editing_pages.page_permission(request, sample)
        links = record_editing_pages.viewer_edit_links(request, sample)

        assert (permission, may_open) == ("sample.change_sample", True)
        assert list(links) == [
            "details",
            "descriptions",
            "keywords",
            "dates",
            "identifiers",
            "delete",
        ]
        assert links["details"] == f"/samples/{sample.uuid}/edit/"
        assert links["delete"] == f"/samples/{sample.uuid}/delete/"

    def test_a_name_resolves_the_same_address_for_a_sample(self, sample):
        address = record_editing_pages.key_dates_address(sample)

        assert address == f"/samples/{sample.uuid}/key-dates/"

    def test_the_date_row_set_names_only_its_model(self):
        inline = record_editing_pages.project_date_inline()

        assert issubclass(inline, RelatedRecordInline)
        assert inline.model is ProjectDate
        assert inline.fields == ProjectDateInline.fields == ("type", "value")
        assert inline.extra == 0
        assert inline.model is ProjectDateInline.model

    def test_the_ordering_row_set_carries_the_ordering_formset(self):
        inline = record_editing_pages.project_dates_inline()

        assert issubclass(inline, ProjectDateInline)
        assert issubclass(inline.formset, BaseInlineFormSet)
        assert inline.formset is not BaseInlineFormSet
        assert inline.formset.__name__ == ProjectDatesInline.formset.__name__


class TestRecordsExportExamples:
    def test_a_csv_file_starts_with_the_byte_order_mark_and_the_headings(self, sample):
        schema = get_definition("sedimentsample").table_schema()
        cores = SedimentSample.objects.filter(pk=sample.pk)

        extension, response = records_export.export_cores(schema, cores)

        assert extension == "csv"
        assert response["Content-Type"].startswith("text/csv")
        assert response["Content-Disposition"] == (
            'attachment; filename="core-14-samples.csv"'
        )
        assert response.content.startswith(b"\xef\xbb\xbfportal_id,local_id,name")
        assert len(response.content.decode("utf-8-sig").splitlines()) == 2

    def test_the_menu_example_draws_a_link_for_each_format(self):
        menu = {
            "filtered": False,
            "shown": 2,
            "type_name": "sediment samples",
            "formats": [
                {
                    "label": "CSV",
                    "hint": "Opens in any spreadsheet",
                    "shown_url": "?export=csv",
                    "all_url": "?export=csv&scope=all",
                }
            ],
        }

        with override_settings(TEMPLATES=with_example_templates()):
            html = get_template("reference/records_export.html").render(
                {"export_menu": menu}
            )

        assert "All sediment samples" in html
        assert 'href="?export=csv&amp;scope=all"' in html

    def test_a_table_with_no_menu_draws_nothing(self):
        with override_settings(TEMPLATES=with_example_templates()):
            html = get_template("reference/records_export.html").render(
                {"export_menu": None}
            )

        assert "details" not in html
