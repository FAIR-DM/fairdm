"""The home page and look guide's claims hold for the example's page, view and settings.

Checks ``docs/portal-developers/guides/home-page-and-look.md`` against
``config/settings.py``, ``sediments/views.py``, ``config/urls.py`` and the templates
``fairdm/landing.html`` and ``cotton/entrance/aside.html``.
"""

import ast
import runpy
from pathlib import Path

import pytest
from django.contrib.auth.models import AnonymousUser
from django.contrib.staticfiles import finders
from django.template import engines
from django.test import RequestFactory
from django.urls import reverse
from sediments.views import HomeView

from fairdm.contrib.identity.models import Identity
from fairdm.factories import DatasetFactory, ProjectFactory
from fairdm.utils.choices import Visibility
from fairdm.views.generic import FairDMHomeView

EXAMPLE = Path(__file__).resolve().parents[1]
LANDING = EXAMPLE / "sediments" / "templates" / "fairdm" / "landing.html"
PAGE = (
    Path(__file__).resolve().parents[2] / "guides" / "home-page-and-look.md"
).read_text(encoding="utf-8")


def assigned(name):
    """The literal value `config/settings.py` assigns to a setting."""
    tree = ast.parse((EXAMPLE / "config" / "settings.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            target = node.targets[0]
            if ast.unparse(target) == ast.unparse(ast.parse(name).body[0].value):
                return ast.literal_eval(node.value)
    raise LookupError(name)


def landing_page(settings):
    """The example's home page as a visitor who has not signed in sees it.

    The test settings list the example's app after FairDM's, so its
    `fairdm/landing.html` is drawn from its file here, over the context the example's
    view gives.
    """
    settings.HOME_PAGE_CONFIG = assigned("HOME_PAGE_CONFIG")
    settings.PORTAL_DESCRIPTION = assigned("PORTAL_DESCRIPTION")
    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    response = HomeView.as_view()(request)
    template = engines["django"].from_string(LANDING.read_text(encoding="utf-8"))
    return template.render(response.context_data, request)


class TestTheHomePagesWords:
    """The hero and the about section read the example's two settings."""

    @pytest.mark.django_db
    def test_the_title_names_the_portal_and_the_about_section_describes_it(
        self, settings
    ):
        html = landing_page(settings)

        assert f"Welcome to {Identity.portal_name()}" in html
        assert assigned("PORTAL_DESCRIPTION") in html
        assert assigned("HOME_PAGE_CONFIG")["title"] == "Welcome to {site_name}"


class TestASectionOfYourOwn:
    """The example's funding section follows the about section."""

    @pytest.mark.django_db
    def test_the_funding_section_comes_straight_after_the_about_section(self, settings):
        html = landing_page(settings)

        about = html.index(assigned("PORTAL_DESCRIPTION"))
        funding = html.index("Supported by the German Research Foundation")
        assert about < funding


class TestWhatASectionShows:
    """The example's view shows six published datasets, routed at `/`."""

    def test_the_base_limits_and_methods(self):
        assert FairDMHomeView.latest_limit == 3
        for limit in (
            "latest_limit",
            "record_type_limit",
            "people_limit",
            "organization_limit",
        ):
            assert isinstance(getattr(FairDMHomeView, limit), int)
            assert f"`{limit}`" in PAGE
        for method in ("get_latest_datasets", "get_latest_projects", "get_people"):
            assert callable(getattr(FairDMHomeView, method))

    @pytest.mark.django_db
    def test_the_latest_datasets_are_six_published_ones(self):
        project = ProjectFactory(visibility=Visibility.PUBLIC)
        published = DatasetFactory.create_batch(
            7, project=project, visibility=Visibility.PUBLIC, published=True
        )
        DatasetFactory(project=project, visibility=Visibility.PUBLIC, published=False)

        latest = list(HomeView().get_latest_datasets())

        assert HomeView.latest_limit == 6
        assert len(latest) == 6
        assert set(latest) <= set(published)

    def test_the_url_module_routes_the_root_to_the_view_first(self):
        urls = runpy.run_path(str(EXAMPLE / "config" / "urls.py"))["urlpatterns"]

        assert str(urls[0].pattern) == ""
        assert urls[0].callback.view_class is HomeView


class TestTheTheme:
    """FairDM's own pair of themes, and the pair the example names."""

    def test_fairdm_starts_on_its_own_themes(self, settings):
        assert settings.MVP_CONFIG["theme"] == {
            "default": "fairdm",
            "dark": "fairdm-dark",
        }
        assert "`fairdm` and `fairdm-dark`" in PAGE

    def test_the_example_assigns_only_the_theme_key(self):
        assert assigned('MVP_CONFIG["theme"]') == {
            "default": "corporate",
            "dark": "business",
        }


class TestTheLogoAndLegalLinks:
    """The logo files exist under the names the page gives, and so does the address."""

    @pytest.mark.parametrize(
        "name",
        [
            "brand/logo.svg",
            "brand/logo_dark.svg",
            "brand/icon.svg",
            "brand/icon_dark.svg",
            "brand/favicon.svg",
        ],
    )
    def test_the_portal_can_replace_the_file(self, name):
        assert finders.find(name), name
        assert f"`{name}`" in PAGE

    def test_a_legal_document_is_under_legal(self):
        address = reverse("mvp_compliance:document", args=["terms-of-use"])

        assert address.startswith("/legal/")
