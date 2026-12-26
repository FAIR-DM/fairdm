"""Checks ``how-to/count-api-callers-behind-a-proxy.md``.

The page includes the template's ``NUM_PROXIES`` line and ``how_to/num_proxies.py``,
and quotes how the count picks the caller's address and when ``fairdm.E601`` appears.
"""

import copy
import re
from pathlib import Path

import pytest
from django.test import RequestFactory
from rest_framework.throttling import BaseThrottle

from fairdm.conf import checks
from fairdm.contrib.autocomplete import throttling as autocomplete

EXAMPLE = Path(__file__).resolve().parents[1]
REPO = EXAMPLE.parents[2]
PAGE = EXAMPLE.parent / "how-to" / "count-api-callers-behind-a-proxy.md"
ENV_EXAMPLE = REPO / "template" / ".env.example.jinja"
CALLER, PROXY = "203.0.113.7", "10.0.0.2"
WRITTEN_BY_CALLER = "198.51.100.9"


def page():
    return PAGE.read_text()


def included(start_at, end_at, path):
    lines = path.read_text().splitlines()
    first = next(i for i, line in enumerate(lines) if start_at in line)
    last = next(i for i, line in enumerate(lines) if i >= first and end_at in line)
    return lines[first : last + 1]


def ident(settings, proxies):
    settings.REST_FRAMEWORK = {**settings.REST_FRAMEWORK, "NUM_PROXIES": proxies}
    request = RequestFactory().get(
        "/api/",
        REMOTE_ADDR=PROXY,
        HTTP_X_FORWARDED_FOR=f"{WRITTEN_BY_CALLER}, {CALLER}",
    )
    return BaseThrottle().get_ident(request)


def proxy_count(values):
    """Run FairDM's API settings with the given environment."""
    namespace = {"env": lambda name, default="": values.get(name, default)}
    source = REPO / "fairdm" / "conf" / "settings" / "api.py"
    exec(source.read_text(), namespace)  # noqa: S102 - FairDM's own settings module
    return namespace["REST_FRAMEWORK"].get("NUM_PROXIES")


class TestTheIncludedFiles:
    def test_the_template_sets_one_proxy_in_the_included_lines(self):
        start_at = re.search(r':start-at: "(.+)"', page()).group(1)
        end_at = re.search(r":end-at: (.+)", page()).group(1)

        assert included(start_at, end_at, ENV_EXAMPLE) == [
            "# The one proxy in front of the portal is Traefik.",
            "NUM_PROXIES=1",
        ]

    def test_the_settings_snippet_sets_one_proxy(self, settings):
        namespace = {"REST_FRAMEWORK": copy.deepcopy(settings.REST_FRAMEWORK)}
        snippet = EXAMPLE / "how_to" / "num_proxies.py"

        exec(snippet.read_text(), namespace)  # noqa: S102 - the example's own snippet

        assert namespace["REST_FRAMEWORK"]["NUM_PROXIES"] == 1
        assert "../example/how_to/num_proxies.py" in page()


class TestTheEnvironmentVariable:
    @pytest.mark.parametrize(("value", "count"), [("1", 1), ("0", 0)])
    def test_num_proxies_in_the_environment_sets_the_count(self, value, count):
        assert proxy_count({"NUM_PROXIES": value}) == count

    def test_no_value_leaves_the_count_unset(self):
        assert proxy_count({}) is None


class TestTheCheck:
    def test_an_unset_count_reports_e601(self, settings):
        framework = dict(settings.REST_FRAMEWORK)
        framework.pop("NUM_PROXIES", None)
        settings.REST_FRAMEWORK = framework

        assert [error.id for error in checks.check_api_proxy_count(None)] == [
            "fairdm.E601"
        ]

    @pytest.mark.parametrize("proxies", [0, 1])
    def test_a_count_of_proxies_clears_e601(self, settings, proxies):
        settings.REST_FRAMEWORK = {**settings.REST_FRAMEWORK, "NUM_PROXIES": proxies}

        assert checks.check_api_proxy_count(None) == []

    def test_the_check_points_at_this_page(self, settings):
        settings.REST_FRAMEWORK = {**settings.REST_FRAMEWORK, "NUM_PROXIES": None}

        (error,) = checks.check_api_proxy_count(None)

        assert "count-api-callers-behind-a-proxy.md" in error.hint


class TestTheCallersAddress:
    def test_one_proxy_takes_the_entry_your_own_proxy_wrote(self, settings):
        assert ident(settings, 1) == CALLER

    def test_a_larger_number_reaches_the_entry_the_caller_wrote(self, settings):
        assert ident(settings, 2) == WRITTEN_BY_CALLER

    def test_no_proxies_counts_the_address_the_request_came_from(self, settings):
        assert ident(settings, 0) == PROXY

    def test_the_search_boxes_count_callers_the_same_way(self):
        for throttle in (
            autocomplete.AutocompleteAnonBurstThrottle,
            autocomplete.AutocompleteAnonDailyThrottle,
        ):
            assert throttle.get_ident is BaseThrottle.get_ident
