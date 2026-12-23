"""Tests for ``fairdm/conf/settings/security.py``."""

import os


class TestSecurity:
    def test_baseline_keeps_the_browser_enforced_cookie_name_prefixes(
        self, isolated_env, settings_module
    ):
        # The prefix stops a network attacker overwriting these cookies from a plain-HTTP subdomain.
        os.environ["DJANGO_ENV"] = "qa"

        module = settings_module()

        assert module.CSRF_COOKIE_NAME.startswith("__Secure-")
        assert module.SESSION_COOKIE_NAME.startswith("__Secure-")

    def test_baseline_is_secure_with_nothing_set(self, isolated_env, settings_module):
        # The settings a portal gets from the baseline when it sets none of the
        # switches, so a change that put one behind a switch fails here.
        os.environ["DJANGO_ENV"] = "qa"
        names = [
            "SECURE_SSL_REDIRECT",
            "SESSION_COOKIE_SECURE",
            "CSRF_COOKIE_SECURE",
            "SECURE_HSTS_INCLUDE_SUBDOMAINS",
            "SECURE_CONTENT_TYPE_NOSNIFF",
        ]

        module = settings_module()

        assert {name: getattr(module, name) for name in names} == dict.fromkeys(
            names, True
        )

    def test_hsts_lifetime_comes_from_the_environment(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"
        os.environ["DJANGO_SECURE_HSTS_SECONDS"] = "31536000"

        module = settings_module()

        assert module.SECURE_HSTS_SECONDS == 31536000

    def test_hsts_preload_is_off_with_nothing_set(self, isolated_env, settings_module):
        # A preload-list entry is hard to undo, so a portal asks for it.
        os.environ["DJANGO_ENV"] = "qa"

        module = settings_module()

        assert module.SECURE_HSTS_PRELOAD is False

    def test_hsts_preload_can_be_turned_on(self, isolated_env, settings_module):
        os.environ["DJANGO_ENV"] = "qa"
        os.environ["DJANGO_SECURE_HSTS_PRELOAD"] = "True"

        module = settings_module()

        assert module.SECURE_HSTS_PRELOAD is True


class TestAllowedHostsComposition:
    # Only truthy entries compose, so an unset domain gives [] rather than [""]. Otherwise the
    # emptiness check could never fire.

    def test_check_allowed_hosts_configured_fires_when_everything_unset(
        self, isolated_env, settings_module
    ):
        from django.test import override_settings

        from fairdm.conf.checks import check_allowed_hosts_configured

        os.environ["DJANGO_ENV"] = "qa"
        module = settings_module()

        with override_settings(ALLOWED_HOSTS=module.ALLOWED_HOSTS):
            errors = check_allowed_hosts_configured(app_configs=None)

        assert len(errors) == 1
        assert errors[0].id == "fairdm.E003"

    def test_configured_domain_and_extra_hosts_both_included(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"
        os.environ["DJANGO_SITE_DOMAIN"] = "example.com"
        os.environ["DJANGO_ALLOWED_HOSTS"] = "www.example.com,api.example.com"

        module = settings_module()

        assert module.ALLOWED_HOSTS == [
            "example.com",
            "www.example.com",
            "api.example.com",
        ]


class TestCsrfTrustedOrigins:
    def test_each_allowed_host_is_trusted_over_https(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"
        os.environ["DJANGO_SITE_DOMAIN"] = "portal.example.org"
        os.environ["DJANGO_ALLOWED_HOSTS"] = "www.example.com"

        module = settings_module()

        assert module.CSRF_TRUSTED_ORIGINS == [
            "https://portal.example.org",
            "https://www.example.com",
        ]

    def test_a_leading_dot_host_trusts_its_subdomains(
        self, isolated_env, settings_module
    ):
        os.environ["DJANGO_ENV"] = "qa"
        os.environ["DJANGO_SITE_DOMAIN"] = "portal.example.org"
        os.environ["DJANGO_ALLOWED_HOSTS"] = ".example.org"

        module = settings_module()

        assert module.CSRF_TRUSTED_ORIGINS == [
            "https://portal.example.org",
            "https://*.example.org",
        ]
