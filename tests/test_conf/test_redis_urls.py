"""Tests for ``fairdm.conf.redis_urls``: each Redis use has its own database."""

import pytest

from fairdm.conf.redis_urls import with_database


class TestWithDatabase:
    @pytest.mark.parametrize(
        ("url", "expected"),
        [
            ("redis://redis:6379", "redis://redis:6379/1"),
            ("redis://redis:6379/", "redis://redis:6379/1"),
            ("redis://redis:6379/0", "redis://redis:6379/1"),
            ("redis://redis:6379/7", "redis://redis:6379/1"),
            ("rediss://cache.example.org:6380/0", "rediss://cache.example.org:6380/1"),
            (
                "redis://:s3cret@redis:6379/0?socket_timeout=5&health_check=1",
                "redis://:s3cret@redis:6379/1?socket_timeout=5&health_check=1",
            ),
            (
                "redis://user:p%40ss@redis:6379?ssl_cert_reqs=none",
                "redis://user:p%40ss@redis:6379/1?ssl_cert_reqs=none",
            ),
        ],
    )
    def test_the_database_is_replaced_and_everything_else_is_kept(self, url, expected):
        assert with_database(url, 1) == expected

    def test_an_unset_url_stays_unset(self):
        assert with_database("", 1) == ""

    def test_a_sentinel_url_is_left_as_it_is(self):
        url = "redis+sentinel://one:26379,two:26379/mymaster/0"

        assert with_database(url, 1) == url

    def test_a_unix_socket_url_is_left_as_it_is(self):
        url = "unix:///run/redis/redis.sock?db=3"

        assert with_database(url, 1) == url
