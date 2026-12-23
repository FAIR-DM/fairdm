# FS-024 decisions

Built from:

- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/017-portal-roles/spec.md (the clarification "Do the development accounts belong to the demo application?"; FS-003 holds the other clarifications)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/017-portal-roles/decisions.md (the opening and D7, D16, D29, D30 and D31, the development accounts; FS-003 holds the rest of the file)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/spec.md (the clarification of the 2026-09-25 session on which accounts development data uses)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/018-overview-pages/decisions.md (the opening and D9, the development data; the rest is with FS-009, FS-011 to FS-015 and FS-008)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/019-contributor-overview-pages/decisions.md (the opening and D5 and D12, the development data; the rest is with FS-004, FS-005 and FS-008)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/031-base-image/spec.md (the clarifications of the 2026-10-16 session that bear on the development image: whether the image contains FairDM, how images are tagged, which architectures are built, and whether a production image needs the development image; all four are also in FS-023)
- https://github.com/FAIR-DM/fairdm/blob/834205f65a2109d891689b616788f03c12a899d8/specs/031-base-image/decisions.md (the opening and the decisions that bear on the development image: D1 to D5, D9 and D13; FS-023 holds the whole file, these decisions included)

Each section below keeps its own D-numbers. A D-number in research.md refers to the decisions section of the same topic. FR, SC, US and AS numbers are those of the specification the topic came from, linked above. Questions under a **Clarifications** heading were put to the maintainer and are kept as they were answered.

## Development accounts

From 017.

Rationale too long to carry inline in `spec.md`, plus every ambiguity resolved without asking the
maintainer. Fine-grained; the record of the maintainer's approvals lives on the issue thread.

### Clarifications

#### Session 2026-09-16

- Q: Do the development accounts belong to the demo application? → A: No. They are distributed with
  FairDM itself so that anyone building a portal on the framework can load them into their own
  development environment. The demo is one consumer of them, not their home.

### D7 — The development accounts ship with the package

**ADR:** docs/adr/0022-development-accounts-are-a-command-that-refuses.md

They could have lived in `demo`, which is where the framework's other development conveniences sit.
They ship with the package because their audience is wider than this repository: a research group
building a portal on FairDM needs to sign in as a curator in *their* portal, and the demo is not
installed there. The demo becomes one consumer of them.

The production refusal is not a policy nicety. These accounts have a published password. Loading
them into a running portal would hand anybody who reads the documentation an administrator account.

### D16 — A second check, for development accounts found in production

**ADR:** docs/adr/0022-development-accounts-are-a-command-that-refuses.md

The command refuses to create the five accounts outside development. That guards the act and not the
state: a database copied down from production, a dump restored the wrong way round, or an
environment variable changed under a live database all produce the condition the command would have
refused. `fairdm.E501` reports it, tagged exactly as `fairdm.E500` is. One of those accounts is a
Portal Administrator whose password is published in the documentation.

### D29 — `create_dev_accounts` tells "its own account, re-run" from "somebody else's account" by

**ADR:** docs/adr/0022-development-accounts-are-a-command-that-refuses.md — recorded there under consequences.
name, not by any stored marker (T027)

**Decision.** FR-028 (re-running creates no duplicate) and FR-029 (an address that already belongs
to somebody is refused, not adopted) both have to hold for the same situation: the command finds a
`Person` row already sitting on one of the five addresses. Nothing is stored on a `Person` to say
"this row was made by `create_dev_accounts`" - no flag, no marker field, and the prohibitions rule
out adding a migration to create one. The command instead compares the existing row's
`first_name`/`last_name` against the specification's *Key entities* table for that exact address:
a match is treated as this command's own account from an earlier run (left unchanged beyond
re-affirming its confirmed `EmailAddress` and role membership); anything else raises `CommandError`
and the whole run - wrapped in one `transaction.atomic()` block - is rolled back, so a conflict on
the third address does not leave the first two created.

**Why:** the five addresses are on `fairdm.org`, a domain no genuine contributor or visitor account
would organically hold, so a name mismatch on one of them is a strong, cheap signal that something
other than this command put it there - test data, a name collision, or a database in a state this
command should refuse to touch - without needing a schema change to record provenance explicitly.

**Revisit if:** a portal's own data ever legitimately produces one of these five addresses under a
different name (for example, importing test fixtures that reuse them) - if that turns out to
happen, the identity check would need a real provenance marker instead of a name comparison, which
is a model change outside this story's scope.

### D30 — `check_dev_accounts_absent` resolves the environment itself, unlike

