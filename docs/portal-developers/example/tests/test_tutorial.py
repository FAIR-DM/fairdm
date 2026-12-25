"""The values the tutorial quotes, checked against the example the tutorial builds.

Part 4 types the records below into the administration interface and then reads them in the
listings, on the sample's page and in the API. These tests make the same records through the same
forms, and fail when a page quotes a value the portal no longer shows.
"""

import re
from pathlib import Path

import pytest
from django.core.management import call_command
from django.test import Client

from fairdm.contrib.contributors.models import Person
from fairdm.core.dataset.models import Dataset
from fairdm.core.project.models import Project
from fairdm.utils.choices import Visibility

from sediments.models import GrainSizeMeasurement, SedimentSample

TUTORIAL = Path(__file__).resolve().parents[2] / "tutorial"

PROJECT = "Lake Sediment Study"
DATASET = "Core C-14 survey"
SAMPLE = {
    "name": "C-14 at 120 cm",
    "core_number": "C-14",
    "depth": "1.2",
    "collected_on": "2026-08-14",
    "texture": "Silt",
    "status": "Available",
}
MEASUREMENT = {
    "name": "Median grain size",
    "method": "laser diffraction",
    "value": "48.25",
}


def page_text(name):
    return (TUTORIAL / name).read_text(encoding="utf-8")


def visible_text(response):
    html = re.sub(r"<(script|style).*?</\1>", "", response.content.decode(), flags=re.S)
    return [
        line.strip() for line in re.sub(r"<[^>]+>", "\n", html).split("\n") if line.strip()
    ]


def labels(response):
    html = response.content.decode()
    found = re.findall(r"<(?:label|legend)[^>]*>(.*?)</(?:label|legend)>", html, re.S)
    return {re.sub(r"<[^>]+>|\s+", " ", text).strip() for text in found}


def defaults(client, path):
    """What a browser sends for a form left untouched."""
    html = client.get(path).content.decode()
    data = {}
    for tag in re.findall(r"<input[^>]*>", html):
        name = re.search(r'name="([^"]+)"', tag)
        if name and 'type="checkbox"' not in tag and 'type="file"' not in tag:
            value = re.search(r'value="([^"]*)"', tag)
            data[name.group(1)] = value.group(1) if value else ""
    for name, options in re.findall(
        r'<select[^>]*name="([^"]+)"[^>]*>(.*?)</select>', html, re.S
    ):
        chosen = re.search(r'<option value="([^"]+)"[^>]*selected', options)
        if chosen and "__prefix__" not in name:
            data[name] = chosen.group(1)
    return data


def form_errors(response):
    html = response.content.decode()
    return [
        re.sub(r"<[^>]+>|\s+", " ", html[max(0, m.start() - 300) : m.start()])[-120:]
        for m in re.finditer("This field is required|valid choice|Enter a", html)
    ]


def submit(client, path, **fields):
    response = client.post(path, {**defaults(client, path), **fields})
    assert response.status_code == 302, (path, form_errors(response))


VOCABULARIES = {
    "status": "https://w3id.org/fairdm/vocabularies/sample-status/",
    "texture": "https://vocab.example.org/sediment-texture/",
}


def concept_uri(field, label):
    """The address a concept field posts for the term a step chooses."""
    return f"{VOCABULARIES[field]}{label.lower()}"


@pytest.fixture
def curator_client(db):
    call_command("seed_licenses", verbosity=0)
    call_command("create_dev_accounts", verbosity=0)
    client = Client()
    client.force_login(Person.objects.get(email="data.curator@example.com"))
    return client


@pytest.fixture
def tutorial_records(curator_client):
    client = curator_client
    submit(
        client,
        "/admin/project/project/add/",
        name=PROJECT,
        visibility=str(Visibility.PUBLIC.value),
    )
    project = Project.objects.get(name=PROJECT)
    submit(
        client,
        "/admin/dataset/dataset/add/",
        name=DATASET,
        project=str(project.pk),
        visibility=str(Visibility.PUBLIC.value),
        published="on",
    )
    dataset = Dataset.objects.get(name=DATASET)
    submit(
        client,
        "/admin/sediments/sedimentsample/add/",
        name=SAMPLE["name"],
        dataset=str(dataset.pk),
        status=concept_uri("status", SAMPLE["status"]),
        core_number=SAMPLE["core_number"],
        depth_0=SAMPLE["depth"],
        depth_1="meter",
        collected_on=SAMPLE["collected_on"],
        texture=concept_uri("texture", SAMPLE["texture"]),
    )
    sample = SedimentSample.objects.get(name=SAMPLE["name"])
    submit(
        client,
        "/admin/sediments/grainsizemeasurement/add/",
        name=MEASUREMENT["name"],
        sample=str(sample.pk),
        dataset=str(dataset.pk),
        method=MEASUREMENT["method"],
        value_0=MEASUREMENT["value"],
        value_1="micrometer",
    )
    return sample, GrainSizeMeasurement.objects.get(name=MEASUREMENT["name"])


