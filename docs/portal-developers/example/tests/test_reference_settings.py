"""Checks the settings reference, ``docs/portal-developers/reference/settings.md``.

The page's defaults, types and accepted values are compared with the settings
``fairdm.setup()`` builds, in production and in development, with and without the
environment variables set. Every file the page includes is loaded.
"""

import ast
import functools
import importlib
import inspect
import logging
import os
import pickle
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest
from django.test import override_settings

from fairdm.conf import checks
from fairdm.conf.environment import env as fairdm_env
from fairdm.utils.markdown import markdownify

ROOT = Path(__file__).resolve().parents[4]
EXAMPLE = ROOT / "docs" / "portal-developers" / "example"
PAGE = ROOT / "docs" / "portal-developers" / "reference" / "settings.md"
FAIRDM = ROOT / "fairdm"

ENVIRONMENT_SECTION = "Environment variables"
#: Keys of REST_FRAMEWORK that have an entry of their own.
REST_FRAMEWORK_KEYS = {"DEFAULT_THROTTLE_RATES", "NUM_PROXIES", "PAGE_SIZE"}
FACTS = ["Type", "Default", "What it does", "Accepts"]


def page():
    return PAGE.read_text(encoding="utf-8")


def strip_code(text):
    """The page without its fenced blocks, so a line in a block is never a heading."""
    kept, fence = [], None
    for line in text.splitlines():
        marker = re.match(r"^(`{3,}|:{3,})", line.strip())
        if fence is None and marker:
            fence = marker.group(1)
            continue
        if fence is not None and line.strip() == fence:
            fence = None
            continue
        if fence is None:
            kept.append(line)
    return kept


@functools.cache
def entries():
    """Each entry of the page: its name, its group and its bold-labelled facts."""
    found, section, current = {}, None, None
    for line in strip_code(page()):
        if line.startswith("## "):
            section, current = line[3:], None
        elif line.startswith("### "):
            heading = re.fullmatch(r"### `([A-Z0-9_]+)`", line)
            current = None
            if heading:
                current = {"section": section, "facts": {}, "labels": []}
                found[heading.group(1)] = current
        elif current is not None:
            fact = re.match(r"- \*\*([^*]+)\*\*: (.*)", line)
            if fact:
                current["labels"].append(fact.group(1))
                current["facts"][fact.group(1)] = fact.group(2)
    return found


def setting_entries():
    return {
        name: entry
        for name, entry in entries().items()
        if entry["section"] != ENVIRONMENT_SECTION
    }


def variable_entries():
    return {
        name: entry
        for name, entry in entries().items()
        if entry["section"] == ENVIRONMENT_SECTION
    }


def fact(name, label):
    return entries()[name]["facts"][label]


def documented_absent(name):
    """Whether the page says FairDM leaves the setting undefined."""
    default = fact(name, "Default")
    return default.startswith("Not set") or "absent unless a portal sets it" in default


def literal(text):
    """The Python value a quoted default stands for, or ``None`` when it is prose."""
    if "..." in text:
        # An abridged value, which the entry spells out in words.
        return (False, None)
    try:
        return (True, ast.literal_eval(text))
    except (ValueError, SyntaxError):
        return (False, None)


def quoted_defaults(default):
    """The production and development values a Default fact quotes, if any."""
    production = re.search(r"Production: `([^`]+)`", default)
    development = re.search(r"Development: `([^`]+)`", default)
    if production or development:
        return (
            literal(production.group(1)) if production else (False, None),
            literal(development.group(1)) if development else (False, None),
        )
    first = re.match(r"`([^`]+)`", default)
    if not first:
        return (False, None), (False, None)
    value = literal(first.group(1))
    return value, value


SETTINGS_SCRIPT = """
import os
import pickle
import runpy
import sys

from django.conf import settings

# Importing FairDM reads a Django setting, so Django's defaults stand in for one.
settings.configure()
path, output = sys.argv[1], sys.argv[2]
scope = runpy.run_path(path)
values = {}
for name, value in scope.items():
    if name.isupper():
        try:
            values[name] = pickle.loads(pickle.dumps(value))
        except Exception:
            values[name] = repr(value)
with open(output, "wb") as stream:
    pickle.dump(values, stream)
"""

BLANK_SETTINGS = "import fairdm\n\nfairdm.setup()\n"


def load_settings(path, environment, variables=()):
    """Run a settings module in a process of its own and return its settings.

    ``fairdm.setup()`` writes into the module that calls it and reads the process's
    environment, so each run gets a fresh process with only the given variables.
    """
    with tempfile.TemporaryDirectory() as directory:
        output = Path(directory) / "settings.pickle"
        result = subprocess.run(  # noqa: S603 - runs this module's own constant script
            [sys.executable, "-c", SETTINGS_SCRIPT, str(path), str(output)],
            cwd=ROOT,
            env={
                "PATH": os.environ.get("PATH", ""),
                "HOME": os.environ.get("HOME", "/tmp"),
                "DJANGO_ENV": environment,
                # The example schema package is installed for the framework guides.
                "FAIRDM_DISCOVER_SCHEMAS": "false",
                **dict(variables),
            },
            capture_output=True,
            text=True,
            timeout=180,
        )
        if result.returncode:
            return {"error": result.stderr}
        with output.open("rb") as stream:
            return pickle.load(stream)  # noqa: S301 - written by this module's script


@functools.cache
def baseline(environment, variables=(), assets=False):
    """The settings a portal with no settings of its own gets."""
    with tempfile.TemporaryDirectory() as directory:
        base = Path(directory)
        (base / "config").mkdir()
        if assets:
            (base / "assets").mkdir()
        module = base / "config" / "settings.py"
        module.write_text(BLANK_SETTINGS, encoding="utf-8")
        values = load_settings(module, environment, variables)
        values["__base__"] = base.resolve()
        return values


def production():
    return baseline("production")


def development():
    return baseline("development")


