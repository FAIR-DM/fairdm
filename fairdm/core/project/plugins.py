"""Registered pages for a project: overview and datasets."""

from collections import Counter

from django.db.models import Count
from django.utils import timezone
from django.utils.translation import gettext, ngettext
from django.utils.translation import gettext_lazy as _

from fairdm import plugins
from fairdm.contrib.activity.lines import recent_activity
from fairdm.contrib.plugins import Plugin
from fairdm.contrib.plugins.access import has_perm
from fairdm.contrib.plugins.mixins import (
    PrivateRecordNotFoundMixin,
)
from fairdm.core.dataset.models import Dataset
from fairdm.core.measurement.models import Measurement
from fairdm.core.overview import (
    as_date,
    format_partial_date,
    json_ld,
    safe_reverse,
)
from fairdm.core.plugins import RecordOverviewPlugin, SamplePoints
from fairdm.core.sample.models import Sample
from fairdm.core.vocabularies import (
    ABSTRACT,
    CONTACT_PERSON,
    CONTRIBUTOR_ROLES,
    CREATOR,
    DOI,
    PROJECT_END,
    PROJECT_LEADER,
    PROJECT_START,
)
from fairdm.utils.choices import Visibility
from fairdm.views.permalink import get_permalink

from ..dataset.views import DatasetListView
from .models import Project, ProjectDescription
from .transforms import to_json_ld


def project_is_visible(request, obj):
    """Return whether the request's user may view a project.

    A public project is always visible, a private one only with ``project.view_project``.
    A registered page resolves its record past filtered managers and relies on the page to gate
    itself, so without this check a private project would be readable by anyone holding its
    address. It is set as ``Overview.check``.

    Args:
        request: The current request.
        obj: The project, or ``None`` when no record has been resolved.

    Returns:
        True when the page may be shown.
    """
    if obj is None:
        return True
    if obj.visibility == Visibility.PUBLIC:
        return True
    return has_perm(request, "project.view_project", obj)


