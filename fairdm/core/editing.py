"""The pages that edit a record, written once and registered on every record type.

A project, a dataset, a sample and a measurement are edited through the same pages, each a plugin
registered on all four models. A sample or measurement type a portal registers gets them with no
further work. Each is reached from an Edit control on the overview panel that shows the part it
changes, never from the tabs.
"""

import inspect
from collections import Counter
from typing import ClassVar

from django.contrib import messages
from django.db import transaction
from django.forms import modelform_factory
from django.http import Http404
from django.urls import reverse
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _
from meta.views import MetadataMixin
from mvp.views import MVPFormView

from fairdm.contrib.contributors.access import RecordAccess
from fairdm.contrib.plugins import Plugin
from fairdm.contrib.plugins import registry as plugin_registry
from fairdm.contrib.plugins import reverse as plugin_reverse
from fairdm.contrib.plugins.access import can_open, has_perm
from fairdm.core.dataset.forms import DatasetForm
from fairdm.core.dataset.models import (
    Dataset,
    DatasetDescription,
    PublishedDatasetProtect,
)
from fairdm.core.descriptions import VocabularyDescriptionsForm
from fairdm.core.forms import KeywordForm
from fairdm.core.identifiers import does_not_resolve
from fairdm.core.measurement.models import Measurement, MeasurementDescription
from fairdm.core.project.forms import ProjectForm
from fairdm.core.project.models import (
    Project,
    ProjectDescription,
    PublicDatasetsProtect,
)
from fairdm.core.related_records import (
    DatasetDatesInline,
    DatasetIdentifierInline,
    MeasurementDateInline,
    MeasurementIdentifierInline,
    ProjectDatesInline,
    ProjectIdentifierInline,
    SampleDateInline,
    SampleIdentifierInline,
)
from fairdm.core.sample.models import Sample, SampleDescription, SampleRelation
from fairdm.registry import registry
from fairdm.utils.choices import Visibility
from fairdm.views import FairDMDeleteView, FairDMUpdateView