def test_the_admin_lists_the_two_types_the_page_names(curator_client):
    page = visible_text(curator_client.get("/admin/"))

    assert "Portal Administration" in " ".join(page)
    assert "Sediment samples" in page
    for name in ("Projects", "Datasets", "Sediment samples", "Grain size measurements"):
        assert name in page_text("4-add-your-records.md")


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("/admin/project/project/add/", {"Name:", "Visibility:"}),
        (
            "/admin/dataset/dataset/add/",
            {"Name:", "Project:", "Visibility:", "Published"},
        ),
        (
            "/admin/sediments/sedimentsample/add/",
            {
                "Name:",
                "Dataset:",
                "Status:",
                "Core number:",
                "Depth:",
                "Collected on:",
                "Texture:",
            },
        ),
        (
            "/admin/sediments/grainsizemeasurement/add/",
            {"Name:", "Sample:", "Dataset:", "Method:", "Value:"},
        ),
    ],
)
def test_the_admin_forms_have_the_fields_the_steps_fill(curator_client, path, expected):
    found = labels(curator_client.get(path))
    step = page_text("4-add-your-records.md")

    assert expected <= found
    for label in expected:
        assert f"**{label.removesuffix(':')}**" in step


def test_the_project_form_keeps_visibility_under_its_own_heading(curator_client):
    html = curator_client.get("/admin/project/project/add/").content.decode()

    assert "Access &amp; Visibility" in html


def test_the_records_the_page_adds_show_in_the_sample_listing(client, tutorial_records):
    response = client.get("/collections/samples/sedimentsample/")
    text = visible_text(response)

    assert SAMPLE["name"] in text
    assert {"Core number", "Depth", "Texture"} <= set(text)
    assert {SAMPLE["core_number"], "1.20 m", SAMPLE["texture"]} <= set(text)
    assert "Sediment samples" in text


def test_the_records_the_page_adds_show_in_the_measurement_listing(
    client, tutorial_records
):
    response = client.get("/collections/measurements/grainsizemeasurement/")
    text = visible_text(response)

    for value in (
        MEASUREMENT["name"],
        SAMPLE["name"],
        MEASUREMENT["method"],
        "48.25 μm",
    ):
        assert value in text
    assert "Grain size measurements" in text


def test_the_sample_page_lists_its_measurement(client, tutorial_records):
    sample, _ = tutorial_records

    page = client.get(sample.get_absolute_url())
    tab = client.get(f"{sample.get_absolute_url()}measurements/")

    assert page.status_code == 200
    assert "Measurements" in visible_text(page)
    text = visible_text(tab)
    assert MEASUREMENT["name"] in text
    assert "48.25 μm" in text


def test_the_api_answers_with_the_values_the_page_quotes(client, tutorial_records):
    samples = client.get("/api/v1/samples/sediment-samples/").json()
    measurements = client.get("/api/v1/measurements/grain-size-measurements/").json()

    assert samples["count"] == 1
    (sample,) = samples["results"]
    assert sample["core_number"] == SAMPLE["core_number"]
    assert sample["depth"] == {"value": 1.2, "unit": "meter"}
    assert sample["collected_on"] == SAMPLE["collected_on"]
    assert sample["texture"] == SAMPLE["texture"]
    (measurement,) = measurements["results"]
    assert measurement["name"] == MEASUREMENT["name"]
    assert measurement["method"] == MEASUREMENT["method"]
    assert measurement["value"] == {"value": 48.25, "unit": "micrometer"}


def test_the_page_quotes_every_value_these_tests_use():
    step = page_text("4-add-your-records.md")

    for value in (
        PROJECT,
        DATASET,
        *SAMPLE.values(),
        *MEASUREMENT.values(),
        "1.20 m",
        "48.25 μm",
        '"count": 1',
        '"core_number": "C-14"',
        '"collected_on": "2026-08-14"',
        '"texture": "Silt"',
        '"unit": "meter"',
        '"unit": "micrometer"',
        '"value": 1.2',
        '"value": 48.25',
    ):
        assert value in step
