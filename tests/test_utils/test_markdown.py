"""Tests for the sanitising markdown renderer in ``fairdm/utils/markdown.py`` (#266)."""

from fairdm.utils.markdown import markdownify


class TestSanitisation:
    def test_script_tag_is_stripped(self):
        html = markdownify("Hello <script>alert('xss')</script> world")

        assert "<script" not in html
        assert "alert(" not in html

    def test_onerror_attribute_is_stripped(self):
        html = markdownify('Look: <img src="x" onerror="alert(1)">')

        assert "onerror" not in html

    def test_javascript_url_is_stripped(self):
        html = markdownify("[click me](javascript:alert(1))")

        assert "javascript:" not in html


class TestOrdinaryMarkdownRenders:
    # Stops TestSanitisation passing by accident when the sanitiser strips everything.

    def test_bold(self):
        html = markdownify("**bold text**")

        assert "<strong>bold text</strong>" in html

    def test_link(self):
        html = markdownify("[FairDM](https://fairdm.org)")

        assert '<a href="https://fairdm.org"' in html
        assert ">FairDM</a>" in html

    def test_table(self):
        html = markdownify("| A | B |\n| - | - |\n| 1 | 2 |")

        assert "<table>" in html
        assert "<td>1</td>" in html

    def test_strikethrough(self):
        html = markdownify("~~gone~~")

        assert "<del>gone</del>" in html

    def test_bare_url_autolinks(self):
        html = markdownify("See https://fairdm.org for details")

        assert '<a href="https://fairdm.org"' in html

    def test_heading(self):
        html = markdownify("## Methods")

        assert "<h2>Methods</h2>" in html

    def test_inline_code(self):
        html = markdownify("Run `make check` first")

        assert "<code>make check</code>" in html

    def test_link_title(self):
        html = markdownify('[FairDM](https://fairdm.org "The project site")')

        assert 'title="The project site"' in html


class TestDefaultAllowList:
    def test_remote_image_is_removed(self):
        html = markdownify("![map](https://example.org/map.png)")

        assert "<img" not in html
        assert "example.org/map.png" not in html

    def test_plain_http_link_loses_its_address(self):
        html = markdownify("[site](http://example.org)")

        assert "http://example.org" not in html
        assert "site" in html

    def test_mailto_link_is_kept(self):
        html = markdownify("[write to us](mailto:team@example.org)")

        assert 'href="mailto:team@example.org"' in html


class TestPortalSettings:
    def test_a_portal_can_allow_a_tag_and_its_attributes(self, settings):
        settings.ALLOWED_HTML_TAGS = [*settings.ALLOWED_HTML_TAGS, "img"]
        settings.ALLOWED_HTML_ATTRIBUTES = {
            **settings.ALLOWED_HTML_ATTRIBUTES,
            "img": ["src", "alt"],
        }

        html = markdownify("![map](https://example.org/map.png)")

        assert 'src="https://example.org/map.png"' in html

    def test_a_portal_can_take_a_tag_away(self, settings):
        settings.ALLOWED_HTML_TAGS = [
            tag for tag in settings.ALLOWED_HTML_TAGS if tag != "strong"
        ]

        html = markdownify("**bold text**")

        assert "<strong>" not in html
        assert "bold text" in html

    def test_a_portal_can_allow_a_scheme(self, settings):
        settings.ALLOWED_URL_SCHEMES = [*settings.ALLOWED_URL_SCHEMES, "http"]

        html = markdownify("[site](http://example.org)")

        assert 'href="http://example.org"' in html
