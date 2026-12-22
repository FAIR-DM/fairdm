# Deployment

A portal goes into production as a container image built on the base images FairDM publishes. The image holds the portal's code and its locked dependencies, and its configuration arrives from the environment when it starts.

This guide builds on [settings](settings.md), which explains the production checks a live portal must pass. It builds the sediment portal's image, starts it with a worker and a scheduler beside it, and explains how the base images are versioned. The portal needs a PostGIS database, a Redis server, an S3 bucket and a reverse proxy that ends TLS, all of which it reaches over the network.

## The base images

FairDM publishes two images, built from `docker/Dockerfile` in its repository:

| | Runtime image | Development image |
| --- | --- | --- |
| Name | `ghcr.io/fair-dm/fairdm:<version>` | `ghcr.io/fair-dm/fairdm:<version>-dev` |
| Adds | Python, uv, the PostgreSQL client and GDAL | A compiler, the PostgreSQL headers and git |
| `DJANGO_ENV` | `production` | `development` |
| For | Running a portal | Installing its dependencies, and developing |

Neither holds FairDM or any portal code. A portal pins FairDM in its own lock file, often to a Git commit, and installs it into the image. The images hold what FairDM needs wherever Django starts, such as the GDAL, GEOS and PROJ libraries that [PostGIS support depends on](../../adr/0031-portals-run-on-postgis.md).

### Which version to use

The image version is not FairDM's version. The FairDM a portal installs names the image it is tested on, and the PostGIS tag it is tested against, in its `pyproject.toml`:

```{literalinclude} ../../../pyproject.toml
:language: toml
:start-at: [tool.fairdm.platform]
:end-at: postgis =
```

Read the table at the FairDM release or commit the portal pins, build on that image and run the database from `postgis/postgis` with that tag. When the portal moves to a newer FairDM, move the image and the database in the same change. [ADR 0036](../../adr/0036-fairdm-declares-the-image-and-database-a-portal-runs-on.md) records why FairDM names them.

The images change far less often than FairDM does, a few times a year, when Python, a system library or the start sequence changes. A new major version changes something a portal may have to adapt to, such as the Python version or the start command. A minor version adds something, such as a system library, and a patch release changes nothing a portal relies on, such as a rebuild for security updates. There is no `latest` tag, and a published tag is never replaced, so a portal's image changes only when its own Dockerfile does.

## Building the image

FairDM ships a Dockerfile for a portal. Copy it to the root of the portal's repository:

```{literalinclude} ../../../docker/portal.Dockerfile
:language: dockerfile
:caption: Dockerfile
:start-at: ARG FAIRDM_IMAGE=
```

It installs the locked dependencies on the development image, which has a compiler and git, then copies them and the portal's code onto the runtime image, which has neither. It copies `README.md` because the `hatchling` build backend reads it, so leave that out if your build backend doesn't. Build it with the image version from FairDM's table:

```bash
docker build --build-arg FAIRDM_IMAGE_VERSION=1.0.0 -t sediment-portal .
```

The Dockerfile copies the whole repository, and anyone who can pull the image can read every file in it. A `.dockerignore` beside it keeps environment files, the Git history and local uploads out:

```{literalinclude} ../example/.dockerignore
:language: text
:caption: .dockerignore
```

The image carries no settings and no secrets. Static files are collected when the container starts, not when the image is built, so settings from the environment apply to them too.

## Starting the portal

The configuration goes in a file outside the repository, such as `/etc/sediment-portal/portal.env`, with one variable on each line:

```text
DJANGO_SECRET_KEY=<at least 50 random characters>
DJANGO_SITE_DOMAIN=cores.example.org
DATABASE_URL=postgis://<user>:<password>@<database host>:5432/<database>
REDIS_URL=redis://<redis host>:6379/0
NUM_PROXIES=1
BACKUP_PUBLIC_KEY=<the armoured public key on one line, with \n for each line break>
S3_BUCKET_NAME=<bucket>
S3_ACCESS_KEY_ID=<access key>
S3_SECRET_ACCESS_KEY=<secret key>
S3_ENDPOINT_URL=<the provider's S3 address, left out for AWS>
EMAIL_HOST=<mail server>
EMAIL_HOST_USER=<mail server user>
EMAIL_HOST_PASSWORD=<mail server password>
```

The portal refuses to start in production without these. It needs `NUM_PROXIES` to count API callers by an address they can't forge, as [the API guide explains](the-api.md#how-callers-are-limited), and email because sign-up, address confirmation and password reset all send it. [Backing up a portal](../how-to/settings-and-deployment/back-up-a-portal.md) shows how to make the backup key. The [container images reference](../../framework/reference/settings-and-deployment/container-images.md#variables-a-production-portal-needs) lists every variable the checks require.

Start the container, and point the reverse proxy at its port 8000:

```bash
docker run --rm --publish 8000:8000 --env-file /etc/sediment-portal/portal.env sediment-portal
```

The container applies the migrations, collects the static files, runs any start steps and serves the portal with gunicorn. If a step fails, the container stops with that step's exit status and a line that names what is missing. To check the configuration without starting the server, run `python manage.py check --deploy` in the same image with the same file.

:::{admonition} The proxy must say the request was secure
:class: warning

The portal redirects plain HTTP to HTTPS, and trusts the `X-Forwarded-Proto` header for the scheme the visitor used. A proxy that ends TLS must set that header, or every request is redirected and no page is ever served.
:::

### Files and static files

The container serves its static files itself. Uploaded files and backups go to the S3 bucket, so replacing the container loses neither. Each uploaded file's address points at the bucket, and the visitor's browser fetches it from there, so a store that runs beside the portal, such as SeaweedFS, must be reachable from outside at its `S3_ENDPOINT_URL`. A portal that kept its files on a volume [moves them to S3](../how-to/settings-and-deployment/move-a-portals-files-and-backups-to-s3.md).

Collecting the static files fails if a stylesheet points at a file that isn't there, or if a module calls `static()` as it is imported, because each file is stored under a name with a hash of its contents.

## The worker and the scheduler

Backups and other scheduled work run as Celery tasks, so a live portal needs a worker and Celery beat, the process that sends tasks on their schedule. Both run from the same image and environment file as the web container:

```{literalinclude} ../example/compose.yaml
:language: yaml
:caption: compose.yaml
```

The image's entrypoint takes `web`, the default, `worker` or `beat`, and passes the rest of the command to Celery. The worker finds the Celery app in the portal's `config` package, which exposes FairDM's:

```{literalinclude} ../example/config/__init__.py
:language: python
:caption: config/__init__.py
:start-at: from fairdm
```

Set `CELERY_APP` if the app is elsewhere, and `WSGI_APP` if the WSGI application isn't `config.wsgi:application`. [Running a background worker](../how-to/settings-and-deployment/run-a-background-worker-in-a-container.md) covers a worker for the portal's own tasks.

:::{admonition} One scheduler for each portal
:class: warning

Run a single `beat` service. A second one sends every scheduled task twice, so every backup runs twice.
:::

A worker builds the archive of uploaded files on its own disk before it sends it to the bucket, so give it free disk of about twice the size of the files. To run work of the portal's own before the server starts, such as loading its vocabularies, [add a start step](../how-to/settings-and-deployment/add-a-start-step-to-a-container.md). The [container images reference](../../framework/reference/settings-and-deployment/container-images.md) lists the commands, the start sequence and every variable the entrypoint reads.
