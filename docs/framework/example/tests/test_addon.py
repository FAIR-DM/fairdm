"""The loans addon installs the way the tutorial and the Addons guide say it does.

Each test builds settings the way a portal does, in a process of its own, because
``fairdm.setup()`` writes into the settings module that calls it.
"""

import os
import shutil
import subprocess
import sys
import uuid
from pathlib import Path
from urllib.parse import quote

import psycopg2
import pytest
from django.contrib.auth.models import Group
from django.db import connection
from loans.models import Loan
from psycopg2 import sql
from sediments.factories import SedimentSampleFactory

from fairdm.factories import DatasetFactory, PersonFactory, ProjectFactory
from fairdm.plugins import reverse
from fairdm.portal_roles import PortalRoles
from fairdm.utils.choices import Visibility

EXAMPLE = Path(__file__).resolve().parents[1]
PORTAL_SETTINGS = EXAMPLE / "portal"
SEDIMENTS = EXAMPLE.parent.parent / "portal-developers" / "example"


def run(*command, environment="development", path=(), cwd=None, extra_env=None):
    """Run a command with a portal's settings importable, and return the finished process."""
    paths = [*map(str, path), str(EXAMPLE), str(SEDIMENTS)]
    return subprocess.run(  # noqa: S603 - runs this interpreter on fixed arguments
        [sys.executable, *command],
        cwd=cwd,
        env={
            **os.environ,
            "DJANGO_ENV": environment,
            "DJANGO_SETTINGS_MODULE": "settings",
            # The reference schema package is installed beside the loans addon.
            "FAIRDM_DISCOVER_SCHEMAS": "false",
            "PYTHONPATH": os.pathsep.join(paths),
            **(extra_env or {}),
        },
        capture_output=True,
        text=True,
        timeout=180,
    )


def manage(*arguments, portal=PORTAL_SETTINGS, **options):
    """Run ``manage.py``'s commands against the portal in ``portal/settings.py``."""
    return run(
        "-m",
        "django",
        *arguments,
        path=[portal],
        **options,
    )


@pytest.mark.slow
def test_a_portal_that_names_the_addon_has_a_layer_for_it():
    result = manage("show_config")

    assert result.returncode == 0, result.stderr[-2000:]
    assert result.stdout.splitlines() == [
        "baseline: found",
        "fairdm override: found",
        "addons: found",
        "portal override: absent",
    ]


@pytest.mark.slow
def test_the_addon_adds_its_app_after_the_apps_fairdm_installs():
    result = manage("show_config", "INSTALLED_APPS")

    assert result.returncode == 0, result.stderr[-2000:]
    line = result.stdout.strip()
    assert line.startswith("INSTALLED_APPS = ['")
    assert "'sediments'" in line
    # The portal's apps and FairDM's come before the addon's.
    assert line.index("'sediments'") < line.index("'fairdm'") < line.index("'loans'")
    assert line.endswith("'loans'] (addons)")


@pytest.mark.slow
def test_the_addons_urls_module_is_included_at_the_site_root():
    result = run(
        "-c",
        "import django; django.setup();"
        "from django.urls import resolve, reverse;"
        "print(reverse('my-loans'));"
        "print(resolve('/loans/').func.view_class.__name__)",
        path=[PORTAL_SETTINGS],
    )

    assert result.returncode == 0, result.stderr[-2000:]
    assert result.stdout.splitlines() == ["/loans/", "MyLoans"]


@pytest.mark.slow
def test_a_migration_made_from_the_model_matches_the_one_in_the_example(tmp_path):
    shutil.copytree(
        EXAMPLE / "loans",
        tmp_path / "loans",
        ignore=shutil.ignore_patterns("migrations", "__pycache__"),
    )

    result = run(
        "-m",
        "django",
        "makemigrations",
        "loans",
        path=[tmp_path, PORTAL_SETTINGS],
        environment="development",
        cwd=tmp_path,
    )

    assert result.returncode == 0, result.stderr[-2000:]
    assert "Migrations for 'loans':" in result.stdout
    assert "loans/migrations/0001_initial.py" in result.stdout
    assert "+ Create model Loan" in result.stdout
    made = (tmp_path / "loans" / "migrations" / "0001_initial.py").read_text()
    shipped = (EXAMPLE / "loans" / "migrations" / "0001_initial.py").read_text()
    # The first line is Django's version and the time it was made.
    assert made.splitlines()[1:] == shipped.splitlines()[1:]