#: Every environment variable set, for the defaults the page derives from them.
VARIABLES = (
    ("DJANGO_SITE_DOMAIN", "cores.example.org"),
    ("DJANGO_ALLOWED_HOSTS", "www.cores.example.org,.example.org"),
    ("DJANGO_SITE_NAME", "Sediment Cores"),
    ("DJANGO_SITE_ID", "2"),
    ("DJANGO_SUPERUSER_EMAIL", "admin@example.org"),
    ("DJANGO_DEFAULT_FROM_EMAIL", "cores@example.org"),
    ("DJANGO_SERVER_EMAIL", "errors@example.org"),
    ("DJANGO_ADMIN_URL", "staff/"),
    ("DJANGO_ROOT_URLCONF", "portal.urls"),
    ("DJANGO_TIME_ZONE", "Europe/London"),
    ("DJANGO_DEBUG", "False"),
    ("DJANGO_SECRET_KEY", "k" * 50),
    ("DJANGO_SENTRY_LOG_LEVEL", "30"),
    ("DJANGO_SECURE_HSTS_SECONDS", "31536000"),
    ("DJANGO_SECURE_SSL_REDIRECT", "False"),
    ("REDIS_URL", "redis://redis:6379/0"),
    ("DATABASE_URL", "postgresql://portal:secret@db:5432/sediments"),
    ("CONN_MAX_AGE", "30"),
    ("BACKUP_KEEP", "8"),
    ("BACKUP_SERVER_NAME", "cores"),
    ("BACKUP_S3_BUCKET_NAME", "core-backups"),
    ("BACKUP_DIR", "/srv/backups"),
    ("S3_BUCKET_NAME", "sediment-portal"),
    ("S3_ACCESS_KEY_ID", "access"),
    ("S3_SECRET_ACCESS_KEY", "secret"),
    ("S3_ENDPOINT_URL", "https://s3.example.org"),
    ("S3_REGION_NAME", "eu-central-1"),
    ("NUM_PROXIES", "1"),
    ("ORCID_BASE_DOMAIN", "sandbox.orcid.org"),
    ("GDAL_LIBRARY_PATH", "/usr/lib/libgdal.so"),
)


def production_with_variables():
    return baseline("production", VARIABLES, assets=True)


def development_with_variables():
    return baseline("development", VARIABLES)


def value_of(settings, name):
    if name in REST_FRAMEWORK_KEYS:
        return settings["REST_FRAMEWORK"][name]
    return settings[name]


def defined(settings, name):
    if name in REST_FRAMEWORK_KEYS:
        return name in settings["REST_FRAMEWORK"]
    return name in settings


def fallback(module, name):
    """The default a module's ``getattr(settings, name, default)`` falls back to."""
    source = inspect.getsource(importlib.import_module(module))
    found = re.search(
        rf'getattr\(\s*settings,\s*"{name}",\s*(.+?)\s*\)(?=[,\n])', source
    )
    assert found, f"{module} reads no {name}"
    return found.group(1)


pytestmark = pytest.mark.slow


class TestTheBaselinesLoad:
    @pytest.mark.parametrize(
        "load",
        [
            production,
            development,
            production_with_variables,
            development_with_variables,
        ],
    )
    def test_each_baseline_loads(self, load):
        assert "error" not in load(), load().get("error")


class TestEntryLayout:
    def test_every_entry_gives_its_facts_in_order(self):
        for name, entry in entries().items():
            assert entry["labels"] == FACTS, name

    def test_every_entry_heading_names_the_setting_in_code(self):
        headings = [line for line in strip_code(page()) if line.startswith("### ")]
        others = [
            line for line in headings if not re.fullmatch(r"### `[A-Z0-9_]+`", line)
        ]
        assert others == ["### Variables nothing reads"]
        assert len(entries()) == len(headings) - 1

    def test_no_heading_runs_straight_into_a_subheading(self):
        last = None
        for line in strip_code(page()):
            if not line.strip():
                continue
            level = len(line) - len(line.lstrip("#")) if line.startswith("##") else 0
            if level:
                assert last is None or level <= last, line
                last = level
            else:
                last = None

    def test_no_python_is_pasted(self):
        assert "```python" not in page()

    def test_the_groups_listed_at_the_top_are_the_groups(self):
        text = page()
        listed = re.findall(r"^- \[([^]]+)\]\(#[a-z-]+\)$", text, re.M)
        assert listed == re.findall(r"^## (.+)$", text, re.M)


class TestSettingsExist:
    def test_a_setting_the_page_calls_not_set_is_absent(self):
        absent = [name for name in setting_entries() if documented_absent(name)]
        assert absent
        for name in absent:
            assert not defined(production(), name), name
            assert not defined(development(), name), name

    def test_every_other_setting_is_defined(self):
        for name in setting_entries():
            if (
                documented_absent(name)
                or name in READ_BY_SETUP
                or name
                in {
                    "NUM_PROXIES",
                    "STATICFILES_DIRS",
                }
            ):
                continue
            assert defined(production(), name), name

    def test_num_proxies_is_set_only_from_its_variable(self):
        assert not defined(production(), "NUM_PROXIES")
        assert value_of(production_with_variables(), "NUM_PROXIES") == 1

    def test_staticfiles_dirs_exists_only_with_an_assets_directory(self):
        assert "STATICFILES_DIRS" not in production()
        settings = production_with_variables()
        assert settings["STATICFILES_DIRS"] == [str(settings["__base__"] / "assets")]


#: Settings whose quoted default holds placeholders for values the variables give.
DERIVED = {"DEFAULT_FROM_EMAIL", "SERVER_EMAIL", "EMAIL_SUBJECT_PREFIX"}

#: Variables `fairdm.setup()` reads from the environment and keeps out of the settings.
READ_BY_SETUP = {"FAIRDM_DISCOVER_SCHEMAS"}


def literal_defaults():
    for name in setting_entries():
        # The fallbacks of settings FairDM leaves undefined are checked on their own.
        if name in DERIVED or name in READ_BY_SETUP or documented_absent(name):
            continue
        (has_production, in_production), (has_development, in_development) = (
            quoted_defaults(fact(name, "Default"))
        )
        if has_production:
            yield pytest.param(name, "production", in_production, id=f"{name}-prod")
        # The environment's own name is the one setting that differs by naming it.
        if has_development and name != "DJANGO_ENV":
            yield pytest.param(name, "development", in_development, id=f"{name}-dev")