**ADR:** docs/adr/0022-development-accounts-are-a-command-that-refuses.md — the environment rule is the record; where it is evaluated is an implementation detail of one check.
`check_portal_roles_present` (T029)

**Decision.** `check_portal_roles_present` (`fairdm.E500`) never looks at the resolved environment
at all - it relies entirely on `FairDMConfig._check_production_configuration()` to skip every
`production_critical` check during boot when the environment is in `NON_PRODUCTION_ENVIRONMENTS`,
and lets `manage.py check --deploy` see it unconditionally otherwise, which is correct for that
check because a missing role is worth reporting regardless of environment. `check_dev_accounts_absent`
(`fairdm.E501`) cannot use the same shape: the whole point of the five accounts is to exist on a
development portal, so the check itself calls
`apps.get_app_config("fairdm").resolved_environment()` and returns `[]` immediately when it is in
`NON_PRODUCTION_ENVIRONMENTS`, before any query. This means a development portal running
`manage.py check --deploy` explicitly - which bypasses the boot-time stand-down entirely - still
reports nothing.

**Why:** the acceptance criterion (T028) requires "a development portal holding all five reports
nothing" as a property of the check itself, not only of when it happens to run. Copying
`check_portal_roles_present`'s shape verbatim would have reported `fairdm.E501` against a
correctly-populated development portal the moment somebody ran `check --deploy` on it by hand,
which is the opposite of what the check exists to catch.

**Revisit if:** a future `production_critical` check needs the same self-contained environment
awareness - if so, consider factoring the `resolved_environment() in NON_PRODUCTION_ENVIRONMENTS`
guard into a shared decorator or helper rather than a third copy of the same three lines.

### D31 — A management command class is wiring, not documented surface

**ADR:** none — a rule about a documentation check, fixed where the check lives.

The documentation check flagged `Command` as a new public name no page documents. Every Django
management command class is named `Command` — the convention is the framework's, nothing imports it,
and what a reader looks up is the command's name. The command has a page of its own under
`docs/portal-development/`, so the gap the check reports is not a real one.

This was first fixed with a per-repo exemption in `pyproject.toml`, and the review was right that
it did not belong there: the entry named a tool this package does not ship and nothing in the
repository reads, in a file its consumers read. Django names every management command class
`Command`, so the rule is universal rather than this repository's, and it now lives with the check
that applies it, beside the same treatment of admin classes, app configs and factories. The
`pyproject.toml` entry is gone.

US-4's one flag on a changed test is `tests/test_conf/test_checks.py`, a new `Test*` class appended with no
deletions. Approved.

## Development data for the record pages

From 018.

Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The maintainer's own rulings are recorded under *Clarifications* below.

### Clarifications

#### Session 2026-09-25

- Q: Each redesign shipped its own development data command, and each one created its own sign-in
  accounts. Which accounts does development data use? → A: Four accounts at `example.com`:
  `regular.user`, `regular.user2`, `staff.user` and `super.user`, each with the password
  `password`. The command creates them if they are missing and leaves them alone if they exist.

### D9 — The development data recognises its own projects by name and by who created them

`seed_overviews` used to delete every project with a seeded name, which removed a project somebody
else had made under the same name, and its datasets. Each seeded project now records `super.user`
as its creator, and the clean-up removes only a project with a seeded name that `super.user`
created. A database seeded by the earlier version holds a few projects with no creator recorded
(the sample and measurement examples) or another one (the empty project); those stay, and the next
run creates fresh copies beside them.

**Revisit if:** a run needs to find its records by something other than a name and a creator.

**ADR:** none — local to this feature, nothing downstream inherits it.

## Development data for the person and organisation pages

From 019.

Questions settled while writing the specification without asking the maintainer, with the reasoning
behind each. The maintainer's own rulings are recorded under *Clarifications* in the 019
specification linked above.

### D5. Pillow is declared directly

The development data command draws placeholder logos with Pillow, and FairDM's image fields need
it at run time already.

**ADR:** none. It records an existing dependency, and changes no behaviour.

### D12. The seed command already reached the organization states, so it is unchanged

**Decision:** T013 adds tests for the three organization states FR-033 names and changes nothing in
`seed_profiles`.

**Why:** the command already seeds an organization with a logo, ROR ID, location, parent,
sub-organizations, members and owned projects, one the signed-in user owns, and one with nothing
recorded. The new tests fail when each of those is removed from the command.

**Revisit if:** FR-033 names a further organization state.

**ADR:** none. A record that nothing changed.

## The development image

From 031.

Questions the specification settled, with the reasoning that is too long for the specification
itself. Each says what would reopen it.

### Clarifications

#### Session 2026-10-16