@pytest.mark.slow
def test_migrate_applies_the_migration_and_showmigrations_marks_it(tmp_path):
    """Run the tutorial's commands against a database made for this test, then drop it."""
    # The example's sediments app has no migrations, so the database is built without it.
    portal = portal_with(tmp_path, ["loans"])
    database = connection.settings_dict
    # Unique for each run, so two runs against one server never share it.
    name = f"loans_tutorial_{uuid.uuid4().hex[:12]}"
    url = (
        f"postgresql://{quote(database['USER'], safe='')}:{quote(database['PASSWORD'], safe='')}"
        f"@{database['HOST']}:{database['PORT'] or 5432}/{name}"
    )
    maintenance = psycopg2.connect(
        host=database["HOST"],
        port=database["PORT"] or 5432,
        user=database["USER"],
        password=database["PASSWORD"],
        dbname="postgres",
    )
    maintenance.autocommit = True
    maintenance.cursor().execute(
        sql.SQL("DROP DATABASE IF EXISTS {}").format(sql.Identifier(name))
    )
    maintenance.cursor().execute(
        sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name))
    )
    try:
        migrated = manage("migrate", extra_env={"DATABASE_URL": url}, portal=portal)
        shown = manage(
            "showmigrations", "loans", extra_env={"DATABASE_URL": url}, portal=portal
        )
    finally:
        maintenance.cursor().execute(
            sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(
                sql.Identifier(name)
            )
        )
        maintenance.close()

    assert migrated.returncode == 0, migrated.stderr[-2000:]
    assert "  Applying loans.0001_initial... OK" in migrated.stdout.splitlines()
    assert migrated.stdout.rstrip().splitlines()[-1].startswith("  Applying ")
    assert shown.stdout.splitlines() == ["loans", " [X] 0001_initial"]


def lines(path, *ranges):
    """The 1-based, inclusive line ranges of a file, as the tutorial's ``:lines:`` option takes them."""
    text = path.read_text().splitlines(keepends=True)
    return "".join(
        line for first, last in ranges for line in text[first - 1 : last or len(text)]
    )


# The lines of loans/plugins.py that parts 3 and 5 of the tutorial show: the tab without the
# filters a later guide adds, then with the decision page.
PART_3_PLUGINS = [(2, 3), (5, 11), (13, 13), (15, 24), (27, 27), (29, None)]
PART_5_PLUGINS = [(2, 3), (5, 11), (13, 24), (27, None)]