class RecordEditingPage(Plugin):
    """What every editing page shares: who may open it and where it leads afterwards.

    A page names its right in ``access``. The rule that reads it lives here, because one page is
    registered on four record types and a plugin has one ``permission`` attribute, not four.

    A request is answered in this order, on every request, so a save is refused as a view is:

    1. A viewer who may neither see the record nor holds the right on it gets a 404, as for a
       record that does not exist.
    2. A visitor who may see the record and may not use the page is sent to sign in.
    3. A signed-in person who may see the record and may not use the page gets a 403.

    Attributes:
        access: ``"change"`` for the pages that edit the record, ``"delete"`` for the one that
            removes it.
        part: The part of the record the page changes, which names its link in
            :func:`edit_links`.
    """

    OPEN: ClassVar[str] = "open"
    MISSING: ClassVar[str] = "missing"
    REFUSED: ClassVar[str] = "refused"

    PERMISSIONS: ClassVar[dict[str, dict[type, str]]] = {
        "change": {
            Project: "project.change_project",
            Dataset: "dataset.change_dataset",
            Sample: "sample.change_sample",
            Measurement: "measurement.change_measurement",
        },
        "delete": {
            Project: "project.delete_project",
            Dataset: "dataset.delete_dataset",
            Sample: "sample.delete_sample",
            Measurement: "measurement.delete_measurement",
        },
    }

    access: ClassVar[str] = "change"
    part: ClassVar[str] = ""

    @classmethod
    def permission_for(cls, record):
        """Name the permission that opens this page on a record.

        Args:
            record: A project, dataset, sample or measurement, of any registered type.

        Returns:
            The permission, with its app label.
        """
        return cls.PERMISSIONS[cls.access][RecordAccess(record).model]

    @staticmethod
    def overview_for(record):
        """Find the overview page of the record's kind, whose check decides who may see it.

        Resolved when asked, because the record modules import this module.

        Args:
            record: A project, dataset, sample or measurement, of any registered type.

        Returns:
            The overview plugin class.
        """
        from fairdm.core.dataset.plugins import Overview as DatasetOverview
        from fairdm.core.measurement.plugins import Overview as MeasurementOverview
        from fairdm.core.project.plugins import Overview as ProjectOverview
        from fairdm.core.sample.plugins import Overview as SampleOverview

        return {
            Project: ProjectOverview,
            Dataset: DatasetOverview,
            Sample: SampleOverview,
            Measurement: MeasurementOverview,
        }[RecordAccess(record).model]

    @classmethod
    def verdict(cls, request, record, may_see=None):
        """Decide what the viewer is told when they ask for this page on a record.

        Args:
            request: The current request.
            record: The record the page belongs to.
            may_see: Whether the viewer may open the record's overview, when the caller already
                knows. Left out, it is checked here.

        Returns:
            ``OPEN`` when the page may run, ``MISSING`` when the viewer is to be told the record
            does not exist, ``REFUSED`` when they may see the record and may not use the page.
        """
        permission = cls.permission_for(record)
        if may_see is None:
            may_see = can_open(cls.overview_for(record), request, record)
        if not may_see and not request.user.has_perm(permission, record):
            return cls.MISSING
        return cls.OPEN if has_perm(request, permission, record) else cls.REFUSED

    @classmethod
    def may_be_used_by(cls, request, record, may_see=None):
        """Say whether the page would open for the viewer, so its Edit control is shown.

        Args:
            request: The current request.
            record: The record the page belongs to.
            may_see: Whether the viewer may open the record's overview, when the caller already
                knows.

        Returns:
            True when the page would run.
        """
        return cls.verdict(request, record, may_see) == cls.OPEN

    def dispatch(self, request, *args, **kwargs):
        """Answer 404 for a record the viewer may not see, before any other refusal."""
        record = self.base_object
        if record is None or self.verdict(request, record) == self.MISSING:
            kind = (
                RecordAccess(record).kind if record is not None else gettext("record")
            )
            raise Http404(
                gettext("No %(kind)s matches the given query.") % {"kind": kind}
            )
        return super().dispatch(request, *args, **kwargs)

    def has_permission(self):
        """Open the page for whoever ``verdict`` admits, so the save is checked as the view is."""
        return self.may_be_used_by(self.request, self.base_object)

    def get_object(self, queryset=None):
        """Edit the record the address names, so no page depends on a ``model`` attribute."""
        return self.base_object

    @staticmethod
    def name_of(record):
        """Name a record as a person does: a measurement by its name, else its portal ID.

        Args:
            record: A project, dataset, sample or measurement, of any registered type.

        Returns:
            The name to show for the record.
        """
        if RecordAccess(record).model is Measurement:
            return record.name or str(record.uuid)
        return str(record)

    @property
    def record_name(self):
        """The page's record, named by :meth:`name_of`."""
        return self.name_of(self.base_object)

    @staticmethod
    def without_form_tag(form):
        """Strip a form's crispy helper of the tag and buttons, which the page draws itself.

        A form element nested in another ends the outer one early, leaving the page's Save
        buttons outside any form.

        Args:
            form: A form that may carry a crispy ``helper``.

        Returns:
            The same form.
        """
        helper = getattr(form, "helper", None)
        if helper is not None:
            helper.form_tag = False
            helper.inputs = []
        return form

    def get_success_message(self, cleaned_data):
        """Tell the person which record was saved."""
        return gettext("Saved %(name)s.") % {"name": self.record_name}

    def get_success_url(self):
        """Return to the record's own page."""
        return self.base_object.get_absolute_url()


@plugin_registry.register(Project, Dataset, Sample, Measurement, menu=False)
class EditDetails(RecordEditingPage, FairDMUpdateView):
    """Edit the record's own fields.

    A sample or measurement is edited with the form its registered type creates records with, less
    the fields that would move it to another dataset or sample. Dates and identifiers have pages
    of their own.
    """

    name = "edit"
    access = "change"
    part = "details"
    page_title = _("Edit details")  # type: ignore[assignment]

    def get_form_class(self):
        """Choose the record's form by its kind, and by its registered type for a sample or measurement."""
        record = self.base_object
        core = RecordAccess(record).model
        if core is Project:
            return ProjectForm
        if core is Dataset:
            return DatasetForm
        model = type(record)
        if registry.is_registered(model):
            return registry.get_for_model(model).get_form_class()
        return modelform_factory(model, fields=("name", "image"))

    def get_form_kwargs(self):
        """Pass the request to a form whose constructor names it or takes keyword arguments."""
        kwargs = super().get_form_kwargs()
        parameters = inspect.signature(self.get_form_class()).parameters.values()
        if any(p.name == "request" or p.kind is p.VAR_KEYWORD for p in parameters):
            kwargs["request"] = self.request
        return kwargs

    def get_form(self, form_class=None):
        """Drop the fields that move a record and the form tag and buttons the page draws itself."""
        form = super().get_form(form_class)
        if RecordAccess(self.base_object).model in {Sample, Measurement}:
            for name in ("dataset", "sample"):
                form.fields.pop(name, None)
        return self.without_form_tag(form)


