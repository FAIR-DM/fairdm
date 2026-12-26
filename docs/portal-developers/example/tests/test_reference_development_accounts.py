"""The development accounts reference holds: `reference/development-accounts.md`.

The accounts each command creates, their names, addresses, roles and password, the
environment rule and the `fairdm.E501` check.
"""

import re
from pathlib import Path

import pytest
from django.apps import apps
from django.contrib.auth.models import Group
from django.core.checks.registry import registry
from django.urls import reverse

from fairdm.conf.checks import check_dev_accounts_absent
from fairdm.conf.environment import NON_PRODUCTION_ENVIRONMENTS
from fairdm.contrib.contributors.models import Person
from fairdm.management.commands.create_dev_accounts import (
    DEV_ACCOUNT_EMAILS,
    DEV_ACCOUNT_PASSWORD,
    DEV_ACCOUNTS,
    EXAMPLE_ACCOUNT_EMAILS,
    EXAMPLE_ACCOUNTS,
    PROFILE_ACCOUNTS,
    SEED_ACCOUNTS,
)

ROOT = Path(__file__).resolve().parents[4]
PAGE = (
    ROOT / "docs" / "portal-developers" / "reference" / "development-accounts.md"
).read_text(encoding="utf-8")


def section(name):
    return PAGE.split(f"\n## {name}\n", 1)[1].split("\n## ", 1)[0]


def table(text, header):
    block = re.search(
        rf"^\| {re.escape(header)} \|.*\n\|[-| ]+\|\n((?:\|.*\n)+)", text, re.M
    )
    return [
        [cell.strip() for cell in row.strip().strip("|").split("|")]
        for row in block.group(1).splitlines()
    ]


def addresses(text, header="Email"):
    return [re.search(r"`([^`]+)`", cells[0]).group(1) for cells in table(text, header)]


class TestThePasswordAndSignIn:
    """The password and the sign-in address the page gives."""

    def test_every_account_shares_the_published_password(self):
        assert DEV_ACCOUNT_PASSWORD == "password"
        assert f"uses the password `{DEV_ACCOUNT_PASSWORD}`" in PAGE

    def test_the_sign_in_address(self):
        assert reverse("account_login") == "/account-center/login/"
        assert "Sign in at `/account-center/login/`" in PAGE


class TestTheCommandsTable:
    """The overview table counts the accounts each command creates."""

    def test_the_counts(self):
        rows = {
            re.search(r"`(\w+)`", r[0]).group(1): r[2] for r in table(PAGE, "Command")
        }

        assert rows["create_dev_accounts"].startswith("Five")
        assert len(DEV_ACCOUNTS) == 5
        assert rows["seed_overviews"].startswith("Four")
        assert rows["seed_profiles"].startswith("Five")
        assert len(PROFILE_ACCOUNTS) == 5


class TestTheRoleAccounts:
    """The `create_dev_accounts` table is `DEV_ACCOUNTS`."""

    def test_each_row_is_an_account(self):
        rows = table(section("create_dev_accounts"), "First name")
        expected = [
            [
                account["first_name"],
                account["last_name"],
                f"`{account['email']}`",
                account["role"] or "None",
            ]
            for account in DEV_ACCOUNTS
        ]

        assert rows == expected
        assert {account["email"] for account in DEV_ACCOUNTS} == DEV_ACCOUNT_EMAILS

    @pytest.mark.django_db
    def test_each_role_is_a_group_the_portal_has(self):
        for account in DEV_ACCOUNTS:
            if account["role"]:
                assert Group.objects.filter(name=account["role"]).exists()

    @pytest.mark.django_db
    def test_the_accounts_are_active_claimed_and_confirmed(self, settings):
        from allauth.account.models import EmailAddress
        from django.core.management import call_command

        settings.DJANGO_ENV = "development"
        call_command("create_dev_accounts", verbosity=0)
        person = Person.objects.get(email="data.curator@example.com")

        assert person.is_active and person.is_claimed
        assert person.check_password("password")
        assert EmailAddress.objects.get(user=person).verified


class TestTheSeedAccounts:
    """The demo seeds' tables are the accounts the seeds create."""

    def test_the_overview_accounts(self):
        source = (ROOT / "demo" / "seed" / "projects.py").read_text(encoding="utf-8")
        expected = [EXAMPLE_ACCOUNTS[0][0], "regular.user2@example.com"]
        expected += [account[0] for account in EXAMPLE_ACCOUNTS[1:]]

        assert addresses(section("seed_overviews")) == expected
        assert SEED_ACCOUNTS == (
            ("regular.user2@example.com", "Second", "User", False, False),
        )
        assert "create_accounts(SEED_ACCOUNTS)" in source
        assert EXAMPLE_ACCOUNTS[1][3:] == (True, False)
        assert EXAMPLE_ACCOUNTS[2][3:] == (True, True)

    def test_the_profile_accounts(self):
        assert addresses(section("seed_profiles")) == [a[0] for a in PROFILE_ACCOUNTS]

    def test_the_contributors_seed_creates_the_data_curator(self):
        source = (ROOT / "demo" / "seed" / "contributors.py").read_text(
            encoding="utf-8"
        )

        assert "data.curator@example.com" in source
        assert "`--keep-records`" in section("seed_contributors")


class TestTheEnvironmentRule:
    """Only development lets the commands run, and production is the default."""

    def test_only_development_is_not_production(self):
        assert frozenset({"development"}) == NON_PRODUCTION_ENVIRONMENTS

    def test_the_environment_defaults_to_production(self, settings):
        del settings.DJANGO_ENV

        assert apps.get_app_config("fairdm").resolved_environment() == "production"


class TestTheDeploymentCheck:
    """`fairdm.E501` looks for the addresses the page lists and reports its quote."""

    def test_the_check_is_a_deploy_check_with_its_tags(self):
        assert check_dev_accounts_absent in registry.deployment_checks
        assert {"deploy", "production_critical"} <= set(check_dev_accounts_absent.tags)

    def test_it_looks_for_the_addresses_of_the_three_commands(self):
        listed = DEV_ACCOUNT_EMAILS | {a[0] for a in EXAMPLE_ACCOUNTS}
        listed |= {a[0] for a in PROFILE_ACCOUNTS}

        assert listed == DEV_ACCOUNT_EMAILS | EXAMPLE_ACCOUNT_EMAILS
        # `regular.user` is both a role account and a seed account.
        assert {a[0] for a in EXAMPLE_ACCOUNTS} & DEV_ACCOUNT_EMAILS == {
            "regular.user@example.com"
        }

    @pytest.mark.django_db
    def test_it_reports_what_the_page_quotes(self, settings):
        Person.objects.create_user(
            email="data.curator@example.com", first_name="Data", last_name="Curator"
        )
        settings.DJANGO_ENV = "production"
        (error,) = check_dev_accounts_absent(None)
        quoted = re.search(r"```text\n(.*?)```", section("fairdm.E501"), re.S).group(1)
        first, *hint = quoted.strip().splitlines()

        assert first == f"?: ({error.id}) {error.msg}"
        assert " ".join(line.strip() for line in hint) == f"HINT: {error.hint}"

    @pytest.mark.django_db
    def test_it_says_nothing_in_development(self, settings):
        Person.objects.create_user(email="data.curator@example.com")
        settings.DJANGO_ENV = "development"

        assert check_dev_accounts_absent(None) == []