def tutorial_addon(directory, stage):
    """Write the loans package as the reader has it at the end of a tutorial part."""
    source = EXAMPLE / "loans"
    package = directory / "loans"
    (package / "templates" / "loans").mkdir(parents=True)
    for name in ("__init__.py", "fdm_setup.py", "models.py", "access.py"):
        shutil.copy(source / name, package / name)
    shutil.copytree(
        source / "migrations",
        package / "migrations",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    apps = (source / "apps.py").read_text()
    (package / "apps.py").write_text(
        apps[: apps.index("    def ready")].rstrip() + "\n"
    )
    item = source / "templates" / "loans" / "loan_list_item.html"
    target = package / "templates" / "loans" / "loan_list_item.html"
    if stage == "5":
        (package / "plugins.py").write_text(
            lines(source / "plugins.py", *PART_5_PLUGINS)
        )
        shutil.copy(source / "pages.py", package / "pages.py")
        shutil.copy(item, target)
        return directory
    plugins = lines(source / "plugins.py", *PART_3_PLUGINS)
    if stage == "4":
        # Part 4 adds an import below the model's and a line under the check.
        plugins = plugins.replace(
            "from .models import Loan\n",
            "from .models import Loan\nfrom .pages import LoanRequest\n",
        ).replace(
            "    check = staticmethod(on_the_team)\n",
            "    check = staticmethod(on_the_team)\n    extra_views = [LoanRequest]\n",
        )
        (package / "pages.py").write_text(lines(source / "pages.py", (1, 25)))
    (package / "plugins.py").write_text(plugins)
    target.write_text(lines(item, (1, 7), (14, None)))
    return directory


@pytest.mark.slow
@pytest.mark.parametrize(
    ("stage", "pages"),
    [
        ("3", []),
        ("4", ["loans-loan-request"]),
        ("5", ["loans-loan-request", "loans-loan-decision"]),
    ],
)
def test_the_addon_starts_the_portal_at_the_end_of_each_tutorial_part(
    tmp_path, stage, pages
):
    """Parts 3 to 5 show the example's files with lines left out, and the portal must start."""
    tutorial_addon(tmp_path / "addon", stage)
    portal = portal_with(tmp_path, ["loans"])

    result = run(
        "-c",
        "import django; django.setup();"
        "from django.urls import NoReverseMatch, reverse;"
        "from django.template.loader import get_template;"
        "get_template('loans/loan_list_item.html');"
        "import uuid; sample = uuid.uuid4();"
        "print(reverse('sample:loans', kwargs={'uuid': sample}));"
        "\nfor name in ('loans-loan-request', 'loans-loan-decision'):\n"
        " try:\n  reverse('sample:' + name, kwargs={'uuid': sample, **({'pk': 1} if 'decision' in name else {})})\n"
        " except NoReverseMatch:\n  pass\n"
        " else:\n  print(name)\n",
        path=[portal, tmp_path / "addon"],
    )

    assert result.returncode == 0, result.stderr[-2000:]
    printed = result.stdout.splitlines()
    assert printed[0].endswith("/loans/")
    assert printed[1:] == pages


def addon_package(directory, *, setup_module=None, defines=True):
    """Write a package named ``loans`` whose setup module is the given source."""
    package = directory / "loans"
    package.mkdir(parents=True)
    init = '__fdm_setup_module__ = "loans.fdm_setup"\n' if defines else ""
    (package / "__init__.py").write_text(init)
    if setup_module is not None:
        (package / "fdm_setup.py").write_text(setup_module)
    return directory


def portal_with(directory, addons):
    portal = directory / "portal"
    portal.mkdir()
    (portal / "settings.py").write_text(
        f"import fairdm\n\nfairdm.setup(addons={addons!r})\n"
    )
    return portal


STARTED = "import settings; print('started')"


@pytest.mark.slow
@pytest.mark.parametrize(
    ("environment", "starts"), [("production", False), ("development", True)]
)
def test_a_setup_module_that_cannot_be_found(tmp_path, environment, starts):
    addon = addon_package(tmp_path / "addon")
    portal = portal_with(tmp_path, ["loans"])

    result = run("-c", STARTED, environment=environment, path=[portal, addon])

    message = (
        "Addon 'loans' setup module 'loans.fdm_setup' could not be found: "
        "No module named 'loans.fdm_setup'"
    )
    if starts:
        assert result.returncode == 0, result.stderr[-2000:]
        assert f"{message} (skipping in development)" in result.stderr
    else:
        assert result.returncode != 0
        assert (
            f"django.core.exceptions.ImproperlyConfigured: {message}" in result.stderr
        )


@pytest.mark.slow
@pytest.mark.parametrize(
    ("environment", "starts"), [("production", False), ("development", True)]
)
def test_a_setup_module_that_raises_leaves_none_of_its_settings(
    tmp_path, environment, starts
):
    addon = addon_package(
        tmp_path / "addon",
        setup_module=(
            'INSTALLED_APPS = [*INSTALLED_APPS, "loans"]\n'
            'MIDDLEWARE = [*MIDDLWARE, "loans.middleware.Audit"]\n'
        ),
    )
    portal = portal_with(tmp_path, ["loans"])

    result = run(
        "-c",
        "import settings; print('loans' in settings.INSTALLED_APPS)",
        environment=environment,
        path=[portal, addon],
    )

    message = (
        "Addon 'loans' setup module raised while applying its settings: "
        "name 'MIDDLWARE' is not defined"
    )
    if starts:
        assert result.returncode == 0, result.stderr[-2000:]
        assert message in result.stderr
        # The app the module assigned before it raised never reached the settings.
        assert result.stdout.strip() == "False"
    else:
        assert result.returncode != 0
        assert (
            f"django.core.exceptions.ImproperlyConfigured: {message}" in result.stderr
        )


def assert_refused_or_skipped(result, message, starts):
    """Production refuses to start with ``message``; development warns and starts."""
    if starts:
        assert result.returncode == 0, result.stderr[-2000:]
        assert f"{message} (skipping in development)" in result.stderr
    else:
        assert result.returncode != 0
        assert (
            f"django.core.exceptions.ImproperlyConfigured: {message}" in result.stderr
        )


@pytest.mark.slow
@pytest.mark.parametrize(
    ("environment", "starts"), [("production", False), ("development", True)]
)
def test_a_name_that_is_not_a_package(tmp_path, environment, starts):
    portal = portal_with(tmp_path, ["loan"])

    result = run("-c", STARTED, environment=environment, path=[portal])

    assert_refused_or_skipped(
        result,
        "Addon 'loan': could not be imported: No module named 'loan'",
        starts,
    )


@pytest.mark.slow
@pytest.mark.parametrize(
    ("environment", "starts"), [("production", False), ("development", True)]
)
def test_a_package_without_a_setup_module(tmp_path, environment, starts):
    addon = addon_package(tmp_path / "addon", defines=False)
    portal = portal_with(tmp_path, ["loans"])

    result = run("-c", STARTED, environment=environment, path=[portal, addon])

    assert_refused_or_skipped(
        result,
        "Addon 'loans': does not define '__fdm_setup_module__', "
        "so no settings can be loaded from it.",
        starts,
    )


@pytest.fixture
def sample():
    """A sediment sample in a published dataset, which everyone may see."""
    project = ProjectFactory(visibility=Visibility.PUBLIC)
    dataset = DatasetFactory(
        project=project, visibility=Visibility.PUBLIC, published=True
    )
    return SedimentSampleFactory(dataset=dataset, core_number="C-14")


@pytest.fixture
def curator():
    """A person holding the Data Curator role, as the development account does."""
    PortalRoles.reconcile()
    person = PersonFactory(name="Data Curator")
    person.groups.add(Group.objects.get(name=PortalRoles.DATA_CURATOR.name))
    return person


@pytest.mark.django_db
def test_a_data_curator_asks_sees_and_decides_on_a_loan(client, sample, curator):
    client.force_login(curator)

    listing = client.get("/collections/samples/sedimentsample/")
    overview = client.get(sample.get_absolute_url())
    empty_tab = client.get(reverse(sample, "loans"))
    request_page = client.get(reverse(sample, "loans-loan-request"))
    asked = client.post(
        reverse(sample, "loans-loan-request"), {"purpose": "Pollen counts"}
    )
    tab = client.get(reverse(sample, "loans"))
    loan = Loan.objects.get()
    decide_page = client.get(reverse(sample, "loans-loan-decision", pk=loan.pk))
    decided = client.post(
        reverse(sample, "loans-loan-decision", pk=loan.pk), {"status": "approved"}
    )
    after = client.get(reverse(sample, "loans"))

    assert listing.status_code == 200
    assert reverse(sample, "loans") in overview.text
    assert "Nobody has asked to borrow this sample" in empty_tab.text
    assert request_page.status_code == 200
    assert "Request a loan" in request_page.text
    assert "Purpose" in request_page.text
    assert asked.status_code == 302
    assert asked["Location"] == sample.get_absolute_url()
    assert "Pollen counts" in tab.text
    assert ">Requested</span>" in tab.text
    assert "Decide" in tab.text
    assert decide_page.status_code == 200
    assert "Decide on a loan" in decide_page.text
    assert "Status" in decide_page.text
    assert "Approved" in decide_page.text
    assert decided.status_code == 302
    assert decided["Location"] == reverse(sample, "loans")
    assert ">Approved</span>" in after.text


@pytest.mark.django_db
@pytest.mark.urls("loans_urlconf")
def test_the_loan_list_item_names_the_borrower_and_the_purpose(client, sample):
    borrower = PersonFactory(name="Ada Byron")
    Loan.objects.create(sample=sample, borrower=borrower, purpose="Pollen counts")
    client.force_login(borrower)

    page = client.get("/loans/")

    assert page.status_code == 200
    assert "Ada Byron" in page.text
    assert "Pollen counts" in page.text


@pytest.mark.django_db
@pytest.mark.urls("loans_urlconf")
def test_my_loans_lists_only_the_signed_in_persons_loans(client, sample):
    mine = PersonFactory()
    Loan.objects.create(sample=sample, borrower=mine, purpose="Pollen counts")
    Loan.objects.create(sample=sample, borrower=PersonFactory(), purpose="Isotopes")
    client.force_login(mine)

    page = client.get("/loans/")

    assert "Pollen counts" in page.text
    assert "Isotopes" not in page.text


@pytest.mark.django_db
@pytest.mark.urls("loans_urlconf")
def test_my_loans_says_so_when_there_are_none_and_asks_a_visitor_to_sign_in(client):
    visitor = client.get("/loans/")
    client.force_login(PersonFactory())
    page = client.get("/loans/")

    assert visitor.status_code == 302
    assert visitor["Location"].startswith("/account-center/login/")
    assert "You have not asked to borrow a sample" in page.text


def write_package(directory, name, setup_module=None, package_setup=False):
    """Write an addon package whose setup module holds the given source."""
    package = directory / name
    package.mkdir(parents=True)
    (package / "__init__.py").write_text(f'__fdm_setup_module__ = "{name}.fdm_setup"\n')
    if package_setup:
        (package / "fdm_setup").mkdir()
        (package / "fdm_setup" / "__init__.py").write_text(setup_module)
    else:
        (package / "fdm_setup.py").write_text(setup_module)
    return directory


@pytest.mark.slow
def test_a_setup_module_sees_the_environment_name_the_base_dir_and_env(tmp_path):
    addon = write_package(
        tmp_path / "addon",
        "loans",
        "SEEN = [DJANGO_ENV, BASE_DIR.name, type(env).__name__]\n",
    )
    portal = portal_with(tmp_path, ["loans"])

    result = run(
        "-c",
        "import settings; print(settings.SEEN)",
        path=[portal, addon],
    )

    assert result.returncode == 0, result.stderr[-2000:]
    assert result.stdout.strip() == str(["development", tmp_path.name, "Env"])


@pytest.mark.slow
def test_a_setup_module_that_assigns_a_list_replaces_it(tmp_path):
    addon = write_package(tmp_path / "addon", "loans", 'INSTALLED_APPS = ["loans"]\n')
    portal = portal_with(tmp_path, ["loans"])

    result = run(
        "-c", "import settings; print(settings.INSTALLED_APPS)", path=[portal, addon]
    )

    assert result.returncode == 0, result.stderr[-2000:]
    assert result.stdout.strip() == "['loans']"


@pytest.mark.slow
def test_addons_apply_in_the_order_listed_and_the_second_sees_the_first(tmp_path):
    addons = tmp_path / "addon"
    write_package(addons, "first", "ORDER = ['first']\n")
    write_package(addons, "second", "ORDER = [*ORDER, 'second']\n")
    portal = portal_with(tmp_path, ["first", "second"])

    result = run("-c", "import settings; print(settings.ORDER)", path=[portal, addons])

    assert result.returncode == 0, result.stderr[-2000:]
    assert result.stdout.strip() == "['first', 'second']"


@pytest.mark.slow
@pytest.mark.parametrize(
    ("environment", "starts"), [("production", False), ("development", True)]
)
def test_a_setup_module_that_is_a_package(tmp_path, environment, starts):
    addon = write_package(
        tmp_path / "addon",
        "loans",
        'INSTALLED_APPS = [*INSTALLED_APPS, "loans"]\n',
        package_setup=True,
    )
    portal = portal_with(tmp_path, ["loans"])

    result = run(
        "-c",
        "import settings; print('loans' in settings.INSTALLED_APPS)",
        environment=environment,
        path=[portal, addon],
    )

    assert_refused_or_skipped(
        result,
        "Addon 'loans': could not locate setup module 'loans.fdm_setup': "
        "'loans.fdm_setup' is a package, not a module",
        starts,
    )
    if starts:
        assert result.stdout.strip() == "False"


def shown_lines(part, file):
    """The ``:lines:`` option of a tutorial part's include of ``file``, as ranges."""
    text = (EXAMPLE.parent / "tutorial" / part).read_text()
    block = text[text.index(f"literalinclude}} ../example/loans/{file}") :]
    option = block[block.index(":lines:") + len(":lines:") : block.index("```")].split(
        "\n"
    )[0]
    ranges = []
    for part_range in option.split(","):
        first, dash, last = part_range.strip().partition("-")
        end = int(last) if last else (None if dash else int(first))
        ranges.append((int(first), end))
    return ranges


def test_the_tutorial_shows_the_lines_the_stage_test_builds():
    assert shown_lines("3-add-a-loans-tab.md", "plugins.py") == PART_3_PLUGINS
    assert shown_lines("5-let-the-team-decide.md", "plugins.py") == PART_5_PLUGINS
