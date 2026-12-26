# FS-023: Deploying and operating a portal

**Serves**: G16 (A research group with no operations staff can deploy and run its own portal), G7 (Development and production settings stay out of a portal's way while remaining configurable where it matters)

A research group with no operations staff has to be able to put a portal into production and keep it running. FairDM publishes two container images for that, a runtime image and a development image, carrying Python, uv and the system libraries FairDM needs and none of FairDM itself. A developer builds their portal's production image on them from a short Dockerfile, starts it against PostGIS, Redis and an S3 bucket, adds steps of their own to its start sequence, and runs a background worker and the scheduler from the same image. A portal generated from the portal template has that Dockerfile, CI that publishes its image, and a production Compose stack that runs it on a server behind Traefik, with SeaweedFS as a bundled bucket for a group with no S3 provider. The same template moves the portal to a newer FairDM. Every portal has a required setup flow: `migrate` creates the tables, and further commands load the vocabularies, the recommended licences and the first administrator account. For now that is several commands, which the deployment guides name in order. A production portal keeps its uploaded files and its backups on S3, backs up its database and its media every week, encrypted to a public key, with schedules a developer changes in the administration interface, and is restored by following the documentation. A superuser sees the state of the portal's Redis, cache and background tasks from an operations dashboard inside the administration interface, and loads fixtures there. A maintainer releases new versions of the images from the GitHub interface, and a change that breaks the images or the portal template fails a check on its pull request. Updating a portal and reading its logs are documented as routine operations.

## User stories

### US-1 — A developer builds their portal's production image on FairDM's images — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

The developer writes a short production Dockerfile. It installs the portal's locked dependencies on the development image, then copies them and the portal's code onto the runtime image of the same version. The container applies migrations, collects static files and serves the portal. The developer installs no system packages and chooses no user, paths or start command.

**Acceptance scenarios**

1. **Given** a portal whose Dockerfile installs its locked dependencies on the development image and runs on the runtime image of the same version, **When** the developer builds it, **Then** the build succeeds without the Dockerfile installing any system package.
2. **Given** that image and a reachable PostGIS database, **When** the container starts, **Then** migrations are applied, static files are collected, and the portal answers HTTP requests.
3. **Given** a running container, **When** the portal uses GeoDjango, **Then** GDAL, GEOS and PROJ load without any library path being set.
4. **Given** a running container, **When** its processes are inspected, **Then** the server does not run as root.
5. **Given** a database that cannot be reached, **When** the container starts, **Then** it exits with a failure and never starts the server.
6. **Given** the image, **When** the developer starts it with a different port set in its environment, **Then** the server listens on that port without the image being rebuilt.
7. **Given** the FairDM release or commit a portal pins, **When** the developer reads its `[tool.fairdm.platform]` table, **Then** it names the image version and the PostGIS tag to run on, and moving to a newer FairDM moves the image and the database in the same change by changing one version in the Dockerfile.
8. **Given** a portal pinned to a FairDM commit between releases, **When** it builds on the image version that commit declares, **Then** it builds and runs, because the image does not depend on FairDM's version.
9. **Given** a portal that needs a system library FairDM does not, **When** its Dockerfile installs it on top of the runtime image, **Then** the image does not prevent it.
10. **Given** settings that reach the container only through its environment, **When** it starts, **Then** static files are collected with those settings, because collecting happens at start and not at build.
11. **Given** a developer following the deployment guide from an empty database, **When** they reach its end, **Then** the portal answers requests with no step beyond those the guide lists.

### US-2 — A developer adds their own steps to the start sequence — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

A portal runs work of its own before its server starts, such as a management command after migrating. The developer adds a step like that to the image's start sequence without copying out and restating the steps the image already runs.

**Acceptance scenarios**

1. **Given** a portal that adds one step to the start sequence, **When** the container starts, **Then** the step runs after migrations are applied and static files collected, and before the server starts.
2. **Given** several steps, **When** the container starts, **Then** they run in the order of their file names.
3. **Given** a portal's step that fails, **When** the container starts, **Then** it exits with a failure and never starts the server.
4. **Given** a step file that is not executable, **When** the container starts, **Then** it is skipped and the container's log names it.
5. **Given** a later image version that changes the default steps, **When** the portal moves to it, **Then** the portal gets the new default steps and its own step still runs, with no change to the portal.
6. **Given** a container started as a worker, the scheduler or any other command, **When** it starts, **Then** no start step runs.

### US-3 — A developer runs a background worker and the scheduler beside the web container — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

The developer starts a Celery worker and Celery beat from the portal's own image, with the same environment as the web container, so background tasks and scheduled tasks such as the backups run.

**Acceptance scenarios**

1. **Given** the portal's image, **When** the developer starts it with `worker` instead of the default, **Then** a Celery worker starts and the web start sequence does not run: no migration, no static files, no start step.
2. **Given** the portal's image, **When** the developer starts it with `beat`, **Then** Celery beat starts and sends the scheduled tasks to the workers, and the web start sequence does not run.
3. **Given** arguments after `worker` or `beat`, **When** the container starts, **Then** they are passed to Celery.
4. **Given** a portal whose Celery application is not in its `config` package, **When** the developer sets `CELERY_APP`, **Then** the worker and beat run that application.
5. **Given** a portal with no worker running, **When** the web container sends a task, **Then** it waits in the broker until a worker runs it.

### US-4 — A developer sets up a new portal and keeps it set up on every deployment — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/973

Issue: https://github.com/FAIR-DM/fairdm/issues/889

The developer brings a new portal from an empty database to one that can hold records and has an administrator, by running the portal's setup flow. For now the flow is several commands.

**Acceptance scenarios**

1. **Given** an empty database, **When** the developer runs `migrate`, **Then** the tables are created and the portal roles installed, and no vocabulary is loaded.
2. **Given** a database `migrate` has run on, **When** the developer runs `sync_vocabularies`, **Then** the vocabularies FairDM's fields draw their terms from are loaded, and records can be created.
3. **Given** the same database, **When** the developer runs `seed_licenses`, **Then** the licences FairDM recommends exist. **Given** it runs again, **Then** nothing changes, even for a licence that was edited.
4. **Given** a portal set up so far, **When** the developer creates a superuser, **Then** that account can open the administration interface.
5. **Given** a portal's web container, **When** it starts, **Then** it runs `migrate` and `collectstatic` and none of the other setup steps. **Given** a portal that adds `sync_vocabularies` or `seed_licenses` as start steps, **Then** they run on every start, after migrations.
6. **Given** a developer deploying a portal, **When** they follow the deployment documentation, **Then** it names every step of the setup flow, in order, and which ones to repeat on each deployment.

### US-5 — A developer keeps a production portal's files and backups on S3 — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

The developer gives a production portal an S3 bucket, at AWS or at another S3-compatible provider, and the portal keeps its uploaded files and its backups there, so a replaced container loses neither and the proxy serves nothing but the portal.

**Acceptance scenarios**

1. **Given** a production portal with `S3_BUCKET_NAME` and its credentials, **When** a person uploads a file, **Then** it is stored in the bucket, and its address points at the bucket.
2. **Given** `S3_ENDPOINT_URL`, **When** the portal stores a file, **Then** it uses that provider rather than AWS.
3. **Given** a production portal whose S3 storage names no bucket, **When** it starts, **Then** it refuses to start and says so, with the other production problems.
4. **Given** a development portal, **When** a file is uploaded or a backup taken, **Then** it is stored on the local disk, whatever the `S3_*` variables say.
5. **Given** a portal that assigns its own `STORAGES`, **When** settings resolve, **Then** its storages are used.
6. **Given** a portal that kept its files and backups on volumes, **When** the developer follows the documentation to move them, **Then** each file keeps its path in the bucket, the backups land under `backups/`, the database does not change, and the portal starts with no storage warning.

### US-6 — A developer deploys a portal and it is backed up by default — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

A developer deploys a portal on FairDM's images, with the scheduler running beside the web server and the worker as the deployment guide shows. They write no backup configuration. Every week the portal backs up its database and, separately, its media files, encrypted to the public key the developer supplies. After deployment the developer adjusts the backups in the administration interface's periodic tasks: they change a schedule, disable one, or run a backup there and then, for instance before an upgrade. Their changes hold through every later deployment.

**Acceptance scenarios**

1. **Given** a portal whose database has just been brought up to date for the first time, **When** a developer lists its periodic tasks, **Then** there is one enabled task that backs up the database and one that backs up the media, each due weekly on Sunday at 03:00 in the portal's time zone.
2. **Given** a portal deployed on the runtime image with the scheduler running, **When** the database task falls due, **Then** a backup of the database is written to the backup location.
3. **Given** the same portal, **When** the media task falls due, **Then** an archive of the media files is written to the backup location, separate from the database backup.
4. **Given** a PostGIS database holding records with locations, **When** it is backed up and the backup is restored into an empty database, **Then** the records and their locations are present.
5. **Given** a backup location that already holds the number of database backups to keep, **When** a new database backup succeeds, **Then** the oldest database backup is removed and the number kept does not change. Media backups are counted and removed on their own.
6. **Given** a backup run that fails, **When** it ends, **Then** no existing backup has been removed, and the failure is reported as a failed task.
7. **Given** a portal that already sets its own backup settings, **When** settings resolve, **Then** the portal's values win over FairDM's.
8. **Given** a portal configured with a public key, **When** a database or media backup is taken, **Then** the backup is encrypted to that key.
9. **Given** a production portal with no encryption key, or one that is not a usable public key, a private key included, **When** it starts, **Then** it refuses to start and says which, alongside any other production problem.
10. **Given** a development portal with no encryption key, **When** a backup is taken, **Then** it is written unencrypted and the portal starts normally.
11. **Given** a production portal with its S3 bucket and no backup bucket of its own, **When** a backup is taken, **Then** it is written to the media bucket under a prefix that holds only backups, survives the container being replaced, and overwrites no media file.
12. **Given** a portal that names a separate backup bucket, **When** a backup is taken, **Then** it is written to that bucket.
13. **Given** backups in the media bucket, **When** retention removes old backups, **Then** only backups are removed, never media files, and a media archive leaves out the earlier backups.
14. **Given** a production portal whose own settings send backups to a local directory, **When** it starts, **Then** a warning says its backups are kept on the machine they protect, and the portal still starts. **Given** a portal that silences the warning, **Then** it does not see it.
15. **Given** a production portal whose backups go to S3, **When** it starts, **Then** no such warning is given.
16. **Given** the default database task, **When** a developer gives it another schedule in the administration interface, **Then** the next backup runs on the new schedule without the portal being redeployed or restarted.
17. **Given** a developer has disabled the media task, **When** its old schedule comes round, **Then** no media backup is taken.
18. **Given** a changed or disabled task, **When** the database is brought up to date again, **Then** the task keeps the developer's schedule and its enabled state.
19. **Given** a developer has deleted a default task, **When** the database is brought up to date again, **Then** the task exists again with its default schedule.
20. **Given** a running portal, **When** a developer runs a default task from the administration interface, or runs the documented backup command in a container, **Then** a new backup is written at once, encrypted, stored and counted like a scheduled one.
21. **Given** an empty media store, **When** the media backup runs, **Then** it writes an empty archive and succeeds.

### US-7 — A developer restores the portal from a backup — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

Something has gone wrong: records were deleted by mistake, or the machine is gone. The developer finds the backups they have, picks one, and restores the database and the media from it by following the documentation. They have practised it beforehand: the documentation shows them how to restore a backup into a separate, empty deployment to check that their backups restore.

**Acceptance scenarios**

1. **Given** a backup location with several backups, **When** a developer follows the documentation, **Then** they can list the available backups with their dates and choose one, without the private key and without the scheduler running.
2. **Given** an encrypted database backup and its private key, **When** the developer restores it into the portal following the documentation, **Then** the portal's records are those at the time of the backup.
3. **Given** an encrypted media backup and its private key, **When** the developer restores it following the documentation, **Then** the media files are those at the time of the backup.
4. **Given** a separate, empty deployment, **When** a developer follows the documentation's check that a backup restores, **Then** they end with a portal whose records and files match the backup, and the portal the backup came from is untouched.
5. **Given** a backup and the wrong private key, **When** a developer restores it, **Then** the restore fails before the database or the media is touched.
6. **Given** the administration interface, **When** a superuser looks for a restore, **Then** none is offered: a restore replaces the whole database and stays a documented command.

### US-8 — A maintainer releases a new version of the images — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

A maintainer changes the image definition and wants portals to have it. In the repository's Actions tab they run the image release workflow and choose a patch, minor or major bump. The workflow works out the next image version, builds and checks both images, publishes them under that version, and creates a GitHub release for it.

**Acceptance scenarios**

1. **Given** the image release workflow, **When** a maintainer runs it from the GitHub interface with a bump, **Then** both images are published under the next version and a GitHub release names that version.
2. **Given** a published image release, **When** a developer pulls the runtime and development images by its version, **Then** both exist and anyone can pull them without signing in.
3. **Given** a published image tag, **When** later image releases are published, **Then** that tag still names the same image, and no tag follows the newest release.
4. **Given** an image release whose images fail to build or fail their checks, **When** the workflow runs, **Then** the failure is visible on the run, nothing is published under that version, and no release is created.
5. **Given** a release run that stopped after publishing one of the two images, **When** the maintainer runs it again, **Then** it publishes the missing image and leaves the published one untouched.
6. **Given** an image release, **When** it is published, **Then** both images are built for amd64.

### US-9 — A FairDM contributor learns at review that their change breaks the images — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

A FairDM contributor opens a pull request that needs a new system library, or that changes the image definition. If either image can no longer run FairDM, a check on their pull request fails before anyone merges it.

**Acceptance scenarios**

1. **Given** a pull request, **When** its checks run, **Then** both images are built from the branch and FairDM's test suite runs in the development image.
2. **Given** a pull request that leaves either image unable to run FairDM, **When** its checks run, **Then** a check fails.
3. **Given** a pull request, **When** its checks build the images, **Then** nothing is published.
4. **Given** the images built on a pull request, **When** the checks run a portal on them, **Then** the portal template's Dockerfile, which the guide shows, is the one built, so the guide cannot drift from what is checked.
5. **Given** a pull request, **When** its checks run, **Then** a portal is generated from the portal template on the branch, with the branch's FairDM, its production image is built on the images built from the branch, and the template's production stack is started with the bundled SeaweedFS, so a change that breaks the template, or what a new portal needs, fails a check.

### US-10 — A superuser checks the portal's services from the administration interface — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

A superuser running a portal opens the operations dashboard in the administration interface. From its background-task panel they see whether a worker is running, which tasks ran, which failed and why; from the Redis panel how much memory it uses and what keys it holds; from the cache panel what the cache holds. They need no shell on the server and no setup in their portal. A Data Curator signed in to the same administration interface sees no link to the dashboard and cannot open it.

**Acceptance scenarios**

1. **Given** a portal with no control-room settings of its own, **When** a superuser opens the administration interface, **Then** it links to the operations dashboard.
2. **Given** the same portal, **When** a superuser opens the dashboard, **Then** it lists the Redis, cache and background-task panels, and each one opens.
3. **Given** a portal that gives its administration interface another address, **When** a superuser opens the dashboard, **Then** it is reached under that address.
4. **Given** a staff account that is not a superuser, **When** it requests the dashboard or any panel, **Then** it is refused.
5. **Given** a holder of a rights-carrying portal role who is not a superuser, **When** they request the dashboard or any panel, **Then** they are refused.
6. **Given** a visitor who is not signed in, **When** they request the dashboard or any panel, **Then** they are sent to the administration sign-in.
7. **Given** a signed-in account that cannot open the dashboard, **When** it views the administration interface, **Then** the interface offers no link to the dashboard or its panels.
8. **Given** a portal whose Redis instance cannot be reached, **When** a superuser opens the dashboard and the Redis and cache panels, **Then** each page opens and says the service cannot be reached, and no server error occurs.
9. **Given** a portal with no background worker running, **When** a superuser opens the background-task panel, **Then** it opens and shows no worker.
10. **Given** a portal with no control-room settings of its own, **When** an AI-agent client requests the package's agent interface, **Then** it is not found.
11. **Given** a portal with no control-room settings of its own, **When** a superuser uses the dashboard and its panels, **Then** no request leaves the portal for an outside service.
12. **Given** a portal with no control-room settings of its own, **When** a superuser opens a key in the Redis panel, **Then** they can read it, and the panel offers no way to edit it, delete it or change its expiry.
13. **Given** a portal that sets its own control-room access settings, **When** settings resolve, **Then** the portal's values win over FairDM's, and the documentation says what a rule without the superuser requirement opens up.
14. **Given** a portal that removes the control-room applications from its settings, **When** it starts, **Then** it starts normally, the administration interface works, and no dashboard is offered.
15. **Given** an installed addon that brings a further control-room panel, **When** a superuser opens the dashboard, **Then** the panel is listed, under the portal's access settings.

### US-11 — A developer inspects a portal's routes and signals while building it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

A developer building a portal adds the URL and signal panel packages to their development dependencies and runs the portal with development settings. Signed in as a superuser, they open the operations dashboard and find two more panels: one lists every URL route in the portal and the view each one reaches, and one lists the signal receivers connected in the portal. A production portal opens neither.

**Acceptance scenarios**

1. **Given** a portal running with development settings and the two panel packages installed, **When** a superuser opens the dashboard, **Then** it lists the URL and signal panels along with the three of US-10, and both open.
2. **Given** a portal running with production settings, **When** a superuser opens the dashboard, **Then** it offers no way to open the URL panel or the signal panel, and requests for either are not found.
3. **Given** a portal running with development settings, **When** a staff account that is not a superuser requests either panel, **Then** it is refused.
4. **Given** the URL panel, **When** a superuser opens a route, **Then** the panel sends no request from the portal to any address.

### US-12 — A superuser loads a fixture into the portal from the administration interface — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

A superuser exports chosen rows from a list in the administration interface as a fixture, and loads a fixture file into a portal through an upload page, without a shell on the server.

**Acceptance scenarios**

1. **Given** a superuser on a list in the administration interface, **When** they choose rows and the export-as-fixture action, **Then** they get those rows as a fixture file.
2. **Given** a superuser on the fixture upload page, **When** they upload a fixture file, compressed or not, **Then** it is loaded with Django's `loaddata` and they return to the administration home page with a message that it loaded.
3. **Given** a fixture that cannot be loaded, **When** a superuser uploads it, **Then** the error is shown as a message, and the temporary file is removed.
4. **Given** an account that is not an active superuser, a holder of a portal role included, **When** it requests the fixture upload page, **Then** it is sent to sign in and nothing is loaded.

### US-13 — A developer upgrades a portal and reads its logs as routine operations — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/973

Issue: https://github.com/FAIR-DM/fairdm/issues/890

A developer moves a running portal to a newer FairDM, and finds out why a portal misbehaves, by following the documentation, without operations experience. A portal generated from the portal template moves with `copier update --vcs-ref v<version>`, which brings the template of that release with the FairDM pin.

**Acceptance scenarios**

1. **Given** a portal on an older FairDM, **When** the developer follows the upgrade documentation, **Then** they take a backup, move FairDM, the image version and the PostGIS tag in one change, rebuild and redeploy, and the portal runs the setup flow's steps that an upgrade needs.
2. **Given** a running portal, **When** something fails, **Then** the documentation shows how to read the logs of its web, worker and beat containers.
3. **Given** a portal generated from the portal template of one release, **When** the developer runs `copier update --vcs-ref` with a later release, **Then** the FairDM pin, the image version in the Dockerfile and the PostGIS tag of both stacks move to the later release's, and `.copier-answers.yml` records it.
4. **Given** the developer changed files the template also generates, **When** they update, **Then** a change to lines the template left alone is kept, a file they deleted stays deleted, and lines both changed are left with conflict markers that the documentation shows how to find and resolve.
5. **Given** the portal's local `.env`, **When** it updates, **Then** the file is left as it is.

### US-14 — A developer deploys a portal with its production stack — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/973

Issue: https://github.com/FAIR-DM/fairdm/issues/840

A developer generates a portal from the portal template, pushes it to GitHub, and its CI publishes the production image. On a server with Docker they copy the production compose file and the environment example, fill in the secrets, and start the stack: Traefik with a Let's Encrypt certificate, the portal, a worker, one beat, PostGIS and Valkey. A group with no S3 provider turns on the bundled SeaweedFS as the bucket. A server that already runs Traefik keeps the portal's labels and joins that Traefik's network instead.

**Acceptance scenarios**

1. **Given** a portal generated from the template, **When** a push reaches its default branch, **Then** its CI builds the production image from the template's Dockerfile and publishes it to `ghcr.io/<owner>/<package>`, and on a pull request it builds the image without publishing it.
2. **Given** the production compose file and a `.env` written from the generated `.env.example`, **When** the developer starts the stack, **Then** the server pulls the image and never builds it, and Traefik routes the portal's domain to the `django` service once its health check passes.
3. **Given** the running stack, **When** a visitor asks for the portal over plain HTTP, **Then** they are redirected to HTTPS.
4. **Given** the running stack, **When** its services are listed, **Then** a worker and exactly one beat run from the portal's image, beside PostGIS at the tag the portal's FairDM declares and Valkey.
5. **Given** `COMPOSE_PROFILES=seaweedfs` and the `S3_*` variables, **When** the stack starts, **Then** SeaweedFS runs as the bucket with the portal's keys as its own, an uploaded file and an encrypted backup are written to it, and Traefik serves it at `S3_DOMAIN`. **Given** no profile, **Then** SeaweedFS does not run and the portal uses the provider the `S3_*` variables name.
6. **Given** the SeaweedFS profile on and either S3 key empty, **When** the stack starts, **Then** SeaweedFS refuses to start rather than serve a bucket anyone can write to.
7. **Given** other containers with Traefik labels on the same Docker host, **When** the bundled Traefik starts, **Then** it routes only the containers of the portal's own stack.
8. **Given** a server whose Traefik already runs, **When** the developer follows the documentation, **Then** the bundled Traefik stays off, the portal joins that Traefik's network and keeps its labels, and `copier update` never touches the file that says so.

## Behaviour

### The images

- Both images are built from `docker/Dockerfile` and published to `ghcr.io/fair-dm/fairdm`: the runtime image (target `runtime`, tagged `<image version>`) on `python:3.13-slim`, and the development image (target `development`, tagged `<image version>-dev`) built from the runtime image. Neither contains FairDM, any portal code or FairDM's documentation; a portal installs its own locked dependencies, FairDM among them. The database, the cache and object storage are never in an image: a portal runs them as separate services. Both are built for `linux/amd64`.
- The runtime image adds `gnupg`, `libgdal36`, `libpq5`, `postgresql-client-17` and `tini`; `libgdal36` is the GDAL library without `gdal-bin`'s tools and Python 3, and GDAL, GEOS and PROJ are found with no library path. The development image adds `build-essential`, `libpq-dev` and `git`. Using the development image for local work is FS-024's.
- In both: working directory `/app`; the environment at `/opt/venv`, first on `PATH` and outside `/app`; the user `fairdm` (uid and gid 1000); `/app/static`, `/app/media` and `/var/lib/fairdm/backups` owned by it, and `/app`, `/opt/venv` and `/docker-entrypoint.d` owned by root, apart from the development image, which gives `/app` and `/opt/venv` to the user because `uv sync` installs into them; PID 1 is `tini`, which runs `fairdm-entrypoint`; a `HEALTHCHECK` requests `/` on `$PORT` with `DJANGO_SITE_DOMAIN` as the host name and `X-Forwarded-Proto: https`, and the compose files disable it for the worker and beat; uv 0.11; `PORT=8000`, `BACKUP_DIR=/var/lib/fairdm/backups`, `DJANGO_SETTINGS_MODULE=config.settings`; `DJANGO_ENV` is `production` in the runtime image and `development` in the development image.
- `template/Dockerfile`, the portal template's, is the portal's production Dockerfile: `uv sync --locked --no-dev` on the development image, then the environment and the code copied onto the runtime image, both owned by root. It takes `FAIRDM_IMAGE` (default `ghcr.io/fair-dm/fairdm`) and `FAIRDM_IMAGE_VERSION` (default the `image` version in `[tool.fairdm.platform]`, which a test holds equal), and needs `pyproject.toml`, `uv.lock` and `README.md` at the portal's root. It is the only copy: the `Image` workflow builds the demo portal with it and the deployment guide includes it, so neither can drift.
- Image versions are three-part versions of their own, separate from FairDM's, and each release is also the Git tag and GitHub release `image-v<image version>`, apart from FairDM's `v<version>` tags. No tag is moved or reused and there is no `latest`. FairDM's `pyproject.toml` declares the image version and the PostGIS tag it is tested on in `[tool.fairdm.platform]`; a portal runs on what its pinned FairDM declares.

### The start sequence and the commands

- `docker/entrypoint.sh`, installed as `fairdm-entrypoint`, takes its command from the first argument (default `web`), under `set -eu`:
  - `web`: `python manage.py migrate_locked` (`migrate --noinput` under a PostgreSQL advisory lock, so web containers that start together migrate one at a time), `python manage.py fairdm_start_checks` (the checks that read the database or run `gpg`, which ignore `SILENCED_SYSTEM_CHECKS`, ADR 0056; only `web` runs them, so a container started with another server command runs this command itself), `collectstatic --noinput`, each executable regular file in `FAIRDM_START_DIR` (default `/docker-entrypoint.d`) in name order, then `exec gunicorn` with `WSGI_APP` (default `config.wsgi:application`). A file that is not executable is skipped with `skipping <path>: not executable` on standard error. The first step that fails stops the start with its status, and gunicorn never starts.
  - `worker` and `beat`: `exec celery --app $CELERY_APP worker` or `beat` (default application `config`), with the remaining arguments. Neither runs a start-sequence step. One beat runs per portal.
  - Anything else is run as given.
- gunicorn listens on `0.0.0.0:$PORT` and reads `GUNICORN_CMD_ARGS`. FairDM depends on neither django-compressor nor django-libsass, so no step compresses; collected static files are served by WhiteNoise. A portal that wants `{% compress %}` installs django-compressor itself and adds `compress` as a start step.

### Setting up a portal

- Every portal has a required setup flow, and for now it is several commands: `migrate` (which also installs the portal roles, FS-003), `sync_vocabularies` (FS-007), `seed_licenses`, and a first superuser with `createsuperuser`. `migrate` does not load the vocabularies, and the web start sequence runs only `migrate` and `collectstatic`. A portal repeats the steps that are safe to repeat on each deployment, by hand or as start steps.
- `seed_licenses` creates `CC0 1.0`, `CC BY 4.0` and `CC BY-SA 4.0` when missing, matched by name, and leaves an existing one unchanged. `upgrade_vocabularies`, run once before `migrate`, converts a database from before vocabulary addresses (FS-007).
- The developer tutorial (`docs/portal-developers/tutorial/`) runs the flow on the development stack. Both deployment guides, `deploy-a-portal-in-a-container.md` and `deploy-a-portal-with-the-production-stack.md`, name every step in order; the production stack's guide has a table of when each runs, and the update guide repeats `sync_vocabularies` and `seed_licenses` after each update of FairDM.

### Files and storage

- In production, `STORAGES["default"]` and `STORAGES["dbbackup"]` are `S3Boto3Storage`, configured by `S3_BUCKET_NAME`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, `S3_REGION_NAME` and `S3_ENDPOINT_URL`; backups go to the same bucket under `backups`, or to `BACKUP_S3_BUCKET_NAME`. Static files use WhiteNoise's `CompressedManifestStaticFilesStorage`. `fairdm.E702` (`check_s3_bucket_named`), production-critical, refuses a production start when an S3 storage names no bucket.
- In development, media and backups stay on the local disk whatever the `S3_*` variables say, the backups at `BACKUP_DIR` or `BASE_DIR / "backups"` (`fairdm/conf/development.py`). A portal that assigns its own `STORAGES` keeps them.

### Backups

- `fairdm.backups` connects `seed_default_tasks` to `post_migrate`. It creates "Back up the database" (`fairdm.backups.tasks.backup_database`) and "Back up the media" (`fairdm.backups.tasks.backup_media`) on a crontab of minute 0, hour 3, day of week 0 in `TIME_ZONE`, enabled, unless a periodic task with that task path already exists, so a changed, disabled or renamed task is never touched and a deleted one comes back. django-celery-beat's database scheduler and its admin screens change, disable and run a task, with no restart.
- Both tasks call `run_backup()` (`fairdm/backups/run.py`) with a soft limit of 5 h 50 min and a hard limit of 6 h. The database backup is PostgreSQL's custom format (`PgDumpBinaryConnector`), restoring into an empty PostGIS database; the media backup is one compressed archive from `SkippingMediaBackup`, which leaves out the backup prefix when backups share the media bucket. File names carry `BACKUP_SERVER_NAME` (default `fairdm`). After a successful backup the oldest of that kind beyond `BACKUP_KEEP` (default 4) are removed; a failed one removes nothing and fails the task.
- `python manage.py backup` writes both now, in the foreground, or one with `--database-only` or `--media-only`, encrypted, stored and counted as a scheduled one. Two backups started at once each write their own file. With no scheduler running, nothing falls due, and `listbackups` shows the gap.
- With `BACKUP_PUBLIC_KEY` (an ASCII-armoured public key, quoted on several lines or written with `\n`), every backup is encrypted with GPG to it, through a keyring of its own for each call (`BackupKey`, `fairdm/backups/keys.py`). The portal never holds the private key. Production-critical checks refuse a production start with no key (`fairdm.E700`) or one that cannot encrypt, a private key included (`fairdm.E701`). In development, with no key, backups are written unencrypted.
- `fairdm.W700` warns, in production only, when `STORAGES["dbbackup"]` is a `FileSystemStorage`; it does not stop the start and is silenced through `SILENCED_SYSTEM_CHECKS`.
- Restoring is a documented command, never a button: `listbackups`, then, in a one-off container holding the imported private key, `dbrestore --decrypt` and `mediarestore --decrypt --uncompress`, with `--input-filename` to choose a backup. Decryption comes first, so a wrong key stops before anything is touched. The same steps on a separate, empty deployment check that a backup restores.
- The default tasks keep the time zone they were created with; a developer changes it like any other schedule. A portal that relies on its storage service's own versioning disables the media task.

### The control room

- One `REDIS_URL` serves three uses on separate Redis databases. The cache keeps the database the URL names, or `0`; the Celery broker uses database `1` and the result backend database `2`, made by replacing the path of `REDIS_URL` (`with_database` in `fairdm/conf/redis_urls.py`). The `CELERY_BROKER_URL` and `CELERY_RESULT_BACKEND` variables, when set, replace the derived values. An unset `REDIS_URL` leaves both empty, so `fairdm.E300` still refuses a production start.
- `fairdm/conf/settings/control_room.py` installs `dj_control_room_base`, `dj_redis_panel`, `dj_cache_panel`, `dj_celery_panel` and `dj_control_room`, and sets `REQUIRE_SUPERUSER: True` in `DJ_CONTROL_ROOM_SETTINGS`, `DJ_CONTROL_ROOM_BASE_SETTINGS` and each panel's dict. The panels also require `is_staff`, so a superuser whose staff flag is cleared is refused. The Redis panel names one instance at the cache's address and leaves editing, deleting and expiry changes off. `DJ_URLS_PANEL_SETTINGS` sets `ENABLE_TESTING: False`. Nothing turns on the agent interface, which answers not found. A production-critical check, `fairdm.E802` in `fairdm/conf/checks.py`, refuses to start a portal when an installed package's dictionary has neither `REQUIRE_SUPERUSER: True` nor `ALLOWED_GROUPS`, because the package's own default admits every staff account and a dictionary a portal assigns replaces FairDM's whole.
- `fairdm/contrib/admin/urls.py` mounts each installed panel under `ADMIN_URL`, ahead of the admin's own pattern, only while its app is installed (`apps.is_installed`). A panel's admin entry follows its own permission check.
- With development settings, `fairdm/conf/development.py` adds `dj_urls_panel` and `dj_signals_panel` to `INSTALLED_APPS` when they are installed. They are FairDM development dependencies and never runtime ones, because the dashboard lists every installed panel package.
- A portal changes a rule by assigning a package's settings dict after `fairdm.setup()` returns, and removes the dashboard by removing these apps from `INSTALLED_APPS`.

### The administration interface's tools

- `FixtureUploadView` (`fairdm/contrib/admin/views.py`), at `upload-fixture/` under the admin (`admin:upload_fixture`), is open to active superusers only. It writes the upload to a temporary file with the upload's extension, a compression suffix kept with the one before it (`get_full_extension`), runs `loaddata`, reports success or the error as a message, removes the file, and returns to the admin home page.
- `CustomAdminSite` (`fairdm/contrib/admin/sites.py`) adds django-adminactions' `export_as_fixture` to every list in the administration interface when the site is set up.
- django-hijack is installed and mounted at `hijack/`: a superuser's Users list offers an "Impersonate user" button, and `/hijack/` stays reachable for a person who has not agreed to the portal's documents.

### The portal template and the production stack

- `copier.yml` at the repository root sets `_subdirectory: template`, so `copier copy gh:FAIR-DM/fairdm` generates from `template/`, at FairDM's newest `v*` tag unless `--vcs-ref` names another. It asks four questions: `portal_name`, `package_name` (a Python identifier, its default made from the name), `domain` and `github_owner`. Python is 3.13. `fairdm_version`, not asked, is the checked-out tag without its `v` (`_commit`); `secret_key`, not asked and never recorded in `.copier-answers.yml`, is written only to the generated `.env`, which `.gitignore` leaves out and `_skip_if_exists` keeps an update from writing over. One task, `uv lock`, runs on `copy` only, which `--trust` allows.
- A generated portal holds `pyproject.toml` with `fairdm==<release>` and the development tools of `mvp-shared` at FairDM's tag, `uv.lock`, `config/` (settings on `fairdm.setup(apps=[<package>])`, URLs, WSGI and the Celery application), one app with `RockSample` and `DensityMeasurement` registered and their migration, `compose.yaml`, `compose.production.yaml`, `.env.example`, `Dockerfile`, a test, `README.md`, and `.github/` with three workflows and Dependabot. The template's own files that carry a platform value (`Dockerfile`, both compose files, the test workflow) have no template syntax, so the guides include them as they are; a test holds the image version, the PostGIS tag and the `mvp-shared` and shared-workflow tags equal to FairDM's.
- `compose.yaml`, the development stack, matches FairDM's own: PostGIS at the declared tag, `valkey/valkey:8`, the development server, a worker and a beat, all on `ghcr.io/fair-dm/fairdm:<image>-dev` with the checkout at `/app`, the dependencies in a `venv` volume, media in `media/` on disk and backups in a `backups` volume (FS-024).
- The portal's CI: `build.yml` calls `django-mvp/shared`'s `build.yml` at the tag FairDM's workflows use (Code Quality through pre-commit, Security Scan, Build Package); `tests.yml` runs the tests on the development image beside the declared PostGIS; `image.yml` builds the image from the Dockerfile on a pull request and publishes it to `ghcr.io/<owner>/<package>` from the default branch (`main`, `sha-<commit>`) and from a `v<version>` tag (`<version>`). Dependabot watches the `fairdm` pin and the workflow actions.
- `compose.production.yaml` reads every value from `.env`, which names it in `COMPOSE_FILE`. Services: `traefik` (`traefik:v3.8`; the Docker provider with nothing exposed by default and a constraint to the stack's own Compose project; `web` on 80 redirecting to `websecure` on 443; the `letsencrypt` resolver on the TLS challenge; the socket mounted read-only), `django` (`${PORTAL_IMAGE}:${PORTAL_IMAGE_TAG:-main}`, a health check that asks for `/` as the proxy would, the routing as labels), `worker` and `beat` from the same image, `postgres` at the declared PostGIS tag and `redis` on `valkey/valkey:8`, each with a volume, and `seaweedfs` (`chrislusf/seaweedfs:4.59`) under the `seaweedfs` profile, which takes `S3_ACCESS_KEY_ID` and `S3_SECRET_ACCESS_KEY` as its admin keys, refuses to start without them, creates the bucket on the first upload and is routed at `S3_DOMAIN`. Production is S3 only, one set of `S3_*` settings; email and Sentry are environment variables only.
- A server's own Traefik: a `compose.server.yaml` named in `COMPOSE_FILE` gives `traefik` a profile nobody turns on and joins `django` to that Traefik's network (`deploy-a-portal-with-the-production-stack.md`). Settings beyond the defaults are the portal's own, after `fairdm.setup()`.
- `docker/portal-template-test.sh`, the `Portal template` job of the `Image` workflow, generates a portal from the branch, installs the branch's FairDM as a wheel through a copy of the development image, builds the image on the branch's base images, starts the production stack with the SeaweedFS profile, and checks the HTTPS route, the HTTP redirect, one worker and exactly one beat, `check --deploy`, an upload and an encrypted backup in the bucket.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **Portals build on two published images that carry no FairDM** (`docs/adr/0034-portals-build-on-the-published-base-images.md`). Portals pin FairDM in their own lock files, often from git, so the image states only FairDM's system requirements. The development image doubles as the stage where a production portal's dependencies are installed.
- **The images have a version of their own, and no tag ever moves.** They change a few times a year while FairDM releases often. A maintainer releases them from the GitHub interface; a rerun completes a release that stopped part way. Which version a portal runs on is declared by FairDM (`docs/adr/0036-fairdm-declares-the-image-and-database-a-portal-runs-on.md`).
- **The start sequence is migrate, collect static files, the portal's steps, then serve, with no compression** (`docs/adr/0035-fairdm-does-not-compress-static-files.md`). Portal steps come after FairDM's, so FairDM's can change under them.
- **amd64 only**, until a portal or contributor needs another architecture.
- **`migrate` does not load the vocabularies; every portal has a required setup flow, and `sync_vocabularies` is one of its steps** (ruled 2026-12-16). For now that is several commands, which the deployment guides name in order. Command-line tooling to automate setting up and redeploying a portal is planned future work.
- **A production portal keeps its files and backups on S3, in one bucket by default** (`docs/adr/0053-a-production-portal-keeps-its-files-and-backups-on-s3.md`), and refuses to start without a bucket.
- **Backup schedules are periodic tasks, created when missing and never reset** (`docs/adr/0040-backup-schedules-are-periodic-tasks.md`). No setting decides a schedule, so a deployment never undoes a change made in the admin. Weekly on Sunday at 03:00, four of each kind kept.
- **Backups are encrypted to a public key; a production portal without one refuses to start** (`docs/adr/0041-backups-are-encrypted-to-a-public-key.md`). Backups on the database's own machine draw a warning, not an error.
- **Restoring stays a documented command**, never a button in the administration interface.
- **The operations dashboard is part of every portal, and only for superusers** (`docs/adr/0043-the-operations-dashboard-is-for-superusers-only.md`). Its panels are the published ones as they are; the Redis panel is read-only, nothing sends a request out of the portal, the agent interface stays off, and the URL and signal panels are development dependencies only.
- **"Portal developer" is the one name for whoever deploys a portal**; no new term is added.
- **A new portal is generated from a Copier template in FairDM's repository, versioned by FairDM's release tags** (ruled 2026-12-22). One tag gives the FairDM pin, the image version and the PostGIS tag together, and `copier update` moves all three. The template asks four questions; everything else is a default the developer changes in the generated files. The template's Dockerfile is the only portal Dockerfile, and the guides include the template's files.
- **The production stack runs the image the portal's CI publishes, behind Traefik, on S3 only** (ruled 2026-12-22). The server never builds. Traefik's routing lives on the `django` service as labels, so a server's own Traefik reads the same labels. SeaweedFS is bundled as an optional profile for groups with no S3 provider, reached through `S3_ENDPOINT_URL` like any other. Advanced setups are the developer's own settings; the guides describe the defaults only.

## Out of scope

- The development image for local work, FairDM's own compose stack as a development environment, development accounts, factories and fake data: FS-024.
- `fairdm.setup()`, the settings layers, the environment files and the production checks in general: FS-001.
- Who may sign in to the administration interface, the portal roles and their protected groups: FS-003. The administration interface's header and the portal's identity: FS-002.
- The vocabularies and what `sync_vocabularies` loads: FS-007. The licences a dataset carries, and the licences `seed_licenses` creates: FS-012.
- The signed-in dashboard and its link to the control room: FS-021.
- The person admin itself: FS-004.
- Hosting choices and managed services, which are the deploying group's decision (R26). Architectures other than amd64. Moving an existing portal onto the images or onto the portal template, which is each portal's own work.
- Backups of anything but the default database and the media files, and storage services other than a local directory and S3-compatible object storage, which a portal names through `STORAGES`.

## Code

- `docker/Dockerfile`, `docker/entrypoint.sh`, `docker/smoke-test.sh`, `docker/portal-template-test.sh`, `docker/publish.sh`, `docker/next-version.sh`; `.github/workflows/image.yml`, `image-release.yml`, `test-suite.yml`; `[tool.fairdm.platform]` in `pyproject.toml`; `docker-compose.yml`
- `copier.yml`; `template/` (`Dockerfile`, `compose.yaml`, `compose.production.yaml`, `.env.example.jinja`, `pyproject.toml.jinja`, `config/`, `{{ package_name }}/`, `.github/`)
- `fairdm/conf/settings/static_media.py` (`STORAGES`), `fairdm/conf/settings/database.py` (`DBBACKUP_CONNECTORS`, `DBBACKUP_CLEANUP_KEEP`), `fairdm/conf/environment.py` (`BACKUP_*`, `S3_*`), `fairdm/conf/development.py`, `fairdm/conf/checks.py` (`check_backup_key_present`, `check_backup_key_usable`, `check_s3_bucket_named`, `check_backup_storage_is_remote`)
- `fairdm/backups/` (`signals.py` `seed_default_tasks`, `tasks.py`, `run.py` `run_backup`, `keys.py` `BackupKey`, `media.py` `SkippingMediaBackup`, `management/commands/backup.py`)
- `fairdm/conf/settings/control_room.py`; `fairdm/contrib/admin/` (`urls.py`, `views.py` `FixtureUploadView`, `sites.py` `CustomAdminSite`)
- `fairdm/management/commands/seed_licenses.py`; `sync_vocabularies` from django-controlled-vocabularies
- Tests: `tests/test_docker/`, `tests/test_portal_template/`, `tests/test_backups/`, `tests/test_contrib/test_admin/test_control_room.py`, `tests/test_conf/test_settings/test_control_room.py`, `tests/test_conf/test_settings/test_static_media.py`
- Docs: `docs/portal-developers/guides/deployment.md`, `docs/portal-developers/how-to/` (`update-a-portal-to-a-newer-fairdm.md`, `add-a-start-step-to-a-container.md`, `run-a-background-worker-in-a-container.md`, `back-up-a-portal.md`, `restore-a-portal-from-a-backup.md`, `move-a-portals-files-and-backups-to-s3.md`), `docs/portal-developers/reference/container-images.md`, `management-commands.md`, `docs/framework/how-to/change-who-can-open-the-control-room.md`, `docs/administrators/how-to/check-the-portals-services-in-the-control-room.md`; ADRs 0034, 0035, 0036, 0040, 0041, 0043 and 0053 in `docs/adr/`