@plugin_registry.register(Project, Dataset, Sample, Measurement, menu=False)
class EditDescriptions(RecordEditingPage, MetadataMixin, MVPFormView):
    """Edit the record's descriptions, one area per type its vocabulary offers."""

    name = "descriptions"
    access = "change"
    part = "descriptions"
    page_title = _("Descriptions")  # type: ignore[assignment]
    form_class = VocabularyDescriptionsForm
    # A plain form view derives no template from a model, so Django raises if this is unset.
    template_name = "form_view.html"

    DESCRIPTIONS: ClassVar[dict[type, type]] = {
        Project: ProjectDescription,
        Dataset: DatasetDescription,
        Sample: SampleDescription,
        Measurement: MeasurementDescription,
    }

    def get_form_kwargs(self):
        """Pass the description model and the record to the form."""
        kwargs = super().get_form_kwargs()
        kwargs["related_model"] = self.DESCRIPTIONS[
            RecordAccess(self.base_object).model
        ]
        kwargs["instance"] = self.base_object
        return kwargs

    def form_valid(self, form):
        """Save the descriptions before redirecting."""
        form.save()
        return super().form_valid(form)


@plugin_registry.register(Project, Dataset, Sample, Measurement, menu=False)
class EditKeywords(RecordEditingPage, FairDMUpdateView):
    """Edit the record's free keywords: words a person types, with no vocabulary behind them.

    Choosing keywords from a controlled vocabulary is a feature of its own (#298). Vocabulary
    keywords already on a record are left as they are.
    """

    name = "keywords"
    access = "change"
    part = "keywords"
    page_title = _("Keywords")  # type: ignore[assignment]
    form_class = KeywordForm

    def get_form(self, form_class=None):
        """Drop the form tag and buttons the page draws itself."""
        return self.without_form_tag(super().get_form(form_class))


@plugin_registry.register(Project, Dataset, Sample, Measurement, menu=False)
class EditKeyDates(RecordEditingPage, FairDMUpdateView):
    """Edit the record's dates, one row per date type its vocabulary offers.

    A project and a dataset refuse an end that falls before the start.
    """

    name = "key-dates"
    access = "change"
    part = "dates"
    page_title = _("Key dates")  # type: ignore[assignment]
    fields = ()
    template_name = "editing/rows.html"

    INLINES: ClassVar[dict[type, list]] = {
        Project: [ProjectDatesInline],
        Dataset: [DatasetDatesInline],
        Sample: [SampleDateInline],
        Measurement: [MeasurementDateInline],
    }

    def get_inlines(self):
        """List the row set of this kind of record's dates."""
        return list(self.INLINES[RecordAccess(self.base_object).model])


@plugin_registry.register(Project, Dataset, Sample, Measurement, menu=False)
class EditIdentifiers(RecordEditingPage, FairDMUpdateView):
    """Edit the record's identifiers, one row per identifier type its vocabulary offers.

    The identifier the portal gives the record is its ``uuid``, which is not a row here.
    """

    name = "identifiers"
    access = "change"
    part = "identifiers"
    page_title = _("Identifiers")  # type: ignore[assignment]
    fields = ()
    template_name = "editing/rows.html"

    INLINES: ClassVar[dict[type, list]] = {
        Project: [ProjectIdentifierInline],
        Dataset: [DatasetIdentifierInline],
        Sample: [SampleIdentifierInline],
        Measurement: [MeasurementIdentifierInline],
    }

    def get_inlines(self):
        """List the row set of this kind of record's identifiers."""
        return list(self.INLINES[RecordAccess(self.base_object).model])

    def form_valid(self, form):
        """Save the rows, then warn about each identifier its registry does not know.

        Only identifiers entered or changed are asked about. The notice is a warning
        and the identifier is kept: a registry that does not yet know an identifier, or
        cannot be reached, says nothing about whether it is right.

        Args:
            form: The page's own form, which holds no fields.

        Returns:
            The redirect to the record, or the page again when a row was refused.
        """
        response = super().form_valid(form)
        if response.status_code == 302:
            for formset in self.construct_inlines():
                for identifier in self.entered_identifiers(formset):
                    if does_not_resolve(identifier.type_id, identifier.value):
                        messages.warning(
                            self.request,
                            _(
                                "'%(value)s' was saved, but it did not resolve at "
                                "doi.org. Check that it is typed correctly."
                            )
                            % {"value": identifier.value},
                        )
        return response

    @staticmethod
    def entered_identifiers(formset):
        """List the identifiers a saved row set added or whose value it changed."""
        changed = [
            row
            for row, fields in formset.changed_objects
            if {"type", "value"} & set(fields)
        ]
        return [*formset.new_objects, *changed]


