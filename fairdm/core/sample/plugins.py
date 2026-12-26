"""Registered pages for a sample: its overview."""

from typing import Any

from django.contrib.contenttypes.models import ContentType
from django.db.models import Count
from django.utils.translation import gettext, ngettext
from django.utils.translation import gettext_lazy as _
from django.views.generic import RedirectView

from fairdm import plugins
from fairdm.contrib.formats.writers import jsonld
from fairdm.contrib.plugins import Plugin
from fairdm.contrib.plugins.access import has_perm
from fairdm.core.measurement.models import Measurement
from fairdm.core.overview import json_ld, safe_reverse, sentence_case
from fairdm.core.plugins import CitationFile, TypedOverviewPlugin
from fairdm.core.vocabularies import (
    CONTRIBUTOR_ROLES,
    DATE_TYPES,
    DESCRIPTION_TYPES,
    IGSN,
    SAMPLE_STATUS,
    SAMPLE_STATUS_DESTROYED,
    SAMPLE_STATUS_UNKNOWN,
)
from fairdm.views.permalink import get_permalink

from .models import Sample, SampleRelation


class OverviewRedirect(Plugin, RedirectView):
    """Send ``overview/``, where a sample's page used to live, to the record's own address.

    It looks at no record. The page it leads to decides who may see the sample, so a private
    sample and an address that does not exist get the same answer here.
    """

    name = "redirect"
    url_path = "overview"
    pattern_name = "sample:overview"
    permanent = True
    query_string = True

    def has_permission(self):
        """Let everyone through to the page that decides."""
        return True


