"""Tests for ``c-overview.row``, the one item of an overview page's record list.

The component is drawn from a child template, as a page calls it, and the tests read its
structure: the record class, the mark, the link on the title, the slots and the
attributes the caller hands to the item. Wording and layout are never asserted.
"""

import pytest

pytestmark = pytest.mark.django_db


class TestRow:
    @pytest.fixture
    def draw(self, child_template, render_template, soup):
        """Draw a ``c-overview.row`` from the template body and return its item."""

        def draw(body):
            name = child_template(f"<ul>{body}</ul>")
            return soup(render_template(name)).find("li")

        return draw

    def test_the_item_carries_the_record_class_and_a_mark(self, draw):
        item = draw(
            '<c-overview.row kind="dataset" icon="dataset" href="/d/" title="T" />'
        )

        assert "record-dataset" in item["class"]
        assert item.select_one(".ov-mark") is not None

    def test_the_title_links_to_the_record(self, draw):
        item = draw(
            '<c-overview.row kind="sample" icon="sample" href="/s/1/" title="T" />'
        )

        link = item.select_one(".ov-row__main a.ov-row__title")
        assert link["href"] == "/s/1/"

    def test_the_meta_and_end_slots_are_drawn(self, draw):
        item = draw(
            '<c-overview.row kind="sample" icon="sample" href="/s/" title="T">'
            '<c-slot name="meta"><span id="in-meta">M</span></c-slot>'
            '<c-slot name="end"><span id="in-end">E</span></c-slot>'
            "</c-overview.row>"
        )

        assert item.select_one(".ov-row__meta #in-meta") is not None
        assert item.select_one(".ov-row__end #in-end") is not None

    def test_without_an_end_slot_no_end_is_drawn(self, draw):
        item = draw(
            '<c-overview.row kind="sample" icon="sample" href="/s/" title="T" />'
        )

        assert item.select_one(".ov-row__end") is None

    def test_the_mark_slot_replaces_the_icon(self, draw):
        item = draw(
            '<c-overview.row kind="sample" icon="sample" href="/s/" title="T">'
            '<c-slot name="mark"><img id="face" src="/x.png" alt="" /></c-slot>'
            "</c-overview.row>"
        )

        mark = item.select_one(".ov-mark")
        assert mark.find("img", id="face") is not None
        assert [tag.name for tag in mark.find_all(True)] == ["img"]

    def test_the_callers_attributes_land_on_the_item(self, draw):
        item = draw(
            '<c-overview.row kind="measurement" icon="measurement" href="/m/" '
            'title="T" data-type="demo.xrf" />'
        )

        assert item["data-type"] == "demo.xrf"
