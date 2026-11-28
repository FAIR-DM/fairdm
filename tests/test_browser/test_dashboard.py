"""Tests for the import dialog on the signed-in home page.

Narrowing the list as the person types happens in the browser only.
"""

import pytest
from playwright.sync_api import expect

from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.factories import (
    ContributionFactory,
    DatasetFactory,
    PersonFactory,
    ProjectFactory,
)
from tests.conftest import requires_browser, wait_until_still

pytestmark = [requires_browser, pytest.mark.e2e]


@pytest.fixture
def editor_with_two_datasets():
    """A person who may edit two datasets, each in a project of its own."""
    person = PersonFactory()
    datasets = [
        DatasetFactory(name=name, project=ProjectFactory(name=project))
        for name, project in (
            ("Core Samples", "Alpine Ice"),
            ("Lake Mud", "Coastal Silt"),
        )
    ]
    for dataset in datasets:
        ContributionFactory(
            content_object=dataset, contributor=person, level=ContributionLevel.EDIT
        )
    return person


class TestImportDialog:
    def test_typing_narrows_the_datasets_and_a_text_matching_none_says_so(
        self, page, live_server, sign_in, editor_with_two_datasets
    ):
        sign_in(editor_with_two_datasets)
        page.goto(live_server.url + "/")
        wait_until_still(page)
        page.locator('[data-card="start"] [aria-haspopup="dialog"]').click()
        dialog = page.locator("dialog[open]")
        rows = dialog.locator("[data-search]")
        expect(rows.locator("visible=true")).to_have_count(2)

        dialog.get_by_role("searchbox").fill("alpine")

        expect(rows.locator("visible=true")).to_have_count(1)
        expect(rows.locator("visible=true").locator("a")).to_have_text("Core Samples")

        dialog.get_by_role("searchbox").fill("zzzz nothing matches")

        expect(rows.locator("visible=true")).to_have_count(0)
        expect(dialog.locator("[data-no-match]")).to_be_visible()
