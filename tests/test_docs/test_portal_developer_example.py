"""The example app the portal developer guides include must keep working.

The guides show the code of ``docs/portal-developers/example/sediments`` instead of copies of it,
so a change to FairDM that breaks the example fails here, not on a reader's machine.
"""

import ast
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]

CHECKS = """
import django
django.setup()

from decimal import Decimal

from django.core.management import call_command
from django.template.loader import get_template

from fairdm.registry import registry
from fairdm.templatetags.fairdm import ureg
from sediments.models import SEDIMENT_TEXTURE, GrainSizeMeasurement, SedimentSample

assert registry.is_registered("sediments.sedimentsample")
assert registry.is_registered("sediments.grainsizemeasurement")
call_command("check", "sediments")
get_template("sediments/sedimentsample_overview.html")

texture = SedimentSample._meta.get_field("texture")
assert texture.vocabulary_uris() == (SEDIMENT_TEXTURE,)
assert hasattr(SedimentSample, "get_texture_label")

config = registry.get_for_model(SedimentSample)
assert config.resolve_fields("table") == ["name", "core_number", "depth", "texture", "dataset"]
assert config.get_search_fields() == ["name", "local_id", "uuid", "core_number"]
assert config.get_table_class() is not None

from django.contrib import admin

from sediments.admin import GrainSizeMeasurementAdmin
from sediments.filters import GrainSizeMeasurementFilter
from sediments.forms import GrainSizeMeasurementForm, SedimentSampleForm
from sediments.tables import GrainSizeMeasurementTable

assert config.get_form_class() is SedimentSampleForm
grain_size = registry.get_for_model(GrainSizeMeasurement)
assert grain_size.get_form_class() is GrainSizeMeasurementForm
assert grain_size.get_table_class() is GrainSizeMeasurementTable
assert grain_size.get_filterset_class() is GrainSizeMeasurementFilter
assert isinstance(admin.site._registry[GrainSizeMeasurement], GrainSizeMeasurementAdmin)

form = SedimentSampleForm()
assert list(form.fields)[:4] == ["name", "dataset", "local_id", "core_number"]
form.cleaned_data = {"core_number": " c-14 "}
assert form.clean_core_number() == "C-14"
assert {"method", "finer_than", "coarser_than", "q", "dataset"} <= set(
    GrainSizeMeasurementFilter.base_filters
)
assert {"method", "value", "latitude"} <= set(GrainSizeMeasurementTable.base_columns)

from django.urls import reverse

from fairdm.contrib.formats.registry import formats
from sediments.serializers import GrainSizeMeasurementSerializer

assert grain_size.get_serializer_class() is GrainSizeMeasurementSerializer
assert "result" in GrainSizeMeasurementSerializer().fields
assert config.resolve_fields("serializer") == ["core_number", "depth", "collected_on", "texture"]
assert reverse("api:samples-sediment-samples-list") == "/api/v1/samples/sediment-samples/"
assert reverse("api:measurements-grain-size-measurements-list") == (
    "/api/v1/measurements/grain-size-measurements/"
)
assert formats.get("dataset-summary").kinds == ("dataset",)

from fairdm.contrib.formats.publication import publisher_schemas

archive = publisher_schemas.get("core-archive")
assert [r.key for r in archive.requirements][-1] == "geoLocations"
assert not archive.requirements[-1].present({})
located = {"geoLocations": [{"geoLocationPlace": "Lake"}]}
assert archive.requirements[-1].present(located)
call_command("check")

from sediments.tasks import count_undated_samples

assert count_undated_samples.name == "sediments.tasks.count_undated_samples"

from django.template import engines

from sediments.config import SedimentSampleConfig

assert SedimentSampleConfig(table_fields=["name", "depth"]).resolve_fields("table") == [
    "name",
    "depth",
]

from sediments.views import HomeView

import runpy

urls = runpy.run_path("docs/portal-developers/example/config/urls.py")
assert HomeView.latest_limit == 6
assert urls["urlpatterns"][0].callback.view_class is HomeView

package = runpy.run_path("docs/portal-developers/example/config/__init__.py")
assert package["celery_app"].main
wsgi = runpy.run_path("docs/portal-developers/example/config/wsgi.py")
assert callable(wsgi["application"])
for name in (
    "fairdm/landing.html",
    "cotton/entrance/aside.html",
    "mvp_accounts/entrance/base.html",
):
    path = f"docs/portal-developers/example/sediments/templates/{name}"
    with open(path, encoding="utf-8") as template:
        engines["django"].from_string(template.read())

measurement = GrainSizeMeasurement(
    name="Run 1",
    value=ureg.Quantity(Decimal("48.25"), "micrometer"),
    uncertainty=ureg.Quantity(Decimal("0.5"), "micrometer"),
)
print(str(measurement))
print(GrainSizeMeasurementTable([]).render_value(record=measurement))
print(str(GrainSizeMeasurement(name="Run 2")))
"""


