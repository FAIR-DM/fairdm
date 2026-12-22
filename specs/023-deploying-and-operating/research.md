# FS-023 research

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/031-base-image/research.md (all of it; the sections on the development image and FairDM's own compose stack bear on developing a portal as well and are also in FS-024)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/033-scheduled-backups/research.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/035-control-room/research.md (all of it)

Each section below keeps its own numbers. In the section from 031, an R-number is that file's own research decision and a D-number refers to the decisions section of the same topic in [decisions.md](decisions.md); a P-number is a section of that specification's implementation plan, linked where it is cited. FR, SC, US and AS numbers are those of the specification the topic came from, linked above.

## The base images and the start sequence

From 031.

Investigated against `origin/main` at `a4a93b71` (v0.1.0). Citations into installed packages are
to the resolved virtual environment of this branch, `.venv/lib/python3.13/site-packages/`.

### Planning notes

#### Tag the images by release, once #525 runs

**Adopted.** #525 merged as #532, and v0.1.0 was released on 2026-10-16 by the Prepare Release →
Tag Release flow. Tag Release creates the release with `RELEASE_TOKEN`, a personal access token,
so the `release: published` event reaches other workflows (GitHub suppresses that event only for
releases created with `GITHUB_TOKEN`). The image workflow publishes on that event, tagged
`<version>` and `<version>-dev`, where `<version>` is the release tag without its `v`. v0.1.0
was released before this feature and gets no images: a run on its tag would use the tree of that
tag, which has no image definition. The first images come with the first release that carries
this feature.

### What the code and the environment already give

- **The development image definition.** `compose/django/Dockerfile` installs `gdal-bin` and `git`
  on `python:3.13-slim`, copies uv in, and keeps the environment at `/opt/venv`. #509 proved it
  runs FairDM against PostGIS under `docker compose up`. The new definition starts from it.
- **GDAL is found without a library path.** Django looks the libraries up with
  `ctypes.util.find_library` (`django/contrib/gis/gdal/libgdal.py:5`, `:59`), which on Debian
  reads the `ldconfig` cache and matches the versioned `libgdal.so.N`. Debian's `gdal-bin` pulls
  in libgdal, GEOS and PROJ. Only the `-dev` packages carry the unversioned `.so` symlink, and the
  runtime does not need it.
- **gunicorn and Celery are FairDM dependencies** (`pyproject.toml`: `gunicorn>=23,<27`,
  `celery>=5.6.2,<6`), so any portal's lock file installs them. The image does not.
- **gunicorn binds to `0.0.0.0:$PORT` when `PORT` is set** (`gunicorn/config.py:670-671`), and
  reads extra options from `GUNICORN_CMD_ARGS` (`gunicorn/config.py:87-88`). The port and the
  worker count need no option of the image's own.
- **Celery reads its application from `CELERY_APP`** (`celery/bin/celery.py:59` declares
  `envvar='APP'`, and `:227` sets `auto_envvar_prefix="CELERY"`). FairDM's demo, and any portal laid
  out like it, exposes the app from `config/__init__.py` (`from fairdm.conf.celery import app as
  celery_app`), so the default is `config`.
- **Static files.** `STATIC_ROOT` is `BASE_DIR / "static"` and `COMPRESS_OFFLINE` is on
  (`fairdm/conf/settings/static_media.py:18`, `:42`), so `compress` has to run before serving, and
  `/app/static` has to be writable by the server's user. WhiteNoise serves the result
  (`fairdm/conf/settings/apps.py:114`).
- **The release token is visible to this repository** (`RELEASE_TOKEN` in its organisation
  secrets), and v0.1.0's Tag Release run succeeded.
- **The image name already exists.** `ghcr.io/fair-dm/fairdm` is public and holds two tags,
  `latest` and `2025.1`, from the archived `FAIR-DM/docker` repository. The package is linked to
  that repository, so this repository's workflows cannot push to it until the package grants this
  repository write access. That is a package setting only an organisation owner can change. The
  pull-request checks build and test without pushing and are not affected.
- **The demo portal installs without the dev group.** `config/settings.py` installs neither
  fairdm-discussions nor fairdm-docs, so the demo builds with `uv sync --no-dev`, the way a portal's
  production image would.

### Decisions

#### R1. One Dockerfile, two targets

`docker/Dockerfile` has a `runtime` stage on `python:3.13-slim` and a `development` stage built
`FROM runtime`, adding `build-essential`, `libpq-dev` and `git`. The development image is then
everything the runtime image is, plus the tools (FR-009), with the same Python, the same paths and
the same user, so a virtual environment built in one runs in the other. Published as
`ghcr.io/fair-dm/fairdm:<version>` and `ghcr.io/fair-dm/fairdm:<version>-dev`, following the
`python:3.13` and `python:3.13-slim` convention of one repository with variant suffixes.

Alternatives: `ghcr.io/osgeo/gdal` images ship GDAL and their own Python, which is Ubuntu's 3.12
and not FairDM's 3.13. Building GDAL from source is slower and gains nothing over Debian's
packages.

#### R2. Runtime packages

`gdal-bin` (libgdal, GEOS, PROJ) and `libpq5`. psycopg2-binary bundles its own libpq, but a
portal that installs psycopg or psycopg2 from source needs the system one at runtime, and the spec
lists it (FR-002).

#### R3. User and paths

A `fairdm` user and group with uid and gid 1000, home `/home/fairdm`. `WORKDIR /app`, owned by
`fairdm`, with `/app/static` and `/app/media` created and owned by it. The environment is
`/opt/venv`, owned by `fairdm`, set with `UV_PROJECT_ENVIRONMENT=/opt/venv` and put first on
`PATH`, so `python` and `gunicorn` are the portal's. `UV_LINK_MODE=copy`,
`UV_PYTHON_DOWNLOADS=never` (uv uses the image's Python, never a downloaded one),
`PYTHONUNBUFFERED=1`, `PYTHONDONTWRITEBYTECODE=1`, `PORT=8000`. uv is copied from
`ghcr.io/astral-sh/uv`, pinned to a minor version.

#### R4. The start sequence is a shell entrypoint

`docker/entrypoint.sh`, installed as `/usr/local/bin/fairdm-entrypoint` and set as `ENTRYPOINT`,
with `CMD ["web"]`.

- `web`: `python manage.py migrate --noinput`, `collectstatic --noinput`, `compress`, then every
  executable file in `/docker-entrypoint.d/` in name order, then `exec gunicorn "$WSGI_APP"`. The
  default `WSGI_APP` is `config.wsgi:application`.
- `worker`: `exec celery worker`, with the application from `CELERY_APP` (default `config`). It
  runs none of the web steps.
- Anything else is run as given with `exec "$@"`, the convention of the official images, so
  `docker run … python manage.py shell` and Compose `command:` lines work unchanged.

`set -eu` makes any failing step stop the start with its exit status (FR-005, FR-008).
`/docker-entrypoint.d/` follows the official nginx image, where the same directory holds the
image's start hooks. A portal adds a step with `COPY --chmod=755 start.d/ /docker-entrypoint.d/`.
Its steps run after FairDM's, so a later release's default steps change under it without the
portal changing (US2 AS 3).

The directory can be moved with `FAIRDM_START_DIR`, which is how the tests point it at a temporary
directory. No other behaviour depends on it.

Not adopted: `django-setup-tools`, configured in `fairdm/conf/settings/apps.py:254-282` and never
called (#193). Its lists differ from the sequence portals run, and its `on_initial` list includes
`createsuperuser`, which prompts. Settling that is #193's (decisions D4).

#### R5. FairDM's compose stack builds the development target and syncs at start

The development image holds no dependencies (FR-003), so the stack keeps them in a named volume
on `/opt/venv` and runs `uv sync --locked` before the server starts. The first start installs
everything and later starts find nothing to do. A portal's own compose file does exactly the
same with `image: ghcr.io/fair-dm/fairdm:<version>-dev` and no Dockerfile (US3 AS 3), and the
guide shows both. FairDM's stack uses `build:` with `target: development` instead of `image:`,
because it has to run the definition on the branch, not a published one (FR-011).

`compose/django/Dockerfile` and the `compose/` directory go.

#### R6. The example portal Dockerfile is a real file, built in CI

`template/Dockerfile`, the portal template's, is the complete production Dockerfile the guide shows, included into
the page with `literalinclude` so the guide cannot drift from it. It takes the image name and
version as build arguments with published defaults. CI builds FairDM's own demo portal with it,
on the images just built from the branch, and runs the checks in R8 against that container. This
is what proves SC-001 and SC-005: the example installs no system package and starts from an
empty database.

#### R7. Tests of the entrypoint run in the suite, without Docker

`tests/test_docker/test_entrypoint.py` runs `docker/entrypoint.sh` with `subprocess`, with a `PATH`
holding stand-in `python`, `gunicorn` and `celery` scripts that record their arguments, and
`FAIRDM_START_DIR` pointing at a temporary directory. It asserts the order of the steps, that a
failing step stops the start and the server never runs, the worker mode, and that any other
command runs as given. These are the behaviours a specification decides, and they run in seconds
on every pull request. `tests/test_docker/` is declared in `pyproject.toml` as a
test directory that does not mirror the source tree, because its subject is a shell script.

#### R8. What only a built image can show is checked in CI by a script

`docker/smoke-test.sh` runs against the built demo portal image and a PostGIS service:

- the container starts, migrates, collects and compresses, and `/` answers with a 200
- `PORT=8123` makes it answer on 8123
- the server process is not uid 0
- `python -c "from django.contrib.gis import gdal, geos; …"` succeeds with no library path set
- the `worker` command starts Celery and runs no migration
- with the database unreachable, the container exits non-zero and nothing ever answers on the port
- a step mounted into `/docker-entrypoint.d/` ran after migrations and before the server

#### R9. Every pull request runs the suite inside the development image

`test-suite.yml` builds the `development` target from the branch with `docker/build-push-action`
(`load: true`, `push: false`, layers cached in the GitHub Actions cache), then runs
`uv sync --locked` and `pytest` in it with the checkout mounted at `/app` and the PostGIS service
reached through the host network. The required check keeps its name. The step that installed
GDAL on the runner goes. Running as root inside the job's container lets the mounted checkout,
which the runner's user owns, receive `coverage.xml`.

#### R10. A new image workflow builds, checks and publishes

`.github/workflows/image.yml` runs on every pull request, on pushes to `main`, on
`release: published`, and by hand. One job builds both targets and the demo portal, runs
`docker/smoke-test.sh`, and only then, and only when the ref is a `v*` tag, logs in to the
registry with `GITHUB_TOKEN` (`packages: write`) and pushes whichever of the two tags does not
exist yet, leaving any that does untouched (FR-013, section P6 of the implementation plan, https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/031-base-image/plan.md). A failure anywhere before the
push publishes nothing (FR-014). Images are built for `linux/amd64` only (FR-015).

The check is named `Image`. Making it required on the ruleset is a tightening that follows once
the check has reported on `main`.

### What already exists

| New piece | Where the search stopped |
|---|---|
| Image definition | this repo: `compose/django/Dockerfile`, extended into `docker/Dockerfile` |
| Choosing the port | gunicorn: `PORT` (`gunicorn/config.py:670`) |
| Worker count and other server options | gunicorn: `GUNICORN_CMD_ARGS` (`gunicorn/config.py:87`) |
| Choosing the Celery app | Celery: `CELERY_APP` (`celery/bin/celery.py:59`, `:227`) |
| Start hooks directory | convention of the official nginx image, `/docker-entrypoint.d/`; no package |
| Start sequence script | new code: `docker/entrypoint.sh`, about 40 lines |
| Finding GDAL | Django: `find_library` in `django/contrib/gis/gdal/libgdal.py`; nothing needed |
| Building and pushing images in CI | `docker/setup-buildx-action`, `docker/build-push-action`, `docker/login-action` |
| Image smoke checks | new code: `docker/smoke-test.sh` |
| Entrypoint tests | new code: `tests/test_docker/test_entrypoint.py` |
| Example portal Dockerfile | `template/Dockerfile`, the portal template's, which is also the guide's example |
| Image workflow | new file: `.github/workflows/image.yml` |
| Publishing without moving a tag | new code: `docker/publish.sh`, using `docker buildx imagetools` |

## Scheduled backups and restoring

From 033.

Investigated against main at 8265846d, with django-dbbackup 5.3.1, django-celery-beat 2.9.0 and
django-storages 1.14.6 as locked.

### Planning notes

#### Ship the schedules as django-celery-beat entries

**Adopted.** `CELERY_BEAT_SCHEDULER` is already the database scheduler and django-celery-beat
registers its models on the admin site FairDM swaps in (`fairdm.contrib.admin.sites.CustomAdminSite`
is the default site, so `admin.site.register` in django-celery-beat lands there). Its periodic-task
changelist already has enable, disable and "Run selected tasks" actions, so changing, disabling and
running a backup at once need no FairDM screen. FairDM creates the two `PeriodicTask` rows, each on
a `CrontabSchedule` of minute 0, hour 3, day of week 0, in `TIME_ZONE`, from a `post_migrate`
receiver, creating a task only when none of its name exists. The database scheduler notices changes
made in the admin through its `PeriodicTasks.changed` marker, so a change takes effect without a
restart.

#### Encrypt by default

**Adopted**, with GPG public-key encryption, which django-dbbackup supports through python-gnupg.
The details are below.

### Findings that change the plan

#### FairDM's existing backup settings stop every backup

django-dbbackup 5 removed `DBBACKUP_STORAGE` and `DBBACKUP_STORAGE_OPTIONS`, and raises
`RuntimeError` whenever either is set (`dbbackup/settings.py:6-11`), so today every `dbbackup` and
`mediabackup` run fails. It now reads the `dbbackup` alias of `STORAGES`. The plan replaces both
settings with `STORAGES["dbbackup"]`, and the settings reference loses the two entries that
describe them. A portal that sets either name itself must move to `STORAGES["dbbackup"]`, and the
changelog says so. The design depends on 5.3 throughout, so 5.3 becomes the dependency's floor.

django-dbbackup reads all of its settings once, when `dbbackup.settings` is imported
(`settings.py:20-38`), and `Storage.__init__` applies `STORAGE_OPTIONS` over any options passed in
(`storage.py:65-67`). `override_settings` therefore does not reach it: tests patch the attributes
of `dbbackup.settings` directly.

#### A media backup walks the whole media storage

`mediabackup` archives every file in the default storage. With backups in the media bucket under a
prefix, as FR-016 asks, each media backup would contain every earlier backup, and its size would
grow without bound. Locally this cannot happen with FairDM's settings: `MEDIA_ROOT` is
`BASE_DIR / "media"` and the backup directory is `BASE_DIR / "backups"` or `/var/lib/fairdm/backups`,
so only the shared-bucket case needs handling. FairDM's media backup must skip the backup prefix
when the backups share the media bucket. This
is done with a subclass of django-dbbackup's `mediabackup` command that overrides
`_explore_storage` and filters out the backup prefix. FairDM runs that subclass. It does not replace
the `mediabackup` command, so a portal that calls it directly keeps upstream behaviour.

#### The time limits on tasks would kill every backup

`CELERY_TASK_TIME_LIMIT` is five minutes and `CELERY_TASK_SOFT_TIME_LIMIT` one minute, for every
task. A media archive of a real portal takes longer than a minute. The two backup tasks carry their
own limits: a soft limit of 5 h 50 min and a hard limit of 6 h.

#### The server name changes with every container

django-dbbackup writes the host name into each file name. A container's host name changes on every
deployment. Cleanup does not filter by server name unless asked, so retention still counts every
file. File names are still easier to read with one stable name, so `DBBACKUP_HOSTNAME` is set from
`BACKUP_SERVER_NAME`, with `fairdm` as the default.

#### Native dump format, and PostGIS

The connector django-dbbackup picks for the PostGIS engine, `PgDumpGisConnector`, writes plain SQL
and restores it with `psql`. `PgDumpBinaryConnector` writes PostgreSQL's custom format and restores
it with `pg_restore --single-transaction --clean --if-exists`. A custom-format dump carries
`CREATE EXTENSION postgis`, so it restores into an empty database. FairDM sets that connector for
the default database through `DBBACKUP_CONNECTORS`.

`dbrestore` decrypts the file before it runs `pg_restore`, so a wrong private key fails before the
database is touched. `dbbackup --clean` cleans up only after the new backup is written, so a failed
backup removes nothing. Both are tested rather than assumed.

#### Encryption

- **Packages.** `python-gnupg` is a new dependency, and the `gnupg` Debian package goes into the
  runtime image. Debian 13 ships gnupg 2.4.7.
- **The key.** `BACKUP_PUBLIC_KEY` holds an ASCII-armoured public key. It is an environment variable
  rather than a mounted file, because every hosting choice has environment variables and not every
  one mounts files. Docker Compose accepts a quoted multi-line value.
- **The recipient.** django-dbbackup reads `DBBACKUP_GPG_RECIPIENT` when it is imported and passes
  it to `gnupg.GPG()` with the default home. FairDM's backup function imports the key into a keyring
  of its own (`GNUPGHOME` set for the duration of the call, under `DBBACKUP_TMP_DIR`), takes the
  fingerprint that gpg reports, and hands it to django-dbbackup as the recipient for that call. The
  portal configures only the key.
- **Trust.** The keyring holds only the one key the portal supplied, so it is always trusted. In
  5.3.1 the settings module assigns `GPG_ALWAYS_TRUST` and then overwrites it with
  `DBBACKUP_GPG_RECIPIENT` (`settings.py:29-30`), which FairDM never sets. The setting
  `DBBACKUP_GPG_ALWAYS_TRUST` therefore has no effect, and trust is off when the file is encrypted
  (`utils.py:192`). A key just imported into a fresh keyring has unknown trust, and gpg refuses it as
  a recipient. FairDM's backup function sets `dbbackup.settings.GPG_ALWAYS_TRUST = True` alongside
  the recipient for the call, and restores both afterwards.
- **A private key is refused.** A secret-key block also imports as a key that can encrypt. The check
  treats any secret key material in `BACKUP_PUBLIC_KEY` as unusable (`fairdm.E701`), so the portal
  never holds the key that decrypts its own backups.
- **Line breaks.** `BACKUP_PUBLIC_KEY` is read with `multiline=True`, so a value written with `\n`
  escapes on one line works as well as a quoted multi-line value.
- **Restoring.** Decryption uses gpg's default keyring. The developer imports the private key into
  the one-off container that runs the restore. The portal never holds it.
- **The production check.** FairDM imports `BACKUP_PUBLIC_KEY` into a temporary keyring and checks
  for a key that can encrypt. With no key it reports `fairdm.E700`, and with a key that cannot be
  used it reports `fairdm.E701`. Both are tagged `production_critical` and registered as deploy
  checks, like `fairdm.E001`, so `FairDMConfig.ready()` refuses to boot on them.
- **Development.** With no key, backups are written unencrypted.

#### The warning about backups on the database's machine

`fairdm.W700` warns when the backup storage is a `FileSystemStorage`. It is not a deploy check. The
web start runs `migrate`, which runs the non-deploy checks and prints their warnings, so the warning
appears at every start. It is reported only when the resolved environment is production, and it
can be silenced through `SILENCED_SYSTEM_CHECKS`.

#### Storage selection

| Media | Backups go to |
|---|---|
| local | `FileSystemStorage` at `BACKUP_DIR`. The default is `BASE_DIR / "backups"`, and the runtime image sets `/var/lib/fairdm/backups`, which it creates owned by `fairdm` |
| S3 | `S3Boto3Storage` with `location="backups"`, in the media bucket, or in `BACKUP_S3_BUCKET_NAME` when that is set |

The development stack gets a `backups` named volume. Retention is `BACKUP_KEEP`, which defaults to
4 and sets both `DBBACKUP_CLEANUP_KEEP` and `DBBACKUP_CLEANUP_KEEP_MEDIA`.

#### Running the scheduler

The runtime image's start script gains a `beat` mode, `celery --app $CELERY_APP beat`, beside
`worker`. Beat reads the scheduler from settings. The development stack gets a `celerybeat` service,
and the deployment guide shows beat as a service of its own. One beat per portal is required, and
the guide says so.

#### PostgreSQL client tools

FairDM's stack runs `postgis/postgis:17-3.5` (`[tool.fairdm] postgis` in `pyproject.toml`). Debian
13, which `python:3.13-slim` is built on, ships `postgresql-client-17` (17.11), and it goes into the
runtime image. The tests run in the development image, which inherits it, so the backup round trip
is tested where it will run, and CI's development-image build carries it with no change to the
workflow.

### What already exists

- Scheduling, the admin screens, enabling, disabling and "run now": **an installed package**,
  django-celery-beat. No new code.
- Dumping, restoring, archiving media, retention, listing backups, GPG: **an installed package**,
  django-dbbackup. No new code.
- S3 storage: **an installed package**, django-storages, the same backend media already uses.
- Production refusal and warnings: **this repo**, `fairdm/conf/checks.py`, `DeployTags`, and the
  aggregation in `fairdm/apps.py`.
- Seeding rows after migrate: **Django**, the `post_migrate` signal, as `fairdm/portal_roles.py`
  already does for the portal roles.
- Importing a key and reading its fingerprint: **an installed package** once added, python-gnupg.
- Skipping the backup prefix in a media archive: **new code**, a `_explore_storage` override on a
  subclass of django-dbbackup's media backup command. Upstream offers no exclusion option.
- Inspecting the key and handing its keyring, recipient and trust to django-dbbackup for one call:
  **new code**, one class in `fairdm/backups/keys.py`, used by both the check and the backup
  function.
- Two Celery tasks and a `backup` management command that call it: **new code**, thin.
- The `beat` start mode and the `celerybeat` service: **new code**, beside the existing `worker`
  mode and `celeryworker` service.

## The control room

From 035.

Read against `origin/main` at `0b194ab0` and the published packages at these versions:
dj-control-room 1.8.1, dj-control-room-base 1.6.0, dj-redis-panel 0.10.0, dj-cache-panel 0.6.0,
dj-celery-panel 0.6.0, dj-urls-panel 0.5.0, dj-signals-panel 0.6.0.

### Planning notes

#### Use Django Control Room

**Adopted.** It covers the three services every portal runs. It is MIT licensed and declares
support for Django 6.0 and Python 3.9 and later. Its only new dependency is the panel packages
themselves (each needs Django and `dj-control-room-base`, the Redis panel needs `redis`, which
FairDM already installs, and the URL panel needs `requests`). It is self-hosted, and it makes no
request to any outside service except the URL panel's test feature, which FairDM turns off
(below). The project is young (first release February 2026) and mostly the work of one
maintainer. Each panel is a separate small package, so a panel that stops being maintained can be
removed on its own.

### Assumptions checked

- **All six packages declare Django 6.0 support.** Read from their published metadata
  (`Framework :: Django :: 6.0`). The suite run in the first task confirms that they import and
  their pages render under FairDM.
- **The panels render inside FairDM's administration site.** Every panel builds its page context
  from `django.contrib.admin.site.each_context()`. FairDM replaces the default site with
  `CustomAdminSite` through `FairDMAdminSite.default_site`, so `admin.site` is FairDM's own site and
  its header and portal name appear on the panel pages.
- **The panels' admin sidebar entries follow the same permission check as their pages.**
  `BasePanelAdmin.has_module_permission` and `has_view_permission` call the panel's own permission
  check, so an account refused a panel is not shown its entry in the administration index.

### Findings that shape the plan

1. **Each panel reads its own access settings.** `PanelConfig` merges, in order: built-in defaults,
   the panel's own defaults, an override the hub may apply, and the project's
   `DJ_<PANEL>_SETTINGS` dict. The hub's `DJ_CONTROL_ROOM_SETTINGS` governs only the hub's own
   pages. Superuser-only access therefore needs `REQUIRE_SUPERUSER: True` in seven dicts:
   `DJ_CONTROL_ROOM_SETTINGS`, `DJ_CONTROL_ROOM_BASE_SETTINGS` (the base package registers an
   admin entry of its own) and one per panel.
2. **The permission check also requires staff.** `_check_permission` refuses any account without
   `is_staff` before it looks at `is_superuser`. A superuser made by `createsuperuser` is staff, so
   this holds in practice. A superuser with `is_staff` cleared is refused, which is stricter than
   the spec and acceptable. The documentation says so.
3. **FairDM's administration site admits more than staff.** `CustomAdminSite.has_permission` admits
   holders of a rights-carrying portal role who are not staff. The panels' own check refuses them
   (finding 2), so the dashboard does not rely on the site's check.
4. **Panel URLs must sit under `ADMIN_URL`, ahead of `admin.site.urls`.** The admin's catch-all
   would otherwise answer them. FairDM mounts the admin in `fairdm/contrib/admin/urls.py`, which is
   the place for them.
5. **The Redis panel needs its instance named.** It reads `INSTANCES` from
   `DJ_REDIS_PANEL_SETTINGS` and has no default. FairDM points it at `REDIS_URL`. Key editing,
   deletion and expiry changes are per-instance features that default to off, and FairDM leaves
   them off (FR-014).
6. **The URL panel's test feature sends real HTTP requests.** With `ENABLE_TESTING` on (its
   default) it sends a request to an address a user enters, with a blocklist for private ranges.
   That is a request leaving the portal, so FairDM sets `ENABLE_TESTING: False` (FR-013).
7. **The AI-agent interface is off by default** (`MCP_ENABLED: False`) and answers 404. FairDM sets
   nothing for it.
8. **The Celery panel reads from `celery.current_app`** and inspects workers over the broker. With
   no worker it reports none. FairDM's Celery app is configured in `fairdm/conf/celery.py`.
9. **Development-only apps follow an existing pattern.** `fairdm/conf/development.py` appends
   `django_browser_reload` to `INSTALLED_APPS` when `find_spec` finds it. The URL and signal
   panels follow it: development dependencies only, added to `INSTALLED_APPS` when installed. Their URL routes are mounted
   only when the app is installed (`django.apps.apps.is_installed`), so production answers 404.
10. **The hub discovers panels through installed distributions' entry points, not
    `INSTALLED_APPS`** (`registry.py`, `admin_integration.register_panel_admins`). A panel package
    that is installed but not in `INSTALLED_APPS` still gets an admin sidebar entry, whose link
    fails. So the URL and signal panels must not be installed in production at all, which is why
    they are development dependencies. Official panels that are not installed show as cards with
    an install guide; such a card opens nothing in the portal.
12. **Only the Celery workers and queues pages talk to the broker.** The Celery index page makes no
    broker call, so the unreachable-service tests request the workers and queues pages, and the
    Redis panel's instance and key-search pages.
11. **A portal's settings win by assignment.** FairDM's settings are applied by `setup()`, and a
    portal's settings module assigns its own values afterwards, as for every other FairDM setting
    (FR-008).

### What already exists

| Piece | Where the search stopped |
|---|---|
| Dashboard, panels, permission checks, sidebar entries | A maintained package: Django Control Room |
| Superuser-only rule | The package's `REQUIRE_SUPERUSER` setting. Nothing new |
| Read-only Redis | The package's per-instance features, left at their default. Nothing new |
| Development-only apps | This repo: the pattern in `fairdm/conf/development.py` |
| Mounting routes under the admin address | This repo: `fairdm/contrib/admin/urls.py` and `ADMIN_URL` |
| Settings documentation | This repo: `docs/developers/reference/settings.md` |
| Tests for the admin's permission split | This repo: the factories and fixtures used by the existing admin tests |
