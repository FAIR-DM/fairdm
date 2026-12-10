"""Shared fixtures for the collections listing tests."""

import pytest
from bs4 import BeautifulSoup

from demo.factories import RockSampleFactory
from fairdm.contrib.contributors.choices import ContributionLevel
from fairdm.factories import ContributionFactory, DatasetFactory, UserFactory


@pytest.fixture
def published_dataset(db):
    return DatasetFactory(published=True)


@pytest.fixture
def unpublished_dataset(db):
    return DatasetFactory(published=False)


@pytest.fixture
def published_sample(db, published_dataset):
    return RockSampleFactory(dataset=published_dataset)


@pytest.fixture
def unpublished_sample(db, unpublished_dataset):
    return RockSampleFactory(dataset=unpublished_dataset)


@pytest.fixture
def dataset_owner(db, unpublished_dataset):

    user = UserFactory()
    ContributionFactory(
        content_object=unpublished_dataset,
        contributor=user,
        level=ContributionLevel.EDIT,
    )
    return user


@pytest.fixture
def dataset_contributor(db, unpublished_dataset):
    from fairdm.factories import PersonFactory

    person = PersonFactory()
    unpublished_dataset.add_contributor(person)
    return person


@pytest.fixture
def staff_user(db):
    return UserFactory(is_staff=True)


@pytest.fixture
def type_tabs():
    """Return a function reading the row of type tabs a listing or records tab draws."""

    def read(response):
        """Return each tab as a dict of its name, address, count and whether it is current.

        Args:
            response: The rendered listing or records tab.

        Returns:
            One dict per tab, in the order drawn, or an empty list where no row is drawn.
        """
        nav = BeautifulSoup(response.content, "html.parser").select_one(
            "nav.fdm-type-tabs"
        )
        if nav is None:
            return []
        return [
            {
                "name": link.find(string=True, recursive=False).strip(),
                "url": link["href"],
                "count": link.select_one(".badge").get_text(strip=True),
                "current": link.get("aria-current") == "page",
            }
            for link in nav.select("a.tab")
        ]

    return read