@pytest.mark.slow
def test_the_example_app_loads_registers_and_reports_its_value():
    result = subprocess.run(  # noqa: S603 - runs this module's own constant script
        [sys.executable, "-c", CHECKS],
        cwd=REPO_ROOT,
        env={
            **os.environ,
            "DJANGO_SETTINGS_MODULE": "tests.test_docs.example_settings",
        },
        capture_output=True,
        text=True,
        timeout=180,
    )

    assert result.returncode == 0, result.stderr
    # The value the guide quotes, and the name standing in for an empty value.
    assert result.stdout.splitlines()[-3:] == [
        "48.25 ± 0.50 μm",
        "48.25 ± 0.50 μm",
        "Run 2",
    ]


EXAMPLE = REPO_ROOT / "docs" / "portal-developers" / "example"


def test_the_example_vocabulary_holds_the_term_the_fields_guide_reads():
    import rdflib
    from rdflib.namespace import SKOS

    graph = rdflib.Graph().parse(EXAMPLE / "vocabularies" / "sediment-texture.ttl")
    scheme = rdflib.URIRef("https://vocab.example.org/sediment-texture")
    clay = rdflib.URIRef("https://vocab.example.org/sediment-texture/clay")

    assert (clay, SKOS.inScheme, scheme) in graph
    assert str(graph.value(clay, SKOS.prefLabel)) == "Clay"


SETTINGS_CHECKS = """
import runpy

settings = runpy.run_path("docs/portal-developers/example/config/settings.py")
assert "sediments" in settings["INSTALLED_APPS"]
source = settings["CONTROLLED_VOCABULARIES"]["sediment-texture"]["source"]
assert source.is_file(), source
assert settings["MVP_CONFIG"]["theme"] == {"default": "corporate", "dark": "business"}
assert settings["MVP_CONFIG"]["site_name"]
assert settings["ROOT_URLCONF"] == "config.urls"
print(" ".join(code for code, _ in settings.get("LANGUAGES", [("all", "")])))
print("ok")
"""


@pytest.mark.slow
@pytest.mark.parametrize("environment", ["development", "production"])
def test_the_example_settings_install_the_app_and_apply_their_override_module(
    environment,
):
    result = subprocess.run(  # noqa: S603 - runs this module's own constant script
        [sys.executable, "-c", SETTINGS_CHECKS],
        cwd=REPO_ROOT,
        env={**os.environ, "DJANGO_ENV": environment},
        capture_output=True,
        text=True,
        timeout=180,
    )

    assert result.returncode == 0, result.stderr
    *_, languages, done = result.stdout.splitlines()
    assert done == "ok"
    # Only production has an override module, and it narrows the languages.
    assert (languages == "en de") is (environment == "production")


