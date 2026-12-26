"""Adding a sample or a measurement from the portal's pages (FS-013 US-10, FS-014 US-5, FS-008 US-12).

Prototype. Someone who may change a dataset is offered Add on its page and on its Samples and
Measurements tabs, and Add measurement on a sample's page. The add page asks which registered type
when more than one is, then offers that type's form with the dataset set (and, from a sample, the
sample chosen and its dataset offered first). Saving lists the person who added the record on it at
the manage level, as creating a project or dataset does, and leads to the record's page.

The rebuild decides where these views live, alongside the editing pages in
``fairdm.core.editing``.
"""

import inspect

from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import redirect
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from fairdm import plugins
from fairdm.contrib.contributors.services.crediting import Crediting
from fairdm.contrib.plugins.access import has_perm
from fairdm.core.measurement.models import Measurement
from fairdm.core.sample.models import Sample
from fairdm.registry import registry
from fairdm.views import FairDMCreateView, FairDMTemplateView

from .models import Dataset

KINDS = ("sample", "measurement")


def may_add(request, dataset):
    """Say whether the viewer may add samples and measurements to a dataset.

    Args:
        request: The current request.
        dataset: The dataset.

    Returns:
        True for someone holding ``dataset.change_dataset`` on it, as for its editing pages.
    """
    return request.user.is_authenticated and has_perm(
        request, "dataset.change_dataset", dataset
    )


def registered(kind):
    """List the registered types of a kind, by name.

    Args:
        kind: ``sample`` or ``measurement``.

    Returns:
        ``[{model, slug, name}]``, sorted by name.
    """
    models = registry.samples if kind == "sample" else registry.measurements
    entries = []
    for model in models:
        config = registry.get_for_model(model)
        entries.append(
            {
                "model": model,
                "slug": config.get_slug(),
                "name": (lambda n: n[:1].upper() + n[1:])(str(config.get_verbose_name())),
            }
        )
    return sorted(entries, key=lambda e: e["name"])


def type_entry(kind, slug):
    """Find a registered type by its slug.

    Raises:
        Http404: No type of that kind has the slug.
    """
    for entry in registered(kind):
        if entry["slug"] == slug:
            return entry
    raise Http404(_("The portal has no record type of that name."))


def add_menu(request, dataset):
    """Build the dataset page's Add menu: each registered type, grouped by kind.

    Args:
        request: The current request.
        dataset: The dataset.

    Returns:
        ``{"groups": [{kind, title, entries: [{name, url}]}]}``, or None when the viewer may not add
        or no type is registered.
    """
    if not may_add(request, dataset):
        return None
    titles = {"sample": _("Samples"), "measurement": _("Measurements")}
    groups = []
    for kind in KINDS:
        entries = [
            {
                "name": e["name"],
                "url": plugins.reverse(dataset, "add-record", kind=kind, type=e["slug"]),
            }
            for e in registered(kind)
        ]
        if entries:
            groups.append({"kind": kind, "title": titles[kind], "entries": entries})
    if not groups:
        return None
    return {
        "groups": groups,
        "sample_url": plugins.reverse(dataset, "add-chooser", kind="sample")
        if any(g["kind"] == "sample" for g in groups)
        else None,
    }


def tab_add_url(request, dataset, kind, slug):
    """Give the Samples or Measurements tab's Add address for the type the tab shows.

    Returns:
        The address, or None when the viewer may not add or the type is not registered.
    """
    if dataset is None or not may_add(request, dataset):
        return None
    if not any(e["slug"] == slug for e in registered(kind)):
        return None
    return plugins.reverse(dataset, "add-record", kind=kind, type=slug)


def sample_add_menu(request, sample):
    """Build a sample page's Add measurement menu.

    Offered to someone who may change the sample's dataset, so the measurement can belong to it.

    Returns:
        ``[{name, url}]``, or None.
    """
    dataset = Dataset.all_objects.filter(pk=sample.dataset_id).first()
    if dataset is None or not may_add(request, dataset):
        return None
    entries = [
        {
            "name": e["name"],
            "url": plugins.reverse(dataset, "add-record", kind="measurement", type=e["slug"])
            + f"?sample={sample.uuid}",
        }
        for e in registered("measurement")
    ]
    return entries or None


class AddPage(plugins.Plugin):
    """What both add pages share: the kind in the address, and who may open them."""

    def dispatch(self, request, *args, **kwargs):
        """Refuse an unknown kind with 404, and someone who may not add with 403 or sign-in."""
        if kwargs.get("kind") not in KINDS:
            raise Http404
        self.kind = kwargs["kind"]
        dataset = self.base_object
        if not request.user.is_authenticated:
            from django.contrib.auth.views import redirect_to_login

            return redirect_to_login(request.get_full_path())
        if not may_add(request, dataset):
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def has_permission(self):
        """Leave the decision to ``dispatch``, which answers as the editing pages do."""
        return True

    def get_breadcrumbs(self):
        """Lead from the dataset to the page."""
        trail = super().get_breadcrumbs()
        trail.append({"text": str(self.get_page_title())})
        return trail


