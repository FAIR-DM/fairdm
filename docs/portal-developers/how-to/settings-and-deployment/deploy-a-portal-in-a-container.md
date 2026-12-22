# Deploy a portal in a container

A portal runs in a container built on the base images FairDM publishes. You follow this guide to build your portal's production image, start it against a PostGIS database and a Redis server, and check the configuration before you put it in front of people. A portal generated from the [portal template](create-a-portal-from-the-portal-template.md) has this Dockerfile already, and a production stack that runs all of it: [How to deploy a portal with the production stack](deploy-a-portal-with-the-production-stack.md).

## Before you start

You need:

- Docker.
- A portal repository with a `pyproject.toml` and a `uv.lock` that lock FairDM among the dependencies.
- A PostGIS database and a Redis server that the container can reach.
- An S3 bucket the portal can read and write, at AWS or at another S3-compatible provider. A production portal keeps its uploaded files and its backups there, the backups under `backups/`, and does not start without it. A store such as SeaweedFS, run beside the portal, works too.
- A reverse proxy or load balancer that ends TLS and sets the `X-Forwarded-Proto` header.

## Steps

1. Find the image version and the PostGIS tag your FairDM declares. Open `pyproject.toml` in the FairDM repository at the release or commit your portal pins and read the `[tool.fairdm.platform]` table.

   ```toml
   [tool.fairdm.platform]
   image = "1.1.0"
   postgis = "17-3.5"
   ```

   Use the image version in the next steps, and run your database from the `postgis/postgis` image with that tag. When you move your portal to a newer FairDM, move the image and the database in the same change.

2. Copy this Dockerfile, the one in the portal template, to the root of your portal's repository. It installs your locked dependencies on the development image, which has a compiler and git, then copies them and your code onto the runtime image. Set the default of `FAIRDM_IMAGE_VERSION` to the image version from step 1.

   ```{literalinclude} ../../../../template/Dockerfile
   :language: dockerfile
   ```

   The Dockerfile copies `README.md` because the `hatchling` build backend reads it. Leave it out if your build backend does not.

3. Add a `.dockerignore` next to the Dockerfile. The Dockerfile copies your whole repository into the image, and anyone who can pull the image can read every file in it.

   ```text
   .env
   stack*.env
   .git
   .venv
   media/
   ```

4. Build the image.

   ```bash
   docker build -t my-portal .
   ```

