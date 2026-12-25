import pytest
from cores.transforms import DirectoryTransform

from fairdm.contrib.contributors.models import Person


@pytest.mark.django_db
def test_a_person_survives_the_round_trip():
    data = {
        "kind": "person",
        "title": "Ada Lovelace",
        "websites": ["https://example.org"],
        "orcid": "0000-0003-1234-5678",
    }

    person = DirectoryTransform().import_data(data)

    assert isinstance(person, Person)
    assert DirectoryTransform().export(person) == data
