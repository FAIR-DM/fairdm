"""The loans addon installs the way the tutorial and the Addons guide say it does.

Each test builds settings the way a portal does, in a process of its own, because
``fairdm.setup()`` writes into the settings module that calls it.
"""

import os
import shutil
import subprocess
import sys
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
    name = "fwdocs_loans_tutorial"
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


@pytest.mark.slow
@pytest.mark.parametrize(
    ("stage", "plugins", "pages", "request_page"),
    [
        ("3", [(1, 10), (12, 22), (24, None)], None, False),
        ("4", None, [(1, 25)], True),
    ],
)
def test_the_tutorial_stages_start_the_portal_before_the_last_part_is_written(
    tmp_path, stage, plugins, pages, request_page
):
    """Parts 3 and 4 show the example's files with lines left out, and the portal must still start."""
    package = tmp_path / "addon" / "loans"
    shutil.copytree(
        EXAMPLE / "loans", package, ignore=shutil.ignore_patterns("__pycache__")
    )
    if plugins:
        (package / "plugins.py").write_text(
            lines(EXAMPLE / "loans" / "plugins.py", *plugins)
        )
        (package / "pages.py").unlink()
    else:
        original = (EXAMPLE / "loans" / "plugins.py").read_text()
        (package / "plugins.py").write_text(
            original.replace(
                "from .pages import LoanDecision, LoanRequest",
                "from .pages import LoanRequest",
            ).replace("[LoanRequest, LoanDecision]", "[LoanRequest]")
        )
        (package / "pages.py").write_text(lines(EXAMPLE / "loans" / "pages.py", *pages))
    (package / "templates" / "loans" / "loan_list_item.html").write_text(
        lines(
            EXAMPLE / "loans" / "templates" / "loans" / "loan_list_item.html",
            (1, 7),
            (14, None),
        )
    )
    portal = portal_with(tmp_path, ["loans"])

    result = run(
        "-c",
        "import django; django.setup();"
        "from django.urls import NoReverseMatch, reverse;"
        "from django.template.loader import get_template;"
        "get_template('loans/loan_list_item.html');"
        "import uuid; sample = uuid.uuid4();"
        "print(reverse('sample:loans', kwargs={'uuid': sample}));"
        "\ntry:\n reverse('sample:loans-loan-request', kwargs={'uuid': sample})\n"
        "except NoReverseMatch:\n print('no request page')\n"
        "else:\n print('request page')\n",
        path=[portal, tmp_path / "addon"],
    )

    assert result.returncode == 0, result.stderr[-2000:]
    printed = result.stdout.splitlines()
    assert printed[0].endswith("/loans/")
    assert printed[1:] == (["request page"] if request_page else ["no request page"])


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


@pytest.mark.slow
@pytest.mark.parametrize("environment", ["production", "development"])
def test_a_name_that_is_not_a_package_is_logged_and_skipped(tmp_path, environment):
    portal = portal_with(tmp_path, ["loan"])

    result = run("-c", STARTED, environment=environment, path=[portal])

    assert result.returncode == 0, result.stderr[-2000:]
    assert "Could not import addon 'loan': No module named 'loan'" in result.stderr


@pytest.mark.slow
@pytest.mark.parametrize("environment", ["production", "development"])
def test_a_package_without_a_setup_module_is_logged_and_skipped(tmp_path, environment):
    addon = addon_package(tmp_path / "addon", defines=False)
    portal = portal_with(tmp_path, ["loans"])

    result = run("-c", STARTED, environment=environment, path=[portal, addon])

    assert result.returncode == 0, result.stderr[-2000:]
    assert (
        "Addon 'loans' does not define '__fdm_setup_module__'. "
        "No settings will be loaded from this addon."
    ) in result.stderr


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
@pytest.mark.parametrize("environment", ["production", "development"])
def test_a_setup_module_that_is_a_package_is_logged_and_skipped(tmp_path, environment):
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

    assert result.returncode == 0, result.stderr[-2000:]
    assert result.stdout.strip() == "False"
    assert (
        "Could not locate setup module 'loans.fdm_setup' for addon 'loans': "
        "'loans.fdm_setup' is a package, not a module"
    ) in result.stderr
