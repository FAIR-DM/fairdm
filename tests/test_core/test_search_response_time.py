"""The first page of a search comes back within the time the documentation states.

The time and the number of records are stated in ``docs/users/guides/finding-records.md``;
change them there and here together. The check reads the clock, not a query plan, so it
holds however the test run is split across workers.
"""

import time
from io import StringIO

import pytest
from django.db import connection
from django.urls import reverse

from demo.seed.record_search import RecordSearchSeed

#: The longest a first page may take, in seconds, as the user guide states it.
FIRST_PAGE_SECONDS = 2.0

#: How many samples the portal holds when the time is measured.
SAMPLE_COUNT = 25_000

#: How many times each search is asked. The fastest answer counts, so a moment when the
#: machine is busy with other tests does not fail a search that is fast.
ATTEMPTS = 3

#: Each search is of a kind a person types: a name cut short, a name with a letter wrong,
#: a local ID, and a word that matches nothing in a name.
TERMS = ["Core sample 0501", "Core sampel 050123", "LC-050123", "granite"]

pytestmark = [pytest.mark.slow, pytest.mark.django_db]


def fastest_first_page(client, term):
    """Return the shortest time, in seconds, the first page of a search took."""
    url = reverse("rocksample-list")
    times = []
    for _ in range(ATTEMPTS):
        started = time.perf_counter()
        response = client.get(url, {"q": term})
        times.append(time.perf_counter() - started)
        assert response.status_code == 200
    return min(times)


def test_the_first_page_of_a_search_comes_back_within_the_stated_time(client):
    RecordSearchSeed(stdout=StringIO()).large_dataset(count=SAMPLE_COUNT)
    with connection.cursor() as cursor:
        # What autovacuum does on a portal that has held the records for a while.
        cursor.execute("ANALYZE")

    answers = {term: fastest_first_page(client, term) for term in TERMS}

    too_slow = {
        term: f"{seconds:.2f} s"
        for term, seconds in answers.items()
        if seconds > FIRST_PAGE_SECONDS
    }
    assert not too_slow, (
        f"Over the stated {FIRST_PAGE_SECONDS:g} s on {SAMPLE_COUNT:,} samples: "
        f"{too_slow}"
    )
