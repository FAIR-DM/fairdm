"""The management commands reference holds: `reference/management-commands.md`.

Which commands FairDM and the demo add, the options and defaults of each, what each
prints and when each refuses.
"""

import re
from io import StringIO
from pathlib import Path

import pytest
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management import (
    CommandError,
    call_command,
    get_commands,
    load_command_class,
)
from django.core.management.base import BaseCommand
from licensing.models import License

from fairdm.contrib.contributors.models import Person
from fairdm.management.commands.create_dev_accounts import SEED_ACCOUNTS

ROOT = Path(__file__).resolve().parents[4]
PAGE = (
    ROOT / "docs" / "portal-developers" / "reference" / "management-commands.md"
).read_text(encoding="utf-8")
FAIRDM_PART, DEMO_PART = PAGE.split("\n## Demo project commands\n")

FAIRDM_COMMANDS = {
    "backup",
    "cleanup_permissions",
    "create_dev_accounts",
    "fairdm_start_checks",
    "generate_fake_data",
    "migrate_locked",
    "seed_licenses",
    "show_config",
    "upgrade_vocabularies",
}
DEMO_COMMANDS = {
    "seed_overviews",
    "seed_profiles",
    "seed_contributors",
    "seed_organization_management",
    "seed_review_requests",
    "seed_record_lists",
    "seed_record_search",
}
BASE_OPTIONS = {
    option
    for action in BaseCommand().create_parser("manage.py", "base")._actions
    for option in action.option_strings
}


def command(name):
    return load_command_class(get_commands()[name], name)


def options(name):
    """The command's own options, by option string, without Django's shared ones."""
    parser = command(name).create_parser("manage.py", name)
    found = {}
    for action in parser._actions:
        own = [o for o in action.option_strings if o not in BASE_OPTIONS]
        if own:
            found[own[0]] = action
        elif not action.option_strings and action.dest != "help":
            found[action.dest] = action
    return found


def run(name, *args):
    out, err = StringIO(), StringIO()
    call_command(name, *args, stdout=out, stderr=err)
    return out.getvalue(), err.getvalue()


def entries(text):
    """Each entry's heading name, module path when it has a role, and its signature."""
    found = re.findall(
        r"^### (?:\{py:mod\}`(\w+) <([\w.]+)>`|`(\w+)`)\n\n"
        r"- \*\*Signature\*\*: `(.*?)`",
        text,
        re.M,
    )
    return [
        (name or plain, module, signature) for name, module, plain, signature in found
    ]


class TestWhichCommandsThereAre:
    """The page lists exactly the commands FairDM and the demo add."""

    def test_fairdm_adds_the_nine_commands_of_the_table(self):
        own = {
            name
            for name, app in get_commands().items()
            if app.startswith("fairdm") and name != "createsuperuser"
        }
        rows = set(re.findall(r"^\| \[`(\w+)`\]\(#\1\)", PAGE, re.M))

        assert own == FAIRDM_COMMANDS == rows
        assert "FairDM adds nine commands" in PAGE

    def test_the_demo_adds_the_seven_commands_of_its_part(self):
        demo = {name for name, app in get_commands().items() if app == "demo"}

        assert demo == DEMO_COMMANDS == {name for name, _, _ in entries(DEMO_PART)}
        assert "The demo project in the FairDM repository adds seven more" in PAGE
        assert "All seven raise a `CommandError`" in DEMO_PART

    def test_each_fairdm_heading_points_at_the_module_of_the_command(self):
        found = entries(FAIRDM_PART)

        assert {name for name, _, _ in found} == FAIRDM_COMMANDS
        for name, module, _ in found:
            assert type(command(name)).__module__ == module


class TestTheSignatures:
    """Each signature lists the command's own options, and nothing else."""

    @pytest.mark.parametrize("name", sorted(FAIRDM_COMMANDS | DEMO_COMMANDS))
    def test_the_signature_names_every_option(self, name):
        signature = {n: s for n, _, s in entries(PAGE)}[name]
        named = set(re.findall(r"--[\w-]+", signature))
        positional = set(re.findall(r"\[([a-z]+)\]", signature))

        assert named | positional == set(options(name))

    def test_the_fake_data_table_gives_each_options_type_and_default(self):
        block = re.search(r"\| Option \|.*?\n\|[-|]+\n((?:\|.*\n)+)", PAGE).group(1)
        actions = options("generate_fake_data")
        for row in block.splitlines():
            option, kind, default, _ = (c.strip() for c in row.strip("|").split("|"))
            action = actions[option.strip("`")]
            if kind == "flag":
                assert (action.const, action.default, default) == (True, False, "off")
            else:
                assert (action.type, action.default) == (int, int(default))
        assert len(block.splitlines()) == len(actions)

    def test_the_backup_options_exclude_each_other(self):
        with pytest.raises(CommandError):
            call_command("backup", "--database-only", "--media-only")

    def test_the_vocabulary_upgrade_defaults_to_the_default_database(self):
        assert options("upgrade_vocabularies")["--database"].default == "default"