@plugins.register(Sample, label=_("Overview"), icon="view", order=0)
class Overview(TypedOverviewPlugin):
    """The sample's own page, drawn from ``sample/sample_overview.html``, which reads only the
    base ``Sample`` model. A sample type adds its own content with
    ``<app_label>/<model_name>_overview.html``; see :class:`TypedOverviewPlugin`.

    A physical sample is best understood through its history: collected, prepared, stored,
    perhaps destroyed. The sample vocabularies already describe that history three ways (a date
    type, a contributor role and a description type for each step), so the page puts them back
    together as one timeline instead of three unrelated lists.

    Attributes:
        lifecycle: Each step in a sample's history as its date type, the contributor role that
            performs it, the description type that explains it and what the page calls it. The
            order is the order a specimen usually moves through; dated steps are then sorted by
            their dates.
        status_variants: The theme colour each custody status carries. Only "destroyed" is a
            warning to a reuser; the rest report where the specimen is.
        status_meanings: What each status means to someone hoping to re-examine the specimen.
        measurements_shown: How many measurements are listed before the rest are counted.
            The list is filtered by type in the page, so it holds enough of each to
            filter.
    """

    # The overview edits no fields, so it declares no fieldsets.
    fieldsets: list[tuple[str | None, dict[str, Any]]] = []
    base_model = Sample
    fallback_template = "sample/sample_overview.html"
    # The root of the sample's address, as the other overviews are. Left unset the plugin base
    # would mount it at `overview/`, and the record's own address would answer 404.
    url_path = None
    extra_views = [OverviewRedirect, CitationFile]

    lifecycle = [
        (f"{DATE_TYPES}/created", None, None, _("Created")),
        (
            f"{DATE_TYPES}/collected",
            f"{CONTRIBUTOR_ROLES}/collection",
            f"{DESCRIPTION_TYPES}/sample-collection",
            _("Collected"),
        ),
        (
            f"{DATE_TYPES}/prepared",
            f"{CONTRIBUTOR_ROLES}/preparation",
            f"{DESCRIPTION_TYPES}/sample-preparation",
            _("Prepared"),
        ),
        (
            f"{DATE_TYPES}/archival",
            f"{CONTRIBUTOR_ROLES}/storage",
            f"{DESCRIPTION_TYPES}/sample-storage",
            _("Archived"),
        ),
        (f"{DATE_TYPES}/returned", None, None, _("Returned")),
        (
            f"{DATE_TYPES}/restored",
            f"{CONTRIBUTOR_ROLES}/restoration",
            None,
            _("Restored"),
        ),
        (
            f"{DATE_TYPES}/destroyed",
            f"{CONTRIBUTOR_ROLES}/destruction",
            f"{DESCRIPTION_TYPES}/sample-destruction",
            _("Destroyed"),
        ),
    ]
    status_variants = {
        f"{SAMPLE_STATUS}/available": "success",
        f"{SAMPLE_STATUS}/in-use": "info",
        f"{SAMPLE_STATUS}/stored": "neutral",
        SAMPLE_STATUS_DESTROYED: "error",
    }
    status_meanings = {
        f"{SAMPLE_STATUS}/available": _(
            "The specimen can be requested for further study."
        ),
        f"{SAMPLE_STATUS}/in-use": _(
            "The specimen is being worked on and may not be available."
        ),
        f"{SAMPLE_STATUS}/stored": _("The specimen is archived and can be retrieved."),
        SAMPLE_STATUS_DESTROYED: _("The specimen no longer exists. Its data remains."),
        SAMPLE_STATUS_UNKNOWN: _("Where the specimen is now has not been recorded."),
    }
    measurements_shown = 30

    def get_context_data(self, **kwargs):
        """Add the sample and everything the overview page draws."""
        from fairdm.core.project.plugins import project_is_visible

        context = super().get_context_data(**kwargs)
        sample = self.base_object
        entries = self.get_credits()
        descriptions = {d.type_id: d.value for d in sample.descriptions.all()}
        dates = {d.type_id: d.value for d in sample.dates.all()}
        measurements = self.get_measurements()
        relations = self.get_related_samples()
        status = self.get_status()
        project = sample.dataset.project
        if project is not None and not project_is_visible(self.request, project):
            project = None
        identifiers = self.get_identifiers()

        context["sample"] = sample
        context.update(
            {
                "record": sample,
                "overview_icon": "sample",
                "can_manage": has_perm(
                    self.request, "dataset.change_dataset", sample.dataset
                ),
                "sample_type": str(type(sample)._meta.verbose_name),
                "status": status,
                "lifecycle": self.get_timeline(
                    self.lifecycle, dates, descriptions, entries
                ),
                "notes": descriptions.get(f"{DESCRIPTION_TYPES}/other"),
                "measurements": measurements,
                "measurement_types": self.get_measurement_types(),
                "relations": relations,
                "location": sample.location,
                "has_map": sample.location is not None,
                "primary_identifier": self.get_primary_identifier(identifiers),
                "project": project,
                "counts": {
                    "measurements": measurements["total"],
                    "related": len(relations["parents"]) + len(relations["children"]),
                    "related_desc": self.get_relations_summary(relations),
                    "people": len(entries),
                },
                "citation": self.get_citation_details(entries, dates, identifiers),
                "identifiers": identifiers,
                "api_url": sample.get_api_url(),
                "measurements_url": safe_reverse(
                    "sample:measurements", uuid=sample.uuid
                ),
                "type_info": self.get_type_info(),
                "people": self.get_people(entries),
                "details": self.get_details(project, status),
            }
        )
        context["json_ld"] = json_ld(jsonld.JsonLd(self, context).describe())
        # FS-014 US-5: Add measurement, for someone who may change the sample's dataset (prototype).
        from fairdm.core.dataset.adding import sample_add_menu

        context["add_measurement_menu"] = sample_add_menu(self.request, sample)
        return context

    def get_status(self):
        """Read the sample's custody status as the page shows it.

        Returns:
            The address of the stored status, its label, the badge colour, what it means for
            re-examining the specimen and whether the specimen is destroyed.
        """
        sample = self.base_object
        value = sample.status_id or SAMPLE_STATUS_UNKNOWN
        return {
            "value": value,
            "label": sample.get_status_label() or value,
            "variant": self.status_variants.get(value),
            "meaning": self.status_meanings.get(value, ""),
            "destroyed": value == SAMPLE_STATUS_DESTROYED,
        }

    def get_details(self, project, status):
        """Write the fact sheet's entries: where the sample sits, its licence, status and dates.

        Args:
            project: The parent project, or ``None`` when there is none or the viewer may not see it.
            status: The sample's status, from :meth:`get_status`.

        Returns:
            The entries for :class:`c-overview.sheet`.
        """
        sample = self.base_object
        parents = []
        if project is not None:
            parents.append(
                {"label": gettext("Project"), "icon": "project", "record": project}
            )
        parents.append(
            {"label": gettext("Dataset"), "icon": "dataset", "record": sample.dataset}
        )
        parents.append(self.get_license_entry(sample.dataset.license))
        return [
            *parents,
            {
                "label": gettext("Status"),
                "icon": "box",
                "text": status["label"],
                "note": status["meaning"],
            },
            {"label": gettext("Added"), "icon": "calendar", "date": sample.added},
            {"label": gettext("Last updated"), "icon": "time", "date": sample.modified},
        ]

    def get_citation_details(self, entries, dates, identifiers):
        """Write the citation, in DataCite's form for a physical object.

        Args:
            entries: The record's credits, from :meth:`get_credits`.
            dates: The sample's dates, by type.
            identifiers: The sample's identifiers, from :meth:`get_identifiers`.

        Returns:
            The card's title and text, with a note when the sample has no IGSN.
        """
        sample = self.base_object
        igsn = next((i for i in identifiers if i["type"].uri == IGSN), None)
        collected = dates.get(f"{DATE_TYPES}/collected")
        authors = self.get_contributors_with_role(
            entries, f"{CONTRIBUTOR_ROLES}/collection", cited_only=True
        )
        year = getattr(collected, "year", None) or sample.added.year
        title = f"{sample.name} [{type(sample)._meta.verbose_name}]"
        link = igsn["link"] if igsn else get_permalink(sample, self.request)
        text = self.get_citation(authors=authors, year=year, title=title, link=link)
        work = self.build_citation(authors=authors, year=year, title=title, link=link)
        citation = {
            "title": gettext("Citation"),
            "text": text,
            **self.get_cited_details(work, text),
        }
        if not igsn:
            citation["note"] = gettext(
                "This sample has no IGSN, so the citation points at this page. An IGSN gives the "
                "physical specimen an identifier that outlives the portal."
            )
        return citation

    def get_visible_measurements(self):
        """Select the measurements made on this sample that the viewer may see.

        A measurement can belong to a different dataset than its sample, which is how one team
        measures another team's specimens. Each is shown only if the viewer may see its own
        dataset, and being on the sample's dataset team opens nothing else.

        Returns:
            The measurements, as a queryset.
        """
        return Measurement.objects.filter(sample=self.base_object).visible_to(
            self.request.user
        )

    def get_measurements(self):
        """Read the measurements made on this sample, most recent first.

        Returns:
            The measurements shown, how many the viewer may see and how many are left
            over. Each shown entry carries its type's name and ``type_key``, the key its
            type has in :meth:`get_measurement_types`.
        """
        sample = self.base_object
        queryset = (
            self.get_visible_measurements().select_related("dataset").order_by("-added")
        )
        total = queryset.count()
        items = [
            {
                "measurement": m,
                "type": sentence_case(type(m)._meta.verbose_name),
                "type_key": type(m)._meta.label_lower,
                "elsewhere": m.dataset_id != sample.dataset_id,
            }
            for m in queryset[: self.measurements_shown]
        ]
        return {
            "items": items,
            "total": total,
            "more": max(total - self.measurements_shown, 0),
        }

    def get_measurement_types(self):
        """Count the visible measurements on this sample by type, for the type filter.

        Returns:
            One ``{"key", "label", "n"}`` entry per type, the most measured first.
            ``key`` is the model's label, which each listed measurement carries as
            ``type_key``.
        """
        rows = (
            self.get_visible_measurements()
            .values("polymorphic_ctype")
            .annotate(n=Count("pk"))
            .order_by("-n", "polymorphic_ctype")
        )
        types = []
        for row in rows:
            model = ContentType.objects.get_for_id(
                row["polymorphic_ctype"]
            ).model_class()
            if model is not None:
                types.append(
                    {
                        "key": model._meta.label_lower,
                        "label": sentence_case(model._meta.verbose_name_plural),
                        "n": row["n"],
                    }
                )
        return types

    def get_related_samples(self):
        """Read the sample's parents and subsamples.

        Either may sit in another dataset, so each is checked against its own dataset. One the
        viewer may not see is described, never named or linked, and is counted in ``hidden``.

        Returns:
            The visible relations, all together and split into parents and subsamples, and how
            many the viewer may not see.
        """
        sample = self.base_object
        parents = [
            r.target_id
            for r in SampleRelation.objects.filter(source=sample, type="child_of")
        ]
        children = [
            r.source_id
            for r in SampleRelation.objects.filter(target=sample, type="child_of")
        ]
        visible = (
            Sample.objects.filter(pk__in=parents + children)
            .visible_to(self.request.user)
            .in_bulk()
        )

        def entries(pks, relation):
            shown = [visible[pk] for pk in pks if pk in visible]
            return [
                {
                    "sample": s,
                    "type": sentence_case(type(s)._meta.verbose_name),
                    "relation": relation,
                    "elsewhere": s.dataset_id != sample.dataset_id,
                }
                for s in shown
            ], len(pks) - len(shown)

        parent_entries, hidden_parents = entries(parents, gettext("Parent sample"))
        child_entries, hidden_children = entries(children, gettext("Subsample"))
        return {
            "items": parent_entries + child_entries,
            "parents": parent_entries,
            "children": child_entries,
            "hidden": hidden_parents + hidden_children,
        }

    def get_relations_summary(self, relations):
        """Say how many parents and subsamples are shown, for the figure's caption.

        Args:
            relations: The relations, from :meth:`get_related_samples`.

        Returns:
            For example "1 parent · 2 subsamples", or "None recorded".
        """
        parts = []
        if relations["parents"]:
            parts.append(
                ngettext("%(n)s parent", "%(n)s parents", len(relations["parents"]))
                % {"n": len(relations["parents"])}
            )
        if relations["children"]:
            parts.append(
                ngettext(
                    "%(n)s subsample", "%(n)s subsamples", len(relations["children"])
                )
                % {"n": len(relations["children"])}
            )
        return " · ".join(parts) or gettext("None recorded")