class TestQuotedDefaults:
    @pytest.mark.parametrize(("name", "environment", "expected"), literal_defaults())
    def test_a_quoted_default_is_the_value(self, name, environment, expected):
        settings = production() if environment == "production" else development()
        if not defined(settings, name):
            pytest.fail(f"{name} is not defined in {environment}")
        assert value_of(settings, name) == expected

    def test_schema_discovery_is_read_from_the_environment_and_on_by_default(self):
        from fairdm.conf.environment import env

        assert env.scheme["FAIRDM_DISCOVER_SCHEMAS"] == (bool, True)
        assert fact("FAIRDM_DISCOVER_SCHEMAS", "Default") == "`True`"

    def test_enough_defaults_are_quoted_to_be_checked(self):
        assert len(list(literal_defaults())) > 150

    def test_the_derived_defaults_follow_the_site_name_and_domain(self):
        settings = production()
        assert settings["DEFAULT_FROM_EMAIL"] == "FairDM Demo <noreply@>"
        assert settings["SERVER_EMAIL"] == "FairDM Demo Server <server@>"
        assert settings["EMAIL_SUBJECT_PREFIX"] == "[FairDM Demo]"
        assert fact("DEFAULT_FROM_EMAIL", "Default").startswith(
            '`"<SITE_NAME> <noreply@<SITE_DOMAIN>>"`'
        )
        assert fact("SERVER_EMAIL", "Default").startswith(
            '`"<SITE_NAME> Server <server@<SITE_DOMAIN>>"`'
        )

    def test_the_subject_prefix_falls_back_to_the_domain(self):
        settings = baseline(
            "production",
            (("DJANGO_SITE_NAME", ""), ("DJANGO_SITE_DOMAIN", "cores.example.org")),
        )
        assert settings["EMAIL_SUBJECT_PREFIX"] == "[cores.example.org]"

    def test_the_paths_follow_base_dir(self):
        settings = production()
        base = settings["__base__"]
        assert settings["BASE_DIR"] == base
        assert settings["FIXTURE_DIRS"] == (str(base / "fixtures"),)
        assert settings["LOCALE_PATHS"] == [str(base / "project" / "locale")]
        assert settings["MEDIA_ROOT"] == str(base / "media")
        assert settings["STATIC_ROOT"] == str(base / "static")
        assert settings["TEMPLATES"][0]["DIRS"] == [base / "templates"]
        assert settings["FAIRDM_APPS"] == []

    def test_the_settings_that_copy_another_setting_copy_it(self):
        for settings in (production(), production_with_variables()):
            assert settings["MANAGERS"] == settings["ADMINS"]
            assert settings["META_SITE_NAME"] == settings["SITE_NAME"]
            assert settings["CELERY_RESULT_BACKEND"] == settings["CELERY_BROKER_URL"]

    def test_the_dictionaries_with_placeholders_hold_the_values_they_name(self):
        settings = production()
        location = settings["CACHES"]["default"]["LOCATION"]
        substitutions = {
            "<SITE_NAME>": repr(settings["SITE_NAME"]),
            "<REDIS_URL>": repr(location),
        }
        for name in ("MVP_CONFIG", "DJ_REDIS_PANEL_SETTINGS"):
            quoted = re.match(r"`([^`]+)`", fact(name, "Default")).group(1)
            for placeholder, value in substitutions.items():
                quoted = quoted.replace(placeholder, value)
            assert settings[name] == ast.literal_eval(quoted), name

    def test_admins_is_empty_without_an_address(self):
        assert production()["ADMINS"] == []
        assert production_with_variables()["ADMINS"] == [
            ("Super User", "admin@example.org")
        ]


class TestTypes:
    TYPES = {
        "str": (str,),
        "bool": (bool,),
        "int": (int,),
        "float": (float,),
        "dict": (dict,),
        "list": (list,),
        "tuple": (tuple,),
        "set": (set,),
        "pathlib.Path": (Path,),
        "None": (type(None),),
    }

    def allowed(self, type_fact):
        found = ()
        for written in re.findall(r"`([^`]+)`", type_fact.split(", a key of")[0]):
            found += self.TYPES[written.split("[")[0]]
        return found

    def test_every_defined_setting_has_the_type_the_page_gives(self):
        for name in setting_entries():
            for settings in (production(), development(), production_with_variables()):
                if not defined(settings, name):
                    continue
                value = value_of(settings, name)
                allowed = self.allowed(fact(name, "Type"))
                assert any(
                    type(value) is kind or (kind is Path and isinstance(value, Path))
                    for kind in allowed
                ), (name, type(value), allowed)

    def test_every_variable_is_read_as_the_type_the_page_gives(self):
        casts = {str: "str", bool: "bool", int: "int", float: "float", list: "list"}
        for name in variable_entries():
            if name in fairdm_env.scheme:
                cast = fairdm_env.scheme[name][0]
                written = re.match(r"`([^`\[]+)", fact(name, "Type")).group(1)
                assert casts[cast] == written, name


#: The variables read with a default where they are read, and the setting each sets.
READ_WHERE_USED = {
    "CONN_MAX_AGE": lambda settings: settings["DATABASES"]["default"]["CONN_MAX_AGE"],
    "DJANGO_SECURE_CONTENT_TYPE_NOSNIFF": lambda settings: settings[
        "SECURE_CONTENT_TYPE_NOSNIFF"
    ],
    "DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS": lambda settings: settings[
        "SECURE_HSTS_INCLUDE_SUBDOMAINS"
    ],
    "DJANGO_SECURE_SSL_REDIRECT": lambda settings: settings["SECURE_SSL_REDIRECT"],
    "ORCID_BASE_DOMAIN": lambda settings: settings["SOCIALACCOUNT_PROVIDERS"]["orcid"][
        "BASE_DOMAIN"
    ],
}


class TestEnvironmentVariables:
    def conf_source(self):
        return "\n".join(
            path.read_text(encoding="utf-8") for path in (FAIRDM / "conf").rglob("*.py")
        )

    def test_every_variable_is_one_fairdm_reads(self):
        source = self.conf_source()
        for name in variable_entries():
            assert f'"{name}"' in source or name in fairdm_env.scheme, name

    def test_every_declared_default_is_the_one_the_page_gives(self):
        checked = 0
        for name in variable_entries():
            quoted, value = literal(
                (re.match(r"`([^`]+)`", fact(name, "Default")) or [None, "x y"])[1]
            )
            if not quoted:
                continue
            if name in fairdm_env.scheme:
                assert fairdm_env.scheme[name][1] == value, name
            else:
                assert READ_WHERE_USED[name](production()) == value, name
            checked += 1
        assert checked == len(variable_entries()) - 2

    def test_the_variables_nothing_reads_are_declared_and_unread(self):
        text = page().split("### Variables nothing reads")[1]
        names = re.findall(r"^- `([A-Z_]+)`$", text, re.M)
        assert names == [
            "DJANGO_CACHE",
            "DJANGO_READ_DOT_ENV_FILE",
            "DJANGO_SECURE",
            "FAIRDM_ALLOW_PUBLIC_REGISTRATION",
            "USE_DOCKER",
        ]
        source = "\n".join(
            path.read_text(encoding="utf-8")
            for path in FAIRDM.rglob("*.py")
            if path.name != "environment.py" and "tests" not in path.parts
        )
        for name in names:
            assert name in fairdm_env.scheme
            assert not re.search(rf"\b{name}\b", source), name

    def test_the_variables_described_under_their_setting_have_an_entry(self):
        text = page().split("## Environment variables")[1].split("### ")[0]
        for name in re.findall(r"`([A-Z_]+)`", text):
            assert name in entries(), name

    def test_every_variable_in_a_text_block_has_an_entry(self):
        blocks = re.findall(r"```text\n(.*?)```", page(), re.S)
        names = {line.split("=")[0] for block in blocks for line in block.splitlines()}
        assert names
        for name in names:
            assert name in entries(), name


