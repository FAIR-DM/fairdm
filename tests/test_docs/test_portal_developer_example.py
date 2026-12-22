"""The example app the portal developer guides include must keep working.

The guides show the code of ``docs/portal-developers/example/sediments`` instead of copies of it,
so a change to FairDM that breaks the example fails here, not on a reader's machine.
"""

import os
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


def test_the_example_compose_file_runs_web_worker_and_one_scheduler_from_one_image():
    import yaml

    compose = yaml.safe_load((EXAMPLE / "compose.yaml").read_text(encoding="utf-8"))
    services = compose["services"]

    assert {service["image"] for service in services.values()} == {"sediment-portal"}
    assert services["worker"]["command"].split()[0] == "worker"
    assert [name for name, s in services.items() if "beat" in s.get("command", "")] == [
        "beat"
    ]


def test_the_example_development_stack_runs_the_image_and_database_fairdm_names():
    import tomllib

    import yaml

    platform = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    platform = platform["tool"]["fairdm"]["platform"]
    compose = yaml.safe_load((EXAMPLE / "compose.dev.yaml").read_text(encoding="utf-8"))
    services = compose["services"]

    assert (
        services["django"]["image"] == f"ghcr.io/fair-dm/fairdm:{platform['image']}-dev"
    )
    assert services["postgres"]["image"] == f"postgis/postgis:{platform['postgis']}"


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
        timeout=600,
    )

    assert result.returncode == 0, result.stdout[-3000:]


def test_the_example_start_step_is_an_executable_script():
    step = EXAMPLE / "docker-entrypoint.d" / "10-sync-vocabularies"

    assert step.read_text(encoding="utf-8").startswith("#!/bin/sh\n")
    assert os.access(step, os.X_OK)