@plugin_registry.register(Project, Dataset, Sample, Measurement, menu=False)
class DeleteRecord(RecordEditingPage, FairDMDeleteView):
    """Delete the record, confirmed by typing its name, or its portal ID when it has no name.

    A project and a dataset say what goes with them as counts by record type, because listing
    every row would run to thousands of lines. A sample and a measurement list the rows that go
    with them. A record that cannot be deleted says what stops it and offers no way to confirm.
    The measurements that stop a deletion and that the viewer may not see are counted in the
    ``protected_unlisted`` context entry and never named.
    """

    name = "delete"
    access = "delete"
    part = "delete"
    page_title = _("Delete")  # type: ignore[assignment]
    template_name = "editing/delete_record.html"
    require_confirmation = True
    show_related_objects = True

    def get_confirmation_value(self):
        """Ask the person to type the record's name."""
        return self.record_name

    def _collect_deletion_data(self):
        """Cache the collector's walk for the life of the request."""
        # The walk loads every row that goes with the record, and the protection check and the
        # counts both need it.
        if not hasattr(self, "deletion_data"):
            related, protected = super()._collect_deletion_data()
            self.related_unlisted = self.drop_unlisted(related)
            self.deletion_data = (related, protected)
        return self.deletion_data

    def drop_unlisted(self, related):
        """Remove from the walk what the page must not list, and count the rows that hide a sample.

        The record's own base row is dropped: a registered type reaches it through its core
        model, and it is not something that goes with the record. For a sample, a relationship
        row is dropped when either end is a sample the viewer may not see, because the row
        prints both names.

        Args:
            related: What the collector found, by model. Changed in place.

        Returns:
            How many relationship rows were dropped for naming a sample the viewer may not see.
        """
        record = self.base_object
        model = RecordAccess(record).model
        if model not in {Sample, Measurement}:
            return 0
        for instances in related.values():
            instances[:] = [
                item
                for item in instances
                if not (type(item) is model and item.pk == record.pk)
            ]
        relations = [
            item
            for instances in related.values()
            for item in instances
            if isinstance(item, SampleRelation)
        ]
        ends = {end for item in relations for end in (item.source_id, item.target_id)}
        seen = set(
            Sample.objects.visible_to(self.request.user)
            .filter(pk__in=ends)
            .values_list("pk", flat=True)
        ) | {record.pk}
        hidden = {
            item.pk
            for item in relations
            if not {item.source_id, item.target_id} <= seen
        }
        for instances in related.values():
            instances[:] = [
                item
                for item in instances
                if not (isinstance(item, SampleRelation) and item.pk in hidden)
            ]
        return len(hidden)

    def get_success_message(self, cleaned_data):
        """Tell the person which record was deleted."""
        return gettext("Deleted %(name)s.") % {"name": self.record_name}

    def get_success_url(self):
        """Lead to the dataset a sample or measurement belonged to, else to a list page.

        Read before the record goes. A person who may not open the dataset is led to the dataset
        list instead.
        """
        record = self.base_object
        model = RecordAccess(record).model
        if model in {Sample, Measurement}:
            dataset = record.dataset
            if can_open(self.overview_for(dataset), self.request, dataset):
                return dataset.get_absolute_url()
            return reverse("dataset-list")
        return reverse("dataset-list" if model is Dataset else "project-list")

    def get_context_data(self, **kwargs):
        """Add what stops the deletion, named only as far as the viewer may see, and the counts."""
        context = super().get_context_data(**kwargs)
        record = self.base_object
        model = RecordAccess(record).model
        context["protected_unlisted"] = 0
        context["related_unlisted"] = 0
        context["published_objects"] = []
        context["published_unlisted"] = 0
        if model is Project:
            public = list(record.datasets.filter(visibility=Visibility.PUBLIC))
            if public:
                context["protected_objects"] = public
            published = Dataset.all_objects.filter(project=record, published=True)
            context["published_objects"] = list(published.visible_to(self.request.user))
            context["published_unlisted"] = published.count() - len(
                context["published_objects"]
            )
        elif model is Dataset and record.published:
            context["protected_objects"] = [record]
        if (
            context["protected_objects"]
            or context["published_objects"]
            or context["published_unlisted"]
        ):
            context["is_protected"] = True
            context["form"] = None
            context["protected_kind"] = (
                "published"
                if model is Dataset
                else self.protected_kind(context["protected_objects"])
            )
            listed, unlisted = self.split_protected(context["protected_objects"])
            context["protected_objects"] = listed
            context["protected_unlisted"] = unlisted
        else:
            context["related_unlisted"] = self.related_unlisted
            if model in {Project, Dataset}:
                context["related_objects"] = self.related_objects_summary()
        return context

    @staticmethod
    def protected_kind(protected):
        """Say what kind of record stops the deletion, so the page can name it.

        Args:
            protected: The objects that stop the deletion.

        Returns:
            ``"measurements"`` or ``"datasets"`` when every object is one, else ``"records"``.
        """
        for kind, model in (("measurements", Measurement), ("datasets", Dataset)):
            if all(isinstance(item, model) for item in protected):
                return kind
        return "records"

    def split_protected(self, protected):
        """Separate what stops the deletion into what the viewer may see and a count of the rest.

        A measurement can sit in a dataset the viewer holds no level on, so it is named only when
        the viewer may see it, and then by :meth:`RecordEditingPage.name_of`.

        Args:
            protected: The objects that stop the deletion.

        Returns:
            The objects to name, and how many measurements were left out.
        """
        measurements = [item for item in protected if isinstance(item, Measurement)]
        others = [item for item in protected if not isinstance(item, Measurement)]
        seen = set(
            Measurement.objects.visible_to(self.request.user)
            .filter(pk__in=[item.pk for item in measurements])
            .values_list("pk", flat=True)
        )
        shown = [self.name_of(item) for item in measurements if item.pk in seen]
        return others + shown, len(measurements) - len(seen)

    def related_objects_summary(self):
        """Count what a project or dataset takes with it, by record type and concrete class.

        Returns:
            A list of ``(label, lines, 0)`` groups, one each for datasets, samples and
            measurements that have instances.
        """
        # Sample and Measurement are multi-table inherited, so the collector reports one row as
        # two entries. Skipping the bare base class avoids counting it twice.
        related_map, _protected = self._collect_deletion_data()
        counts = {Dataset: Counter(), Sample: Counter(), Measurement: Counter()}
        for instances in related_map.values():
            for instance in instances:
                concrete = type(instance)
                if concrete in {Sample, Measurement}:
                    continue
                for base, found in counts.items():
                    if isinstance(instance, base):
                        found[concrete] += 1
        groups = []
        for base, label in (
            (Dataset, _("Datasets")),
            (Sample, _("Samples")),
            (Measurement, _("Measurements")),
        ):
            if not counts[base]:
                continue
            lines = [
                f"{concrete._meta.verbose_name_plural.title()} ({count})"
                for concrete, count in sorted(
                    counts[base].items(),
                    key=lambda item: item[0]._meta.verbose_name_plural,
                )
            ]
            groups.append((label, lines, 0))
        return groups

    def form_valid(self, form):
        """Draw the page again in its protected state when a dataset blocks deleting."""
        try:
            # The refusal is raised from inside the delete, so it runs in its own savepoint and
            # the page can still query once the refusal is caught.
            with transaction.atomic():
                return super().form_valid(form)
        except PublishedDatasetProtect:
            # The dataset may have been published after this request read it.
            if isinstance(self.base_object, Dataset):
                self.base_object.refresh_from_db(fields=["published"])
            return self.render_to_response(
                self.get_context_data(object=self.base_object)
            )
        except PublicDatasetsProtect:
            return self.render_to_response(
                self.get_context_data(object=self.base_object)
            )


EDITING_PAGES = (
    EditDetails,
    EditDescriptions,
    EditKeywords,
    EditKeyDates,
    EditIdentifiers,
    DeleteRecord,
)


def edit_links(request, record):
    """Find the editing pages the viewer may use on a record, keyed by the part each changes.

    The overview page draws each as the Edit control on the panel that shows that part, and draws
    no control for a part that is missing here.

    Args:
        request: The current request.
        record: A project, dataset, sample or measurement, of any registered type.

    Returns:
        ``{part: address}`` for each page the viewer may open: ``details``, ``descriptions``,
        ``keywords``, ``dates``, ``identifiers`` and ``delete``.
    """
    may_see = can_open(RecordEditingPage.overview_for(record), request, record)
    return {
        page.part: plugin_reverse(record, page.get_name())
        for page in EDITING_PAGES
        if page.may_be_used_by(request, record, may_see)
    }