class TestDerivedFromVariables:
    def test_hosts_and_trusted_origins(self):
        settings = production_with_variables()
        assert settings["ALLOWED_HOSTS"] == [
            "cores.example.org",
            "www.cores.example.org",
            ".example.org",
        ]
        assert settings["CSRF_TRUSTED_ORIGINS"] == [
            "https://cores.example.org",
            "https://www.cores.example.org",
            "https://*.example.org",
        ]
        assert development_with_variables()["ALLOWED_HOSTS"] == ["*"]

    def test_names_addresses_and_time_zone(self):
        settings = production_with_variables()
        assert settings["SITE_NAME"] == "Sediment Cores"
        assert settings["MVP_CONFIG"]["site_name"] == "Sediment Cores"
        assert settings["PAGE_CONFIG"]["brand"]["text"] == "Sediment Cores"
        assert settings["SITE_DOMAIN"] == "cores.example.org"
        assert settings["SITE_ID"] == 2
        assert settings["ADMIN_URL"] == "staff/"
        assert settings["ROOT_URLCONF"] == "portal.urls"
        assert settings["DEFAULT_FROM_EMAIL"] == "Sediment Cores <cores@example.org>"
        assert settings["SERVER_EMAIL"] == "Sediment Cores Server <errors@example.org>"
        assert settings["EMAIL_SUBJECT_PREFIX"] == "[Sediment Cores]"
        assert settings["TIME_ZONE"] == settings["CELERY_TIMEZONE"] == "Europe/London"

    def test_redis_feeds_the_cache_the_panel_and_the_broker(self):
        settings = production_with_variables()
        cache = settings["CACHES"]["default"]
        assert list(settings["CACHES"]) == ["default"]
        assert cache["BACKEND"] == "django_redis.cache.RedisCache"
        assert cache["LOCATION"] == "redis://redis:6379/0"
        assert cache["OPTIONS"] == {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
            "IGNORE_EXCEPTIONS": True,
        }
        panel = settings["DJ_REDIS_PANEL_SETTINGS"]["INSTANCES"]["default"]
        assert panel == {"url": "redis://redis:6379/0"}
        assert settings["CELERY_BROKER_URL"] == "redis://redis:6379/0"
        assert settings["CELERY_RESULT_BACKEND"] == "redis://redis:6379/0"

    def test_without_redis_production_names_a_placeholder(self):
        location = production()["CACHES"]["default"]["LOCATION"]
        assert location == checks.UNCONFIGURED_REDIS_LOCATION
        assert f"`{location}`" in fact("CACHES", "Default")

    def test_without_redis_development_keeps_caches_in_memory_and_runs_tasks(self):
        settings = development()
        backend = settings["CACHES"]["default"]["BACKEND"]
        assert backend == "django.core.cache.backends.locmem.LocMemCache"
        assert settings["CELERY_TASK_ALWAYS_EAGER"] is True
        with_redis = development_with_variables()
        assert with_redis["CACHES"]["default"]["LOCATION"] == "redis://redis:6379/0"
        assert with_redis["CELERY_TASK_ALWAYS_EAGER"] is False

    def test_the_database(self):
        settings = production_with_variables()
        database = settings["DATABASES"]["default"]
        assert database["ENGINE"] == "django.contrib.gis.db.backends.postgis"
        assert database["NAME"] == "sediments"
        assert database["CONN_MAX_AGE"] == 30
        assert database["ATOMIC_REQUESTS"] is True
        composed = production()["DATABASES"]["default"]
        assert composed["ENGINE"] == "django.contrib.gis.db.backends.postgis"
        assert (composed["HOST"], composed["PORT"], composed["USER"]) == (
            "postgres",
            5432,
            "postgres",
        )
        assert composed["CONN_MAX_AGE"] == 60

    def test_a_postgres_password_with_special_characters_survives(self):
        settings = baseline(
            "production",
            (("POSTGRES_PASSWORD", "p@ss/w:rd"), ("POSTGRES_DB", "cores")),
        )
        assert settings["DATABASES"]["default"]["PASSWORD"] == "p@ss/w:rd"
        assert settings["DATABASES"]["default"]["NAME"] == "cores"

    def test_backups(self):
        settings = production_with_variables()
        assert settings["DBBACKUP_CLEANUP_KEEP"] == 8
        assert settings["DBBACKUP_CLEANUP_KEEP_MEDIA"] == 8
        assert settings["DBBACKUP_HOSTNAME"] == "cores"
        backups = settings["STORAGES"]["dbbackup"]
        assert backups["BACKEND"] == "storages.backends.s3boto3.S3Boto3Storage"
        assert backups["OPTIONS"] == {
            "bucket_name": "core-backups",
            "location": "backups",
        }
        media_bucket = production()["STORAGES"]["dbbackup"]["OPTIONS"]["bucket_name"]
        assert media_bucket == ""
        local = development_with_variables()["STORAGES"]["dbbackup"]
        assert local["BACKEND"] == "django.core.files.storage.FileSystemStorage"
        assert local["OPTIONS"] == {"location": "/srv/backups"}
        beside = development()["STORAGES"]["dbbackup"]["OPTIONS"]["location"]
        assert beside == str(development()["__base__"] / "backups")

    def test_a_backup_keep_below_one_stops_the_settings(self):
        settings = baseline("production", (("BACKUP_KEEP", "0"),))
        assert "BACKUP_KEEP must be a whole number, 1 or more." in settings["error"]

    def test_storages(self):
        settings = production_with_variables()
        storages = settings["STORAGES"]
        assert storages["default"] == {
            "BACKEND": "storages.backends.s3boto3.S3Boto3Storage"
        }
        assert storages["staticfiles"] == {
            "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
        }
        assert settings["AWS_STORAGE_BUCKET_NAME"] == "sediment-portal"
        assert settings["AWS_ACCESS_KEY_ID"] == "access"
        assert settings["AWS_SECRET_ACCESS_KEY"] == "secret"
        assert settings["AWS_S3_ENDPOINT_URL"] == "https://s3.example.org"
        assert settings["AWS_S3_REGION_NAME"] == "eu-central-1"
        # Development uses no S3, whatever the variables say.
        local = development_with_variables()["STORAGES"]
        assert (
            local["default"]["BACKEND"] == "django.core.files.storage.FileSystemStorage"
        )
        assert local["staticfiles"]["BACKEND"] == (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
        )

    def test_security_from_variables(self):
        settings = production_with_variables()
        assert settings["SECRET_KEY"] == "k" * 50
        assert settings["SECURE_HSTS_SECONDS"] == 31536000
        assert settings["SECURE_SSL_REDIRECT"] is False
        assert settings["SENTRY_LOG_LEVEL"] == logging.WARNING
        assert settings["GDAL_LIBRARY_PATH"] == "/usr/lib/libgdal.so"
        assert settings["SOCIALACCOUNT_PROVIDERS"]["orcid"] == {
            "BASE_DOMAIN": "sandbox.orcid.org",
            "MEMBER_API": False,
        }

    def test_development_turns_debug_on_whatever_the_variable_says(self):
        assert production_with_variables()["DEBUG"] is False
        assert development_with_variables()["DEBUG"] is True

    def test_a_proxy_count_that_is_not_a_number_stops_the_settings(self):
        settings = baseline("production", (("NUM_PROXIES", "two"),))
        assert "NUM_PROXIES must be a whole number" in settings["error"]


