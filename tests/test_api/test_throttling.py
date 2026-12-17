"""Tests for the request limits of the FairDM API (FS-020 US-14 scenarios 1 and 2)."""

import pytest
from django.core.cache.backends.locmem import LocMemCache
from django.urls import reverse
from rest_framework.throttling import SimpleRateThrottle

SCOPES = ("anon_burst", "anon_day", "user_burst", "user_day")

#: A rate nothing in these tests reaches, so a case can set only the rate it is about.
OUT_OF_REACH = {
    "anon_burst": "1000/minute",
    "anon_day": "1000/day",
    "user_burst": "1000/minute",
    "user_day": "1000/day",
}


@pytest.fixture(autouse=True)
def counting_cache(monkeypatch):
    """Give the throttles a cache that stores counts: the test settings use one that stores none."""
    cache = LocMemCache("throttle-test", {})
    cache.clear()
    monkeypatch.setattr(SimpleRateThrottle, "cache", cache)
    yield cache
    cache.clear()


@pytest.fixture
def set_rates(settings, monkeypatch):
    """Return a function that changes the rates in the settings for one test.

    Rates not named stay out of reach, so a case sees only the limit it sets.
    """

    def set_rates(**rates):
        configured = settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]
        for scope, rate in {**OUT_OF_REACH, **rates}.items():
            monkeypatch.setitem(configured, scope, rate)

    return set_rates


@pytest.fixture
def url():
    return reverse("api:project-list")


def passes(client, url, times):
    """Send requests until one is refused, or the number is reached; return the answers."""
    answers = []
    for _ in range(times):
        answers.append(client.get(url).status_code)
        if answers[-1] != 200:
            break
    return answers


@pytest.mark.django_db
class TestLimits:
    def test_an_anonymous_caller_past_the_short_rate_is_refused(
        self, api_client, url, set_rates
    ):
        set_rates(anon_burst="3/minute")

        answers = passes(api_client, url, 5)

        assert answers == [200, 200, 200, 429]

    def test_an_anonymous_caller_past_the_daily_rate_is_refused(
        self, api_client, url, set_rates
    ):
        set_rates(anon_day="3/day")

        answers = passes(api_client, url, 5)

        assert answers == [200, 200, 200, 429]

    def test_a_token_caller_is_not_stopped_at_the_anonymous_rate(
        self, authenticated_client, url, set_rates
    ):
        set_rates(anon_burst="2/minute", user_burst="5/minute")

        answers = passes(authenticated_client, url, 5)

        assert answers == [200] * 5

    def test_a_token_caller_past_the_short_rate_is_refused(
        self, authenticated_client, url, set_rates
    ):
        set_rates(anon_burst="2/minute", user_burst="4/minute")

        answers = passes(authenticated_client, url, 6)

        assert answers == [200, 200, 200, 200, 429]
        assert int(authenticated_client.get(url)["Retry-After"]) > 0

    def test_a_token_caller_past_the_daily_rate_is_refused(
        self, authenticated_client, url, set_rates
    ):
        set_rates(user_day="3/day")

        answers = passes(authenticated_client, url, 5)

        assert answers == [200, 200, 200, 429]

    def test_an_anonymous_caller_is_counted_by_the_anonymous_rates_alone(
        self, api_client, url, set_rates
    ):
        # A signed-in rate below the anonymous one would stop the caller early if it counted
        # anonymous requests by address.
        set_rates(anon_burst="5/minute", user_burst="2/minute", user_day="2/day")

        answers = passes(api_client, url, 7)

        assert answers == [200] * 5 + [429]

    def test_a_signed_in_caller_is_not_counted_by_the_anonymous_rates(
        self, api_client, authenticated_client, url, set_rates
    ):
        set_rates(anon_burst="2/minute", anon_day="2/day")
        passes(authenticated_client, url, 4)

        answers = passes(api_client, url, 3)

        assert answers == [200, 200, 429]


@pytest.mark.django_db
class TestCallerBehindAProxy:
    """The limits count the address the portal's own proxy wrote, not what the caller sent."""

    def test_a_forged_forwarded_address_does_not_reset_the_count(
        self, api_client, url, set_rates, settings
    ):
        settings.REST_FRAMEWORK = {**settings.REST_FRAMEWORK, "NUM_PROXIES": 1}
        set_rates(anon_burst="3/minute")

        answers = [
            api_client.get(
                url, HTTP_X_FORWARDED_FOR=f"10.0.0.{i}, 192.0.2.7"
            ).status_code
            for i in range(5)
        ]

        assert answers == [200, 200, 200, 429, 429]
