"""Checks ``how-to/update-a-portal-to-a-newer-fairdm.md``.

The page quotes the file Copier records the release in, the conflict markers it writes,
the template files an update can change, what moves with FairDM, the commands the
deploy runs and the Dependabot pull request.
"""

import tomllib
from pathlib import Path

import pytest
import yaml
from django.core.management import get_commands

EXAMPLE = Path(__file__).resolve().parents[1]
REPO = EXAMPLE.parents[2]
TEMPLATE = REPO / "template"
PAGE = EXAMPLE.parent / "how-to" / "update-a-portal-to-a-newer-fairdm.md"


def page():
    return PAGE.read_text()


def platform():
    pyproject = tomllib.loads((REPO / "pyproject.toml").read_text())
    return pyproject["tool"]["fairdm"]["platform"]


class TestTheTemplate:
    def test_copier_records_the_release_in_copier_answers_yml(self):
        copier = yaml.safe_load((REPO / "copier.yml").read_text())

        assert copier["_answers_file"] == ".copier-answers.yml"
        assert "`.copier-answers.yml`" in page()

    def test_the_conflict_markers_are_the_ones_copier_writes(self):
        main = pytest.importorskip("copier._main")
        source = Path(main.__file__).read_text()

        assert '"before updating"' in source
        assert '"after updating"' in source
        assert "`<<<<<<< before updating`" in page()
        assert "`>>>>>>> after updating`" in page()

    def test_the_files_an_update_can_change_are_in_the_template(self):
        assert (TEMPLATE / "compose.production.yaml").is_file()
        assert (TEMPLATE / ".env.example.jinja").is_file()
        assert "`compose.production.yaml`" in page()
        assert "`.env.example`" in page()

    def test_the_base_image_and_postgis_tag_move_with_fairdm(self):
        dockerfile = (TEMPLATE / "Dockerfile").read_text()
        production = yaml.safe_load((TEMPLATE / "compose.production.yaml").read_text())

        assert f"ARG FAIRDM_IMAGE_VERSION={platform()['image']}" in dockerfile
        postgres = production["services"]["postgres"]["image"]
        assert postgres == f"postgis/postgis:{platform()['postgis']}"


class TestTheDeploy:
    @pytest.mark.parametrize(
        "command", ["backup", "sync_vocabularies", "seed_licenses"]
    )
    def test_each_command_the_page_runs_exists(self, command):
        assert command in get_commands()
        assert f"python manage.py {command}" in page()

    def test_merging_to_main_publishes_the_image(self):
        workflow = (TEMPLATE / ".github" / "workflows" / "image.yml.jinja").read_text()

        assert "push:\n    branches:\n      - main" in workflow


class TestDependabot:
    def test_dependabot_opens_a_pull_request_for_a_fairdm_release(self):
        config = yaml.safe_load((TEMPLATE / ".github" / "dependabot.yml").read_text())
        uv = next(u for u in config["updates"] if u["package-ecosystem"] == "uv")

        assert uv["allow"] == [{"dependency-name": "fairdm"}]