class TestListsInOrder:
    def test_middleware(self):
        assert production()["MIDDLEWARE"] == [
            "django.middleware.security.SecurityMiddleware",
            "whitenoise.middleware.WhiteNoiseMiddleware",
            "corsheaders.middleware.CorsMiddleware",
            "django.contrib.sessions.middleware.SessionMiddleware",
            "django.middleware.csrf.CsrfViewMiddleware",
            "django.contrib.auth.middleware.AuthenticationMiddleware",
            "mvp_compliance.middleware.AgreementMiddleware",
            "django.contrib.messages.middleware.MessageMiddleware",
            "django.middleware.locale.LocaleMiddleware",
            "mvp.middleware.PreferencesMiddleware",
            "django.middleware.common.CommonMiddleware",
            "django.contrib.sites.middleware.CurrentSiteMiddleware",
            "django.middleware.clickjacking.XFrameOptionsMiddleware",
            "allauth.account.middleware.AccountMiddleware",
            "fairdm.contrib.onboarding.middleware.OnboardingMiddleware",
            "django_htmx.middleware.HtmxMiddleware",
            "django_tomselect.middleware.TomSelectMiddleware",
            "hijack.middleware.HijackUserMiddleware",
        ]
        assert "`mvp_compliance.middleware.AgreementMiddleware`" in fact(
            "MIDDLEWARE", "Default"
        )
        assert "`fairdm.contrib.onboarding.middleware.OnboardingMiddleware`" in fact(
            "MIDDLEWARE", "Default"
        )

    def test_installed_apps_put_the_portals_apps_ahead_of_fairdms(self):
        apps = load_example("reference/settings.py")["INSTALLED_APPS"]
        assert apps.index("django_cleanup.apps.CleanupConfig") < apps.index("sediments")
        assert apps.index("fairdm.contrib.formats") < apps.index("sediments")
        assert apps.index("sediments") < apps.index("fairdm")
        assert apps.index("django.contrib.staticfiles") < apps.index("sediments")

    def test_templates(self):
        engine = production()["TEMPLATES"][0]
        processors = engine["OPTIONS"]["context_processors"]
        short = [path.rsplit(".", 1)[1] for path in processors[:9]]
        assert short == [
            "auth",
            "messages",
            "i18n",
            "debug",
            "request",
            "media",
            "csrf",
            "tz",
            "static",
        ]
        assert processors[9:] == [
            "fairdm.utils.context_processors.fairdm",
            "mvp.context_processors.mvp_config",
        ]
        assert engine["OPTIONS"]["builtins"] == [
            "django.templatetags.i18n",
            "easy_icons.templatetags.easy_icons",
        ]

    def test_the_context_processor_supplies_the_names_the_page_lists(self):
        source = inspect.getsource(
            importlib.import_module("fairdm.utils.context_processors")
        )
        for name in ("config", "identity", "theme_options", "registry", "page_config"):
            assert f'"{name}":' in source, name
        assert 'context["json_config"]' in source

    def test_authentication_backends(self):
        assert production()["AUTHENTICATION_BACKENDS"] == [
            "django.contrib.auth.backends.ModelBackend",
            "allauth.account.auth_backends.AuthenticationBackend",
            "fairdm.core.permissions.PolymorphicObjectPermissionBackend",
            "fairdm.contrib.contributors.permissions.OrganizationPermissionBackend",
            "fairdm.contrib.contributors.permissions.RecordLevelBackend",
            "fairdm.permissions.PortalRolePermissionBackend",
        ]

    def test_password_hashers_and_validators(self):
        settings = production()
        assert [path.rsplit(".", 1)[1] for path in settings["PASSWORD_HASHERS"]] == [
            "Argon2PasswordHasher",
            "PBKDF2PasswordHasher",
            "PBKDF2SHA1PasswordHasher",
            "BCryptSHA256PasswordHasher",
        ]
        validators = [
            entry["NAME"].rsplit(".", 1)[1]
            for entry in settings["AUTH_PASSWORD_VALIDATORS"]
        ]
        assert validators == [
            "UserAttributeSimilarityValidator",
            "MinimumLengthValidator",
            "CommonPasswordValidator",
            "NumericPasswordValidator",
        ]

    def test_finders_and_thumbnail_processors(self):
        settings = production()
        assert [path.rsplit(".", 1)[1] for path in settings["STATICFILES_FINDERS"]] == [
            "FileSystemFinder",
            "AppDirectoriesFinder",
        ]
        assert [
            path.rsplit(".", 1)[1] for path in settings["THUMBNAIL_PROCESSORS"]
        ] == ["colorspace", "autocrop", "scale_and_crop", "filters"]


