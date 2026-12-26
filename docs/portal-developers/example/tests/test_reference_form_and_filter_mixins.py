"""The form and filter mixins reference page (`reference/form-and-filter-mixins.md`)
holds.

Every value the page quotes is checked against FairDM and the example, every example
the page includes runs, and every file it includes is loaded.
"""

import importlib
import inspect
import logging
import re
from pathlib import Path

import django_filters
import pytest
from django import forms
from django.contrib.auth.models import AnonymousUser
from django.contrib.contenttypes.models import ContentType
from django.test import RequestFactory
from sediments.factories import GrainSizeMeasurementFactory, SedimentSampleFactory
from sediments.filters import GrainSizeMeasurementFilter
from sediments.forms import GrainSizeMeasurementForm, SedimentSampleForm
from sediments.models import GrainSizeMeasurement, SedimentSample

from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.core.filters import (
    ConceptTypeFilter,
    DatasetRecordFilterSet,
    PartialDateFilter,
    RecordTypeFilter,
)
from fairdm.core.forms import ConceptSelectField, ManagerOnlyFieldsMixin
from fairdm.core.measurement.filters import MeasurementFilter, MeasurementFilterMixin
from fairdm.core.measurement.forms import MeasurementFormMixin
from fairdm.core.measurement.models import MeasurementDate
from fairdm.core.sample.filters import SampleFilter, SampleFilterMixin
from fairdm.core.sample.forms import SampleFormMixin
from fairdm.core.vocabularies import SAMPLE_STATUS_UNKNOWN
from fairdm.factories import (
    ContributionFactory,
    DatasetFactory,
    MeasurementDateFactory,
    PersonFactory,
)
from fairdm.utils.location.forms import LocationField, LocationFormMixin

EXAMPLE = Path(__file__).resolve().parents[1]
PAGE = EXAMPLE.parent / "reference" / "form-and-filter-mixins.md"
MODULE = EXAMPLE / "reference" / "form_and_filter_mixins.py"


def page():
    return PAGE.read_text(encoding="utf-8")


def entry(heading):
    """The text of the `###` entry whose heading names `heading`."""
    text = page()
    start = re.search(rf"\n### .*\b{heading}`\n", text).end()
    end = text.find("\n### ", start)
    return text[start:end]


def table_rows(text):
    """The rows of the first Markdown table in `text`, as lists of cells."""
    block = re.search(r"^\|.*\|\n\|[-| ]+\|\n((?:\|.*\n)+)", text, re.M)
    return [
        [cell.strip() for cell in line.strip().split("|")[1:-1]]
        for line in block.group(1).splitlines()
    ]


def request_for(user=None, data=None):
    request = RequestFactory().post("/", data or {})
    request.user = user or AnonymousUser()
    return request


class TestTheIncludedFiles:
    """Every file the page includes loads, and every included range exists."""

    def test_every_included_file_loads(self):
        included = re.findall(r"\{literalinclude\} \.\./example/(\S+)\.py", page())

        assert sorted(set(included)) == [
            "reference/form_and_filter_mixins",
            "sediments/filters",
            "sediments/forms",
        ]
        for path in set(included):
            importlib.import_module(path.replace("/", "."))

    def test_every_marker_the_page_names_is_in_the_reference_module(self):
        module = MODULE.read_text(encoding="utf-8")
        markers = re.findall(r':(?:start-after|end-before): "(.*)"', page())

        assert markers
        for marker in markers:
            assert module.count(marker + "\n") == 1, marker

    def test_no_python_is_pasted_on_the_page(self):
        assert "```python" not in page()


