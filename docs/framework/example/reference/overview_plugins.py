"""Short examples for the overview plugins reference page."""


def panel_sizes():
    """Read how many credits the People panel names and draws as faces."""
    from fairdm.core.sample.plugins import Overview

    return Overview.people_named, Overview.people_faces


def people_methods(sample, request):
    """Read the credits, the People panel and the identifiers of a sample."""
    from fairdm.core.sample.plugins import Overview

    overview = Overview()
    overview.request = request
    overview.base_object = sample
    entries = overview.get_credits()
    people = overview.get_people(entries)
    return len(entries), people["total"], overview.get_identifiers()


def citation_methods():
    """Write a citation from names, a year, a title and a link."""
    from fairdm.core.citation import CitedName
    from fairdm.core.sample.plugins import Overview

    overview = Overview()
    names = [
        CitedName(family="Keller", given="Anna"),
        CitedName(family="Oliveira", given="Tomas"),
    ]
    authors = overview.format_cited_names(names)
    text = overview.get_citation(
        authors=names,
        year=2026,
        title="Core C-14",
        link="https://doi.org/10.1234/c14",
        publisher="Lake Constance Portal",
    )
    return authors, text


def citation_address(sample):
    """Give the address of a sample's BibTeX file."""
    from django.urls import reverse

    return reverse(
        "sample:overview-citation",
        kwargs={"uuid": sample.uuid, "format": "bibtex"},
    )


def template_names(sample):
    """Name the templates that draw a sediment sample, in order."""
    from fairdm.core.sample.plugins import Overview

    view = Overview()
    view.base_object = sample
    return view.get_template_names()


def project_overview(project, request):
    """Read the datasets preview size and the progress of a project."""
    from fairdm.core.project.plugins import Overview

    overview = Overview()
    overview.request = request
    overview.base_object = project
    return Overview.dataset_preview, overview.get_progress()


def dataset_overview(dataset, request):
    """Read the access state and the dates of a dataset."""
    from fairdm.core.dataset.plugins import Overview

    overview = Overview()
    overview.request = request
    overview.base_object = dataset
    return overview.get_access(), overview.get_dates()["published"]


def sample_overview(sample, request):
    """Read the custody status and the measurements of a sample."""
    from fairdm.core.sample.plugins import Overview

    overview = Overview()
    overview.request = request
    overview.base_object = sample
    return Overview.measurements_shown, overview.get_status()["value"]


def measurement_overview(measurement, request):
    """Read the result and the title of a measurement."""
    from fairdm.core.measurement.plugins import Overview

    overview = Overview()
    overview.request = request
    overview.base_object = measurement
    return Overview.siblings_shown, overview.get_page_title()


def contributor_overview():
    """Read how many faces and records the contributor cards show."""
    from fairdm.contrib.contributors.plugins.overview import Overview

    return Overview.collaborators_shown, Overview.records_shown, Overview.member_slots


def overview_helpers(contributors):
    """Write creators and dates the way an overview does."""
    from fairdm.core.overview import (
        describe_coverage,
        format_authors,
        sentence_case,
    )
    from fairdm.utils.location.coverage import Coverage

    coverage = Coverage(south=48.8, north=49.2, west=7.8, east=8.7)
    return (
        format_authors(contributors),
        sentence_case("XRF measurements"),
        describe_coverage(coverage),
    )


def citation_helpers():
    """Write a name and a file stem the way citations do."""
    from fairdm.core.citation import CitedName, escape_tex, file_stem

    name = CitedName(family="Müller", given="Anna")
    return name.family, escape_tex("costs $5"), file_stem("Core C-14", "abc")


def profile_helpers():
    """Share out places on a profile card and rank counts."""
    from fairdm.contrib.contributors.profiles import fill_slots, link_host

    slots = fill_slots(["a", "b", "c", "d"], 3, reserve=True)
    return slots, link_host("https://www.example.org/people/ada")


def visible_samples(request):
    """Narrow the sediment samples to those the viewer may open."""
    from sediments.models import SedimentSample

    return SedimentSample.objects.visible_to(request.user)