@pytest.mark.slow
def test_the_example_portals_own_tests_pass():
    result = subprocess.run(  # noqa: S603 - runs pytest on the example's own tests
        [
            sys.executable,
            "-m",
            "pytest",
            str(EXAMPLE / "tests"),
            "--ds=tests.test_docs.example_settings",
            "--create-db",
            "-n",
            "0",
            "-p",
            "no:cacheprovider",
            "-q",
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        # About six minutes alone, and well over ten in a whole-suite run under load.
        timeout=1800,
    )

    assert result.returncode == 0, result.stdout[-3000:]


def test_the_example_start_step_is_an_executable_script():
    step = EXAMPLE / "docker-entrypoint.d" / "10-sync-vocabularies"

    assert step.read_text(encoding="utf-8").startswith("#!/bin/sh\n")
    assert os.access(step, os.X_OK)


TUTORIAL = REPO_ROOT / "docs" / "portal-developers" / "tutorial"


def included_lines(page, source):
    """The lines a page's `literalinclude` of one example file shows, from `:lines:`."""
    text = (TUTORIAL / page).read_text(encoding="utf-8")
    block = re.search(
        rf"\{{literalinclude\}} [./a-z0-9-]*{re.escape(source)}\n((?::.*\n)+)", text
    )
    options = dict(re.findall(r":(\w+): ?(.*)", block.group(1)))
    lines = (EXAMPLE / source).read_text(encoding="utf-8").splitlines()
    chosen = []
    for part in options["lines"].split(","):
        first, _, last = part.partition("-")
        chosen += lines[int(first) - 1 : int(last or first)]
    return chosen


class TestTheTutorialPages:
    """The tutorial pages show the parts of the example and the template they name."""

    def test_part_two_includes_the_sample_type_and_none_of_the_measurement_type(self):
        shown = "\n".join(
            included_lines("2-describe-a-sample-type.md", "sediments/models.py")
        )
        tree = ast.parse(shown)

        assert [n.name for n in tree.body if isinstance(n, ast.ClassDef)] == [
            "SedimentSample"
        ]
        for name in ("core_number", "depth", "collected_on", "texture"):
            assert f"    {name} = " in shown
        assert "Measurement" not in shown
        page = (TUTORIAL / "2-describe-a-sample-type.md").read_text(encoding="utf-8")
        for name in ("core_number", "depth", "collected_on", "texture"):
            assert f"`{name}`" in page

    def test_part_three_registers_both_types_and_nothing_they_need_later(self):
        shown = "\n".join(
            included_lines("3-add-a-measurement-type.md", "sediments/config.py")
        )
        tree = ast.parse(shown)

        assert [n.name for n in tree.body if isinstance(n, ast.ClassDef)] == [
            "SedimentSampleConfig",
            "GrainSizeMeasurementConfig",
        ]
        assert "form_class = " not in shown
        assert "from .models import GrainSizeMeasurement, SedimentSample" in shown
        for later in (".admin", ".filters", ".forms", ".serializers", ".tables"):
            assert later not in shown

    def test_part_two_registers_the_sample_type_from_a_file_that_matches_the_example(
        self,
    ):
        step = EXAMPLE / "steps" / "2-describe-a-sample-type" / "config.py"
        tree = ast.parse(step.read_text(encoding="utf-8"))
        example = (
            (EXAMPLE / "sediments" / "config.py")
            .read_text(encoding="utf-8")
            .splitlines()
        )

        assert [n.name for n in tree.body if isinstance(n, ast.ClassDef)] == [
            "SedimentSampleConfig"
        ]
        # Every registration line is a line of the example, so the step can't drift.
        shown = step.read_text(encoding="utf-8").splitlines()
        registration = shown[shown.index("@register") :]
        assert [
            line for line in registration if line.strip() and line not in example
        ] == []

    def test_part_two_settings_name_the_vocabulary_file_the_page_creates(self):
        text = (EXAMPLE / "config" / "settings.py").read_text(encoding="utf-8")
        shown = text[text.index("import fairdm") : text.index("PORTAL_DESCRIPTION")]

        assert "CONTROLLED_VOCABULARIES" in ast.parse(shown).body[-1].targets[0].id
        assert '"vocabularies" / "sediment-texture.ttl"' in shown
        page = (TUTORIAL / "2-describe-a-sample-type.md").read_text(encoding="utf-8")
        assert "vocabularies/sediment-texture.ttl" in page

    def test_part_one_names_the_starter_types_the_template_ships(self):
        models = next((REPO_ROOT / "template").glob("*package_name*")) / "models.py"
        text = models.read_text(encoding="utf-8")
        page = (TUTORIAL / "1-create-your-portal.md").read_text(encoding="utf-8")

        for plural in ("Rock Samples", "Density Measurements"):
            assert f'verbose_name_plural = "{plural}"' in text
            assert f"**{plural}**" in page

    def test_part_four_names_the_group_the_template_gives_the_portals_own_app(self):
        app = next((REPO_ROOT / "template").glob("*package_name*")) / "apps.py.jinja"
        page = (TUTORIAL / "4-add-your-records.md").read_text(encoding="utf-8")

        assert 'verbose_name = "{{ portal_name }}"' in app.read_text(encoding="utf-8")
        assert "**SEDIMENT CORES**" in page

    def test_part_one_quotes_the_site_name_a_generated_portal_shows(self):
        env = (REPO_ROOT / "template" / ".env.jinja").read_text(encoding="utf-8")
        page = (TUTORIAL / "1-create-your-portal.md").read_text(encoding="utf-8")

        # The local env file names the portal with the name Copier asked for.
        assert "DJANGO_SITE_NAME={{ portal_name }}" in env.splitlines()
        assert "**Welcome to Sediment Cores**" in page


TEMPLATE = REPO_ROOT / "template"


def written_values(text):
    """The `NAME=value` lines of an environment file or of a page's code block."""
    return dict(re.findall(r"^\s*([A-Z][A-Z0-9_]*)=(.*)$", text, flags=re.M))


class TestPartSevenDeploysWhatTheTemplateWrites:
    """Part 7 sets the values that the template's production files ask for."""

    PAGE = "7-deploy-it.md"

    def page(self):
        return (TUTORIAL / self.PAGE).read_text(encoding="utf-8")

    def block(self):
        """The `.env` lines the page tells the reader to set."""
        return next(
            block
            for block in re.findall(r"```text\n(.*?)```", self.page(), flags=re.S)
            if "COMPOSE_PROFILES" in block
        )

    def example_env(self):
        return (TEMPLATE / ".env.example.jinja").read_text(encoding="utf-8")

    def test_the_page_sets_every_value_the_example_file_leaves_in_angle_brackets(self):
        asked = {
            name
            for name, value in written_values(self.example_env()).items()
            if value.startswith("<")
        }

        assert asked
        assert asked <= set(written_values(self.block()))

    def test_every_variable_the_page_sets_is_one_the_example_file_names(self):
        known = set(written_values(self.example_env()))

        assert set(written_values(self.block())) <= known

    def test_the_example_file_fills_in_what_the_page_says_copier_filled_in(self):
        text = self.example_env()

        for name in ("DJANGO_SITE_DOMAIN", "PORTAL_IMAGE", "S3_BUCKET_NAME"):
            assert re.search(rf"^{name}=\S+", text, flags=re.M)
            assert not written_values(text)[name].startswith("<")
        assert "Copier filled in the domain, the image and the bucket's name" in (
            self.page()
        )

    def test_the_bundled_store_is_the_profile_and_the_domain_the_page_names(self):
        compose = (TEMPLATE / "compose.production.yaml").read_text(encoding="utf-8")
        values = written_values(self.block())

        assert "profiles: [seaweedfs]" in compose
        assert values["COMPOSE_PROFILES"] == "seaweedfs"
        assert values["S3_ENDPOINT_URL"] == f"https://{values['S3_DOMAIN']}"
        assert values["S3_DOMAIN"] == "files.cores.example.org"

    def test_the_commands_the_page_runs_exist(self):
        from django.core.management import get_commands

        found = set(get_commands())
        for command in re.findall(
            r"docker compose exec django python manage\.py (\w+)", self.page()
        ):
            assert command in found

    def test_the_workflow_the_page_waits_for_publishes_the_image_it_names(self):
        workflow = (TEMPLATE / ".github" / "workflows" / "image.yml.jinja").read_text(
            encoding="utf-8"
        )

        assert workflow.startswith("name: Image\n")
        assert "**Image**" in self.page()
        assert "refs/heads/main) tags=" in workflow
        assert "ghcr.io/<owner>/sediments:main" in self.page()
        assert "ghcr.io/{{ github_owner | lower }}/{{ package_name }}" in workflow

    def test_the_key_commands_are_the_ones_the_backup_guide_gives(self):
        guide = (
            (REPO_ROOT / "docs" / "portal-developers" / "how-to")
            .joinpath("back-up-a-portal.md")
            .read_text(encoding="utf-8")
        )
        generate = re.search(r"^gpg --quick-generate-key .*$", self.page(), flags=re.M)

        assert generate.group(0) in guide
        assert "gpg --armor --export backups@cores.example.org | awk" in self.page()

    def test_the_stack_starts_the_django_service_the_page_waits_for(self):
        compose = (TEMPLATE / "compose.production.yaml").read_text(encoding="utf-8")

        assert re.search(r"^  django: &portal$", compose, flags=re.M)
        assert "docker compose ps" in self.page()
        assert "healthcheck:" in compose

    def test_the_superuser_command_ends_with_the_line_the_page_quotes(self):
        from django.contrib.auth.management.commands import createsuperuser

        source = Path(createsuperuser.__file__).read_text(encoding="utf-8")

        assert "Superuser created successfully." in source
        assert "`Superuser created successfully.`" in self.page()

    def test_plain_http_is_sent_to_https_as_the_page_says(self):
        compose = (TEMPLATE / "compose.production.yaml").read_text(encoding="utf-8")

        assert "--entrypoints.web.http.redirections.entrypoint.to=websecure" in compose
        assert "--entrypoints.web.http.redirections.entrypoint.scheme=https" in compose


class TestTheTutorialScreenshots:
    """Every screenshot is a small PNG that a page includes, with a description."""

    IMAGES = TUTORIAL / "images"
    PAGES = sorted(TUTORIAL.glob("[1-7]-*.md"))

    def included(self):
        found = []
        for page in self.PAGES:
            found += [
                (page.name, name, alt)
                for name, alt in re.findall(
                    r"\{image\} images/(\S+)\n\s*:alt: (.*)\n",
                    page.read_text(encoding="utf-8"),
                )
            ]
        return found

    def test_there_are_seven_parts(self):
        assert [page.name[0] for page in self.PAGES] == list("1234567")

    @pytest.mark.parametrize("part", "1234567")
    def test_every_part_shows_at_least_one_screenshot(self, part):
        assert [name for page, name, _ in self.included() if page.startswith(part)]

    def test_every_screenshot_a_page_includes_exists_and_starts_with_its_part(self):
        for page, name, _ in self.included():
            assert (self.IMAGES / name).is_file(), name
            assert name.startswith(page[0]), (page, name)

    def test_every_file_in_the_folder_is_included_by_a_page(self):
        shown = {name for _, name, _ in self.included()}

        assert {path.name for path in self.IMAGES.iterdir()} == shown

    def test_each_description_says_what_the_reader_should_see(self):
        for _, name, alt in self.included():
            assert len(alt.split()) >= 8, name
            assert alt.endswith("."), name

    def test_each_file_is_a_png_no_wider_than_the_browser_and_under_200_kb(self):
        from PIL import Image

        for path in self.IMAGES.iterdir():
            with Image.open(path) as image:
                assert image.format == "PNG", path.name
                assert image.width <= 1280, path.name
            assert path.stat().st_size < 200 * 1024, path.name
