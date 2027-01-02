"""The pages that add a measurement from a dataset or a sample in the portal.

``add-measurement/`` under a dataset or a sample asks which registered measurement type to
add, and ``add-measurement/<type>/`` is the form of one type. Opened from a dataset, the
form has the dataset set and no choice of one. Opened from a sample, it has the sample chosen
and the sample's dataset chosen too, where the person may add to it. A published dataset takes
no new measurement, as it takes no import.
"""

from typing import ClassVar

from django.forms import HiddenInput
from django.http import Http404
from django.shortcuts import redirect
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from fairdm.contributors.access import RecordAccess
from fairdm.contributors.choices import ContributionLevel
from fairdm.core.dataset.models import Dataset
from fairdm.core.editing import RecordEditingPage, takes_request
from fairdm.core.sample.models import Sample
from fairdm.plugins import registry as plugin_registry
from fairdm.plugins import reverse
from fairdm.plugins.access import can_open
from fairdm.registry import registry
from fairdm.views import FairDMCreateView, FairDMTemplateView


def registered_types():
    """List the measurement types the portal registers, by name.

    Returns:
        The model classes, in the order they are offered.
    """
    return sorted(
        registry.measurements,
        key=lambda model: registry.get_for_model(model).get_display_name(),
    )


def open_datasets(user):
    """Find the datasets a person may add a measurement to.

    Args:
        user: The person, or an anonymous user.

    Returns:
        The datasets they may change that are not published.
    """
    return Dataset.all_objects.accessible_to(user, ContributionLevel.EDIT).filter(
        published=False
    )


def add_measurement_url(request, record):
    """Give the address that adds a measurement from a dataset or a sample, for someone who may use it.

    Args:
        request: The current request.
        record: The dataset or sample, or None when no record has been resolved.

    Returns:
        The address of the page that asks which type to add, or None when the viewer
        may not add a measurement there or the portal registers no measurement type.
    """
    if record is None or not registered_types():
        return None
    if not AddingPage.may_be_used_by(request, record):
        return None
    return reverse(record, "add-measurement")


class AddingPage(RecordEditingPage):
    """What both pages share: who may add, whichever record they start from.

    Someone may add from a dataset when they may change it and it is not published, and from
    a sample when they may see it and may add to some dataset. A published dataset is refused
    to everyone, so a person who may change it is offered no way to add to it.
    """

    access: ClassVar[str] = "change"
    part: ClassVar[str] = "add-measurement"

    @classmethod
    def verdict(cls, request, record, may_see=None):
        """Decide what the viewer is told, by the kind of record the page starts from."""
        if RecordAccess(record).model is Dataset:
            verdict = super().verdict(request, record, may_see)
            if verdict == cls.OPEN and record.published:
                return cls.REFUSED
            return verdict
        if may_see is None:
            may_see = can_open(cls.overview_for(record), request, record)
        if not may_see:
            return cls.MISSING
        if open_datasets(request.user).exists():
            return cls.OPEN
        return cls.REFUSED

    @property
    def sample(self):
        """The sample the page starts from, or None when it starts from a dataset."""
        record = self.base_object
        return record if RecordAccess(record).model is Sample else None

    def get_page_lead(self):
        """Name the record the measurement is added to."""
        return gettext("to %(record)s") % {"record": self.base_object}


@plugin_registry.register(Dataset, Sample, menu=False)
class ChooseMeasurementType(AddingPage, FairDMTemplateView):
    """Ask which registered measurement type to add, or go straight to the only one."""

    name = "add-measurement"
    url_path = "add-measurement"
    page_title = _("Add a measurement")
    template_name = "measurement/add_measurement_types.html"

    def type_entries(self):
        """List the types to choose from, each with the address of its form."""
        entries = []
        for model in registered_types():
            config = registry.get_for_model(model)
            name = config.get_display_name()
            description = config.get_description()
            # A type described by nothing but its name says it once.
            if description.lower() == name.lower():
                description = ""
            entries.append(
                {
                    "name": name,
                    "description": description,
                    "url": reverse(
                        self.base_object, "add-measurement-type", type=config.get_slug()
                    ),
                }
            )
        return entries

    def get(self, request, *args, **kwargs):
        """Go to the form of the one registered type, when there is only one."""
        entries = self.type_entries()
        if not entries:
            raise Http404(gettext("The portal registers no measurement type."))
        if len(entries) == 1:
            return redirect(entries[0]["url"])
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        """Add the types to choose from."""
        context = super().get_context_data(**kwargs)
        context["types"] = self.type_entries()
        return context


@plugin_registry.register(Dataset, Sample, menu=False)
class AddMeasurement(AddingPage, FairDMCreateView):
    """Add a measurement of one registered type, with the form its registration builds."""

    name = "add-measurement-type"
    url_path = "add-measurement/<slug:type>"
    page_title = _("Add %(verbose_name)s")

    def dispatch(self, request, *args, **kwargs):
        """Find the type the address names before the page is built."""
        self.model = self.find_type(kwargs["type"])
        return super().dispatch(request, *args, **kwargs)

    @staticmethod
    def find_type(slug):
        """Find the registered measurement type an address names.

        Args:
            slug: The type's address name.

        Returns:
            The model class.

        Raises:
            Http404: The portal registers no measurement type of that name.
        """
        for model in registered_types():
            if registry.get_for_model(model).get_slug() == slug:
                return model
        raise Http404(gettext("The portal has no measurement type of that name."))

    def get_form_class(self):
        """Use the form the type's registration creates records with."""
        return registry.get_for_model(self.model).get_form_class()

    def get_form_kwargs(self):
        """Start the measurement on the record the page belongs to, so the form validates it there."""
        kwargs = super().get_form_kwargs()
        if self.sample is None:
            kwargs["instance"] = self.model(dataset=self.base_object)
        else:
            kwargs["instance"] = self.model(sample=self.sample)
        if takes_request(self.get_form_class()):
            kwargs["request"] = self.request
        return kwargs

    def get_form(self, form_class=None):
        """Fix the dataset from a dataset, or offer the sample's dataset from a sample."""
        form = super().get_form(form_class)
        datasets = open_datasets(self.request.user)
        if "dataset" in form.fields:
            field = form.fields["dataset"]
            field.queryset = field.queryset.filter(pk__in=datasets.values("pk"))
            if self.sample is None:
                # The sample picker reads this field's value to list the dataset's samples first.
                field.widget = HiddenInput()
                field.disabled = True
            elif datasets.filter(pk=self.sample.dataset_id).exists():
                form.initial["dataset"] = self.sample.dataset_id
        return self.without_form_tag(form)

    def get_success_message(self, cleaned_data):
        """Tell the person which measurement was added."""
        return gettext("Added %(name)s.") % {"name": self.name_of(self.object)}

    def get_success_url(self):
        """Open the measurement that was added."""
        return self.object.get_absolute_url()
