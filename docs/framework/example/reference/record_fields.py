"""Examples for the record fields reference page."""


def core_form():
    """Return a form with a record field of each kind."""
    from django import forms
    from sediments.models import SedimentSample

    from fairdm.contrib.autocomplete.fields import (
        DatasetChoiceField,
        OrganizationMultipleChoiceField,
        PersonChoiceField,
        ProjectMultipleChoiceField,
        SampleChoiceField,
    )

    class CoreForm(forms.Form):
        dataset = DatasetChoiceField(scope="edit")
        projects = ProjectMultipleChoiceField(scope="public")
        core = SampleChoiceField(type=SedimentSample, depends_on="dataset")
        person = PersonChoiceField()
        organizations = OrganizationMultipleChoiceField()

    return CoreForm


def refused_scope():
    """Create a field with a scope its kind does not offer."""
    from fairdm.contrib.autocomplete.fields import SampleChoiceField

    return SampleChoiceField(scope="owner")


def scope_argument():
    """Narrow a field to the datasets a person may edit."""
    from fairdm.contrib.autocomplete.fields import DatasetChoiceField

    return DatasetChoiceField(scope="edit")


def owner_argument(person):
    """Offer the projects one person is credited on."""
    from fairdm.contrib.autocomplete.fields import ProjectMultipleChoiceField

    return ProjectMultipleChoiceField(owner=person)


def type_argument():
    """Offer sediment samples and nothing else."""
    from sediments.models import SedimentSample

    from fairdm.contrib.autocomplete.fields import SampleChoiceField

    return SampleChoiceField(type=SedimentSample)


def depends_on_argument():
    """Offer the samples of the dataset chosen in the form's dataset field."""
    from fairdm.contrib.autocomplete.fields import SampleChoiceField

    return SampleChoiceField(depends_on="dataset")


def prefer_argument():
    """List the samples of the chosen dataset first and offer all the others."""
    from fairdm.contrib.autocomplete.fields import SampleChoiceField

    return SampleChoiceField(prefer="dataset")


def core_field_class():
    """Set the class attributes of a field of the portal's own."""
    from fairdm.contrib.autocomplete.fields import SampleChoiceField

    class CoreChoiceField(SampleChoiceField):
        placeholder = "Choose a core"
        search_in_list = False

    return CoreChoiceField


def publication_form():
    """Return a form that chooses the publication a core was described in."""
    from django import forms

    from fairdm.contrib.autocomplete.fields import PublicationChoiceField

    class CoreSourceForm(forms.Form):
        publication = PublicationChoiceField(required=False)

    return CoreSourceForm


def tags_form():
    """Return a form that chooses tags and accepts new ones."""
    from django import forms

    from fairdm.contrib.autocomplete.fields import TagsField

    class CoreTagsForm(forms.Form):
        tags = TagsField(scope="public", allow_new=True)

    return CoreTagsForm


def lab_form():
    """Return a form that looks a laboratory up in the ROR registry."""
    from django import forms

    from fairdm.contrib.autocomplete.fields import RorChoiceField

    class LabForm(forms.Form):
        ror = RorChoiceField(required=False)

    return LabForm


def core_filter():
    """Return a filter set over the dataset and tags of sediment samples."""
    import django_filters
    from sediments.models import SedimentSample

    from fairdm.contrib.autocomplete.fields import DatasetMultipleChoiceField
    from fairdm.contrib.autocomplete.filters import RecordMultipleFilter, TagFilter

    class CoreFilter(django_filters.FilterSet):
        dataset = RecordMultipleFilter(DatasetMultipleChoiceField, field_name="dataset")
        tags = TagFilter(field_name="tags__name")

        class Meta:
            model = SedimentSample
            fields = ["dataset", "tags"]

    return CoreFilter


def sample_edit_address():
    """Resolve the address that serves the samples a person may edit."""
    from django.urls import reverse

    return reverse("autocomplete:sample-edit")


def scoped_urlpatterns():
    """Serve the samples a person may edit at an address of the portal's own."""
    from django.urls import path

    from fairdm.contrib.autocomplete.views import SampleAutocompleteView, scoped_view

    return [
        path("samples/edit/", scoped_view(SampleAutocompleteView, "edit").as_view()),
    ]
