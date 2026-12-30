"""The listing of a portal's public records that a search engine's crawler walks.

The listing is a sitemap index at ``/sitemap.xml`` that leads to one sitemap for each
kind of record. It lists only what a visitor who has not signed in may open, using the
same rule the record pages use, so a private record is never named in it.
"""

from dataclasses import dataclass

from django.contrib.sitemaps import Sitemap
from django.contrib.sites.requests import RequestSite
from django.core.paginator import EmptyPage, PageNotAnInteger
from django.db.models import Max
from django.http import Http404
from django.template.response import TemplateResponse
from django.urls import reverse
from django.views.decorators.http import require_safe

from fairdm.core.dataset.models import Dataset
from fairdm.core.measurement.models import Measurement
from fairdm.core.project.models import Project
from fairdm.core.sample.models import Sample


class PublicRecords(Sitemap):
    """The records of one kind that a visitor who has not signed in may open."""

    def lastmod(self, item):
        """Return when the record last changed."""
        return item.modified

    def get_latest_lastmod(self):
        """Return when the most recently changed listed record changed, in one query."""
        return self.items().aggregate(latest=Max("modified"))["latest"]


class PublicProjects(PublicRecords):
    """The public projects."""

    def items(self):
        """Return the projects anyone may open."""
        return Project.objects.released().order_by("pk")


class PublicDatasets(PublicRecords):
    """The datasets anyone may open."""

    def items(self):
        """Return the datasets a visitor may see."""
        return Dataset.all_objects.visible_to(None).order_by("pk")


class PublicSamples(PublicRecords):
    """The samples whose dataset is public and published."""

    def items(self):
        """Return the samples a visitor may see."""
        return Sample.all_objects.visible_to(None).non_polymorphic().order_by("pk")


class PublicMeasurements(PublicRecords):
    """The measurements whose dataset is public and published."""

    def items(self):
        """Return the measurements a visitor may see."""
        return Measurement.all_objects.visible_to(None).non_polymorphic().order_by("pk")


SITEMAPS = {
    "projects": PublicProjects,
    "datasets": PublicDatasets,
    "samples": PublicSamples,
    "measurements": PublicMeasurements,
}


@dataclass
class IndexEntry:
    """One address in the sitemap index, and when what it leads to last changed."""

    location: str
    last_mod: object = None


def keep_out_of_search_results(response):
    """Mark a response so that search engines read it but never list it as a page.

    Args:
        response: The sitemap response.

    Returns:
        The same response, with its ``X-Robots-Tag`` header set.
    """
    response.headers["X-Robots-Tag"] = "noindex, noodp, noarchive"
    return response


@require_safe
def index(request):
    """Answer with the sitemap index: one entry for each page of each kind of record.

    Addresses are written with the host the crawler asked, so a portal needs no site
    domain set.

    Args:
        request: The request.

    Returns:
        The index as XML.
    """
    base = f"{request.scheme}://{RequestSite(request).domain}"
    entries = []
    for section, sitemap_class in SITEMAPS.items():
        sitemap = sitemap_class()
        address = f"{base}{reverse('sitemap-section', kwargs={'section': section})}"
        last_mod = sitemap.get_latest_lastmod()
        entries.append(IndexEntry(address, last_mod))
        entries.extend(
            IndexEntry(f"{address}?p={page}", last_mod)
            for page in range(2, sitemap.paginator.num_pages + 1)
        )
    return keep_out_of_search_results(
        TemplateResponse(
            request,
            "sitemap_index.xml",
            {"sitemaps": entries},
            content_type="application/xml",
        )
    )


@require_safe
def records(request, section):
    """Answer with one page of the sitemap for one kind of record.

    Args:
        request: The request.
        section: The kind of record, a key of ``SITEMAPS``.

    Returns:
        The page of addresses as XML.

    Raises:
        Http404: The kind or the page does not exist.
    """
    if section not in SITEMAPS:
        raise Http404(f"No sitemap for {section!r}")
    try:
        urls = SITEMAPS[section]().get_urls(
            page=request.GET.get("p", 1),
            site=RequestSite(request),
            protocol=request.scheme,
        )
    except (EmptyPage, PageNotAnInteger) as error:
        raise Http404("No such page of the sitemap") from error
    return keep_out_of_search_results(
        TemplateResponse(
            request,
            "sitemap.xml",
            {"urlset": urls},
            content_type="application/xml",
        )
    )
