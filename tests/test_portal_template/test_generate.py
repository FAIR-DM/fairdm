"""The portal template generates a portal that runs on what FairDM declares."""

import re
import shutil
import subprocess
import tomllib
from pathlib import Path

import copier
import pytest
import yaml

pytestmark = pytest.mark.slow

REPOSITORY = Path(__file__).resolve().parents[2]
RELEASE = "9.8.7"
ANSWERS = {
    "portal_name": "Rock Portal",
    "domain": "rocks.example.org",
    "github_owner": "Example-Group",
}


def fairdm_pyproject():
    return tomllib.loads((REPOSITORY / "pyproject.toml").read_text())


def shared_workflow_tags():
    """Every tag FairDM's own workflows call django-mvp/shared at."""
    text = "\n".join(
        path.read_text()
        for path in (REPOSITORY / ".github" / "workflows").glob("*.yml")
    )
    return set(re.findall(r"django-mvp/shared/\S+@(v[\d.]+)", text))


def git(directory, *args):
    subprocess.run(  # noqa: S603
        [  # noqa: S607
            "git",
            *("-c", "user.name=Test", "-c", "user.email=test@example.com"),
            *args,
        ],
        cwd=directory,
        check=True,
        capture_output=True,
    )


@pytest.fixture(scope="module")
def template_source(tmp_path_factory):
    """The portal template of the working tree, as a repository tagged as a release.

    Copier names the release from the tag it checks out. Generating from a repository of
    its own makes that independent of how the checkout was cloned: a shallow clone has
    no tags.
    """
    source = tmp_path_factory.mktemp("template-source")
    shutil.copy(REPOSITORY / "copier.yml", source)
    shutil.copytree(REPOSITORY / "template", source / "template")
    git(source, "init", "--quiet")
    git(source, "add", "--all")
    git(source, "commit", "--quiet", "--message", "Release")
    git(source, "tag", f"v{RELEASE}")
    return source


@pytest.fixture(scope="module")
def portal(template_source, tmp_path_factory):
    """A portal generated from the template, without running `uv lock`."""
    destination = tmp_path_factory.mktemp("generated") / "rockportal"
    copier.run_copy(
        str(template_source),
        str(destination),
        data=ANSWERS,
        vcs_ref=f"v{RELEASE}",
        defaults=True,
        unsafe=True,
        skip_tasks=True,
        quiet=True,
    )
    return destination


class TestGeneratedPortal:
    def test_the_package_is_named_from_the_portal_name(self, portal):
        assert (portal / "rock_portal" / "models.py").is_file()
        assert (portal / "rock_portal" / "migrations" / "0001_initial.py").is_file()
        settings = (portal / "config" / "settings.py").read_text()
        assert 'apps=["rock_portal"]' in settings

    def test_fairdm_is_pinned_to_a_release(self, portal):
        dependencies = tomllib.loads((portal / "pyproject.toml").read_text())[
            "project"
        ]["dependencies"]

        assert dependencies == [f"fairdm=={RELEASE}"]

    def test_the_secret_key_is_in_the_local_env_file_only(self, portal):
        env = (portal / ".env").read_text()
        key = re.search(r"^DJANGO_SECRET_KEY=(\S+)$", env, re.MULTILINE).group(1)

        assert len(key) >= 50
        assert ".env" in (portal / ".gitignore").read_text().splitlines()
        for path in portal.rglob("*"):
            if path.is_file() and path.name != ".env":
                assert key not in path.read_text(errors="ignore"), path

    def test_the_local_env_file_names_the_portal(self, portal):
        env = (portal / ".env").read_text()

        assert "DJANGO_SITE_NAME=Rock Portal" in env.splitlines()

    def test_the_answers_file_records_the_four_answers_and_the_release(self, portal):
        answers = yaml.safe_load((portal / ".copier-answers.yml").read_text())

        assert {key for key in answers if not key.startswith("_")} == {
            *ANSWERS,
            "package_name",
        }
        assert answers["_commit"] == f"v{RELEASE}"

    def test_the_image_is_published_under_the_owner_and_package(self, portal):
        image = (portal / ".github" / "workflows" / "image.yml").read_text()
        env_example = (portal / ".env.example").read_text()

        assert "IMAGE: ghcr.io/example-group/rock_portal" in image
        assert "PORTAL_IMAGE=ghcr.io/example-group/rock_portal" in env_example
        assert "DJANGO_SITE_DOMAIN=rocks.example.org" in env_example

    def test_every_generated_file_is_free_of_template_syntax(self, portal):
        for path in portal.rglob("*"):
            if path.is_file() and ".git" not in path.parts:
                text = path.read_text(errors="ignore")
                assert "{%" not in text and "{{ " not in text.replace("${{ ", ""), path


class TestReleasePin:
    """The portal pins FairDM at the release the template came from, or not at all."""

    def test_a_source_with_no_release_tag_is_refused(self, template_source, tmp_path):
        untagged = tmp_path / "untagged"
        shutil.copytree(template_source, untagged)
        git(untagged, "tag", "--delete", f"v{RELEASE}")

        with pytest.raises(ValueError, match="no release tag"):
            copier.run_copy(
                str(untagged),
                str(tmp_path / "portal"),
                data=ANSWERS,
                vcs_ref="HEAD",
                defaults=True,
                unsafe=True,
                skip_tasks=True,
                quiet=True,
            )