class TestDictionaries:
    def test_page_config(self):
        config = production()["PAGE_CONFIG"]
        assert config["brand"] == {
            "text": "FairDM Demo",
            "image_light": "brand/logo.svg",
            "icon_light": "brand/icon.svg",
        }
        assert config["sidebar"] == {"show_at": False, "collapsible": True}
        assert config["navbar"] == {"fixed": False, "menu_visible_at": "lg"}
        hrefs = [action["href"] for action in config["actions"]]
        assert hrefs == ["#", "https://github.com/FAIR-DM/fairdm", "/docs/"]
        assert config["actions"][0]["id"] == "themeToggle"

    def test_fairdm_config_keys(self):
        keys = re.findall(r"`(\w+)`", fact("FAIRDM_CONFIG", "Default"))
        assert list(production()["FAIRDM_CONFIG"]) == keys

    def test_easy_icons(self):
        icons = production()["EASY_ICONS"]
        assert icons["default"]["config"] == {"tag": "i"}
        assert icons["default"]["packs"] == ["mvp.utils.BS5_ICONS"]
        for name in ("add", "edit", "delete", "project", "dataset", "sample"):
            assert icons["default"]["icons"][name].startswith("bi bi-"), name
        assert icons["default"]["icons"]["measurement"].startswith("bi bi-")
        assert icons["svg"]["config"]["svg_dir"] == "icons"
        for name in ("orcid", "ror", "spinner"):
            assert icons["svg"]["icons"][name].endswith(".svg"), name

    def test_flex_menus(self):
        assert production()["FLEX_MENUS"] == {
            "renderers": {
                "sidebar": "mvp.renderers.SidebarRenderer",
                "plugin-menu-renderer": (
                    "fairdm.contrib.plugins.menus.PluginMenuRenderer"
                ),
            }
        }
        assert (FAIRDM / "templates" / "cotton" / "app" / "dock.html").is_file()

    def test_mvp_config_files_and_functions(self):
        from fairdm.contrib.contributors.utils.helpers import avatar_url  # noqa: F401
        from fairdm.utils.brand import FAVICON_HEIGHT, icon_url  # noqa: F401

        assert FAVICON_HEIGHT == "16px"
        static = FAIRDM / "static"
        assert (static / "brand" / "favicon.svg").is_file()
        assert len(list((static / "brand" / "pwa").iterdir())) == 4
        theme = (static / "css" / "fairdm-theme.css").read_text(encoding="utf-8")
        assert "fairdm-dark" in theme

    def test_parler_languages(self):
        languages = production()["PARLER_LANGUAGES"]
        assert [entry["code"] for entry in languages[1]] == ["en", "fr", "de"]
        assert languages["default"] == {"fallback": "en", "hide_untranslated": False}

    def test_thumbnail_aliases(self):
        aliases = production()["THUMBNAIL_ALIASES"]
        assert aliases[""] == {
            "core_small": {"size": (600, 400), "crop": "smart"},
            "core_cover": {"size": (1200, 0)},
            "core_large": {"size": (1200, 800), "crop": "smart"},
        }
        assert aliases["contributors"] == {
            "thumb": {"size": (48, 48), "crop": False},
            "small": {"size": (150, 150), "crop": False},
            "medium": {"size": (600, 600), "crop": False},
        }

    def test_logging(self):
        logging_config = production()["LOGGING"]
        assert logging_config["root"] == {"level": "INFO", "handlers": ["console"]}
        assert logging_config["loggers"]["django.request"]["handlers"] == [
            "mail_admins"
        ]
        assert (
            "mail_admins"
            in (logging_config["loggers"]["django.security.DisallowedHost"]["handlers"])
        )
        assert logging_config["handlers"]["mail_admins"]["filters"] == [
            "require_debug_false"
        ]
        loggers = development()["LOGGING"]["loggers"]
        assert loggers["fairdm"]["level"] == "DEBUG"
        assert loggers["django"]["level"] == "INFO"
        assert loggers["django.db.backends"]["level"] == "WARNING"
        assert "mail_admins" not in development()["LOGGING"]["handlers"]

    def test_identifier_schemes(self):
        schemes = production()["FAIRDM_ALLOWED_IDENTIFIERS"]
        assert list(schemes) == [
            "samples.Sample",
            "contributors.Person",
            "contributors.Organization",
        ]
        assert list(schemes["samples.Sample"]) == ["IGSN"]
        assert list(schemes["contributors.Person"]) == ["ORCID"]
        assert list(schemes["contributors.Organization"]) == [
            "ROR",
            "GRID",
            "Wikidata",
            "ISNI",
            "Crossref Funder ID",
        ]
        assert schemes["contributors.Organization"]["ROR"] == "https://ror.org/"

    def test_allowed_html_tags(self):
        tags = production()["ALLOWED_HTML_TAGS"]
        quoted = re.findall(r"`(\w+)`", fact("ALLOWED_HTML_TAGS", "Default"))
        headings = ["h1", "h2", "h3", "h4", "h5", "h6"]
        expected = sorted(set(quoted) - {"h1", "h6"} | set(headings))
        assert sorted(tags) == expected
        assert "img" not in tags

    def test_import_and_export_formats(self):
        from import_export.formats.base_formats import (
            CSV,
            DEFAULT_FORMATS,
            ODS,
            TSV,
            XLS,
            XLSX,
        )

        from fairdm.contrib.import_export.formats import LaTex

        settings = production()
        assert settings["IMPORT_EXPORT_FORMATS"] == [LaTex, *DEFAULT_FORMATS]
        assert settings["IMPORT_FORMATS"] == [CSV, TSV, XLS, XLSX, ODS]

    def test_rest_framework_table(self):
        framework = production()["REST_FRAMEWORK"]
        rows = dict(re.findall(r"^\| `([A-Z_]+)` \| (.*) \|$", page(), re.M))
        assert set(rows) == set(framework)
        assert framework["DEFAULT_AUTHENTICATION_CLASSES"] == [
            "knox.auth.TokenAuthentication",
            "rest_framework.authentication.SessionAuthentication",
        ]
        assert framework["DEFAULT_PERMISSION_CLASSES"] == [
            "fairdm.api.permissions.FairDMObjectPermissions"
        ]
        assert framework["DEFAULT_RENDERER_CLASSES"][1].endswith("BrowsableAPIRenderer")
        assert "orjson" in framework["DEFAULT_RENDERER_CLASSES"][0]
        assert [
            path.rsplit(".", 1)[1] for path in framework["DEFAULT_PARSER_CLASSES"]
        ] == [
            "ORJSONParser",
            "FormParser",
            "MultiPartParser",
        ]
        assert framework["DEFAULT_SCHEMA_CLASS"] == "drf_spectacular.openapi.AutoSchema"
        assert framework["DEFAULT_PAGINATION_CLASS"] == (
            "fairdm.api.pagination.FairDMPagination"
        )
        assert [
            path.rsplit(".", 1)[1] for path in framework["DEFAULT_THROTTLE_CLASSES"]
        ] == [
            "AnonBurstThrottle",
            "AnonDailyThrottle",
            "UserBurstThrottle",
            "UserDailyThrottle",
        ]
        assert framework["DEFAULT_FILTER_BACKENDS"] == [
            "fairdm.api.filters.FairDMVisibilityFilter",
            "fairdm.api.filters.FairDMFilterBackend",
            "rest_framework.filters.OrderingFilter",
        ]
        count = len(framework["DEFAULT_THROTTLE_RATES"])
        words = {7: "seven"}
        assert f"The {words[count]} scopes" in rows["DEFAULT_THROTTLE_RATES"]

    def test_throttle_rates(self):
        from fairdm.contrib.autocomplete import throttling

        rates = dict(
            re.findall(
                r'`(\w+)` at `"([^"]+)"`', fact("DEFAULT_THROTTLE_RATES", "Default")
            )
        )
        configured = production()["REST_FRAMEWORK"]["DEFAULT_THROTTLE_RATES"]
        search_boxes = {
            kind.scope: kind.default_rate
            for kind in vars(throttling).values()
            if isinstance(kind, type) and getattr(kind, "default_rate", None)
        }
        assert len(search_boxes) == 4
        assert not set(search_boxes) & set(configured)
        assert rates == {**configured, **search_boxes}

    def test_spectacular_settings(self):
        spectacular = production()["SPECTACULAR_SETTINGS"]
        assert spectacular["TITLE"] == production()["FAIRDM_API_TITLE"]
        assert spectacular["DESCRIPTION"] == production()["FAIRDM_API_DESCRIPTION"]
        assert spectacular["VERSION"] == "1.0.0"
        assert spectacular["SERVE_INCLUDE_SCHEMA"] is False
        assert spectacular["SWAGGER_UI_DIST"] == "SIDECAR"
        assert spectacular["SWAGGER_UI_FAVICON_HREF"] == "SIDECAR"
        assert spectacular["SCHEMA_PATH_PREFIX"] == r"/api/v[0-9]+"
        assert spectacular["SORT_OPERATIONS"] is False
        assert list(spectacular["ENUM_NAME_OVERRIDES"]) == [
            "ProjectStatusEnum",
            "OrganizationTypeEnum",
            "AffiliationTypeEnum",
        ]
        assert spectacular["POSTPROCESSING_HOOKS"] == [
            "drf_spectacular.hooks.postprocess_schema_enums",
            "fairdm.api.schema.describe_api",
        ]