class TestTheFormMixins:
    """What each form mixin is, what it is built on and what it takes."""

    def test_the_mixins_are_plain_classes_on_the_bases_the_page_names(self):
        for mixin in (SampleFormMixin, MeasurementFormMixin):
            assert mixin.__bases__ == (LocationFormMixin, ManagerOnlyFieldsMixin)
            assert not issubclass(mixin, forms.ModelForm)
            assert mixin.manager_only_fields == ("dataset",)
        assert ManagerOnlyFieldsMixin.manager_only_fields == ()
        assert callable(ManagerOnlyFieldsMixin.withhold_manager_only_fields)

    def test_the_mixins_live_in_the_modules_the_page_names(self):
        for cls in (
            SampleFormMixin,
            MeasurementFormMixin,
            ManagerOnlyFieldsMixin,
            LocationFormMixin,
        ):
            assert f"in `{cls.__module__}`" in entry(cls.__name__)

    @pytest.mark.django_db
    def test_the_sample_form_keeps_the_request_and_draws_its_inputs(self):
        from reference.form_and_filter_mixins import sample_form

        person = PersonFactory()
        request = request_for(person)
        form = sample_form(request)

        assert form.request is request
        assert form.fields["dataset"].scope == "edit"
        assert isinstance(form.fields["status"], ConceptSelectField)
        assert isinstance(form.fields["status"].widget, forms.Select)
        assert form.fields["status"].initial == SAMPLE_STATUS_UNKNOWN
        assert isinstance(form.fields["location"], LocationField)
        assert "location_elevation" not in form.fields
        assert form.helper.form_tag is False

    @pytest.mark.django_db
    def test_the_dataset_choices_are_the_datasets_the_person_can_edit(self):
        from reference.form_and_filter_mixins import sample_form

        person = PersonFactory()
        editable, viewable = DatasetFactory(), DatasetFactory()
        ContributionFactory(
            content_object=editable, contributor=person, level=ContributionLevel.EDIT
        )
        ContributionFactory(
            content_object=viewable, contributor=person, level=ContributionLevel.VIEW
        )

        offered = sample_form(request_for(person)).fields["dataset"].queryset

        assert list(offered) == [editable]

    @pytest.mark.django_db
    def test_a_form_with_no_user_offers_no_dataset_and_logs_a_warning(self, caplog):
        DatasetFactory()
        with caplog.at_level(logging.WARNING):
            form = SedimentSampleForm()

        assert list(form.fields["dataset"].queryset) == []
        assert "offers no dataset choices" in caplog.text

    @pytest.mark.django_db
    def test_only_a_manager_is_offered_the_dataset_of_a_saved_sample(self):
        from reference.form_and_filter_mixins import offers_dataset

        sample = SedimentSampleFactory()
        editor, manager = PersonFactory(), PersonFactory()
        for person, level in (
            (editor, ContributionLevel.EDIT),
            (manager, ContributionLevel.MANAGE),
        ):
            ContributionFactory(
                content_object=sample.dataset, contributor=person, level=level
            )

        assert offers_dataset(request_for(editor), sample) is False
        assert offers_dataset(request_for(manager), sample) is True
        assert "# False for someone who can't manage the sample" in MODULE.read_text()

    @pytest.mark.django_db
    def test_the_measurement_form_draws_its_sample_and_location_inputs(self):
        from reference.form_and_filter_mixins import measurement_form

        form = measurement_form(request_for(PersonFactory()))

        assert isinstance(form, GrainSizeMeasurementForm)
        assert form.fields["dataset"].scope == "edit"
        assert form.fields["sample"].prefer == "dataset"
        assert form.helper.form_tag is False

    @pytest.mark.django_db
    def test_the_measurement_location_help_text_names_the_samples_place(self):
        class LocatedForm(MeasurementFormMixin, forms.ModelForm):
            class Meta:
                model = GrainSizeMeasurement
                fields = ["name", "location"]

        field = LocatedForm(request=request_for()).fields["location"]

        assert isinstance(field, LocationField)
        assert "sample" in str(field.help_text)

    @pytest.mark.django_db
    def test_the_location_form_draws_the_location_input_alone(self):
        from reference.form_and_filter_mixins import SedimentSampleLocationForm

        form = SedimentSampleLocationForm()

        assert list(form.fields) == ["name", "location"]
        assert isinstance(form.fields["location"], LocationField)