class TestTemplatePlatform:
    """The template runs on the images and the database FairDM declares.

    So the three move together.
    """

    template = REPOSITORY / "template"

    def platform(self):
        return fairdm_pyproject()["tool"]["fairdm"]["platform"]

    def test_the_dockerfile_builds_on_the_declared_image(self):
        dockerfile = (self.template / "Dockerfile").read_text()

        assert f"ARG FAIRDM_IMAGE_VERSION={self.platform()['image']}\n" in dockerfile

    @pytest.mark.parametrize(
        "path",
        ["compose.yaml", ".github/workflows/tests.yml"],
    )
    def test_development_runs_on_the_declared_image(self, path):
        text = (self.template / path).read_text()

        assert re.findall(r"ghcr\.io/fair-dm/fairdm:(\S+)", text) == [
            f"{self.platform()['image']}-dev"
        ]

    @pytest.mark.parametrize(
        "path",
        ["compose.yaml", "compose.production.yaml", ".github/workflows/tests.yml"],
    )
    def test_the_database_is_the_declared_postgis(self, path):
        text = (self.template / path).read_text()

        assert re.findall(r"postgis/postgis:(\S+)", text) == [
            self.platform()["postgis"]
        ]

    def test_the_development_tools_match_fairdms(self):
        fairdm_tag = fairdm_pyproject()["tool"]["uv"]["sources"]["mvp-shared"]["tag"]
        template = (self.template / "pyproject.toml.jinja").read_text()

        assert f'tag = "{fairdm_tag}"' in template

    def test_the_shared_workflows_are_called_at_fairdms_tag(self):
        build = (
            self.template / ".github" / "workflows" / "build.yml.jinja"
        ).read_text()

        assert set(re.findall(r"django-mvp/shared/\S+@(v[\d.]+)", build)) == (
            shared_workflow_tags()
        )


class TestProductionStack:
    """Security properties of the stack that its running check cannot show."""

    @pytest.fixture
    def stack(self):
        path = REPOSITORY / "template" / "compose.production.yaml"
        return yaml.safe_load(path.read_text())["services"]

    def test_traefik_routes_only_this_stacks_labelled_containers(self, stack):
        command = " ".join(stack["traefik"]["command"])

        assert "--providers.docker.exposedbydefault=false" in command
        assert "com.docker.compose.project" in command
        assert "${COMPOSE_PROJECT_NAME}" in command

    def test_the_docker_socket_is_mounted_read_only(self, stack):
        sockets = [v for v in stack["traefik"]["volumes"] if "docker.sock" in v]

        assert sockets and all(volume.endswith(":ro") for volume in sockets)

    def test_the_portal_is_pulled_and_never_built(self, stack):
        for name in ("django", "worker", "beat"):
            assert "build" not in stack[name]

    def test_only_traefik_publishes_ports(self, stack):
        assert [name for name, service in stack.items() if service.get("ports")] == [
            "traefik"
        ]


class TestUpdate:
    """`copier update` moves a portal to the template of a later release."""

    @pytest.fixture
    def updated(self, template_source, tmp_path):
        portal = tmp_path / "portal"
        copier.run_copy(
            str(template_source),
            str(portal),
            data=ANSWERS,
            vcs_ref=f"v{RELEASE}",
            defaults=True,
            unsafe=True,
            skip_tasks=True,
            quiet=True,
        )
        env_before = (portal / ".env").read_bytes()
        git(portal, "init", "--quiet")
        git(portal, "add", "--all")
        git(portal, "commit", "--quiet", "--message", "Generate")
        # The developer's own changes: a line the template leaves alone, a deleted file.
        models = portal / "rock_portal" / "models.py"
        models.write_text(
            models.read_text().replace("max_length=100", "max_length=250")
        )
        git(portal, "rm", "--quiet", "tests/test_portal.py")
        git(portal, "commit", "--quiet", "--all", "--message", "Mine")

        # The later release moves the base image and the database.
        dockerfile = template_source / "template" / "Dockerfile"
        dockerfile.write_text(
            re.sub(
                r"(FAIRDM_IMAGE_VERSION=)\S+", r"\g<1>99.0.0", dockerfile.read_text()
            )
        )
        for name in ("compose.yaml", "compose.production.yaml"):
            path = template_source / "template" / name
            path.write_text(
                re.sub(
                    r"postgis/postgis:\S+", "postgis/postgis:99-9.9", path.read_text()
                )
            )
        git(template_source, "commit", "--quiet", "--all", "--message", "Later release")
        git(template_source, "tag", "v9.9.0")
        try:
            copier.run_update(
                str(portal),
                vcs_ref="v9.9.0",
                defaults=True,
                unsafe=True,
                skip_tasks=True,
                quiet=True,
                overwrite=True,
            )
        finally:
            git(template_source, "reset", "--quiet", "--hard", f"v{RELEASE}")
            git(template_source, "tag", "--delete", "v9.9.0")
        return portal, env_before

    def test_the_pin_the_image_and_the_database_move_together(self, updated):
        portal, _ = updated

        assert '"fairdm==9.9.0"' in (portal / "pyproject.toml").read_text()
        assert (
            "ARG FAIRDM_IMAGE_VERSION=99.0.0\n" in (portal / "Dockerfile").read_text()
        )
        for name in ("compose.yaml", "compose.production.yaml"):
            assert re.findall(
                r"postgis/postgis:(\S+)", (portal / name).read_text()
            ) == ["99-9.9"]
        answers = yaml.safe_load((portal / ".copier-answers.yml").read_text())
        assert answers["_commit"] == "v9.9.0"

    def test_the_developers_changes_are_kept(self, updated):
        portal, _ = updated

        assert "max_length=250" in (portal / "rock_portal" / "models.py").read_text()
        assert not (portal / "tests" / "test_portal.py").exists()

    def test_the_local_env_file_is_left_as_it_is(self, updated):
        portal, env_before = updated

        assert (portal / ".env").read_bytes() == env_before