class TestSettingsReadWithAFallback:
    def test_claim_tokens(self):
        from fairdm.contrib.contributors.utils import tokens

        assert tokens._DEFAULT_MAX_AGE == 604800
        assert tokens._DEFAULT_SALT == "fairdm.contributor.claim"
        assert fact("CLAIM_TOKEN_MAX_AGE", "Default").startswith("`604800`")
        assert fact("CLAIM_TOKEN_SALT", "Default").startswith(
            '`"fairdm.contributor.claim"`'
        )
        assert "Claim token has expired." in inspect.getsource(tokens)

    def test_home_page(self):
        from fairdm.views.generic import FairDMHomeView

        hero = FairDMHomeView.hero_defaults
        assert str(hero["eyebrow"]) == "Research data portal"
        assert str(hero["title"]) == "Welcome to {site_name}"
        assert hero["image"] is None
        assert hero["logo"] is True
        rows = dict(re.findall(r"^\| `(\w+)` \| ([^|]+) \|", page(), re.M))
        assert rows["eyebrow"].strip() == '`"Research data portal"`'
        assert rows["title"].strip() == '`"Welcome to {site_name}"`'
        assert rows["image"].strip() == "`None`"
        assert rows["logo"].strip() == "`True`"
        assert fallback("fairdm.views.generic", "PORTAL_DESCRIPTION") == '""'

    def test_the_settings_fairdm_reads_with_a_default(self):
        assert (
            fallback(
                "fairdm.contrib.contributors.models", "ACCOUNT_USER_MODEL_EMAIL_FIELD"
            )
            == '"email"'
        )
        assert (
            fallback(
                "fairdm.management.commands.generate_fake_data", "FAIRDM_FACTORIES"
            )
            == "{}"
        )
        assert fallback("fairdm.core.dataset.models", "FAIRDM_DEFAULT_LICENSE") == (
            '"CC BY 4.0"'
        )
        assert fallback("fairdm.contrib.import_export.utils", "EXPORT_FORMATS") == (
            "get_formats()"
        )

    @pytest.mark.parametrize(
        ("module", "name"),
        [
            ("mvp_compliance.middleware", "MVP_COMPLIANCE_AGREEMENT_CHECK_INTERVAL"),
            ("mvp_compliance.middleware", "MVP_COMPLIANCE_AGREEMENT_EXEMPT_USERS"),
            ("mvp_compliance.views", "MVP_COMPLIANCE_AGREEMENT_REDIRECT_URL"),
            ("mvp_compliance.models", "MVP_COMPLIANCE_RECORD_IP_ADDRESS"),
        ],
    )
    def test_the_compliance_package_defaults(self, module, name):
        source = inspect.getsource(importlib.import_module(module))
        found = re.search(rf'"{name}",\s*([^)\n]+)\s*\)', source)
        package_default = found.group(1).strip()
        assert f"The package uses `{package_default}`." in fact(name, "Default")

    def test_the_compliance_checks_exist(self):
        source = inspect.getsource(importlib.import_module("mvp_compliance.checks"))
        for check in re.findall(r"mvp_compliance\.E\d{3}", page()):
            assert f'id="{check}"' in source, check

    def test_api_tokens_are_open_to_every_signed_in_person_by_default(self):
        from mvp_accounts.tokens.access import may_use_tokens

        class Visitor:
            is_authenticated = False

        class Member:
            is_authenticated = True

        with override_settings(MVP_ACCOUNTS_API_TOKEN_ACCESS=None):
            assert may_use_tokens(Member()) is True
            assert may_use_tokens(Visitor()) is False


