"""The pages that add a sample to a dataset from the portal.

``add-sample/`` under a dataset asks which registered sample type to add, and
``add-sample/<type>/`` is the form of one type, with the dataset already set. The pages are
offered on the dataset's page and its Samples tab to whoever may change the dataset, and a
published dataset takes no new sample, as it takes no import.
"""

from typing import ClassVar

from django.http import Http404
from django.shortcuts import redirect
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from fairdm.core.dataset.models import Dataset
from fairdm.core.editing import RecordEditingPage, takes_request
from fairdm.plugins import registry as plugin_registry
from fairdm.plugins import reverse
from fairdm.registry import registry
from fairdm.views import FairDMCreateView, FairDMTemplateView


def registered_types():
    """List the sample types the portal registers, by name.

    Returns:
        The model classes, in the order they are offered.
    """
    return sorted(
        registry.samples,
        key=lambda model: registry.get_for_model(model).get_display_name(),
    )


def add_sample_url(request, dataset):
    """Give the address that adds a sample to a dataset, for someone who may use it.

    Args:
        request: The current request.
        dataset: The dataset, or None when no record has been resolved.

    Returns:
        The address of the page that asks which type to add, or None when the viewer may not add
        a sample to the dataset or the portal registers no sample type.
    """
    if dataset is None or not registered_types():
        return None
    if not AddingPage.may_be_used_by(request, dataset):
        return None
    return reverse(dataset, "add-sample")


class AddingPage(RecordEditingPage):
    """What both pages share: the right to change the dataset, and the dataset being open to it.

    A published dataset is refused to everyone, so a person who may change it is offered no
    way to add to it.
    """

    access: ClassVar[str] = "change"
    part: ClassVar[str] = "add-sample"

    @classmethod
    def verdict(cls, request, record, may_see=None):
        """Refuse a published dataset, whatever the viewer may otherwise do."""
        verdict = super().verdict(request, record, may_see)
        if verdict == cls.OPEN and record.published:
            return cls.REFUSED
        return verdict

    @property
    def dataset(self) -> Dataset:
        """The dataset the sample is added to."""
        return self.base_object


@plugin_registry.register(Dataset, menu=False)
class ChooseSampleType(AddingPage, FairDMTemplateView):
    """Ask which registered sample type to add, or go straight to the only one."""

    name = "add-sample"
    url_path = "add-sample"
    page_title = _("Add a sample")
    template_name = "sample/add_sample_types.html"

    def get_page_lead(self):
        """Name the dataset the sample is added to."""
        return gettext("to %(dataset)s") % {"dataset": self.dataset}

    def type_entries(self):
        """List the types to choose from, each with the address of its form."""
        entries = []
        for model in registered_types():
            config = registry.get_for_model(model)
            name = config.get_display_name()
            description = config.get_description()
            entries.append(
                {
                    "name": name,
                    # A type that describes itself with nothing but its name says it once.
                    "description": ""
                    if description.lower() == name.lower()
                    else description,
                    "url": reverse(
                        self.dataset, "add-sample-type", type=config.get_slug()
                    ),
                }
            )
        return entries

    def get(self, request, *args, **kwargs):
        """Go to the form of the one registered type, when there is only one."""
        entries = self.type_entries()
        if not entries:
            raise Http404(gettext("The portal registers no sample type."))
        if len(entries) == 1:
            return redirect(entries[0]["url"])
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        """Add the types to choose from."""
        context = super().get_context_data(**kwargs)
        context["types"] = self.type_entries()
        return context


@plugin_registry.register(Dataset, menu=False)
class AddSample(AddingPage, FairDMCreateView):
    """Add a sample of one registered type to the dataset, with the form its type creates records with."""

    name = "add-sample-type"
    url_path = "add-sample/<slug:type>"
    page_title = _("Add %(verbose_name)s")

    def dispatch(self, request, *args, **kwargs):
        """Find the type the address names before the page is built."""
        self.model = self.find_type(kwargs["type"])
        return super().dispatch(request, *args, **kwargs)

    @staticmethod
    def find_type(slug):
        """Find the registered sample type an address names.

        Args:
            slug: The type's address name.

        Returns:
            The model class.

        Raises:
            Http404: The portal registers no sample type of that name.
        """
        for model in registered_types():
            if registry.get_for_model(model).get_slug() == slug:
                return model
        raise Http404(gettext("The portal has no sample type of that name."))

    def get_form_class(self):
        """Use the form the type's registration creates records with."""
        return registry.get_for_model(self.model).get_form_class()

    def get_form_kwargs(self):
        """Start the sample in the dataset, so the form validates it there."""
        kwargs = super().get_form_kwargs()
        kwargs["instance"] = self.model(dataset=self.dataset)
        if takes_request(self.get_form_class()):
            kwargs["request"] = self.request
        return kwargs

    def get_form(self, form_class=None):
        """Drop the choice of dataset and the form tag and buttons the page draws itself."""
        form = super().get_form(form_class)
        form.fields.pop("dataset", None)
        return self.without_form_tag(form)

    def get_success_message(self, cleaned_data):
        """Tell the person which sample was added."""
        return gettext("Added %(name)s.") % {"name": self.object}

    def get_success_url(self):
        """Open the sample that was added."""
        return self.object.get_absolute_url()