class TestTheRefusals:
    """Every command the page says refuses outside development does."""

    @pytest.mark.django_db
    @pytest.mark.parametrize(
        "name", sorted({"create_dev_accounts", "generate_fake_data"} | DEMO_COMMANDS)
    )
    @pytest.mark.parametrize("environment", ["production", "developmnet", ""])
    def test_the_command_refuses_and_creates_nothing(self, settings, name, environment):
        settings.DJANGO_ENV = environment
        before = Person.objects.count()

        with pytest.raises(CommandError):
            run(name)
        assert Person.objects.count() == before


class TestWhatTheCommandsPrint:
    """The output each entry's Returns bullet quotes."""

    def test_the_backup_reports_each_kind_it_wrote(self, monkeypatch):
        written = []
        monkeypatch.setattr(
            "fairdm.backups.management.commands.backup.run_backup", written.append
        )

        assert run("backup")[0].splitlines() == [
            "Database backed up.",
            "Media backed up.",
        ]
        assert run("backup", "--media-only")[0] == "Media backed up.\n"
        assert written == ["database", "media", "media"]

    @pytest.mark.django_db
    def test_the_permission_cleanup_lists_and_deletes_a_stale_row(self):
        content_type = ContentType.objects.get_for_model(Person)
        Permission.objects.create(
            codename="fly_person", name="Can fly", content_type=content_type
        )
        out = run("cleanup_permissions")[0]

        assert re.search(r"^Found \d+ stale permissions:$", out, re.M)
        assert "  contributors.fly_person" in out.splitlines()
        assert re.search(r"^Deleted \d+ stale permissions\.$", out, re.M)
        assert run("cleanup_permissions")[0].splitlines()[-1] == (
            "No stale permissions found."
        )

    @pytest.mark.django_db
    def test_the_accounts_command_creates_once_and_then_leaves_alone(self, settings):
        settings.DJANGO_ENV = "development"

        first = run("create_dev_accounts")[0].splitlines()
        again = run("create_dev_accounts")[0].splitlines()

        assert len(first) == 5
        assert "Created portal.administrator@example.com." in first
        assert "data.curator@example.com already exists; left unchanged." in again
        assert Person.objects.filter(email__endswith="@example.com").count() == 5

    @pytest.mark.django_db
    def test_the_accounts_command_refuses_an_address_with_another_name(self, settings):
        settings.DJANGO_ENV = "development"
        Person.objects.create_user(
            email="data.curator@example.com", first_name="Someone", last_name="Else"
        )

        with pytest.raises(CommandError, match="refusing to adopt it"):
            run("create_dev_accounts")
        assert not Person.objects.filter(email="regular.user@example.com").exists()

    @pytest.mark.django_db
    def test_the_licences_are_the_three_the_page_names(self):
        out = run("seed_licenses")[0]
        names = {"CC0 1.0", "CC BY 4.0", "CC BY-SA 4.0"}

        assert names <= set(License.objects.values_list("name", flat=True))
        assert "Created licence 'CC BY 4.0'." in out or "already exists" in out
        assert (
            "Licence 'CC BY 4.0' already exists; left unchanged."
            in (run("seed_licenses")[0])
        )
        quoted = re.search(r"if they do not exist: (.*?)\. ", PAGE).group(1)
        assert set(re.findall(r"`([^`]+)`", quoted)) == names

    def test_the_configuration_report_names_each_layer_and_a_settings_source(self):
        layers = run("show_config")[0].splitlines()
        line = run("show_config", "DEBUG")[0].strip()

        assert layers
        assert all(re.fullmatch(r".+: (found|absent)", layer) for layer in layers)
        assert re.fullmatch(r"DEBUG = (True|False) \(.+\)", line)
        assert run("show_config", "NOT_A_SETTING")[0].strip().endswith("(unattributed)")
        assert "********" in run("show_config", "SECRET_KEY")[0]

    @pytest.mark.django_db
    def test_a_new_database_needs_no_vocabulary_upgrade(self):
        out = run("upgrade_vocabularies")[0]

        assert out.startswith("Nothing to upgrade")

    def test_fairdm_has_five_vocabularies_to_wait_for(self):
        from fairdm.management.commands.upgrade_vocabularies import (
            FAIRDM_VOCABULARIES,
        )

        assert len(FAIRDM_VOCABULARIES) == 5


class TestTheDemoSeeds:
    """The demo entries name the accounts and classes the seeds use."""

    def test_the_overview_seed_signs_in_through_four_accounts(self):
        source = (ROOT / "demo" / "seed" / "projects.py").read_text(encoding="utf-8")

        assert "create_accounts(SEED_ACCOUNTS)" in source
        assert SEED_ACCOUNTS[0][0] == "regular.user2@example.com"
        assert (
            "`regular.user`, `regular.user2`, `staff.user` and `super.user`"
            in DEMO_PART
        )

    def test_the_classes_the_page_names_exist(self):
        from demo.seed.organization_management import OrganizationManagementSeed
        from demo.seed.review_requests import ReviewRequestsSeed

        assert OrganizationManagementSeed and ReviewRequestsSeed
