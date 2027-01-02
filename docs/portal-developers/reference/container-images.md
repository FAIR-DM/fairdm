# Container images

FairDM publishes a runtime image and a development image, and every portal builds on them.

The two base images carry the tags below, the system packages and settings each holds, the variables and commands the containers read, the start sequence, and the record of the image and database versions that FairDM declares.

## The images

Both images are built from `docker/Dockerfile` in the FairDM repository. Neither contains FairDM or any portal code. A portal installs its own locked dependencies, FairDM among them.

| | Runtime image | Development image |
| --- | --- | --- |
| Dockerfile target | `runtime` | `development` |
| Registry name | `ghcr.io/fair-dm/fairdm:<image version>` | `ghcr.io/fair-dm/fairdm:<image version>-dev` |
| Built from | `python:3.13-slim` | The runtime image |
| Added system packages | `gnupg`, `libgdal36`, `libpq5`, `postgresql-client-17`, `tini` | `build-essential`, `libpq-dev`, `git` |
| `DJANGO_ENV` | `production` | `development` |
| Used for | Running a portal | Installing a portal's dependencies, and running a portal on your own machine |

Both images are published for `linux/amd64`. GDAL, GEOS and PROJ come with `libgdal36`, the library without the command-line tools, and are found without `GDAL_LIBRARY_PATH` or `GEOS_LIBRARY_PATH`.

`<image version>` is a three-part version such as `1.0.0`. It is the version of the images and not of FairDM. There is no `latest` tag, and a published tag is never replaced. A release is also recorded as the Git tag and GitHub release `image-v<image version>`.

## What is in an image

| Item | Value |
| --- | --- |
| Working directory | `/app` |
| Python environment | `/opt/venv`, first on `PATH` |
| User | `fairdm`, user id 1000, group id 1000 |
| Directories created | `/app/static`, `/app/media` and `/var/lib/fairdm/backups`, owned by `fairdm`, and `/opt/venv` and `/docker-entrypoint.d`, owned by root |
| Ownership | `fairdm` owns only what a running portal writes: the collected static files, the uploaded media and the backups. A portal that copies its own `media` directory into `/app` replaces the media directory's owner with root, which does not matter while its files are in the S3 bucket. `/app`, `/opt/venv` and `/docker-entrypoint.d` belong to root, so the running portal cannot change its own code, environment or start steps. The development image gives `/app` and `/opt/venv` to `fairdm`, because `uv sync` installs into them |
| Health check | Requests `/` on `$PORT` every 30 seconds, with `DJANGO_SITE_DOMAIN` as the host name and `X-Forwarded-Proto: https`. It is meaningful for the `web` command only. A container that runs `worker` or `beat` disables it with `healthcheck: {disable: true}`, as the compose files do |
| Backup tools | `pg_dump` and `pg_restore` of PostgreSQL 17, which write and read the database backups, and `gpg`, which encrypts them to `BACKUP_PUBLIC_KEY` |
| Package manager | uv 0.11, copied from `ghcr.io/astral-sh/uv:0.11` |
| Exposed port | `8000` |
| Entrypoint | `tini -- fairdm-entrypoint`. `tini` is the init process, so it reaps the processes the portal leaves behind and passes stop signals on |
| Default command | `web` |

The images carry these OCI labels: `org.opencontainers.image.title`, `description`, `source`, `licenses` (`MIT`) and `version`. The `version` label takes the `VERSION` build argument, which defaults to `dev`.

## Environment variables the image sets

