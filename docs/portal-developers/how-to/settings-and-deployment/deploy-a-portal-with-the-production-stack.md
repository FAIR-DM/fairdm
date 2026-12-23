# Deploy a portal with the production stack

A portal generated from the [portal template](create-a-portal-from-the-portal-template.md) carries its production stack: `compose.production.yaml`, which runs the portal behind Traefik with its worker, its scheduler, PostGIS and Valkey, a Redis server. You follow this guide to put the portal on a server of your own, set it up, deploy new versions and read its logs.

## Before you start

You need:

- A Linux server with Docker and Compose 2.24 or later, reachable from the internet on ports 80 and 443.
- A DNS record pointing the portal's domain at the server.
- An S3 bucket the portal can read and write, at AWS or another S3-compatible provider, with its keys. A group with no provider runs the bundled SeaweedFS instead, which needs a second DNS record for the domain its files are served at, such as `files.portal.example.org`.
- A mail server the portal can send through.
- A key pair to encrypt the backups to. [How to back up a portal](back-up-a-portal.md#encrypt-the-backups) shows how to create one and write its public key on one line.
- The portal's repository on GitHub, with at least one push to `main`, so its `Image` workflow has published `ghcr.io/<owner>/<package>:main`.

## The stack

```{literalinclude} ../../../../template/compose.production.yaml
:language: yaml
```

Traefik finds the `django` service through its labels, gets its certificate from Let's Encrypt and sends plain HTTP to HTTPS. The worker and the scheduler, Celery beat, run from the same image as `django`. The server pulls the image; it never builds it.

## Steps

1. Make a directory for the portal on the server, and copy `compose.production.yaml` and `.env.example` into it from the portal's repository.

   ```bash
   mkdir /srv/my-portal
   cd /srv/my-portal
   cp .env.example .env
   ```

2. Fill in every value in angle brackets in `.env`. The file holds the portal's secrets, so keep it on the server only.

   | Variable | What to give |
   | --- | --- |
   | `DJANGO_SECRET_KEY` | At least 50 random characters, such as the output of `openssl rand -hex 32` |
   | `POSTGRES_PASSWORD` | A long random password. The database is created with it on the first start |
   | `S3_BUCKET_NAME`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY` | The bucket and its keys |
   | `S3_ENDPOINT_URL`, `S3_REGION_NAME` | The provider's S3 address and region. Leave the address empty for AWS |
   | `BACKUP_PUBLIC_KEY` | The public key on one line |
   | `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` | The mail server and its account |

   Compose reads a `$` in a value as the start of a variable, so write `$$` for each `$` in a password or key, or choose values without one: `openssl rand -hex 32` gives letters and digits only.

   `.env.example` fills in the domain, the image and everything else from the template's answers. `COMPOSE_FILE` names the stack, so the `docker compose` commands below need no `-f`. To send errors to Sentry, set `SENTRY_DSN`. [Settings](../../../framework/reference/settings-and-deployment/settings.md#environment-variables) describes every variable.

3. With no S3 provider, turn on the bundled SeaweedFS in `.env`. Choose the bucket name and both keys yourself: SeaweedFS takes the keys as its own and creates the bucket on the first upload.

   ```text
   COMPOSE_PROFILES=seaweedfs
   S3_DOMAIN=files.portal.example.org
   S3_ENDPOINT_URL=https://files.portal.example.org
   S3_ACCESS_KEY_ID=<a random string>
   S3_SECRET_ACCESS_KEY=<a long random string>
   ```

   Each uploaded file's address points at the bucket, and the visitor's browser fetches the file from there, so Traefik serves SeaweedFS at `S3_DOMAIN` with a certificate of its own. Inside the stack that name is Traefik's, so the portal reaches the bucket at the same address without its requests leaving the server.

4. If the repository is private, so is its image. Sign the server in to the registry with a [personal access token](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry#authenticating-with-a-personal-access-token-classic) that can read packages.

   ```bash
   docker login ghcr.io --username <your GitHub user>
   ```

5. Start the stack.

   ```bash
   docker compose up --detach
   ```

   The `django` container migrates the database and collects the static files before it answers. `docker compose ps` shows it `healthy` once it does, and Traefik routes to it from then on.

6. Set the portal up, once for a new database: load the controlled vocabularies, add the licences a dataset can carry and create the first administrator.

   ```bash
   docker compose exec django python manage.py sync_vocabularies
   docker compose exec django python manage.py seed_licenses
   docker compose exec django python manage.py createsuperuser
   ```

7. Run the deployment checks.

   ```bash
   docker compose exec django python manage.py check --deploy
   ```

## The result

The portal answers at `https://<domain>`, and plain HTTP is redirected there. Uploaded files and backups go to the bucket, the backups under `backups/`, so a replaced container or a lost server loses neither. The scheduler runs the weekly backups ([How to back up a portal](back-up-a-portal.md)). `check --deploy` exits with `0` when every check passes. Each check and its fix is in [Configuration checks](../../../administrators/reference/configuration-checks.md).

The setup flow, and when each step runs:

| Step | When |
| --- | --- |
| `migrate` | On every start of the `django` container, by itself |
| `collectstatic` | On every start of the `django` container, by itself |
| `sync_vocabularies` | On a new database, and again after each update of FairDM, which may bring new vocabulary releases. Safe to repeat |
| `seed_licenses` | On a new database, and again after each update of FairDM. Safe to repeat: a licence you edited is left as it is |
| `createsuperuser` | Once, for the first administrator |

To run a step on every start instead, add it as a start step ([How to add a start step to a container](add-a-start-step-to-a-container.md)).

## Deploy a new version

Every push to `main` publishes a new image under the tag `main`. Pull it and recreate the containers that run it:

```bash
docker compose pull
docker compose up --detach
```

To run a fixed release instead, push a tag `v<version>` in the portal's repository, which publishes the image under `<version>`, and set `PORTAL_IMAGE_TAG=<version>` in `.env`. When the new version moves FairDM, run `sync_vocabularies` and `seed_licenses` again after it starts. [How to update a portal to a newer FairDM](update-a-portal-to-a-newer-fairdm.md) covers the whole update.

## Read the logs

Each service keeps its own log. Read the last lines of the web server, the worker or the scheduler:

```bash
docker compose logs --tail 200 django
docker compose logs --tail 200 worker
docker compose logs --tail 200 beat
```

Add `--follow` to watch new lines as they come. A `django` container that keeps restarting names what is missing in its last lines, such as a production check it fails. `docker compose logs traefik` shows why a certificate was not issued, most often a DNS record that does not yet point at the server.

## Use a Traefik the server already runs

On a server whose Traefik already serves other sites, keep the portal's labels and join that Traefik's network, and leave the bundled one off. Write `compose.server.yaml` beside the stack, with the name of that network:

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

Name both files in `.env`, then start the stack again:

```text
COMPOSE_FILE=compose.production.yaml:compose.server.yaml
```

The labels route to an entry point named `websecure` with a certificate resolver named `letsencrypt`. If the server's Traefik names them otherwise, set `traefik.http.routers.portal.entrypoints` and `traefik.http.routers.portal.tls.certresolver` to its names in the same `labels` list. With the bundled SeaweedFS, give the `seaweedfs` service the same `networks` and `traefik.docker.network` label. The file is yours, so `copier update` never touches it.

Settings beyond these defaults, such as another storage backend, are the portal's own: assign them in `config/settings.py` after `fairdm.setup()`, as [How to override a FairDM setting](override-a-fairdm-setting.md) shows.
