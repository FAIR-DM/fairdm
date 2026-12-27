"""Tests for the plugin slug helper."""

from fairdm.plugins.utils import slugify


class TestSlugify:
    def test_acronyms_are_not_split_into_letters(self):
        assert slugify("URLTestPlugin") == "url-test-plugin"

    def test_spaces_and_underscores_become_hyphens(self):
        assert slugify("My Plugin_Name") == "my-plugin-name"
