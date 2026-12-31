# Deployment

A portal goes into production with the stack it was generated with: its published image behind Traefik, with a worker, a scheduler, PostGIS and Valkey, on one server. The portal's configuration arrives from an environment file on that server.

This guide builds on [settings](settings.md), which explains the production checks a live portal must pass. A real portal starts from the [portal template](../tutorial/1-create-your-portal.md), which writes the stack, the Dockerfile and the workflow that publishes the image. The sediment portal was generated that way, with the package `sediments` and the domain `cores.example.org`. This guide puts it on a server, explains the images it runs on, and deploys new versions.

## The production stack

The stack is `compose.production.yaml`, at the root of every portal the template generates. Its first two services are the proxy and the portal:

```{literalinclude} ../../../template/compose.production.yaml
:language: yaml
:caption: compose.production.yaml
:start-at: "  traefik:"
:end-before: "  # The worker and beat"
```

Traefik finds the `django` service through its labels, gets its certificate from Let's Encrypt and sends plain HTTP to HTTPS. It routes to `django` only once its health check passes, which the first start allows five minutes for while the database is migrated. `worker` and `beat` run the same image, and `postgres` and `redis` keep their data on volumes. The server pulls the image and never builds it.

The portal's own repository builds the image. Every push to `main` publishes `ghcr.io/<owner>/sediments:main`, and a tag `v<version>` publishes `ghcr.io/<owner>/sediments:<version>`.

## Putting it on GitHub

Every push to the portal's repository starts its workflows: lint and format checks, a security scan and a package build, the tests on the development image beside PostGIS, and a build of the production image. A push to `main` publishes the image to `ghcr.io/<owner>/sediments`, which the production server pulls. The [last part of the tutorial](../tutorial/7-deploy-it.md#publish-the-image) pushes the sediment portal and waits for that image.

## Putting it on a server

