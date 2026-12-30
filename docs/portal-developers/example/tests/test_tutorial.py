"""The values the tutorial quotes, checked against the example the tutorial builds.

Part 4 types the records below into the administration interface and then reads
them in the listings, on the sample's page and in the API. Part 5 shapes the
forms, the table and the filters around those records, and part 6 changes the
home page and the sign-in page. These tests make the same records through the
same forms and read the same pages, and fail when a page quotes a value the
portal no longer shows.
"""

import ast
import re
from pathlib import Path

import pytest
from django.core.management import call_command
from django.test import Client
from mvp.config import MVP_CONFIG
from sediments.models import GrainSizeMeasurement, SedimentSample

from fairdm.contributors.models import Person
from fairdm.core.dataset.models import Dataset
from fairdm.core.project.models import Project
from fairdm.utils.choices import Visibility

EXAMPLE = Path(__file__).resolve().parents[1]
TUTORIAL = EXAMPLE.parent / "tutorial"

PROJECT = "Lake Sediment Study"
DATASET = "Core C-14 survey"
SAMPLE = {
    "name": "C-14 at 120 cm",
    "core_number": "C-14",
    "depth": "1.2",
    "collected_on": "2026-08-14",
    "texture": "Silt",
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
        line.strip()
        for line in re.sub(r"<[^>]+>", "\n", html).split("\n")
        if line.strip()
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
    project = Project.all_objects.get(name=PROJECT)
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
        # The browser fills Status with its default, so the page never asks for it.
        status="https://w3id.org/fairdm/vocabularies/sample-status/unknown",
        core_number=SAMPLE["core_number"],
        depth_0=SAMPLE["depth"],
        depth_1="meter",
        collected_on=SAMPLE["collected_on"],
        texture=concept_uri("texture", SAMPLE["texture"]),
    )
    sample = SedimentSample.all_objects.get(name=SAMPLE["name"])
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
    return sample, GrainSizeMeasurement.all_objects.get(name=MEASUREMENT["name"])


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


def edit_path(record):
    return f"{record.get_absolute_url()}edit/"


class TestPartFiveShapesTheRecordsPages:
    """Part 5 registers a form, a table, a filter set and a serializer of its own."""

    def test_the_sample_form_groups_its_fields_under_the_legends_the_page_names(
        self, curator_client, tutorial_records
    ):
        sample, _ = tutorial_records
        found = labels(curator_client.get(edit_path(sample)))

        assert {"Core", "Where and in what state"} <= found
        for legend in ("Core", "Where and in what state"):
            assert f"**{legend}**" in page_text(
                "5-shape-the-forms-tables-and-filters.md"
            )

    def test_a_core_number_typed_in_lowercase_is_saved_in_capitals(
        self, curator_client, tutorial_records
    ):
        sample, _ = tutorial_records
        submit(curator_client, edit_path(sample), core_number="c-14")

        sample.refresh_from_db()
        listing = curator_client.get("/collections/samples/sedimentsample/")
        assert sample.core_number == "C-14"
        assert "C-14" in visible_text(listing)
        assert "`c-14`" in page_text("5-shape-the-forms-tables-and-filters.md")

    def test_the_measurement_form_refuses_an_uncertainty_above_the_value(
        self, curator_client, tutorial_records
    ):
        _, measurement = tutorial_records
        path = edit_path(measurement)
        data = {**defaults(curator_client, path), "uncertainty_0": "100"}
        data.setdefault("uncertainty_1", "micrometer")

        response = curator_client.post(path, data)

        assert response.status_code == 200
        message = "The uncertainty can't be larger than the value."
        assert message.replace("'", "&#x27;") in response.content.decode() or (
            message in response.content.decode()
        )
        assert message in page_text("5-shape-the-forms-tables-and-filters.md")

    def test_the_table_shows_the_columns_the_page_lists(self, client, tutorial_records):
        text = visible_text(
            client.get("/collections/measurements/grainsizemeasurement/")
        )
        step = page_text("5-shape-the-forms-tables-and-filters.md")

        for column in ("Name", "Sample", "Latitude", "Longitude", "Method"):
            assert column in text
            assert f"**{column}**" in step
        assert "Median grain size" in text
        assert "**Median grain size**" in step
        assert "48.25 μm" in text
        assert "Uncertainty" not in text

    def test_the_filter_drawer_offers_the_three_filters_the_page_names(
        self, client, tutorial_records
    ):
        found = labels(client.get("/collections/measurements/grainsizemeasurement/"))
        step = page_text("5-shape-the-forms-tables-and-filters.md")

        for label in ("Method", "Finer than (μm)", "Coarser than (μm)"):
            assert label in found
            assert f"**{label}**" in step

    @pytest.mark.parametrize(
        ("query", "shown"),
        [
            ("coarser_than=50", False),
            ("finer_than=50", True),
            ("method=Laser+Diffraction", True),
            ("method=sieving", False),
        ],
    )
    def test_each_filter_narrows_the_table_by_what_the_page_says(
        self, client, tutorial_records, query, shown
    ):
        path = f"/collections/measurements/grainsizemeasurement/?{query}"
        text = visible_text(client.get(path))

        assert ("48.25 μm" in text) is shown
        assert ("No grain size measurements match" in text) is not shown

    def test_the_page_quotes_what_the_empty_table_says(self):
        step = page_text("5-shape-the-forms-tables-and-filters.md")

        assert "`No grain size measurements match`" in step
        assert "Type `50` in **Coarser than (μm)**" in step

    def test_the_api_returns_the_result_the_page_quotes(self, client, tutorial_records):
        (measurement,) = client.get(
            "/api/v1/measurements/grain-size-measurements/"
        ).json()["results"]

        assert measurement["result"] == "48.25 μm"
        assert '"result": "48.25 μm"' in page_text(
            "5-shape-the-forms-tables-and-filters.md"
        )

    def test_the_administration_form_groups_the_result_under_its_own_heading(
        self, curator_client
    ):
        html = curator_client.get(
            "/admin/sediments/grainsizemeasurement/add/"
        ).content.decode()

        assert re.search(r"fieldset-heading[^>]*>\s*Grain size\s*<", html)
        assert "**Grain size**" in page_text("5-shape-the-forms-tables-and-filters.md")

    def test_the_page_shows_the_five_files_and_the_registration_whole(self):
        step = page_text("5-shape-the-forms-tables-and-filters.md")

        for name in ("forms", "tables", "filters", "admin", "serializers", "config"):
            block = re.search(
                rf"literalinclude\}} \.\./example/sediments/{name}\.py\n((?::.*\n)+)",
                step,
            )
            assert block, name
            assert ":lines:" not in block.group(1)
            assert ":pyobject:" not in block.group(1)