5. Write the portal's configuration to a file outside the repository, such as `/etc/my-portal/portal.env`, with one variable on each line.

   ```text
   DJANGO_SECRET_KEY=<at least 50 random characters>
   DJANGO_SITE_DOMAIN=portal.example.org
   POSTGRES_HOST=<database host>
   POSTGRES_DB=<database name>
   POSTGRES_USER=<database user>
   POSTGRES_PASSWORD=<database password>
   REDIS_URL=redis://<redis host>:6379/0
   NUM_PROXIES=<the number of proxies in front of the portal, 1 for a single reverse proxy>
   BACKUP_PUBLIC_KEY=<the armoured public key on one line, with \n in place of each line break>
   S3_BUCKET_NAME=<bucket name>
   S3_ACCESS_KEY_ID=<access key>
   S3_SECRET_ACCESS_KEY=<secret key>
   S3_ENDPOINT_URL=<the provider's S3 address, left out for AWS>
   EMAIL_HOST=<mail server>
   EMAIL_PORT=587
   EMAIL_HOST_USER=<mail server user>
   EMAIL_HOST_PASSWORD=<mail server password>
   DJANGO_DEFAULT_FROM_EMAIL=<the address people receive the portal's email from, noreply@ the site domain when left out>
   ```

   [Container images](../../../framework/reference/settings-and-deployment/container-images.md#variables-a-production-portal-needs) lists the variables the production checks require, and [Settings](../../../framework/reference/settings-and-deployment/settings.md#environment-variables) describes each one.

   The portal refuses to start in production without `BACKUP_PUBLIC_KEY`, `S3_BUCKET_NAME`, `EMAIL_HOST` or `NUM_PROXIES`. Sign-up, address confirmation and password reset all send email, so a portal that cannot send it lets nobody in. [How to back up a portal](back-up-a-portal.md#encrypt-the-backups) shows how to create the key pair and write it on one line. [How to count API callers behind a proxy](count-api-callers-behind-a-proxy.md) explains the count.

6. Start the portal.

   ```bash
   docker run --rm --publish 8000:8000 --env-file /etc/my-portal/portal.env my-portal
   ```

7. Point your proxy at port 8000 of the container. The portal redirects plain HTTP to HTTPS and trusts `X-Forwarded-Proto` for the original scheme. A request that reaches the container without the header gets a redirect and not a page.

8. Set the portal up, once for a new database: load the controlled vocabularies, add the licences a dataset can carry and create the first administrator. Run `sync_vocabularies` and `seed_licenses` again after each update of FairDM; both are safe to repeat. The container runs `migrate` itself on every start.

   ```bash
   docker run --rm --env-file /etc/my-portal/portal.env my-portal python manage.py sync_vocabularies
   docker run --rm --env-file /etc/my-portal/portal.env my-portal python manage.py seed_licenses
   docker run --rm -it --env-file /etc/my-portal/portal.env my-portal python manage.py createsuperuser
   ```

9. Run the deployment checks against the same configuration.

   ```bash
   docker run --rm --env-file /etc/my-portal/portal.env my-portal python manage.py check --deploy
   ```

## Run the worker and the scheduler

Backups run as scheduled tasks, so the portal needs a Celery worker and Celery beat, the process that sends the tasks on their schedule. Start both from the same image and environment file, so they write to the same bucket as the web container. Run one beat for each portal: a second beat sends every task twice.

```yaml
services:
  worker:
    image: my-portal
    env_file: /etc/my-portal/portal.env
    command: worker --loglevel INFO
  beat:
    image: my-portal
    env_file: /etc/my-portal/portal.env
    command: beat --loglevel INFO
```

A worker builds the media archive on its own local disk before it uploads it to the bucket, so give it free disk of about twice the size of the media. See [How to back up a portal](back-up-a-portal.md).

## The result

The container applies the database migrations, collects the static files and starts gunicorn on port 8000. If a step fails, the container exits with that step's status and names what is missing. Collecting the static files fails when a stylesheet points at a file that is not there, or when a module calls `static()` as it is imported, because each file is written under a hashed name (see [`STORAGES`](../../../framework/reference/settings-and-deployment/settings.md#storages)). The log lines of the start sequence are in [Container images](../../../framework/reference/settings-and-deployment/container-images.md#start-sequence).

`check --deploy` exits with `0` when every check passes and `1` when it finds an error. Each check and its fix is in [Configuration checks](../../../administrators/reference/configuration-checks.md).

The container serves static files itself. Uploaded files and backups go to the bucket, so a replaced container loses neither, and the proxy serves nothing but the portal: each uploaded file's address points at the bucket, and the visitor's browser fetches it from there. With [`S3_ENDPOINT_URL`](../../../framework/reference/settings-and-deployment/settings.md#s3_endpoint_url) set, that address starts with the endpoint, so a store run beside the portal must be reachable from outside at the same address. To keep files anywhere else, assign [`STORAGES`](../../../framework/reference/settings-and-deployment/settings.md#storages) in the portal's settings. A portal that kept its files on a volume moves them with [How to move a portal's files and backups to S3](move-a-portals-files-and-backups-to-s3.md).

To change the port, set `PORT`, as [Container images](../../../framework/reference/settings-and-deployment/container-images.md#environment-variables-the-entrypoint-reads) describes. To run work of your own before the server starts, see [How to add a start step to a container](add-a-start-step-to-a-container.md). To run a background worker, see [How to run a background worker in a container](run-a-background-worker-in-a-container.md). Why the images have a version of their own is in [How the container images are versioned](../../../framework/explanation/how-the-container-images-are-versioned.md).