class TestTheFilterSets:
    """The filters, `Meta.fields` and toolbar of each filter set."""

    def test_the_mixins_are_filter_sets_whose_meta_names_no_model(self):
        for mixin in (SampleFilterMixin, MeasurementFilterMixin):
            assert issubclass(mixin, DatasetRecordFilterSet)
            assert issubclass(mixin, django_filters.FilterSet)
            assert getattr(mixin.Meta, "model", None) is None

    def test_the_shared_filters_are_declared_once(self):
        filters = DatasetRecordFilterSet.base_filters

        assert set(filters) == {"dataset", "description", "date_after", "date_before"}
        assert filters["dataset"].extra["scope"] == "public"
        assert isinstance(filters["description"], django_filters.CharFilter)
        assert filters["description"].lookup_expr == "icontains"
        assert isinstance(filters["date_after"], PartialDateFilter)
        assert isinstance(filters["date_before"], PartialDateFilter)

    def test_the_sample_filter_mixin(self):
        filters = SampleFilterMixin.base_filters

        assert SampleFilterMixin.Meta.fields == [
            "status",
            "dataset",
            "polymorphic_ctype",
        ]
        assert SampleFilterMixin.toolbar_filters == ("q", "status", "dataset")
        assert isinstance(filters["status"], django_filters.ModelChoiceFilter)
        assert filters["status"].extra["to_field_name"] == "slug"
        assert tuple(filters["q"].search_fields) == ("name", "local_id", "uuid")
        assert not [name for name in filters if "image" in name]
        rows = [row[0] for row in table_rows(entry("SampleFilterMixin"))]
        assert set(re.findall(r"`(\w+)`", " ".join(rows))) == {
            *filters,
            "polymorphic_ctype",
        }

    def test_the_sample_filter_example_gets_the_type_filter_once_it_names_a_model(
        self,
    ):
        from reference.form_and_filter_mixins import SedimentSampleFilter

        assert {"polymorphic_ctype", "core_number", "q", "status"} <= set(
            SedimentSampleFilter.base_filters
        )

    def test_the_measurement_filter_mixin(self):
        filters = MeasurementFilterMixin.base_filters

        assert MeasurementFilterMixin.Meta.fields == [
            "dataset",
            "sample",
            "polymorphic_ctype",
        ]
        assert MeasurementFilterMixin.toolbar_filters == ("q", "dataset", "sample")
        assert filters["sample"].extra["scope"] == "public"
        assert isinstance(filters["polymorphic_ctype"], RecordTypeFilter)
        assert filters["polymorphic_ctype"].label == "Measurement Type"
        assert tuple(filters["q"].search_fields) == ("name", "local_id", "uuid")
        rows = [row[0] for row in table_rows(entry("MeasurementFilterMixin"))]
        assert set(re.findall(r"`(\w+)`", " ".join(rows))) == set(filters)

    def test_the_filter_sets_for_the_bases_add_the_date_filters(self):
        assert SampleFilter.Meta.fields == [
            *SampleFilterMixin.Meta.fields,
            "date_after",
            "date_before",
        ]
        assert MeasurementFilter.Meta.fields == [
            *MeasurementFilterMixin.Meta.fields,
            "date_after",
            "date_before",
        ]
        assert isinstance(
            SampleFilter.base_filters["polymorphic_ctype"], RecordTypeFilter
        )
        assert "polymorphic_ctype" in vars(SampleFilter)["declared_filters"]

    def test_the_signatures_the_page_gives(self):
        # Each passes its arguments on to django-filter's `FilterSet`.
        base = inspect.signature(django_filters.FilterSet.__init__)
        shown = str(base).replace("(self, ", "(")
        for cls in (SampleFilter, MeasurementFilter):
            assert str(inspect.signature(cls.__init__)) == "(self, *args, **kwargs)"
            assert f"`{cls.__name__}{shown}`" in entry(cls.__name__)
        assert "row_model" in inspect.signature(ConceptTypeFilter).parameters

    @pytest.mark.django_db
    def test_the_filter_sets_for_the_bases_run(self):
        from reference.form_and_filter_mixins import (
            filtered_measurements,
            filtered_samples,
        )

        request = RequestFactory().get("/")
        request.user = AnonymousUser()

        assert list(filtered_samples(request)) == []
        assert list(filtered_measurements(request)) == []

    @pytest.mark.django_db
    def test_the_measurement_example_keeps_runs_dated_2025_or_later(self):
        from reference.form_and_filter_mixins import grain_sizes_from_2025

        kept = GrainSizeMeasurementFactory(name="Run 1")
        early = GrainSizeMeasurementFactory(name="Run 2")
        other = GrainSizeMeasurementFactory(name="Calibration")
        for measurement, year in ((kept, "2025-03"), (early, "2020"), (other, "2026")):
            MeasurementDateFactory(related=measurement, value=year)
        request = RequestFactory().get("/")
        request.user = AnonymousUser()

        assert list(grain_sizes_from_2025(request)) == [kept]

    def test_the_example_filter_set_extends_the_mixins_meta(self):
        assert issubclass(GrainSizeMeasurementFilter.Meta, MeasurementFilterMixin.Meta)


class TestTheFilters:
    """The three filters FairDM ships for a portal's own filter sets."""

    @pytest.mark.django_db
    def test_the_concept_type_filter_offers_the_rows_types_by_address(self):
        from reference.form_and_filter_mixins import date_type

        offered = date_type.extra["queryset"](None)
        concepts = MeasurementDate.get_type_concepts()

        assert {record.uri for record in offered} == {c.uri for c in concepts}
        assert date_type.extra["to_field_name"] == "uri"
        assert date_type.extra["empty_label"] == "Any type"
        assert date_type.field_name == "dates__type"
        assert "Any type" in entry("ConceptTypeFilter")

    @pytest.mark.django_db
    def test_the_record_type_filter_labels_a_type_by_its_verbose_name(self):
        from reference.form_and_filter_mixins import kind

        content_type = ContentType.objects.get_for_model(SedimentSample)
        field = kind.field

        assert content_type in kind.queryset
        assert field.label_from_instance(content_type) == "sediment sample"
        assert str(content_type) != "sediment sample"

    @pytest.mark.django_db
    def test_offer_types_offers_exactly_the_given_models(self):
        type_filter = RecordTypeFilter(field_name="polymorphic_ctype", queryset=None)
        type_filter.offer_types([SedimentSample])

        assert list(type_filter.queryset) == [
            ContentType.objects.get_for_model(SedimentSample)
        ]

    def test_the_partial_date_filter_takes_three_forms_and_refuses_the_rest(self):
        from reference.form_and_filter_mixins import collected_after

        field = collected_after.field

        assert collected_after.lookup_expr == "gte"
        for value in ("2025", "2025-03", "2025-03-14"):
            assert field.clean(value) == value
        for value in ("yesterday", "2025-3-14", "14/03/2025"):
            with pytest.raises(forms.ValidationError):
                field.clean(value)


class TestTheDatasetFilters:
    """A dataset filter offers nothing without a request."""

    @pytest.mark.django_db
    def test_a_filter_set_built_without_a_request_offers_no_dataset(self):
        DatasetFactory()

        unasked = GrainSizeMeasurementFilter(
            {}, queryset=GrainSizeMeasurement.objects.all()
        )

        assert list(unasked.form.fields["dataset"].queryset) == []