| Variable | Value | Notes |
| --- | --- | --- |
| `DJANGO_ENV` | `production` in the runtime image, `development` in the development image | Picks the settings, through the [`DJANGO_ENV`](settings.md#django_env) setting |
| `DJANGO_SETTINGS_MODULE` | `config.settings` | Set another value in a portal whose settings module is elsewhere |
| `PORT` | `8000` | gunicorn listens on `0.0.0.0:$PORT` |
| `BACKUP_DIR` | `/var/lib/fairdm/backups` | Where the development image writes its backups. A production portal writes them to the S3 bucket. The [`BACKUP_DIR` setting](settings.md#backup_dir) reads it. |
| `UV_PROJECT_ENVIRONMENT` | `/opt/venv` | Keeps the environment outside `/app`, so a source tree mounted at `/app` never hides it |
| `UV_LINK_MODE` | `copy` | |
| `UV_PYTHON_DOWNLOADS` | `never` | uv uses the image's Python |
| `PATH` | `/opt/venv/bin:$PATH` | |
| `PYTHONUNBUFFERED` | `1` | |
| `PYTHONDONTWRITEBYTECODE` | `1` | |

## Environment variables the entrypoint reads

| Variable | Default | What it does |
| --- | --- | --- |
| `FAIRDM_START_DIR` | `/docker-entrypoint.d` | The directory the `web` command takes [start steps](#start-steps) from |
| `WSGI_APP` | `config.wsgi:application` | The WSGI application gunicorn serves |
| `CELERY_APP` | `fairdm.conf.celery` | The application the `worker` and `beat` commands run. Celery finds the Celery instance in that module. |
| `PORT` | `8000` | Read by gunicorn for its address |

## Variables a production portal needs

The `web` command starts the portal on the production baseline, so [the production checks](../../administrators/reference/configuration-checks.md) apply. These variables are the ones the checks require.

| Variable | Required | Notes |
| --- | --- | --- |
| [`DJANGO_SECRET_KEY`](settings.md#django_secret_key) | Yes | At least 50 characters, with no default |
| [`DJANGO_SITE_DOMAIN`](settings.md#django_site_domain) | Yes, or `DJANGO_ALLOWED_HOSTS` | Added to `ALLOWED_HOSTS` |
| [`DJANGO_ALLOWED_HOSTS`](settings.md#django_allowed_hosts) | No | A comma-separated list of further hosts |
| [`DJANGO_SITE_NAME`](settings.md#django_site_name) | Yes | The portal's name. The default, "FairDM Demo", is refused |
| [`POSTGRES_HOST`](settings.md#postgres_host), [`POSTGRES_DB`](settings.md#postgres_db), [`POSTGRES_USER`](settings.md#postgres_user), [`POSTGRES_PASSWORD`](settings.md#postgres_password) | Yes, or `DATABASE_URL` | [`POSTGRES_PORT`](settings.md#postgres_port) defaults to `5432` |
| [`DATABASE_URL`](settings.md#database_url) | Yes, or the `POSTGRES_*` variables | |
| [`REDIS_URL`](settings.md#redis_url) | Yes | The cache, on its database, and the Celery broker and results, on databases `1` and `2`. [`CELERY_BROKER_URL`](settings.md#celery_broker_url) and [`CELERY_RESULT_BACKEND`](settings.md#celery_result_backend) take their place when set |
| [`NUM_PROXIES`](settings.md#num_proxies) | Yes | The number of proxies in front of the portal, `0` for none |
| [`BACKUP_PUBLIC_KEY`](settings.md#backup_public_key) | Yes | The public key backups are encrypted to |
| [`EMAIL_HOST`](settings.md#email_host) | Yes, unless `EMAIL_BACKEND` sends without one | The mail server. [`EMAIL_PORT`](settings.md#email_port) defaults to `587` and [`EMAIL_USE_TLS`](settings.md#email_use_tls) to `True`. Set [`EMAIL_HOST_USER`](settings.md#email_host_user) and [`EMAIL_HOST_PASSWORD`](settings.md#email_host_password) as the server needs |
| [`DJANGO_DEFAULT_FROM_EMAIL`](settings.md#django_default_from_email) | No | The sender address of the portal's email, `noreply@` the site domain when unset |
| [`S3_BUCKET_NAME`](settings.md#s3_bucket_name) | Yes | The bucket that holds uploaded files and backups |
| [`S3_ACCESS_KEY_ID`](settings.md#s3_access_key_id), [`S3_SECRET_ACCESS_KEY`](settings.md#s3_secret_access_key) | Yes, unless the server supplies credentials another way | The key the portal reads and writes the bucket with |
| [`S3_ENDPOINT_URL`](settings.md#s3_endpoint_url) | For a provider other than AWS | The address of the provider's S3 service |

## Commands

The first argument of `docker run` after the image name selects what the container does.

| Command | What it runs |
| --- | --- |
| `web` (the default) | The [start sequence](#start-sequence), ending in gunicorn |
| `worker [arguments]` | `celery --app $CELERY_APP worker` with the arguments you give. It runs no migration and no start step. |
| `beat [arguments]` | `celery --app $CELERY_APP beat` with the arguments you give. It runs no migration and no start step. Run one beat for each portal. It sends the scheduled tasks, such as the weekly backups, to the workers. |
| Anything else | The command as given, with no start sequence and no start checks. `python manage.py shell` and a Compose `command:` line work without a wrapper. A container that serves the portal with another command, such as `gunicorn` or `uvicorn` given directly, must run `python manage.py fairdm_start_checks` itself after `migrate` and before it serves. |

The portal template's production stack runs the worker and the scheduler from the portal's own image:

```{literalinclude} ../../../template/compose.production.yaml
:language: yaml
:caption: compose.production.yaml
:start-at: "  worker:"
:end-before: "  postgres:"
```

## Start sequence

The `web` command runs these steps in this order. It stops at the first one that fails and exits with that step's status, and gunicorn does not start.

1. `python manage.py migrate_locked`, which runs `migrate --noinput` while holding a PostgreSQL advisory lock, so web containers that start together migrate one at a time
2. `python manage.py fairdm_start_checks`, the [start checks](../../administrators/reference/configuration-checks.md) that read the database or run `gpg`
3. `python manage.py collectstatic --noinput`
4. Each [start step](#start-steps), one at a time
5. `gunicorn $WSGI_APP`, started with `exec`

Static files are collected when the container starts, so settings that arrive through the environment apply to them.

## Start steps

A start step is a file in the start directory, `/docker-entrypoint.d` unless `FAIRDM_START_DIR` names another.

| Rule | Behaviour |
| --- | --- |
| Which files | Every regular file in the directory |
| Order | The order of the file names. Prefix the names with numbers to choose it. |
| A file that is not executable | Skipped, with `skipping <path>: not executable` on standard error |
| A missing or empty directory | The sequence runs with no start steps |
| A step that exits with a non-zero status | The start stops with that status |
| User, directory and environment | The user `fairdm`, in `/app`, with the container's environment |
| A directory the `fairdm` user cannot read | Treated as empty, so no step runs |

The `worker`, `beat` and any other command run no start steps. A portal adds a step by following [Add a start step to a container](../how-to/add-a-start-step-to-a-container.md).

```bash
docker run --rm --publish 127.0.0.1:8000:8000 --env-file /etc/sediment-portal/portal.env sediment-portal
```

The port is published on `127.0.0.1` so that only a proxy on the same machine reaches it. The portal trusts the `X-Forwarded-Proto` header, which anyone who reaches the port directly could set.

## Portal image build arguments

The `Dockerfile` of the [portal template](../tutorial/1-create-your-portal.md) builds a portal's production image on the base images. Every portal generated from the template has it at its root.

| Build argument | Default | What it does |
| --- | --- | --- |
| `FAIRDM_IMAGE` | `ghcr.io/fair-dm/fairdm` | The registry name of the base images |
| `FAIRDM_IMAGE_VERSION` | The `image` version in `[tool.fairdm.platform]` of the FairDM release the template came from | The image version to build on. `copier update` moves it with FairDM. |

The build installs the locked dependencies with `uv sync --locked --no-dev` on the development image, then copies the environment and the portal's code onto the runtime image. It needs a `pyproject.toml`, a `uv.lock` and a `README.md` in the portal's root.

```bash
docker build -t sediment-portal .
docker build --build-arg FAIRDM_IMAGE_VERSION=1.1.0 -t sediment-portal .  # another image version
```

## `[tool.fairdm.platform]`

FairDM records the image and the database it is tested on in its `pyproject.toml`:

```{literalinclude} ../../../pyproject.toml
:language: toml
:caption: pyproject.toml
:start-at: "[tool.fairdm.platform]"
:end-at: "postgis = "
```

| Key | Type | What it holds |
| --- | --- | --- |
| `image` | `str` | The image version FairDM is tested on, a version of the images described on this page |
| `postgis` | `str` | The tag of the `postgis/postgis` image FairDM is tested against |

A portal reads the table at the FairDM release or commit it pins and uses the image version and the PostGIS tag that it declares. FairDM's own workflows read `postgis` from the table.
