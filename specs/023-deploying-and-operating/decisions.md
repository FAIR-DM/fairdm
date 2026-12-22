# FS-023 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/031-base-image/spec.md (its Clarifications session; the questions on what the images hold, how they are tagged and which architectures are built bear on the development image as well and are also in FS-024)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/031-base-image/decisions.md (all of it; the sections on the development image and FairDM's own compose stack bear on developing a portal as well and are also in FS-024)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/033-scheduled-backups/spec.md (its Clarifications session)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/033-scheduled-backups/decisions.md (all of it)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/035-control-room/spec.md (its Clarifications session)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/035-control-room/decisions.md (all of it)
- The maintainer's ruling of 2026-12-16 on setting up a portal, made while the specifications were consolidated (the section "Setting up and redeploying a portal")

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic. FR, SC, US and AS numbers are those of the specification the topic came from, linked above. Questions under a **Clarifications** heading were put to the maintainer, or answered from his replies, and are kept as they were answered.

## The base images and the start sequence

From 031.

Questions the specification settled, with the reasoning that is too long for the specification
itself. Each says what would reopen it.

### Clarifications

#### Session 2026-10-16

Each question was answered from the maintainer's replies while the feature was agreed, without
putting it to him again. The longer reasoning follows below.

- Q: Does the image contain FairDM itself? → A: No. It contains Python, uv, the system libraries
  and the start sequence. The portal's own lock file installs FairDM, so a portal that pins FairDM
  to a commit can still use the image.
- Q: Are images tagged by commit or by release? → A: By image release only. The images have a
  semantic version of their own, separate from FairDM's, because they change far less often than
  FairDM does: only when the Python version, the system libraries, uv or the start sequence
  changes. A maintainer releases a new version from the GitHub interface, choosing a patch, minor
  or major bump, as a FairDM package release is started. No tag moves once published, and there is
  no `latest` tag. FairDM's changelog says when a FairDM release needs a newer image. The
  maintainer changed this from per-FairDM-release tags during the build, on 2026-10-19.
- Q: Which architectures are built? → A: amd64 only.
- Q: Does the default start run the `django-setup-tools` pipeline? → A: No. It runs the sequence
  portals use today, without its compression step: apply migrations, collect static files, then
  serve. #193 decides whether that changes.
- Q: Does the start sequence compress static files? → A: No. Nothing in FairDM uses
  django-compressor, and its `compress` command fails when no template uses `{% compress %}`, so
  the start could never succeed. FairDM stops depending on django-compressor, and its settings and
  the `compress` step go with it. The maintainer decided this during the build.
- Q: Does a portal's production image need the development image? → A: Yes, as the stage where
  its dependencies are installed. Portals install FairDM and its addons from git, and some
  dependencies compile, so that stage needs git and build tools that the runtime image leaves out.

### D1. The images do not contain FairDM

A portal installs FairDM through its own lock file. The GHFDB portal pins FairDM, fairdm-geo and
fairdm-discussions to git commits through `[tool.uv.sources]`. If the image installed FairDM, its
copy would either be replaced by the portal's on every build, or would fight it. Leaving FairDM out
makes the image a statement about FairDM's system requirements only, which is the part every
portal currently repeats.

**Reopen if** FairDM is published to a package index and portals stop pinning it from git.

**ADR:** docs/adr/0034-portals-build-on-the-published-base-images.md

### D2. The images have a version of their own

The images change only when the Python version, the system libraries, uv or the start sequence
changes, a few times a year, while FairDM releases often. The maintainer first chose tags that
follow FairDM's releases, then on 2026-10-19 chose a separate semantic version, released from the
GitHub interface with an Image Release workflow that takes a patch, minor or major bump the way
FairDM's package release does. A FairDM release that needs a newer image says so in its changelog.
Image releases are tagged `image-v<version>` so they never collide with FairDM's `v<version>`.

No tag moves once published, and there is no `latest`. The image last published as
`ghcr.io/fair-dm/fairdm:latest` stopped being updated when its repository was archived. Portals
building on it broke without warning, because a moving tag gives no signal when it stops moving.

**Reopen if** most FairDM releases start changing the image, which would make the two versions
move together.

**ADR:** docs/adr/0034-portals-build-on-the-published-base-images.md

### D3. A production portal uses both images

Portals install FairDM and its addons from git, and some of their dependencies compile. Installing
them needs git and build tools, which have no place in a production container. The development
image carries them, so it serves as the stage where a portal installs its dependencies, as well as
the local development image. The runtime image carries only what FairDM needs to run.

**ADR:** docs/adr/0034-portals-build-on-the-published-base-images.md

### D4. The start sequence is the one portals run today, without compression