@plugins.register(Dataset, menu=False)
class AddChooser(AddPage, FairDMTemplateView):
    """Ask which registered type to add when there is more than one; go straight on when one."""

    url_path = "add/<str:kind>"
    name = "add-chooser"
    template_name = "dataset/add_chooser.html"

    def get(self, request, *args, **kwargs):
        """Skip the question when the portal registers one type of the kind."""
        entries = registered(self.kind)
        if not entries:
            raise Http404
        if len(entries) == 1:
            return redirect(
                plugins.reverse(
                    self.base_object, "add-record", kind=self.kind, type=entries[0]["slug"]
                )
            )
        return super().get(request, *args, **kwargs)

    def get_page_title(self):
        """Name what is being added."""
        return _("Add a sample") if self.kind == "sample" else _("Add a measurement")

    def get_page_lead(self):
        """Name the dataset."""
        return _("to %(dataset)s") % {"dataset": self.base_object}

    def get_context_data(self, **kwargs):
        """List the types, each with how many the dataset holds."""
        context = super().get_context_data(**kwargs)
        dataset = self.base_object
        base = Sample if self.kind == "sample" else Measurement
        entries = []
        for e in registered(self.kind):
            entries.append(
                {
                    "name": e["name"],
                    "count": base.objects.filter(dataset=dataset)
                    .instance_of(e["model"])
                    .count(),
                    "url": plugins.reverse(dataset, "add-record", kind=self.kind, type=e["slug"]),
                }
            )
        context.update(kind=self.kind, entries=entries, dataset=dataset)
        return context


@plugins.register(Dataset, menu=False)
class AddRecord(AddPage, FairDMCreateView):
    """The type's own form, with the dataset set, which saves a new sample or measurement."""

    url_path = "add/<str:kind>/<slug:type>"
    name = "add-record"
    template_name = "dataset/add_record.html"

    def dispatch(self, request, *args, **kwargs):
        """Find the type before anything else, so an unknown one answers 404."""
        if kwargs.get("kind") in KINDS:
            self.entry = type_entry(kwargs["kind"], kwargs.get("type"))
            self.model = self.entry["model"]
        return super().dispatch(request, *args, **kwargs)

    def get_page_title(self):
        """Name the type being added."""
        return _("Add %(type)s") % {"type": self.entry["name"].lower()}

    def get_page_lead(self):
        """Name the dataset."""
        return _("to %(dataset)s") % {"dataset": self.base_object}

    @property
    def from_sample(self):
        """The sample a measurement is being added to, when the page was opened from one."""
        uuid = self.request.GET.get("sample") or self.request.POST.get("from_sample")
        if self.kind != "measurement" or not uuid:
            return None
        return Sample.objects.filter(uuid=uuid).visible_to(self.request.user).first()

    def get_form_class(self):
        """Use the form the type's registration creates records with."""
        return registry.get_for_model(self.model).get_form_class()

    def get_form_kwargs(self):
        """Pass the request where the form takes it, and set the sample and dataset first."""
        kwargs = super().get_form_kwargs()
        parameters = inspect.signature(self.get_form_class()).parameters.values()
        if any(p.name == "request" or p.kind is p.VAR_KEYWORD for p in parameters):
            kwargs["request"] = self.request
        initial = kwargs.setdefault("initial", {})
        sample = self.from_sample
        if sample is not None:
            initial["sample"] = sample.pk
            initial["dataset"] = sample.dataset_id
        return kwargs

    def get_form(self, form_class=None):
        """Drop the dataset field, which the address sets, and the form's own tag and buttons.

        From a sample, a measurement keeps its dataset field with the sample's dataset chosen, so
        it can belong to another dataset the person may change (FS-014 US-5).
        """
        form = super().get_form(form_class)
        if self.from_sample is None:
            form.fields.pop("dataset", None)
            form.instance.dataset = self.base_object
        helper = getattr(form, "helper", None)
        if helper is not None:
            helper.form_tag = False
            helper.inputs = []
        return form

    def form_valid(self, form):
        """Save the record in the dataset and list the person who added it as its manager."""
        response = super().form_valid(form)
        Crediting(self.object).make_creator(self.request.user)
        return response

    def get_success_message(self, cleaned_data):
        """Say what was added."""
        return gettext("Added %(name)s.") % {"name": self.object}

    def get_success_url(self):
        """Lead to the new record's page."""
        return self.object.get_absolute_url()

    def get_context_data(self, **kwargs):
        """Add the dataset, the sample it was opened from, and where Cancel leads."""
        context = super().get_context_data(**kwargs)
        sample = self.from_sample
        context.update(
            dataset=self.base_object,
            from_sample=sample,
            cancel_url=(sample or self.base_object).get_absolute_url(),
        )
        return context