@plugins.register(Project, label=_("Overview"), icon="view", order=0)
class Overview(PrivateRecordNotFoundMixin, RecordOverviewPlugin):
    """The project's own page and the root of its collection.

    The editing pages are the shared ones in :mod:`fairdm.core.editing`, each reached from the
    panel that shows what it changes.

    ``PrivateRecordNotFoundMixin`` makes a private project answer a stranger with a 404, since a
    403 or a sign-in redirect would confirm the record exists.

    The page is a landing page, read by someone deciding whether the data is usable to them,
    someone who has to cite the project and the team keeping the record complete. Everything on it
    is derived from the project's own records, counted through ``visible_to``: the datasets, samples
    and measurements the viewer may see, so the figures always equal the Samples and Measurements
    tabs. A visitor, a member of a private dataset and the project's team each see their own share,
    with the private share called out for the team.

    Attributes:
        dataset_preview: How many datasets the page lists before it hands over to the Datasets
            page.
        lead_roles: The addresses of the roles that name the people a visitor should see first,
            in this order.
        map_counts_datasets: True, so the map panel counts the datasets the samples
            come from.
    """

    url_path = None
    model = Project
    map_counts_datasets = True
    check = staticmethod(project_is_visible)
    template_name = "project/project_detail.html"
    dataset_preview = 5
    lead_roles = [PROJECT_LEADER, f"{CONTRIBUTOR_ROLES}/project-manager"]

    @classmethod
    def get_extra_views(cls):
        """Keep the shared overview's views and add the address of the map's points."""
        return [*super().get_extra_views(), SamplePoints]

    def get_map_samples(self):
        """Give the samples the page's Samples figure counts, which the map draws.

        Returns:
            The project's samples the viewer may see.
        """
        return Sample.objects.filter(dataset__project=self.base_object).visible_to(
            self.request.user
        )

    def get_context_data(self, **kwargs):
        """Add the project and everything the overview page draws.

        The datasets, samples and measurements counted are those the viewer may see.
        """
        context = super().get_context_data(**kwargs)
        project = self.base_object
        can_manage = has_perm(self.request, "project.change_project", project)

        user = self.request.user
        datasets = Dataset.all_objects.filter(project=project).visible_to(user)
        samples = self.get_map_samples()
        measurements = Measurement.objects.filter(dataset__project=project).visible_to(
            user
        )

        page = {
            "can_manage": can_manage,
            "descriptions": self.get_descriptions(),
            "timeline": self.get_progress(),
            "team": self.get_team(),
            "funding": project.funding or [],
            "counts": self.get_counts(datasets, samples, measurements, can_manage),
            "datasets_preview": self.get_datasets_preview(datasets),
            "licenses": self.get_licenses(datasets),
            "mix": self.get_type_mix(samples, measurements),
            "growth_chart": self.get_growth_chart(samples, measurements),
            "citation": self.get_citation_details(),
            "json_ld": json_ld(to_json_ld(project)),
            "api_url": safe_reverse(
                f"api:{project._meta.model_name}-detail", uuid=project.uuid
            ),
            "urls": {
                "datasets": safe_reverse("project:dataset-list", uuid=project.uuid),
                "samples": safe_reverse("project:samples", uuid=project.uuid),
                "measurements": safe_reverse("project:measurements", uuid=project.uuid),
                "contributors": safe_reverse(
                    "project:contribution-list", uuid=project.uuid
                ),
                "update": safe_reverse("project:edit", uuid=project.uuid),
                "key_dates": safe_reverse("project:key-dates", uuid=project.uuid),
                "identifiers": safe_reverse("project:identifiers", uuid=project.uuid),
                "descriptions": safe_reverse("project:descriptions", uuid=project.uuid),
                "keywords": safe_reverse("project:keywords", uuid=project.uuid),
                "add_dataset": safe_reverse("dataset-create"),
            },
        }
        self.add_sample_map(page, samples)
        if can_manage:
            page["readiness"] = self.get_readiness(page)
        page.update(self.get_shared_context(page))

        page["activity"] = recent_activity(project, self.request)

        context["project"] = project
        context.update(page)
        return context

    def get_shared_context(self, page):
        """Provide the keys every overview page has, which the shared skeleton and cards read.

        Args:
            page: The page context gathered so far.

        Returns:
            The record, its icon, the header's people, the People, Identifiers and citation cards,
            the Details rows and, for the team, the readiness checklist.
        """
        leads = [entry["contributor"] for entry in page["team"]["leads"]]
        identifiers = self.get_identifiers()
        result = {
            "record": self.base_object,
            "overview_icon": "project",
            "has_charts": bool(page["growth_chart"]),
            "citation": {
                "title": gettext("Citation"),
                "text": page["citation"]["text"],
                "work": page["citation"]["work"],
                "formats": page["citation"]["formats"],
            },
            "identifiers": identifiers,
            "primary_identifier": self.get_primary_identifier(identifiers),
            "people": self.get_people(),
            "people_url": page["urls"]["contributors"],
            "header_people": leads,
            "header_people_label": gettext("Project leaders"),
            "details": self.get_details(page["licenses"]),
        }
        if not page["citation"]["has_doi"]:
            result["citation"]["note"] = gettext(
                "This project has no DOI, so the citation points at this page."
            )
        if "readiness" in page:
            readiness = page["readiness"]
            readiness["title"] = gettext("Metadata readiness")
            readiness["summary"] = gettext("%(done)s of %(total)s in place") % readiness
            readiness["about"] = gettext(
                "What search engines, data repositories and other researchers look for before "
                "they trust and reuse a project."
            )
            result["readiness"] = readiness
        return result

    def get_descriptions(self):
        """List the project's descriptions in the order of the project description types.

        The abstract comes first. Each entry's ``type`` is the type's address.
        """
        by_type = {d.type_id: d.value for d in self.base_object.descriptions.all()}
        return [
            {
                "type": concept.uri,
                "label": concept.display_label(),
                "value": by_type[concept.uri],
            }
            for concept in ProjectDescription.get_type_concepts()
            if by_type.get(concept.uri)
        ]

    def get_progress(self):
        """Work out the project's start, its end and how far through it today is, in whole years.

        Returns:
            The start and end as recorded and as dates, the percentage elapsed, the year the
            project is in and a label saying where it stands.
        """
        dates = {d.type_id: d.value for d in self.base_object.dates.all()}
        start, end = dates.get(PROJECT_START), dates.get(PROJECT_END)
        start_date, end_date = as_date(start), as_date(end)
        result = {
            "start": start,
            "end": end,
            "start_date": start_date,
            "end_date": end_date,
            "start_text": format_partial_date(start),
            "end_text": format_partial_date(end),
            "percent": None,
            "year": None,
            "years": None,
        }
        if start_date and end_date and end_date > start_date:
            today = timezone.localdate()
            total = (end_date - start_date).days
            elapsed = min(max((today - start_date).days, 0), total)
            result["percent"] = round(100 * elapsed / total)
            result["years"] = max(round(total / 365.25), 1)
            result["year"] = min(elapsed // 365 + 1, result["years"])
            result["finished"] = today > end_date
            result["not_started"] = today < start_date
            if result["finished"]:
                result["label"] = gettext("Finished")
            elif result["not_started"]:
                result["label"] = gettext("Not started yet")
            else:
                result["label"] = gettext("Year %(year)s of %(years)s") % result
        return result

    def get_team(self):
        """Name the leads and the contact person, and count everyone else.

        Returns:
            The leads, the contact person, the other contributors, the counts of people and
            organisations, and who a would-be collaborator writes to: the contact person, else the
            first lead.
        """
        contributions = self.get_contributions()
        ranked_leads, contact, others = [], None, []
        for contribution in contributions:
            roles = self.get_role_uris(contribution)
            entry = {
                "contributor": contribution.contributor,
                "roles": [
                    r.display_label()
                    for r in contribution.roles.all()
                    if r.uri != CREATOR
                ],
            }
            if CONTACT_PERSON in roles and contact is None:
                contact = entry
            if roles & set(self.lead_roles):
                ranked_leads.append((0 if PROJECT_LEADER in roles else 1, entry))
            elif CONTACT_PERSON not in roles:
                others.append(entry)
        leads = [entry for _rank, entry in sorted(ranked_leads, key=lambda t: t[0])]
        return {
            "leads": leads,
            "contact": contact if contact and contact not in leads else None,
            "contact_is_lead": bool(contact and contact in leads),
            "others": others,
            "total": len(contributions),
            "people": sum(1 for c in contributions if c.is_person()),
            "organizations": sum(1 for c in contributions if not c.is_person()),
            "has_contact": contact is not None,
            "reach": (contact or (leads[0] if leads else None) or {}).get(
                "contributor"
            ),
        }

    def get_counts(self, datasets, samples, measurements, can_manage):
        """Count the figures in the strip and describe each in a line.

        Args:
            datasets: The datasets the viewer may see.
            samples: The samples beneath them.
            measurements: The measurements beneath them.
            can_manage: Whether the viewer is on the project's team.

        Returns:
            The three counts, each with its description.
        """
        total = datasets.count()
        public = datasets.filter(visibility=Visibility.PUBLIC).count()
        published = datasets.filter(published=True).count()
        sample_types = samples.values("polymorphic_ctype").distinct().count()
        measurement_types = measurements.values("polymorphic_ctype").distinct().count()

        if can_manage and total != public:
            dataset_desc = gettext("%(public)s public · %(private)s private") % {
                "public": public,
                "private": total - public,
            }
        elif total:
            dataset_desc = ngettext("%(n)s published", "%(n)s published", published) % {
                "n": published
            }
        else:
            dataset_desc = gettext("None yet")
        return {
            "datasets": total,
            "datasets_desc": dataset_desc,
            "samples": samples.count(),
            "samples_desc": ngettext("%(n)s type", "%(n)s types", sample_types)
            % {"n": sample_types}
            if sample_types
            else gettext("None yet"),
            "measurements": measurements.count(),
            "measurements_desc": ngettext(
                "%(n)s type", "%(n)s types", measurement_types
            )
            % {"n": measurement_types}
            if measurement_types
            else gettext("None yet"),
        }

    def get_datasets_preview(self, datasets):
        """List the most recently updated datasets with their record counts.

        Args:
            datasets: The datasets the viewer may see.

        Returns:
            The first ``dataset_preview`` rows and how many more there are.
        """
        rows = (
            datasets.select_related("license")
            .annotate(
                n_samples=Count("samples", distinct=True),
                n_measurements=Count("measurements", distinct=True),
            )
            .order_by("-modified")
        )
        return {
            "rows": list(rows[: self.dataset_preview]),
            "more": max(rows.count() - self.dataset_preview, 0),
        }

    def get_licenses(self, datasets):
        """Summarise the licences the project's public datasets carry.

        Args:
            datasets: The datasets the viewer may see.

        Returns:
            The licences with how many datasets carry each, most common first, and how many public
            datasets carry none.
        """
        counter = Counter(
            datasets.filter(visibility=Visibility.PUBLIC).values_list(
                "license__name", flat=True
            )
        )
        unlicensed = counter.pop(None, 0)
        return {"items": counter.most_common(), "unlicensed": unlicensed}

    def get_citation_details(self):
        """Write the project's citation: Creators (Year). Title. Publisher. Identifier.

        Returns:
            The citation text, the link it ends with, whether that link is a DOI, how
            many creators it names, the ``work`` it is written from and its ``formats``.
        """
        project = self.base_object
        creators = [
            c.contributor
            for c in self.get_contributions()
            if CREATOR in self.get_role_uris(c) and c.in_citation
        ]
        start = {d.type_id: d.value for d in project.dates.all()}.get(PROJECT_START)
        year = as_date(start).year if as_date(start) else project.added.year
        doi = next(
            (i.value for i in project.identifiers.all() if i.type_id == DOI), None
        )
        link = f"https://doi.org/{doi}" if doi else get_permalink(project, self.request)
        text = self.get_citation(
            authors=creators, year=year, title=project.name, link=link
        )
        work = self.build_citation(
            authors=creators, year=year, title=project.name, link=link
        )
        return {
            "text": text,
            "link": link,
            "has_doi": bool(doi),
            "creators": len(creators),
            **self.get_cited_details(work, text),
        }

    def get_readiness(self, page):
        """List the metadata a harvester or a reuser looks for, and whether the project has it.

        Each item comes from DataCite's required and recommended properties or from what the FAIR
        principles ask of a record. Items with nowhere to fix them yet carry no link.

        Args:
            page: The page context gathered so far.

        Returns:
            The items, how many are done, the total and the percentage.
        """
        project = self.base_object
        urls = page["urls"]
        descriptions = {d["type"] for d in page["descriptions"]}
        team = page["team"]
        counts = page["counts"]
        items = [
            (
                gettext("An abstract describes the project"),
                ABSTRACT in descriptions,
                urls["descriptions"],
            ),
            (
                gettext("At least one creator is credited"),
                page["citation"]["creators"] > 0,
                urls["contributors"],
            ),
            (
                gettext("Someone is named as the contact"),
                team["has_contact"],
                urls["contributors"],
            ),
            (
                gettext("A start date is recorded"),
                page["timeline"]["start"] is not None,
                urls["key_dates"],
            ),
            (
                gettext("Keywords make it findable"),
                project.keywords.exists(),
                urls["keywords"],
            ),
            (gettext("Funding is acknowledged"), bool(project.funding), None),
            (
                gettext("It has a persistent identifier (DOI)"),
                page["citation"]["has_doi"],
                urls["identifiers"],
            ),
            (
                gettext("At least one dataset is public"),
                Dataset.all_objects.filter(
                    project=project, visibility=Visibility.PUBLIC
                ).exists(),
                urls["datasets"],
            ),
            (
                gettext("Every public dataset has a licence"),
                counts["datasets"] > 0
                and page["licenses"]["unlicensed"] == 0
                and bool(page["licenses"]["items"]),
                urls["datasets"],
            ),
            (
                gettext("The project is public"),
                project.visibility == Visibility.PUBLIC,
                urls["update"],
            ),
        ]
        done = sum(1 for _label, ok, _url in items if ok)
        return {
            "items": [
                {"label": label, "done": ok, "url": url} for label, ok, url in items
            ],
            "done": done,
            "total": len(items),
            "percent": round(100 * done / len(items)),
        }

    def get_details(self, licenses):
        """List the rows of the fact sheet: organisation, status, licences and dates.

        Args:
            licenses: The licence summary from :meth:`get_licenses`.

        Returns:
            The rows, for :class:`c-overview.sheet`.
        """
        project = self.base_object
        rows = []
        if project.owner:
            rows.append(
                {
                    "label": gettext("Organisation"),
                    "icon": "organization",
                    "record": project.owner,
                }
            )
        rows.append(
            {
                "label": gettext("Status"),
                "icon": "info",
                "badge": project.get_status_display(),
                "badge_variant": project.status_badge_variant,
            }
        )
        if licenses["items"]:
            text = ", ".join(f"{name} ({n})" for name, n in licenses["items"])
        else:
            text = gettext("No public datasets yet")
        row = {"label": gettext("Licences"), "icon": "license", "text": text}
        if licenses["unlicensed"]:
            row["note"] = ngettext(
                "%(n)s public dataset has no licence and can't be reused safely.",
                "%(n)s public datasets have no licence and can't be reused safely.",
                licenses["unlicensed"],
            ) % {"n": licenses["unlicensed"]}
        rows.append(row)
        rows.append(
            {"label": gettext("Added"), "icon": "calendar", "date": project.added}
        )
        rows.append(
            {
                "label": gettext("Last updated"),
                "icon": "time",
                "date": project.modified,
            }
        )
        return rows


@plugins.register(Project, label=_("Datasets"), icon="dataset", order=100)
class DatasetList(PrivateRecordNotFoundMixin, Plugin, DatasetListView):
    """List the datasets that belong to the project."""

    page_title = _("Datasets")
    check = staticmethod(project_is_visible)

    def get_page_lead(self):
        """Say whose datasets these are. The project's name is already in the header above."""
        return gettext("The datasets collected as part of this project.")

    def get_queryset(self, *args, **kwargs):
        """List the project's datasets the viewer may see, loaded for their cards."""
        datasets = Dataset.all_objects.filter(project=self.base_object)
        return datasets.visible_to(self.request.user).with_list_data()

    def get_lookup_kwargs(self) -> dict:
        """Return no lookup kwargs, as the queryset is already scoped to the project."""
        return {}
