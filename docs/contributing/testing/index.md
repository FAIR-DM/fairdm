# Running the tests

What gets a test, how tests are written and structured, and the coverage floors are set out in the
[testing standard](../standards/testing.md). This page covers running the suite.

## Requirements

The suite needs four things on the machine that runs it:

- **PostgreSQL with PostGIS.** The tests run against the database `POSTGRES_DB` names, and
  Django creates its test databases on the same server. The database user needs the right to
  create databases and to create the `postgis` and `pg_trgm` extensions; the `postgres` user of
  the compose file has it. FairDM always uses GeoDjango's PostGIS backend.
- **The GDAL, GEOS and PROJ libraries** that GeoDjango loads when Django starts.
- **`pg_dump` and `pg_restore` of the same major version as the server.** The backup tests in
  `tests/test_backups/` write a real database backup with `pg_dump` and restore it with
  `pg_restore`. `pg_dump` refuses to dump a server newer than itself, so a client one version
  behind fails those tests. The compose file starts PostgreSQL 17 (`postgis/postgis:17-3.5`), so
  you need the version 17 tools: `postgresql-client-17` on Debian and Ubuntu, `brew install
  postgresql@17` on macOS. Check them with `pg_dump --version` and `pg_restore --version`.
  With a server of your own, install the tools that match its major version instead.
- **`gpg`**, which the tests that encrypt and decrypt a backup call.

The development image has all four, and the `Test suite` workflow runs the suite in that image,
built from the branch, against a PostGIS service container. Docker is all that running the suite
the same way needs:

```bash
docker compose up -d postgres redis
docker compose run --rm --no-deps django sh -c "uv sync --locked && pytest"
```

To run it on your own machine instead, install the four things above (the libraries are covered
in [Run FairDM outside Docker](../run-fairdm-outside-docker.md)), start the databases with
`docker compose up -d postgres redis`, and install the development dependencies with:

```bash
uv sync
```

### Environment variables

The tests read the database from the same variables as a development portal. `pytest` sets
`DJANGO_ENV=development`, so `stack.development.env` supplies the values the compose file
publishes on `localhost`, and a variable already set in your shell takes precedence over the
file.

| Variable | What it does | Default |
| --- | --- | --- |
| `DATABASE_URL` | The whole connection as a URL. When set, it replaces the `POSTGRES_*` variables. | Not set |
| `POSTGRES_HOST` | The database server's host. | `localhost` in `stack.development.env` |
| `POSTGRES_PORT` | Its port. | `5432` |
| `POSTGRES_USER` | The database user. | `postgres` |
| `POSTGRES_PASSWORD` | The user's password. | `postgres` in `stack.development.env` |
| `POSTGRES_DB` | The database name. The tests create their own test databases beside it. | `fairdm` in `stack.development.env` |
| `GDAL_LIBRARY_PATH`, `GEOS_LIBRARY_PATH` | The full path to each library, for when Django cannot find it. | Not set: the system library path is searched |
| `CI` | When `true`, a missing browser fails the browser tests instead of skipping them. | Not set |

To point the suite at a PostGIS server of your own:

```bash
export POSTGRES_HOST=db.example.org POSTGRES_USER=fairdm POSTGRES_PASSWORD=secret POSTGRES_DB=fairdm
uv run pytest
```

## Running

```bash
uv run pytest                                    # everything: tests/ and demo/tests/
uv run pytest tests/test_core/test_project/      # one area
uv run pytest tests/test_core/test_project/test_models.py::TestProjectModel   # one class
```

Tests mirror the source tree, so the tests for `fairdm/core/project/models.py` are in
`tests/test_core/test_project/test_models.py`. The reference application's own tests are in
`demo/tests/`.

The default options in `pyproject.toml` run the suite in parallel, one worker per core, with each
class or module kept on one worker. Add `-n0` to run serially, which is easier to read when
debugging a single test.

## Browser tests

The tests in `tests/test_browser/` drive a real Chromium through Playwright. Chromium is not
part of `uv sync`, so a machine without it **skips** them: a run shows them as skipped, and
the rest of the suite is unaffected. In CI a missing browser is a **failure** (the `CI`
environment variable is `true`), so the checks page never shows a skip as a pass. The `Test
suite` workflow installs it with `playwright install --with-deps chromium`.

The development image has no Chromium and lacks the system libraries it needs, so a run
there skips the browser tests, or with `CI=true` fails them. To run them in the image,
install the browser and its libraries in the same container as `pytest`. Installing system
libraries needs root, as it does in the workflow, so give that run an environment of its own
rather than the `venv` volume, whose files belong to the image's user:

```bash
docker compose up -d postgres redis
docker compose run --rm --no-deps --user root -e UV_PROJECT_ENVIRONMENT=/tmp/venv django sh -c \
    "uv sync --locked && uv run playwright install --with-deps chromium && uv run pytest -m e2e"
```

Nothing survives the container, so the environment and the browser are installed again on
every run. On your own machine install it once, after `uv sync`:

```bash
uv run playwright install --with-deps chromium    # --with-deps installs system libraries, and needs sudo on Linux
uv run pytest -m e2e                              # only the browser tests
```

`--with-deps` is for Linux. On macOS and Windows, `uv run playwright install chromium` is enough.

## The test database

The suite builds its database straight from the models (`--no-migrations`) and keeps it between
runs (`--reuse-db`). Each run starts by checking that every column and index the models
declare is in the kept database, and rebuilds the database when one is missing, so a model change
needs no flag. It then empties every table and writes the seed data again, so rows a stopped run
left behind never reach the next one. Add `--create-db` to rebuild the database from scratch
regardless.