The server needs Docker with Compose 2.24 or later, ports 80 and 443 open to the internet and a DNS record for `cores.example.org`. The portal also needs an S3 bucket with its keys, a mail server and a key to encrypt backups to, which [backing up a portal](../how-to/back-up-a-portal.md#encrypt-the-backups) makes. The [tutorial's last part](../tutorial/7-deploy-it.md) takes the sediment portal through its first deployment in order, with the bundled SeaweedFS as its bucket. This section explains what the server holds.

The stack and its settings are two files, `compose.production.yaml` and `.env`. The server keeps them in a folder of its own, and `.env` is written from the repository's `.env.example`. The template has filled in the domain, the image and the rest from its answers, and every value in angle brackets is yours to fill in:

```text
COMPOSE_FILE=compose.production.yaml
PORTAL_IMAGE=ghcr.io/<owner>/sediments
PORTAL_IMAGE_TAG=main
DJANGO_SITE_DOMAIN=cores.example.org
DJANGO_SECRET_KEY=<at least 50 random characters>
NUM_PROXIES=1
POSTGRES_PASSWORD=<a long random password>
S3_BUCKET_NAME=sediments
S3_ACCESS_KEY_ID=<access key>
S3_SECRET_ACCESS_KEY=<secret key>
S3_ENDPOINT_URL=<the provider's S3 address, left empty for AWS>
BACKUP_PUBLIC_KEY=<the public key on one line, with \n for each line break>
EMAIL_HOST=<mail server>
EMAIL_HOST_USER=<mail server user>
EMAIL_HOST_PASSWORD=<mail server password>
```

`openssl rand -hex 32` gives a secret key or a password of letters and digits. `COMPOSE_FILE` names the stack, so the commands on the server need no `-f`. `NUM_PROXIES` is `1` because Traefik is the one proxy in front of the portal, which is how the API [counts callers by an address they can't fake](the-api.md#how-callers-are-limited). Set `SENTRY_DSN` to send errors to Sentry. Every other variable the portal reads is [an environment variable in the settings reference](../reference/settings.md#environment-variables), with its default.

If the repository is private, so is its image, and the server signs in to the registry with a [personal access token](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry#authenticating-with-a-personal-access-token-classic) that can read packages. The first start of the stack waits for `django` to be healthy before the worker and the scheduler start, because `django` migrates the database.

A new database needs three commands, run with `docker compose exec django python manage.py`. `sync_vocabularies` loads the controlled vocabularies and `seed_licenses` adds the licences a dataset can carry. `createsuperuser` makes the first administrator. `check --deploy` exits with `0` when every [configuration check](../../administrators/reference/configuration-checks.md) passes.

The portal then answers at `https://cores.example.org`, and plain HTTP is redirected there. A `django` container that refuses to start names what is missing in its log, such as a production check it fails.

:::{admonition} A `$` in a value needs doubling
:class: warning

Compose reads `$` in `.env` as the start of a variable. Write `$$` for each `$` in a password or key, or choose values without one.
:::

### When each step runs

| Step | When |
| --- | --- |
| `migrate`, the start checks and `collectstatic` | On every start of the `django` container, by itself |
| `sync_vocabularies` | On a new database, and after each update of FairDM, which may bring new vocabulary releases. Safe to repeat |
| `seed_licenses` | On a new database, and after each update of FairDM. A licence you edited is left as it is |
| `createsuperuser` | Once, for the first administrator |

A step that should run on every start becomes a [start step](../how-to/add-a-start-step-to-a-container.md) instead.

The start checks are `python manage.py fairdm_start_checks`. They read the database and run `gpg`, so the image runs them once, after `migrate`, and they ignore `SILENCED_SYSTEM_CHECKS`. A portal that does not start from FairDM's image runs the same command after `migrate` and before it starts serving. `python manage.py check --deploy --tag web_start` runs them on demand.

## Files and backups

Uploaded files and backups go to the bucket, the backups under `backups/`, so a replaced container or a lost server loses neither. Each uploaded file's address points at the bucket, and the visitor's browser fetches it from there. A portal that kept its files on a volume [moves them to S3](../how-to/move-a-portals-files-and-backups-to-s3.md).

A group with no S3 provider runs the bundled SeaweedFS as its bucket. It needs a second DNS record for the domain its files are served at, and these values in `.env`, with a bucket name and keys you choose:

```text
COMPOSE_PROFILES=seaweedfs
S3_DOMAIN=files.cores.example.org
S3_ENDPOINT_URL=https://files.cores.example.org
S3_ACCESS_KEY_ID=<a random string>
S3_SECRET_ACCESS_KEY=<a long random string>
```

SeaweedFS takes the keys as its own, creates the bucket on the first upload and refuses to start without both keys. Traefik serves it at `S3_DOMAIN` with a certificate of its own. Inside the stack that name is Traefik's, so the portal reaches the bucket at the same address without its requests leaving the server.

The container serves its static files itself. Collecting them fails if a stylesheet points at a file that isn't there, or if a module calls `static()` as it is imported, because each file is stored under a name with a hash of its contents.

## The worker and the scheduler

Backups and other scheduled work run as Celery tasks, so the stack runs a worker and Celery beat, the process that sends tasks on their schedule:

```{literalinclude} ../../../template/compose.production.yaml
:language: yaml
:caption: compose.production.yaml
:start-at: "  # The worker and beat"
:end-before: "  postgres:"
```

The image's entrypoint takes `web`, the default, `worker` or `beat`, and passes the rest of the command to Celery. Both wait for `django`, which migrates the database before it is healthy. They find the Celery app in the portal's `config` package, which exposes FairDM's:

```{literalinclude} ../example/config/__init__.py
:language: python
:caption: config/__init__.py
:start-at: from fairdm
```

Set `CELERY_APP` if the app is elsewhere, and `WSGI_APP` if the WSGI application isn't `config.wsgi:application`. A worker builds the archive of uploaded files on its own disk before it sends it to the bucket, so give the server free disk of about twice the size of the files. [Running a background worker](../how-to/run-a-background-worker-in-a-container.md) adds a task of the portal's own.

:::{admonition} One scheduler for each portal
:class: warning

Run a single `beat` service. A second one sends every scheduled task twice, so every backup runs twice.
:::

## New versions

Every push to `main` publishes a new image under the tag `main`. Pull it and recreate the containers that run it:

```bash
docker compose pull
docker compose up --detach
```

To run a fixed release, push a tag `v<version>` in the repository and set `PORTAL_IMAGE_TAG=<version>` in `.env`. When the new version moves FairDM, run `sync_vocabularies` and `seed_licenses` again once it starts, the last steps of [updating a portal to a newer FairDM](../how-to/update-a-portal-to-a-newer-fairdm.md).

Each service keeps its own log, as in `docker compose logs --tail 200 django`, `worker` or `beat`, with `--follow` to watch new lines. `docker compose logs traefik` shows why a certificate wasn't issued, most often a DNS record that doesn't yet point at the server.

## The image

The template's `Dockerfile` builds the image on the base images FairDM publishes:

```{literalinclude} ../../../template/Dockerfile
:language: dockerfile
:caption: Dockerfile
:start-at: ARG FAIRDM_IMAGE=
```

It installs the locked dependencies on the development image, which has a compiler and git, then copies them and the portal's code onto the runtime image, which has neither. It copies `README.md` because the `hatchling` build backend reads it. To build the image on your own machine, run `docker build -t sediment-portal .`.

The Dockerfile copies the whole repository, and anyone who can pull the image can read every file in it. The template's `.dockerignore` keeps environment files, the Git history, local uploads and backups out:

```{literalinclude} ../../../template/.dockerignore
:language: text
:caption: .dockerignore
:start-at: .env
```

The image carries no settings and no secrets. Static files are collected when the container starts, not when the image is built, so settings from the environment apply to them too.

### The base images

FairDM publishes two images, built from `docker/Dockerfile` in its repository:

| | Runtime image | Development image |
| --- | --- | --- |
| Name | `ghcr.io/fair-dm/fairdm:<version>` | `ghcr.io/fair-dm/fairdm:<version>-dev` |
| Adds | Python, uv, the PostgreSQL client and GDAL | A compiler, the PostgreSQL headers and git |
| `DJANGO_ENV` | `production` | `development` |
| For | Running a portal | Installing its dependencies, and developing |

Neither holds FairDM or any portal code. A portal pins FairDM in its own lock file and installs it into the image. The images hold what FairDM needs wherever Django starts, such as the GDAL, GEOS and PROJ libraries that [PostGIS support depends on](../../adr/0031-portals-run-on-postgis.md).

### Which version to use

The image version is not FairDM's version. The FairDM a portal installs names the image it is tested on, and the PostGIS tag it is tested against, in its `pyproject.toml`:

```{literalinclude} ../../../pyproject.toml
:language: toml
:start-at: [tool.fairdm.platform]
:end-at: postgis =
```

The template writes both into the portal: the image version as the Dockerfile's default `FAIRDM_IMAGE_VERSION` and into the development stack, and the PostGIS tag into both stacks. `copier update` moves them with FairDM, so the image and the database always change in the same commit as the FairDM they were tested with, which is [why FairDM names them at all](../../adr/0036-fairdm-declares-the-image-and-database-a-portal-runs-on.md).

The images change far less often than FairDM does, when Python, a system library or the start sequence changes. A new major version changes something a portal may have to adapt to, such as the Python version or the start command. A minor version adds something, such as a system library. A patch release changes nothing a portal relies on, and every Monday a scheduled run makes one, rebuilding both images from the newest base images so that the base system's security fixes reach portals without waiting for a change to FairDM. No image is published while a scan finds a critical or high vulnerability that has a fixed package. There is no `latest` tag, and a published tag is never replaced.

## Another Traefik

On a server whose Traefik already serves other sites, keep the portal's labels, join that Traefik's network and leave the bundled one off. Write `compose.server.yaml` beside the stack, with the name of that network:

```yaml
services:
  traefik:
    # Never started: no profile in COMPOSE_PROFILES names it.
    profiles: [bundled-traefik]
  django:
    networks: [default, proxy]
    labels:
      - traefik.docker.network=proxy

networks:
  proxy:
    external: true
    name: <the network of the server's Traefik>
```

Then name both files in `.env`, as `COMPOSE_FILE=compose.production.yaml:compose.server.yaml`, and start the stack again. The labels route to an entry point named `websecure` with a certificate resolver named `letsencrypt`. If the server's Traefik names them otherwise, set `traefik.http.routers.portal.entrypoints` and `traefik.http.routers.portal.tls.certresolver` in the same `labels` list. With the bundled SeaweedFS, give the `seaweedfs` service the same network and label. The file is yours, so `copier update` never touches it.

:::{admonition} Any other proxy must say the request was secure
:class: warning

The portal can also run from its image without the stack, as `docker run --publish 127.0.0.1:8000:8000 --env-file portal.env sediment-portal`, behind a proxy of your own. Publish the port on `127.0.0.1` (or give the proxy and the portal a network of their own), never on every interface: the portal believes the `X-Forwarded-Proto` header it is sent, so a visitor who reaches the port directly could claim any request was secure. That proxy must end TLS and set the `X-Forwarded-Proto` header, which the portal trusts for the scheme the visitor used, or every request is redirected and no page is served. `NUM_PROXIES` is then [the number of proxies in front of it](../how-to/count-api-callers-behind-a-proxy.md).
:::

The image's entrypoint takes [commands of its own, starts in a fixed sequence and reads its own variables](../reference/container-images.md).