class TestAcceptedValues:
    def test_every_check_the_page_names_exists(self):
        source = (FAIRDM / "conf" / "checks.py").read_text(encoding="utf-8")
        named = set(re.findall(r"fairdm\.[EW]\d{3}", page()))
        assert named
        for check in named:
            assert f'id="{check}"' in source, check

    def ids(self, check, **settings):
        with override_settings(**settings):
            return [error.id for error in check(None)]

    def test_secret_key(self):
        check = checks.check_secret_key_exists
        assert self.ids(check, SECRET_KEY="") == ["fairdm.E001"]
        assert self.ids(check, SECRET_KEY="django-insecure-" + "k" * 50) == [
            "fairdm.E001"
        ]
        assert self.ids(check, SECRET_KEY="k" * 49) == ["fairdm.E001"]
        assert self.ids(check, SECRET_KEY="k" * 50) == []

    def test_hosts_debug_and_cookies(self):
        assert self.ids(checks.check_allowed_hosts_configured, ALLOWED_HOSTS=[]) == [
            "fairdm.E003"
        ]
        assert self.ids(checks.check_allowed_hosts_secure, ALLOWED_HOSTS=["*"]) == [
            "fairdm.E004"
        ]
        assert self.ids(checks.check_debug_false, DEBUG=True) == ["fairdm.E005"]
        assert self.ids(
            checks.check_secure_cookie_prefixes_match_secure_flag,
            CSRF_COOKIE_NAME="__Secure-csrftoken",
            CSRF_COOKIE_SECURE=False,
            SESSION_COOKIE_NAME="sessionid",
        ) == ["fairdm.E006"]

    def test_email_verification_and_backend(self):
        check = checks.check_email_verification_mandatory
        assert self.ids(check, ACCOUNT_EMAIL_VERIFICATION="mandatory") == []
        for value in ("optional", "none"):
            assert self.ids(check, ACCOUNT_EMAIL_VERIFICATION=value) == ["fairdm.E800"]
        backend = checks.check_email_backend_configured
        for name in ("console", "dummy", "filebased", "locmem"):
            path = f"django.core.mail.backends.{name}.EmailBackend"
            assert self.ids(backend, EMAIL_BACKEND=path) == ["fairdm.E801"]
        smtp = "django.core.mail.backends.smtp.EmailBackend"
        assert self.ids(backend, EMAIL_BACKEND=smtp, EMAIL_HOST="") == ["fairdm.E801"]
        assert (
            self.ids(backend, EMAIL_BACKEND=smtp, EMAIL_HOST="smtp.example.org") == []
        )


EXAMPLE_FILES = ["config/settings.py", "reference/settings.py"]


@functools.cache
def load_example(relative):
    return load_settings(EXAMPLE / relative, "development")


def includes():
    """Each ``literalinclude`` of the page: its path and its options."""
    found = []
    for block in re.findall(r"```\{literalinclude\} (\S+)\n(.*?)```", page(), re.S):
        options = dict(re.findall(r"^:([\w-]+): (.*)$", block[1], re.M))
        found.append((block[0], options))
    return found


class TestIncludedFiles:
    def test_every_included_file_is_one_these_tests_load(self):
        paths = {path for path, _ in includes()}
        assert paths == {
            "../example/config/settings.py",
            "../example/config/production.py",
            "../example/reference/settings.py",
        }

    @pytest.mark.parametrize(("path", "options"), includes())
    def test_every_include_marks_lines_the_file_has(self, path, options):
        text = (PAGE.parent / path).resolve().read_text(encoding="utf-8")
        lines = text.splitlines()
        for key in ("start-at", "end-at", "end-before"):
            if key in options:
                marker = options[key]
                assert any(marker in line for line in lines), (path, marker)

    @pytest.mark.parametrize("relative", EXAMPLE_FILES)
    def test_every_settings_module_loads(self, relative):
        settings = load_example(relative)
        assert "error" not in settings, settings.get("error")
        assert "sediments" in settings["INSTALLED_APPS"]

    def test_the_production_override_loads(self):
        import runpy

        scope = runpy.run_path(str(EXAMPLE / "config" / "production.py"))
        assert [code for code, _ in scope["LANGUAGES"]] == ["en", "de"]
        assert [entry["code"] for entry in scope["PARLER_LANGUAGES"][1]] == ["en", "de"]

    def test_the_reference_module_makes_the_changes_the_page_shows(self):
        changed = load_example("reference/settings.py")
        base = development()
        assert changed["ACCOUNT_EMAIL_CONFIRMATION_EXPIRE_DAYS"] == 7
        assert changed["CLAIM_TOKEN_MAX_AGE"] == 14 * 24 * 60 * 60
        assert changed["ALLOWED_HTML_TAGS"] == [*base["ALLOWED_HTML_TAGS"], "img"]
        assert changed["ALLOWED_HTML_ATTRIBUTES"] == {
            **base["ALLOWED_HTML_ATTRIBUTES"],
            "img": ["src", "alt"],
        }
        rates = changed["REST_FRAMEWORK"]["DEFAULT_THROTTLE_RATES"]
        assert rates == {
            **base["REST_FRAMEWORK"]["DEFAULT_THROTTLE_RATES"],
            "user_day": "50000/day",
        }
        assert changed["MVP_COMPLIANCE_AGREEMENT_EXEMPT_URLS"] == [
            "/hijack/",
            "/status/",
        ]

    def test_markdown_shows_images_from_https_only_once_allowed(self):
        changed = load_example("reference/settings.py")
        secure = "![Core](https://example.org/core.png)"
        plain = "![Core](http://example.org/core.png)"
        assert "<img" not in markdownify(secure)
        with override_settings(
            ALLOWED_HTML_TAGS=changed["ALLOWED_HTML_TAGS"],
            ALLOWED_HTML_ATTRIBUTES=changed["ALLOWED_HTML_ATTRIBUTES"],
        ):
            assert 'src="https://example.org/core.png"' in markdownify(secure)
            assert "<img" in markdownify(plain)
            assert "http://example.org" not in markdownify(plain)