def literal_settings():
    """The values the example's settings file assigns, read without running it."""
    tree = ast.parse((EXAMPLE / "config" / "settings.py").read_text(encoding="utf-8"))
    values = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            target = node.targets[0]
            if isinstance(target, ast.Name):
                try:
                    values[target.id] = ast.literal_eval(node.value)
                except ValueError:
                    continue
            elif (
                isinstance(target, ast.Subscript)
                and isinstance(target.value, ast.Name)
                and target.value.id == "MVP_CONFIG"
            ):
                values["theme"] = ast.literal_eval(node.value)
    return values


@pytest.fixture
def portal_words(settings, db, monkeypatch):
    """The settings and templates part 6 adds, applied to the test portal.

    A generated portal lists its own app ahead of FairDM's, so its templates are found
    first. The test settings list the example after FairDM's apps, so the folder of the
    example's templates is put first here.
    """
    values = literal_settings()
    settings.PORTAL_DESCRIPTION = values["PORTAL_DESCRIPTION"]
    settings.HOME_PAGE_CONFIG = values["HOME_PAGE_CONFIG"]
    settings.SITE_NAME = "Sediment Cores"
    # The pages read the theme from the dictionary the portal's settings assign to.
    monkeypatch.setitem(MVP_CONFIG, "theme", values["theme"])
    engine, *others = settings.TEMPLATES
    settings.TEMPLATES = [
        {**engine, "DIRS": [EXAMPLE / "sediments" / "templates", *engine["DIRS"]]},
        *others,
    ]
    return values


class TestPartSixMakesTheHomePageTheCommunitys:
    """Part 6 sets the words, the theme, a section and the sign-in pane."""

    def test_the_page_includes_the_settings_it_adds_and_the_file_they_follow(self):
        step = page_text("6-make-the-home-page-your-own.md")
        earlier = page_text("2-describe-a-sample-type.md")

        assert ":start-at: PORTAL_DESCRIPTION\n:end-before: MVP_CONFIG" in step
        assert ":start-at: MVP_CONFIG\n:end-before: LOGGING" in step
        # Part 2 stops where part 6 starts, so the two give one file without a gap.
        assert ":end-before: PORTAL_DESCRIPTION" in earlier

    def test_the_home_page_says_the_words_the_page_quotes(self, client, portal_words):
        step = page_text("6-make-the-home-page-your-own.md")
        text = visible_text(client.get("/"))

        assert "Welcome to Sediment Cores" in text
        assert portal_words["HOME_PAGE_CONFIG"]["lead"] in text
        assert portal_words["PORTAL_DESCRIPTION"] in text
        for quoted in (
            "**Welcome to Sediment Cores**",
            f"`{portal_words['HOME_PAGE_CONFIG']['lead']}`",
            f"`{portal_words['PORTAL_DESCRIPTION']}`",
        ):
            assert quoted in step

    def test_the_title_takes_the_name_of_the_portal(self, portal_words):
        assert portal_words["HOME_PAGE_CONFIG"]["title"] == "Welcome to {site_name}"
        assert "`{site_name}`" in page_text("6-make-the-home-page-your-own.md")

    def test_the_home_page_draws_the_funding_section_under_the_about_section(
        self, client, portal_words
    ):
        html = client.get("/").content.decode()
        heading = "Supported by the German Research Foundation"

        assert html.index("landing-about") < html.index(heading)
        assert f"**{heading}**" in page_text("6-make-the-home-page-your-own.md")
        assert f"`{heading}`" in page_text("6-make-the-home-page-your-own.md")

    def test_the_theme_the_page_sets_is_the_one_the_pages_are_drawn_in(
        self, client, portal_words
    ):
        html = client.get("/").content.decode()

        assert portal_words["theme"] == {"default": "corporate", "dark": "business"}
        assert 'configuredDefault = "corporate"' in html
        assert 'configuredDark = "business"' in html

    def test_the_sign_in_pane_names_the_portal_and_says_the_words_the_page_quotes(
        self, client, portal_words
    ):
        text = visible_text(client.get("/account-center/login/"))
        sentence = "Sediment cores from lakes and coastal seas, open to everyone."

        assert sentence in text
        assert sentence in page_text("6-make-the-home-page-your-own.md")

    def test_the_settings_the_page_adds_leave_what_part_two_wrote_in_place(self):
        text = (EXAMPLE / "config" / "settings.py").read_text(encoding="utf-8")
        before, after = text.index("import fairdm"), text.index("PORTAL_DESCRIPTION")
        added = text[after : text.index("LOGGING")]

        assert "CONTROLLED_VOCABULARIES" in text[before:after]
        assert "MVP_CONFIG" in added
        assert "fairdm.setup" not in added