Each question was answered from the maintainer's replies while the feature was agreed, without
putting it to him again. The longer reasoning is in the decisions below.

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

### D9. Review watch items

From the review of the plan, carried into the build rather than re-planned:

- name each environment variable passed to `docker run`; docker does not expand `POSTGRES_*`
- requests in the smoke test send `X-Forwarded-Proto: https`
- `docker buildx imagetools inspect` exits non-zero on errors as well as on absence
- the runtime image's `COPY --chown` makes portal code writable by the server; FR-004 does not
  require otherwise, so it stays as planned
- the matrix's Python version no longer selects Python inside the image; it stays at 3.13, which
  the image provides

**ADR:** none — implementation watch items for this feature only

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

### D14. A new portal starts from the portal template

**Decision.** Setting up a new portal starts from FairDM's portal template, generated with Copier
from `template/` at a FairDM release tag (ruled by the maintainer on 2026-12-22, on
https://github.com/FAIR-DM/fairdm/issues/840). Its development stack, `compose.yaml`, is FairDM's
own stack on the published development image: PostGIS at the declared tag, Valkey, the
development server, a worker and a beat, media on disk. The services are named `django`, `worker`
and `beat`, as in the production stack, so one command reads a service's log in either.

**Why.** A developer who writes the compose file, the settings and the first app by hand makes
the same choices every portal makes, and moves their image version and PostGIS tag by hand. The
template makes those choices once, and `copier update` moves them with FairDM. The tutorial still
builds a portal by hand, because it teaches what each part does.

**Revisit if.** Command-line tooling for setting up a portal (below) takes over what the template
generates.

**ADR:** none — recorded in FS-023 and FS-024

## Planned future work

- **Tooling to set up and redeploy a portal.** Ruled by the maintainer on 2026-12-16: `migrate`
  does not load the vocabularies. Every portal has a required setup flow, and `sync_vocabularies`
  is one of its steps; for now, getting a portal running takes several commands, run one after
  another (FS-024 US-1). Command-line tooling to automate setting up and redeploying a portal is
  planned future work, and belongs to deploying and developing a portal (FS-023 and FS-024). It is
  not written as a story until it is planned.

## Rulings during the review of this specification

From the maintainer's rulings of 2026-12-16, made on the pull request that wrote this specification.

- **`generate_fake_data` refuses to run outside development** (ruled by the maintainer on
  2026-12-16), as the other commands that create development data do, because its `--clear`
  option deletes every person and organisation in the database. Issue
  https://github.com/FAIR-DM/fairdm/issues/893.
- **`DJANGO_SUPERUSER_EMAIL` has no default** (ruled by the maintainer on 2026-12-16). Today it
  defaults to `super.user@example.com` (`fairdm/conf/environment.py`), one of the development
  addresses `fairdm.E501` looks for, so a production portal whose first administrator kept the
  default would refuse to start. The setting itself belongs to portal setup (FS-001). Filed as
  https://github.com/FAIR-DM/fairdm/issues/894.

## Where the code differs

- **The development accounts are at `example.com`, not `fairdm.org`** (development accounts, D29;
  the 017 specification's FR-024 and its Key entities table). Since #537 ("Move the development
  accounts to example.com", 2026-10-20) `DEV_ACCOUNTS` in
  `fairdm/management/commands/create_dev_accounts.py` holds `portal.administrator@example.com`,
  `data.curator@example.com`, `community.manager@example.com`, `portal.developer@example.com` and
  `regular.user@example.com`, so they match the accounts the demo's development data creates.
  `regular.user@example.com` is shared: whichever command runs first creates it as "Regular User",
  and the other finds the same name and leaves it as it is. D29's reasoning holds for the new
  domain, which is reserved for examples and no genuine account holds. Accounts an earlier run left
  at `fairdm.org` are no longer reported by `fairdm.E501`.
- **`fairdm.E501` looks for more than the five accounts** (development accounts, D16 and D30; ADR
  0022, which says "those five addresses"). `check_dev_accounts_absent` in `fairdm/conf/checks.py`
  reports any address in `DEV_ACCOUNT_EMAILS` or `EXAMPLE_ACCOUNT_EMAILS`: the five above, the
  three example accounts the demo's development data signs in through (`regular.user`,
  `staff.user`, `super.user`) and the five that `seed_profiles` adds around an organisation. They
  share the published password, which is why the check looks for them. `regular.user2@example.com`,
  which `seed_overviews` creates for the empty project with the same password, is not among them.
  D30 holds as written: the check returns nothing in an environment in
  `NON_PRODUCTION_ENVIRONMENTS`, before any query.
- **The documentation and the fixtures R7 and D31 name have moved** (development accounts, R7 and
  D31). The command's pages are now
  `docs/portal-developers/how-to/development-and-testing/sign-in-as-each-portal-role-while-developing.md`
  and `docs/framework/reference/development-and-testing/development-accounts.md`, not a page
  under `docs/portal-development/`. `fairdm/fixtures/` holds one fixture, `django-waffle.json`, and
  the `DJANGO_SETUP_TOOLS` superuser R7 mentions is gone with `django-setup-tools`, removed in #610
  ("Remove runtime dependencies FairDM no longer uses", 2026-10-28).
- **`seed_overviews` creates four accounts and loads the vocabularies first** (development data
  for the record pages, the clarification on which accounts development data uses, and D9). The
  command signs its records in through `regular.user`, `regular.user2`, `staff.user` and
  `super.user` at `example.com`, as the clarification says; the 018 specification's success
  criterion SC-007 says "three development accounts", and
  `docs/framework/reference/development-and-testing/development-accounts.md` lists three.
  Before seeding it runs `sync_vocabularies`, because a contributor role is a vocabulary concept
  that exists only once the vocabulary is loaded; `seed_contributors`, `seed_record_lists` and
  `seed_record_search` do the same. D9 holds: `remove_own_projects` in `demo/seed/common.py`
  removes only a project with a seeded name that `super.user` created.
- **The demo's development data is now seven commands** (development data for the record pages
  and for the person and organisation pages; the 018 specification's FR-051 says "one command").
  `seed_overviews` and `seed_profiles` serve the record, person and organisation pages, and later
  features added `seed_contributors`, `seed_organization_management`, `seed_review_requests`,
  `seed_record_lists` and `seed_record_search` in `demo/management/commands/`, each refusing
  outside development. `seed_profiles` runs `seed_overviews` first when its showcase project is
  missing, and adds five accounts around the organisation `regular.user` owns, where the 019
  specification's FR-033 says it uses "the three standard development accounts".
- **The development image sets `DJANGO_ENV=development`, and the runtime image it builds on
  carries the backup tools** (the development image, research R1 to R3 and "What the code and the
  environment already give"). The `development` stage of `docker/Dockerfile` adds
  `build-essential`, `libpq-dev` and `git` as R1 says, and also sets `DJANGO_ENV=development`, so a
  portal run on it takes FairDM's development settings; the runtime stage sets `production`. The
  runtime stage now also installs `gnupg` and `postgresql-client-17` and creates
  `/var/lib/fairdm/backups`, for the scheduled backups (FS-023). uv is copied from
  `ghcr.io/astral-sh/uv:0.11`.
- **Which image a FairDM release needs is declared in `pyproject.toml`, not in the changelog**
  (the development image, the clarification on how images are tagged, and D2). Since ADR 0036,
  FairDM's `[tool.fairdm.platform]` table names the image version (`image = "1.0.0"`) and the
  PostGIS tag (`postgis = "17-3.5"`) it is tested on, and a portal reads it at the FairDM release
  or commit it pins. The images are still versioned on their own, tagged `<version>` and
  `<version>-dev` with no `latest`, and released as `image-v<version>`.
- **Static files are no longer compressed** (the development image, "What the code and the
  environment already give", the bullet on static files, and R4). `COMPRESS_OFFLINE` and the
  `compress` step are gone with django-compressor (031 D11, now FS-023's), and
  `docker/entrypoint.sh` runs `migrate`, `collectstatic`, the portal's start steps, then gunicorn.
  It also takes a `beat` command, added for the scheduled backups (FS-023).
- **FairDM's compose stack also runs Celery beat and mounts a backups volume** (the development
  image, R5 and D13). `docker-compose.yml` starts PostGIS, Redis, the development server, a worker
  and a beat, all on the `development` target, with the `venv` volume on `/opt/venv` and a
  `backups` volume. The server's service runs `uv sync --locked`, then `migrate`, then Django's
  development server; the worker and the beat wait for the server to be healthy, as D13 decided. The `compose/` directory is gone.
- **The setup pipeline D4 and R4 point to is gone, and setup is several commands** (the development
  image, D4 and R4). `django-setup-tools` and its configuration were removed in #610 on 2026-10-28, and
  https://github.com/FAIR-DM/fairdm/issues/193 is still open. Neither the start sequence nor
  FairDM's compose stack runs `sync_vocabularies` or `seed_licenses`; the developer tutorial
  (`docs/portal-developers/tutorial/1-set-up-the-portal.md`) runs `migrate`, `sync_vocabularies`
  and `seed_licenses` one after another. This is the setup flow the maintainer ruled on
  2026-12-16, under "Planned future work" above.
