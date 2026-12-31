"""The application-shell settings in ``fairdm/conf/settings/addons.py``."""

import json
import posixpath
import re
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from bs4 import BeautifulSoup
from django.conf import settings
from django.contrib.staticfiles import finders
from django.templatetags.static import static
from django.urls import reverse
from waffle import get_waffle_sample_model, sample_is_active


class TestWaffleSamples:
    def test_a_sample_code_asks_for_is_created(self, db):
        sample_is_active("sample-nobody-created")

        assert (
            get_waffle_sample_model()
            .objects.filter(name="sample-nobody-created")
            .exists()
        )


@pytest.mark.django_db
class TestSidebarFooterControls:
    def sidebar(self, client):
        response = client.get(reverse("project-list"))
        soup = BeautifulSoup(response.content, "html.parser")
        return soup.find("aside", class_="mvp-sidebar")

    def test_a_visitor_who_is_not_signed_in_can_log_in_from_the_drawer(self, client):
        sidebar = self.sidebar(client)

        assert sidebar is not None
        login_url = reverse("account_login")
        assert any(
            urlsplit(link["href"]).path == login_url
            for link in sidebar.find_all("a", href=True)
        )

    def test_the_theme_toggle_is_in_the_drawer(self, client):
        sidebar = self.sidebar(client)

        assert sidebar is not None
        assert sidebar.find(attrs={"data-theme-cycle": True}) is not None

    def test_the_language_dialog_is_drawn_once(self, client):
        response = client.get(reverse("project-list"))
        soup = BeautifulSoup(response.content, "html.parser")

        assert len(soup.find_all("dialog", id="languageModal")) == 1


@pytest.mark.django_db
class TestInstallableApp:
    def test_the_app_is_named_after_the_portal(self, client):
        manifest = json.loads(client.get(reverse("mvp-pwa-manifest")).content)

        assert manifest["name"] == settings.SITE_NAME

    def test_every_image_the_app_names_is_in_the_static_files(self):
        missing = [
            name
            for name in (
                "brand/pwa/icon-192.png",
                "brand/pwa/icon-512.png",
                "brand/pwa/icon-maskable-512.png",
                "brand/pwa/apple-touch-icon.png",
            )
            if finders.find(name) is None
        ]

        assert missing == []


@pytest.mark.django_db
class TestIconStylesheet:
    """Pages draw Bootstrap Icons from the portal's own static files."""

    STYLESHEET = "libs/bootstrap-icons/bootstrap-icons.min.css"

    def test_a_page_links_the_icon_stylesheet_from_static_files_not_the_cdn(
        self, client
    ):
        response = client.get(reverse("home"))
        soup = BeautifulSoup(response.content, "html.parser")
        stylesheets = [
            link["href"] for link in soup.select('link[rel="stylesheet"][href]')
        ]

        assert static(self.STYLESHEET) in stylesheets
        assert [href for href in stylesheets if "cdn.jsdelivr.net" in href] == []

    def test_every_font_the_icon_stylesheet_names_is_a_static_file(self):
        css = Path(finders.find(self.STYLESHEET)).read_text()
        fonts = re.findall(r'url\("?([^")?#]+)', css)

        assert fonts
        folder = posixpath.dirname(self.STYLESHEET)
        missing = [
            font for font in fonts if not finders.find(posixpath.join(folder, font))
        ]
        assert missing == []