`tests/test_smoke.py` is the exception: it runs the real migrations, so a model change without a
migration fails there. It creates two empty databases on the same server for this and drops them
afterwards, so the database user needs the right to create databases.

## Coverage

```bash
uv run pytest --cov --cov-report=term-missing
uv run pytest --cov --cov-report=html            # report in htmlcov/
```

Coverage is measured on the `fairdm` package, with branches, and not on templates, migrations or
the tests themselves. `codecov.yml` sets the floors a pull request must meet: **90% for the
whole package and 85% for the lines the pull request changes**, each with 1% of tolerance.
The `Test suite` workflow runs `pytest --cov=fairdm --cov-report=xml` and uploads the report
from its Python 3.13 run to Codecov.

## Checking the images

Every pull request runs the `Image` workflow. It builds the runtime image, the development image and
the demo portal on top of them, with the portal template's `template/Dockerfile`, then runs
`docker/smoke-test.sh` against all three. A change to `docker/`, to the system libraries FairDM
needs, or to the code that starts the portal can fail it, even when every test passes. It publishes
nothing.

Its `Portal template` job runs `docker/portal-template-test.sh`. The script generates a portal from
the template in the checkout, installs the checkout's FairDM into it as a wheel, builds its
production image and starts the template's production stack with the bundled SeaweedFS as its
bucket. It then checks that the proxy serves the portal over HTTPS and redirects plain HTTP, that
one worker and exactly one beat run, that `check --deploy` finds no error, and that an uploaded file
and an encrypted backup land in the bucket. A change to `template/` or to what a new portal needs
can fail it. To run it on your machine, where ports 80 and 443 are often taken:

```bash
HTTP_PORT=8080 HTTPS_PORT=8443 docker/portal-template-test.sh
```

It builds on the published base images of the version `[tool.fairdm.platform]` declares unless
given two others, as the workflow gives it the images it has just built.

## Releasing the images

The images have a version of their own, separate from FairDM's, and are released when the
image changes: a new Python, new system libraries, a new uv, or a change to the start sequence. A
release that only picks up security updates from the base system is a patch release.

Every Monday a scheduled run of **Image Release** makes that patch release by itself. It
rebuilds both images from the newest base images without the layer cache, so the base
system's security updates reach portals without waiting for a change here. The `Image`
workflow scans the runtime image, and a CRITICAL or HIGH vulnerability that has a fixed
package fails it, so no release is published with one.

To release, open the repository's *Actions* tab, choose **Image Release**, and run it on `main`
with a bump: `patch`, `minor`, `major`, or an explicit version such as `1.0.0`. The run works out
the next version from the `image-v<version>` tags, builds and checks both images the way the
`Image` workflow does, publishes `ghcr.io/fair-dm/fairdm:<version>` and `:<version>-dev`, and
creates the `image-v<version>` tag with a GitHub release listing the changes under `docker/`.
Nothing is published and no release is created unless every check passes. A run that stopped after
publishing is completed by running it again.

| Change | Bump |
| --- | --- |
| A new Python version, different paths or user, a changed start command | `major` |
| A new system library or tool, a new start-sequence feature | `minor` |
| A rebuild for security updates, a fix that changes no behaviour | `patch` |

When a FairDM change needs something only a newer image has, release the image first and say in
FairDM's changelog which image version the change needs.

After a release, set `image` under `[tool.fairdm.platform]` in `pyproject.toml` to the new version.
That table is what a portal that installs FairDM runs on: the image version, and the
`postgis/postgis` tag FairDM is tested against. The `Test suite` and `Image` workflows read the
PostGIS tag from it, so a new database version is a change to the table, and to
`docker-compose.yml`, which cannot read it.

Publishing pushes to `ghcr.io/fair-dm/fairdm`. That package was first created by another
repository, so before the first release an organisation owner gives this repository the Write role
under the package's *Manage Actions access* settings. Until then the publish step is refused by the
registry, and nothing is released.

To run the same check on your machine, build the three images, start PostGIS and Redis on a network
of their own, and run the script on that network:

```bash
docker build -f docker/Dockerfile --target runtime -t fairdm-base:local .
docker build -f docker/Dockerfile --target development -t fairdm-base:local-dev .
docker build -f template/Dockerfile --build-arg FAIRDM_IMAGE=fairdm-base \
    --build-arg FAIRDM_IMAGE_VERSION=local -t fairdm-demo:local .

docker network create fairdm-smoke
docker run -d --name fairdm-smoke-db --network fairdm-smoke -e POSTGRES_PASSWORD=postgres \
    -e POSTGRES_DB=fairdm postgis/postgis:17-3.5
docker run -d --name fairdm-smoke-redis --network fairdm-smoke valkey/valkey:8
SMOKE_NETWORK=fairdm-smoke SMOKE_DB_HOST=fairdm-smoke-db \
    SMOKE_REDIS_URL=redis://fairdm-smoke-redis:6379/0 \
    docker/smoke-test.sh fairdm-base:local fairdm-base:local-dev fairdm-demo:local
```

The script prints one line per check and stops at the first failure. It needs an empty database, so
remove and recreate `fairdm-smoke-db` before running it again. Remove the containers and the
network when you are done:

```bash
docker rm -f fairdm-smoke-db fairdm-smoke-redis
docker network rm fairdm-smoke
```