The GHFDB portal starts with migrate, collectstatic, compress, then gunicorn. The setup pipeline
configured through `django-setup-tools` lists different steps (`preload`, `sync_site_id`) and is
never called (#193). Choosing between the two belongs to #193. The image takes the sequence that
is known to run a portal in production.

**Reopen when** #193 settles the sequence.

**ADR:** none — the start sequence is recorded in ADR 0034 and is #193's to settle

### D5. amd64 only

The deployed portal and the people developing on FairDM today all run on amd64. Building for arm64
doubles the build and is not needed by anyone yet.

**Reopen when** a portal or a contributor needs arm64.

**ADR:** none — a build setting to change when someone needs arm64, nothing depends on it

### D6. The first image release can be made as soon as this merges

The images are no longer tied to FairDM's releases, so v0.1.0 needs no images of its own. The
first image release is made from the Actions tab after the merge, with an explicit version
(`1.0.0`). The example Dockerfile carries no default version, so a portal always writes one.

**ADR:** none — a one-off about the first release

### D7. Publishing completes a partial set instead of refusing it

The review found that refusing to publish when either tag exists leaves a release with one
image for good if the second push fails. Publishing pushes only the tags that are missing and
leaves existing ones alone, which keeps every published tag fixed and lets a rerun finish the
pair. A concurrency group stops two runs on the same tag from racing.

**ADR:** docs/adr/0034-portals-build-on-the-published-base-images.md

### D8. The demo stops overriding its environment's compression settings

`config/settings.py` set `COMPRESS_ENABLED = True` and `COMPRESS_OFFLINE = False` after
`fairdm.setup()`, from the repository's first commit. With them the start sequence's `compress`
refuses to run, so the example Dockerfile could not build a working demo. Both lines go and the
framework's per-environment values apply.

**ADR:** none — a demo settings cleanup, superseded in effect by D11

### D9. Review watch items

From the review, carried into the work rather than re-planned:

- name each environment variable passed to `docker run`; docker does not expand `POSTGRES_*`
- requests in the smoke test send `X-Forwarded-Proto: https`
- `docker buildx imagetools inspect` exits non-zero on errors as well as on absence
- the runtime image's `COPY --chown` makes portal code writable by the server; FR-004 does not
  require otherwise, so it stays as planned
- the matrix's Python version no longer selects Python inside the image; it stays at 3.13, which
  the image provides

**ADR:** none — implementation watch items for this feature only

### D10. The smoke test asks the container for its own pages

**Decision.** `docker/smoke-test.sh` requests `/` with `docker exec` and Python's standard library,
inside the portal container, and passes the database and Redis hosts in by environment variable.
It publishes no port.

**Why.** Docker Desktop does not give containers the host's network, and a CI runner does. A
request made from inside works the same on both, and the image already has Python. Only the
database and Redis hosts differ between the two places, so those are the script's only
network inputs.

**Revisit if.** A check needs to reach the container from outside, for instance through a proxy.

**ADR:** none — local to the smoke test

### D11. FairDM stops depending on django-compressor

The `compress` step failed on the demo with `No 'compress' template tags found in templates`. No
template in FairDM, the demo, the django-mvp packages or the GHFDB portal uses `{% compress %}`, and
`COMPRESS_OFFLINE` is on in production, so the step could never succeed. Asked during the build,
the maintainer decided to remove django-compressor and the `compress` step. django-libsass goes
with it, because its only use was as compressor's SCSS precompiler. The start sequence is migrate,
collectstatic, the portal's steps, then gunicorn. This amends FR-005 and adds FR-020, approved by
the maintainer in the session on 2026-10-16.

**Reopen if** a portal needs offline compression back, in which case it belongs to that portal.

**ADR:** docs/adr/0035-fairdm-does-not-compress-static-files.md

### D12. The smoke test copies its start step into the container

**Decision.** `docker/smoke-test.sh` creates the web container, copies the start step into
`/docker-entrypoint.d` with `docker cp`, then starts it. It does not bind-mount the step.

**Why.** Docker Desktop with `docker.exe` receives an empty directory when a WSL path is bind-mounted
by `docker run --volume`, so the step never ran locally. Copying works the same on Docker Desktop
and on a CI runner. The step logs a line to stderr, the same stream as gunicorn, so the script can
compare their order in the container log.

**Revisit if.** The script only ever runs on Linux runners and a mount reads more simply.

**ADR:** none — local to the smoke test

### D13. In the compose stack the worker waits for the web service to be healthy

**Decision.** `django` has a healthcheck that requests the home page, and `celeryworker` depends on it
being healthy. Both still run `uv sync --locked`, as the plan says.

**Why.** Both services mount the same `venv` volume. Started together, the two installs raced: the web
service failed with "failed to remove directory /opt/venv: Permission denied" and the worker started
without a `celery` executable. With the worker waiting, its `uv sync` finds the environment complete
and returns at once.

**Revisit if.** The development image ships an environment of its own, which would make the first
`uv sync` unnecessary.

**ADR:** none — local to the development compose file

### D14. publish.sh asks about both tags before it pushes either

**Decision.** `docker/publish.sh VERSION [REPOSITORY]` runs `docker buildx imagetools inspect` on
`<version>` and `<version>-dev` first, and only then tags and pushes whichever is missing. The local
images come from `RUNTIME_IMAGE` and `DEVELOPMENT_IMAGE` (defaults `fairdm-base:ci` and
`fairdm-base:ci-dev`, the names image.yml builds), the docker command from `DOCKER`.

**Why.** Section P6 of the implementation plan (https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/031-base-image/plan.md) says an authentication or network error stops the script before anything is
pushed. Checking and pushing one tag at a time would push the first tag and then stop on an error
asking about the second. Environment variables for the image names keep the argument list the plan
gives, and match how smoke-test.sh takes `DOCKER`.

**Revisit if.** A third image joins the release, which would make a loop over images worth its lines.

**ADR:** none — local to the publish script

### D15. The demo portal is built with the engine's own builder

**Decision.** In image.yml the runtime and development images are built with
`docker/build-push-action` (container builder, GitHub Actions cache, `load: true`), and the portal
with `docker buildx build --builder default --load`.

**Why.** The portal Dockerfile starts `FROM fairdm-base:ci-dev`, an image that exists only in the
engine's image store. A container builder cannot see that store: a probe with `FROM fairdm-dev:ci`
failed with "pull access denied", and the engine's builder built it. The portal build needs no cache.

**Revisit if.** The runner's builder is not named `default`, which the first run on a runner shows,
or the images are pushed to a registry before the portal is built.

**ADR:** none — local to the image workflow

### D16. publish.sh has tests, and they sit in tests/test_docker

**Decision.** `tests/test_docker/test_publish.py` runs the script with a stand-in `docker` command
and checks which pushes it makes: both tags, one tag, none, and none when the registry cannot be
asked. The list of files the work was to change names no test directory.

**Why.** Skipping a published tag and pushing nothing on an error are the script's contract, and a
registry run recorded as evidence for the work shows them once. The tests keep showing them. The directory
is declared in `pyproject.toml` as a test directory that does not mirror the source tree.

**Revisit if.** A review would rather the script's evidence stay a one-time run.

**ADR:** none — test placement for one script, covered by the testing standard

### D17. Image releases come from a dispatched workflow, and their version from the tags

**Decision.** `.github/workflows/image-release.yml` runs from the Actions tab on `main` with a bump
input. `docker/next-version.sh` works out the version from the `image-v<version>` tags. The run
calls `image.yml` to build and check, then one job publishes with `docker/publish.sh` and creates
the tag and the GitHub release last, with notes listing the commits that changed `docker/`.
`image.yml` publishes nothing and no longer runs on releases.

**Why.** The maintainer asked to release images from the GitHub interface the way he releases a
package. FairDM's package release goes through a pull request because the version lives in
`pyproject.toml`. The image's version lives only in its tags, so there is nothing to review and
the release can be one run. Creating the tag last means a run that stopped after publishing
works out the same version again and completes. This change was written directly,
without a separate piece of work for it: it rewires two workflows and one small script, and the context was
already in hand.

**Revisit if.** The image gains a version file or a changelog of its own that should be reviewed
before a release.

**ADR:** none — recorded in ADR 0034's decision

## Scheduled backups and restoring

From 033.

Rationale too long to keep in the specification, and every ambiguity resolved while it was written.

### Clarifications

#### Session 2026-10-26

Each question was answered from the maintainer's replies while the feature was agreed, without
putting it to him again. The longer reasoning follows below.

- Q: Where does a portal change how often backups run? → A: In the administration interface's
  periodic tasks, and nowhere else. FairDM ships one periodic task for the database and one for the
  media, each weekly on Sunday at 03:00 in the portal's time zone. Neither schedule is an
  environment variable or a setting. The maintainer ruled out environment variables and cron
  strings as not user friendly.
- Q: What happens to a schedule someone has changed when the database is brought up to date
  again? → A: Nothing. The two default tasks are created only when they do not exist, and an
  existing task is never reset. A task that has been deleted is created again on the next update,
  so the way to stop a backup is to disable its task.
- Q: What happens in production when no encryption key is supplied? → A: The portal refuses to
  start, with the other production-critical checks. Backups are encrypted by default, and FairDM
  ships no working default for a security-critical value. In development a portal without a key
  makes unencrypted backups, so the development stack needs no key to try backups.
- Q: Is the warning about backups on the database's machine an error? → A: No, a warning. A group
  may copy its backup directory off the machine by other means, and it can silence the warning in
  the usual way.
- Q: Are a production portal's backups stored in the media bucket? → A: Yes, under a prefix of
  their own, so a production portal needs one bucket and one set of credentials. A portal can name
  a different bucket for backups.

### D1. Which backup package


FairDM keeps django-dbbackup, which it already depends on. A different package with a similar
name, django-db-backups, was considered and set aside: it is at version 0.1, stores backups only
on local disk or Dropbox, describes itself as a minimal implementation for its author's own use,
and installs management commands with the same names as django-dbbackup's, so the two cannot be
installed together. The maintainer confirmed django-dbbackup was the package he meant.

**ADR:** none — keeps a dependency the project already had

### D2. Schedules live in the periodic task table, not in configuration


An earlier reading made each schedule an environment variable holding a cron expression. The
maintainer rejected it: "This is not user friendly. We already include celery_beat which I'm
pretty sure allows portal devs to set task schedules in the admin site. We should be shipping items
in celery_beat by default, then a dev can change it in the admin site if required."

FR-015 follows from that. If a setting could also decide a schedule, there would be two places a
schedule comes from, and a change in the administration interface could be undone by a deployment.

**ADR:** docs/adr/0040-backup-schedules-are-periodic-tasks.md

### D3. Created when missing, never reset


The default tasks must exist without anyone creating them, and a developer's changes must survive
every later deployment. Creating each task only when no task of its name exists does both. The cost
is that a deleted task comes back on the next database update. That is accepted: the task's enabled
state is the supported way to stop a backup, and it is what the documentation shows.

**ADR:** docs/adr/0040-backup-schedules-are-periodic-tasks.md

### D4. Weekly, Sunday 03:00


The maintainer judged nightly too often for a typical research portal. Sunday 03:00 in the
portal's own time zone avoids working hours for most groups. Retention defaults to four of each
kind, a month of weekly backups, replacing the ten that the existing settings keep.

**ADR:** none — a default a portal changes in the admin

### D5. Encrypted by default, refused in production without a key


The maintainer asked for backups to be encrypted by default. FS-001 already rules that the
baseline never supplies a working default for a security-critical value and that a production
portal omitting one refuses to start. An encryption key is such a value, so a production portal
without one refuses to start (FR-011). A development portal makes unencrypted backups instead, so
that the development stack can try backups with no key to manage (FR-012).

Encryption is to a public key. The portal holds only the public half, so a portal that is
compromised does not expose its own past backups.

**ADR:** docs/adr/0041-backups-are-encrypted-to-a-public-key.md

### D6. A warning, not an error, for backups on the database's machine


Some groups copy a backup directory off the machine with tools of their own. Refusing to start
would force them to fake an off-site location. The warning is a system check like the others, so
`SILENCED_SYSTEM_CHECKS` silences it.

**ADR:** none — the behaviour of one check, documented in the checks reference

### D7. The backup bucket when media is in S3


The default is the media bucket under a prefix holding only backups, so a portal that already has
S3 credentials needs nothing new. A backup in the bucket it protects shares that bucket's fate, so a
separate bucket can be named (FR-017) and the documentation recommends one. Retention is confined to
the backup prefix (FR-018), because a pruning step that could reach media files would be the most
dangerous part of the feature.

**ADR:** none — a default location, documented in the settings reference

### D8. One name for the person who deploys


During agreement a new term, "portal operator", was proposed for whoever runs the deployment,
because "Portal Administrator" is already a portal role. FairDM's documentation already splits its
readers: portal developers build and deploy a portal, and administrators look after a running one
through the administration interface. The deployer is a portal developer, and the maintainer
described the person changing a schedule as "a dev". The specification uses "portal developer"
throughout and adds no new term, keeping one name for one thing.

**ADR:** none — wording in this specification only

### D9. #597 is taken in


#597 reports that neither image has a PostgreSQL client, so no backup can run in a container. That
gap is a precondition of this feature rather than a separate decision, so FR-007 covers it and the
feature's pull request closes #597.

**ADR:** none — scope of this feature only

### D10. Two stories, not six


The first draft had six stories: default backups, the encryption key, changing a schedule, S3
storage with its warning, restoring, and a backup by hand. The maintainer asked for them to be
condensed. Encryption, the storage location, the warning and the schedule are all parts of one
thing a developer gets, a portal that is backed up by default, so they are scenarios under US1.
A backup by hand is not a story of its own either: the periodic task screens already run a
selected task at once, so it is one more scenario under US1. Restoring is a separate thing a
developer sets out to do, and stays US2. Nothing was dropped. Every scenario and requirement of the
first draft is still in the specification.

**ADR:** none — how this specification is organised

### D11. Trust in the backup key is set for each backup


django-dbbackup 5.3.1 overwrites its `DBBACKUP_GPG_ALWAYS_TRUST` setting with
`DBBACKUP_GPG_RECIPIENT` when it is imported, and FairDM never sets the recipient there, so trust
would be off when a backup is encrypted. gpg refuses a key of unknown trust, so every encrypted
backup would fail. The keyring FairDM builds for each backup holds only the portal's own public
key, so FairDM sets trust on for the duration of the call, with the recipient, and restores both
afterwards. The setting is not used at all, since it has no effect.

**ADR:** none — a workaround local to the backup code, explained where it is made

### D12. The plan's smaller corrections before building


The plan was read against the installed packages before any code was written, and these changed:

- django-dbbackup reads its settings once at import, so tests patch its settings module rather
  than using `override_settings`, and the backup and restore tests use a transactional database,
  because `pg_dump` and `pg_restore` use connections of their own.
- A private key supplied as `BACKUP_PUBLIC_KEY` is refused like any other unusable key, so a portal
  can never hold the key that decrypts its own backups.
- Inspecting the key and preparing its keyring are one class, used by both the production check and
  the backup, instead of two routines that each import the key.
- The media backup skips the backup prefix only when the backups share the media bucket. Locally
  the backup directory and the media directory are siblings, so there is nothing to skip.
- The dependency floor becomes django-dbbackup 5.3, which the whole design relies on.
- The test modules mirror the source tree, and the default-task receiver lives in `signals.py`, as
  the repo's standards ask.
- A placeholder task in the restore story was dropped. Any settings change the restore tests need is
  made as their own green step.
- `BACKUP_PUBLIC_KEY` accepts a key written with `\n` escapes on one line as well as a quoted
  multi-line value.
- Changing a schedule in the admin without a restart is the job of django-celery-beat's database
  scheduler, and is not tested again here.

**ADR:** none — each is local to this feature's code and tests

## The control room

From 035.

### Clarifications

#### Session 2026-11-08

Each question was answered from the maintainer's request and the reasoning agreed with him before
specifying, without putting it to him again. The longer reasoning follows
below.

- Q: Who can open the dashboard? → A: Superusers only. The package's default is any staff
  account, and FairDM's administration interface also admits holders of a rights-carrying portal
  role. The Redis panel can read and delete keys and the background-task panel shows task
  arguments, which may hold personal data, so access is limited to the accounts that already
  control everything else in the portal.
- Q: Which panels are part of every portal? → A: Redis, cache and background tasks, the three
  services every portal already runs. The URL and signal panels describe the code rather than the
  running portal, so they appear only in development.
- Q: Can a portal turn the dashboard off? → A: Yes. A portal that leaves it out of its settings no
  longer has the dashboard, and the rest of the portal is unaffected.
- Q: Can a portal change who has access? → A: Yes, through the package's own settings. A portal's
  values win over FairDM's.
- Q: Where is the dashboard? → A: Inside the administration interface, at whatever address the
  portal gives that interface, so a portal that moves its administration interface moves the
  dashboard with it.
- Q: Does the URL panel send test requests to addresses? → A: No. The package can send a real
  request to an address to show how it answers, which is a request leaving the portal. FairDM turns
  that off and keeps the list of routes.
- Q: Can the Redis panel change or delete keys? → A: No. The package leaves editing, deleting and
  expiry changes off unless a portal turns them on, and FairDM keeps them off. The cache panel's own
  editing stays, for superusers only.
- Q: How does a portal get the URL and signal panels? → A: It adds the two packages to its own
  development dependencies. FairDM does not install them for every portal, because the dashboard
  lists every installed panel and a production portal would then show links to panels it does not
  serve. FairDM's development settings turn them on whenever they are installed.
- Q: What happens when Redis or the worker is down? → A: The dashboard and its panels still open
  and say the service cannot be reached. The rest of the administration interface is unaffected.

### D1 — Access is limited to superusers

The package's own default admits any staff account. FairDM's administration interface goes
further and admits holders of a rights-carrying portal role who are not staff at all
(`fairdm/contrib/admin/sites.py`). Those people curate records and manage contributors.

The panels reach the portal's infrastructure. The cache panel can change and delete entries, and
the background-task panel shows the arguments each task was called with, which can include
personal data. Neither belongs to the people who curate records, so the dashboard is limited to
superusers, the accounts that can already do everything else in the portal.

A portal that wants a narrower or wider rule sets the package's access settings itself. FairDM's
values are defaults a portal's own settings override, the same as every other setting FairDM
supplies.

**ADR:** docs/adr/0043-the-operations-dashboard-is-for-superusers-only.md

### D2 — Which panels every portal gets

The three panels shipped for every portal match the three services every portal already runs:
Redis, the cache held in it, and Celery. None of them adds a service on the server.

The URL and signal panels describe the portal's code, not its running state. They are useful to
the person building a portal and of no use to the person running it, and listing every route and
receiver of a production portal tells an attacker more than it tells an operator. They are offered
only with development settings.

**ADR:** docs/adr/0043-the-operations-dashboard-is-for-superusers-only.md

### D3 — The AI-agent interface stays off

The package offers an interface through which an AI agent can call every panel's tools. It is off
unless a portal turns it on, with a token and a named account. FairDM leaves it off and sets
nothing for it: turning it on is a decision about who outside the portal may reach its
infrastructure, and that belongs to the people running the portal.

**ADR:** none — the package's own default, left as it is. Nothing to inherit.

### D4 — No panels written for FairDM

The published panels are adopted as they are. Writing FairDM's own panels, or restyling the
dashboard to match the portal, would be custom code for something an established package already
does.

**ADR:** none — adopting a package as published is the repo's standing practice, not a new decision.

### D5 — No request leaves the portal, and Redis stays read-only

Found while researching, after the specification was approved, and written into it as FR-013 and
FR-014. Both narrow the feature, so the specification was not put to the maintainer for approval again.

- The URL panel can send a real HTTP request to an address a user types, to show how it answers.
  That is a request leaving the portal, which the feature rules out, so FairDM turns it off. The
  list of routes stays.
- The Redis panel's key editing, deletion and expiry changes are off unless a portal turns them on
  per instance. FairDM leaves them off. Reading the portal's state is the feature. Changing Redis
  under a running portal is a separate decision for the people running it.

**ADR:** docs/adr/0043-the-operations-dashboard-is-for-superusers-only.md

### D6 — The dashboard is part of FairDM's core, not an addon

The constitution leaves advanced dashboards to addons. This dashboard is about running the portal,
not about its research data. It serves G16, a research group with no operations staff runs its own
portal, and that group is exactly the one that would not know to install an addon. The maintainer
decided it ships with every portal.

**ADR:** none — the maintainer's placement decision for this feature, recorded here and in the specification.

### D7 — The URL and signal panels are development dependencies only

Found in review. The dashboard finds panels from the packages installed in the
environment, not from the apps a portal turns on. A panel package installed in production but not
turned on would still appear in the administration sidebar, and its link would fail. So FairDM
does not install the two packages for every portal. They are in FairDM's own development
dependencies, and FairDM's development settings turn them on wherever they are installed. A portal
developer who wants them adds the two packages to the portal's development dependencies. This
narrows US2, so the specification was not put to the maintainer for approval again.

**ADR:** docs/adr/0043-the-operations-dashboard-is-for-superusers-only.md

## Setting up and redeploying a portal

From the maintainer's ruling of 2026-12-16, made while the specifications were consolidated. None of the specifications above held it. FS-007's decisions record the same ruling for the vocabularies.

- **`migrate` does not load the vocabularies. Every portal has a required setup flow, and
  `sync_vocabularies` is one of its steps.** Ruled by the maintainer on 2026-12-16. For now,
  getting a portal running takes several commands: `migrate`, which creates the tables and
  installs the portal roles (FS-003); `sync_vocabularies`, which loads the vocabularies FairDM's
  fields draw their terms from (FS-007); `seed_licenses`, which creates the recommended licences;
  and `createsuperuser`, for the first account that can open the administration interface. The
  developer tutorial runs them in that order (`docs/portal-developers/tutorial/1-set-up-the-portal.md`
  and `4-add-your-records.md`). The runtime image's `web` start sequence runs only `migrate` and
  `collectstatic` of these. A portal runs the others by hand, or adds the ones that are safe to
  repeat as start steps, which `docs/framework/reference/settings-and-deployment/management-commands.md`
  advises for `seed_licenses`, "beside `sync_vocabularies`". A portal can create records once
  its setup has run `sync_vocabularies`.
- **Planned future work: command-line tooling to set up and redeploy a portal.** Command-line
  tooling to automate setting up and redeploying a portal is planned future work, and belongs to
  deploying and developing a portal (FS-023 and FS-024). Until it exists, setting up a portal is
  the separate commands above, and redeploying one is building its image again and starting the
  containers. #193 ("The deployment setup pipeline is configured but never invoked"), which asked
  whether a configured setup pipeline should run when a container starts, is still open; the
  pipeline it named was removed in #610.

## The portal template and the production stack

Ruled by the maintainer on 2026-12-22, on https://github.com/FAIR-DM/fairdm/issues/840, after
storage was settled in ADR 0053.

- **Copier, with the template in FairDM's repository.** `copier.yml` at the root and the files
  in `template/`, so the template's versions are FairDM's `v*` tags and a portal moves FairDM and
  the template together with `copier update --vcs-ref v<version>`. Cookiecutter was rejected: it
  cannot update a generated project.
- **Four questions**: the portal's name, the Python package, the domain and the GitHub owner.
  Python 3.13 is fixed. A random secret key goes to the local `.env` only.
- **The template's Dockerfile replaces `docker/portal.Dockerfile`**, so there is one copy, and the
  guides include the template's Dockerfile and compose files. To be included as they are, those
  files carry no template syntax; a test holds their image version and PostGIS tag equal to
  `[tool.fairdm.platform]`.
- **The production stack**: Traefik with the routing as labels on `django`, Let's Encrypt, HTTP
  sent to HTTPS and the Docker socket mounted read-only; `django`, `worker` and exactly one `beat`
  from the image the portal's CI publishes to `ghcr.io/<owner>/<package>`, which the server pulls
  and never builds; PostGIS and Valkey; SeaweedFS as an optional profile for groups with no S3
  provider. Production is S3 only, with one set of `S3_*` settings. Email and Sentry are
  environment variables only. Advanced setups are the developer's own settings overrides.
- **Decided while building it.** Traefik is constrained to its own Compose project, because on a
  server running other labelled containers the Docker provider otherwise routes and requests
  certificates for all of them. SeaweedFS takes the portal's S3 keys as its admin keys and refuses
  to start without them, because with no keys it lets anyone read and write. It is served at
  `S3_DOMAIN`, because an uploaded file's address is a signed link to the bucket that the
  visitor's browser follows. The stack reads `COMPOSE_FILE` and `COMPOSE_PROFILES` from `.env`,
  so a server's own Traefik is a second compose file there rather than an edit `copier update`
  would conflict with. The image is tagged `main` and `sha-<commit>` from the default branch and
  `<version>` from a `v<version>` tag; `PORTAL_IMAGE_TAG` chooses one, default `main`.
- **The check on every pull request** generates a portal from the branch with the branch's FairDM
  installed as a wheel, so a change to the template and to FairDM together is checked together.

## Rulings during the review of this specification

From the maintainer's rulings of 2026-12-16, made on the pull request that wrote this specification.

- **Upgrading a portal and reading its logs stay part of deploying a portal** (ruled by the
  maintainer on 2026-12-16). `docs/ROADMAP.md` marks R26 delivered, but its deliverable "upgrades
  and log access documented" has no page. FS-023 US-13 keeps it as declared and not yet built,
  tracked in https://github.com/FAIR-DM/fairdm/issues/890.

## Where the code differs

Checked against the code on this branch. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

- **A portal learns its image version from FairDM's `pyproject.toml`, not from the changelog**
  (base images, Clarifications Q2 "FairDM's changelog says when a FairDM release needs a newer
  image", D2, and the 031 specification's FR-019). `docs/adr/0036-fairdm-declares-the-image-and-database-a-portal-runs-on.md`
  replaced that mechanism: FairDM's `pyproject.toml` holds `[tool.fairdm.platform]` with
  `image = "1.0.0"` and `postgis = "17-3.5"`, a portal reads the table at the FairDM release or
  commit it pins and runs on that image and that PostGIS tag, and FairDM's `Test suite` and `Image`
  workflows read the PostGIS tag from it. `image` is raised in the pull request that follows an
  image release. Step 1 of `docs/portal-developers/how-to/settings-and-deployment/deploy-a-portal-in-a-container.md`
  tells a portal to read it.
- **The runtime image also carries the backup tools, a backup directory and a `beat` command**
  (base images, research "What the code and the environment already give", R2, R3 and R4; the
  031 specification's FR-002 and its Key entity "Runtime image"). `docker/Dockerfile` installs
  `gdal-bin`, `gnupg`, `libpq5` and `postgresql-client-17`, sets `BACKUP_DIR=/var/lib/fairdm/backups`
  and creates that directory owned by `fairdm`. `docker/entrypoint.sh` has a `beat` command beside
  `worker`, which runs `celery --app $CELERY_APP beat` with none of the web steps. All three came
  with the backups (#602, "Scheduled, encrypted backups of the database and media"), as the
  backups research's "PostgreSQL client tools", "Encryption" and "Running the scheduler" planned.
  `docs/adr/0034-portals-build-on-the-published-base-images.md` names only `web` and `worker`.
- **The start sequence has no compression step** (base images, R4 and R8, which list `compress`,
  and research "Static files", which says `COMPRESS_OFFLINE` is on). D11 removed it during the
  build: `docker/entrypoint.sh` runs `migrate --noinput`, `collectstatic --noinput`, each start
  step, then `exec gunicorn`, and FairDM depends on neither django-compressor nor django-libsass
  (`docs/adr/0035-fairdm-does-not-compress-static-files.md`). Since #690 ("Give production static
  files hashed names") the production static storage is WhiteNoise's
  `CompressedManifestStaticFilesStorage` (`fairdm/conf/settings/static_media.py`), which writes
  hashed and compressed copies of each collected file; ADR 0035's "does not compress" means
  bundling with django-compressor.
- **Images are published only by the Image Release workflow** (base images, R10, which has
  `image.yml` publish on `release: published` when the ref is a `v*` tag, and the planning note's
  adoption of per-release tags). D17 replaced that: `.github/workflows/image.yml` runs on pull
  requests, on pushes to `main`, by hand and when called, and publishes nothing;
  `.github/workflows/image-release.yml` is started from the Actions tab with a bump, works out the
  version with `docker/next-version.sh`, calls `image.yml` to build and check, then publishes with
  `docker/publish.sh` and creates the `image-v<version>` tag and release.
- **django-setup-tools is gone, and the question it raised is still open** (base images, R4 "Not
  adopted", D4, and Clarifications Q4). The `DJANGO_SETUP_TOOLS` block and the dependency were
  removed in #610 ("Remove unused runtime dependencies"). #193 ("The deployment setup pipeline is
  configured but never invoked") is still open. The web start sequence runs only `migrate` and
  `collectstatic` of a portal's setup; the other steps are the portal's own (see "Setting up and
  redeploying a portal" above).
- **The deployment guide and its neighbours are several pages, at other paths** (base images,
  "What the code and the environment already give" and the 031 specification's FR-018; the
  control room's research, "What already exists", which names `docs/developers/reference/settings.md`).
  Building and running a portal's image is
  `docs/portal-developers/how-to/settings-and-deployment/deploy-a-portal-in-a-container.md`, with
  `add-a-start-step-to-a-container.md` and `run-a-background-worker-in-a-container.md` beside it;
  the images, their variables, commands and start steps are described in
  `docs/framework/reference/settings-and-deployment/container-images.md`, and why they have a
  version of their own in `docs/framework/explanation/how-the-container-images-are-versioned.md`.
  Backups are `back-up-a-portal.md` and `restore-a-portal-from-a-backup.md` in the same how-to
  folder. The settings reference is `docs/framework/reference/settings-and-deployment/settings.md`.
  The control room is `docs/framework/how-to/roles-and-permissions/change-who-can-open-the-control-room.md`
  and `docs/administrators/how-to/check-the-portals-services-in-the-control-room.md`. Using the
  development image for local work is described with developing a portal (FS-024).
- **A production portal has no local-disk storage, for files or for backups** (backups, research
  "Storage selection", whose first row sends backups to `BACKUP_DIR` when media is local, and
  D7; the 033 specification's FR-006 and FR-016). Since #842 ("Keep a production portal's
  uploaded files and backups on S3", `docs/adr/0053-a-production-portal-keeps-its-files-and-backups-on-s3.md`)
  the production `STORAGES` keep media on S3 and backups in the same bucket under `backups`, or in
  `BACKUP_S3_BUCKET_NAME` (`fairdm/conf/settings/static_media.py`), configured by the `S3_*`
  variables, with `S3_ENDPOINT_URL` for a provider other than AWS. A production portal whose S3
  storage names no bucket refuses to start (`fairdm.E702`, `check_s3_bucket_named` in
  `fairdm/conf/checks.py`). Development keeps both on the local disk, the backups at `BACKUP_DIR` or
  `BASE_DIR / "backups"` (`fairdm/conf/development.py`). `fairdm.W700` is therefore given only when
  a production portal assigns its own `STORAGES["dbbackup"]` to a `FileSystemStorage`, and its
  hint says to remove that assignment. A portal that kept its files on a volume moves them with
  `docs/portal-developers/how-to/settings-and-deployment/move-a-portals-files-and-backups-to-s3.md`.
- **A default backup task is found by its task path, not its name** (backups, Clarifications
  "What happens to a schedule someone has changed…", research "Ship the schedules as
  django-celery-beat entries", "creating a task only when none of its name exists", and D3).
  `seed_default_tasks` in `fairdm/backups/signals.py` skips a default task when any periodic task
  runs `fairdm.backups.tasks.backup_database` or `fairdm.backups.tasks.backup_media`, so a task
  someone renamed keeps its schedule and is not created a second time. The change was made while
  the backups were built, after a review finding, in the same pull request (#602).
  `docs/adr/0040-backup-schedules-are-periodic-tasks.md` still says "no task of that name".
- **The Redis panel reads the cache's address as the baseline settings give it** (control room,
  research finding 5, "FairDM points it at `REDIS_URL`"). `DJ_REDIS_PANEL_SETTINGS` in
  `fairdm/conf/settings/control_room.py` names one instance whose address is
  `CACHES["default"]["LOCATION"]` when that file is read, which is `REDIS_URL` in production. The
  development settings later swap the cache to memory when `REDIS_URL` is not set, and the panel
  keeps the baseline address.
- **A superuser must also be staff to open the control room** (control room, Clarifications "Who
  can open the dashboard?" and research finding 2). The panels check `is_staff` before
  `is_superuser`, as finding 2 found, and
  `docs/framework/how-to/roles-and-permissions/change-who-can-open-the-control-room.md` says a
  superuser whose staff flag is cleared is refused.
