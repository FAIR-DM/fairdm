# FS-024: Developing and testing a portal

**Serves**: G16 (A research group with no operations staff can deploy and run its own portal), G7 (Development and production settings stay out of a portal's way while remaining configurable where it matters), G8 (Portal roles and their permissions ship with the framework, so running a portal is a standard job rather than a bespoke setup)

A developer builds a portal on their own machine before anyone uses it, and tests it as they go. FairDM gives them what that takes: a portal template that generates a new portal ready to run, a development image that runs the portal with nothing installed but Docker, five development accounts so they can sign in as each portal role, a command that fills a database with fake records, and factories that build the records a test needs. Developing a portal starts with its setup. Every portal has a required setup flow: `migrate` creates the tables and installs the portal roles, `sync_vocabularies` loads the controlled vocabularies the records draw their terms from, and `seed_licenses` adds the licences a dataset can carry. For now these are several commands, run one after another. A contributor to FairDM itself runs the repository's demo portal and its test suite on the same development image, and loads development data that reaches every state the demo's pages answer for. None of this reaches a portal's users: the development accounts and the demo's development data refuse to load outside development, and a portal outside development that holds one of their accounts refuses to start. Deploying a portal with its production stack and updating it to a newer FairDM are FS-023's.

## User stories

### US-1 — A developer sets up a new portal on their own machine — **delivered**

Delivered in https://github.com/FAIR-DM/fairdm/pull/973

Issue: https://github.com/FAIR-DM/fairdm/issues/840

The developer generates the portal from FairDM's portal template with Copier, answering four questions: the portal's name, its Python package, its domain and its GitHub owner. The portal they get pins FairDM at the release the template came from and registers an example sample type and measurement type, so the first `docker compose up` shows a working portal. They then run the portal's setup: `sync_vocabularies`, then `seed_licenses`. Each is a command of its own, and nothing yet runs them together.

**Acceptance scenarios**

1. **Given** the portal template at a FairDM release, **When** the developer runs `copier copy` and answers its four questions, **Then** they get a portal whose `pyproject.toml` pins FairDM at that release, with `uv.lock`, settings on `fairdm.setup()`, one app with an example sample type and measurement type registered and migrated, a development and a production compose file, a Dockerfile, `.env.example`, CI and a README.
2. **Given** the generated portal, **When** the developer starts its development stack, **Then** PostGIS at the tag the pinned FairDM declares, Valkey, the development server, a worker and a beat start on the development image of the version it declares, and the home page answers and lists the example types.
3. **Given** a generated portal, **When** the developer looks for its secret key, **Then** it is in the local `.env` only, which `.gitignore` leaves out and the answers file does not record.
4. **Given** a generated portal on which `migrate` has run, **When** the developer runs `sync_vocabularies` and `seed_licenses` in turn, **Then** a project, dataset, sample or measurement can be created.
5. **Given** a portal on which `migrate` has run, **When** `create_dev_accounts` runs in development (US-4), **Then** each account is given its role, because `migrate` installed the four portal roles (FS-003).
6. **Given** a portal on which `migrate` has run and `sync_vocabularies` has not, **When** a sample is saved, **Then** it is refused, because the vocabulary of sample statuses is not loaded (FS-007). Neither `migrate` nor the start of the portal loads the vocabularies.
7. **Given** a portal on which `seed_licenses` has run, **When** it runs again, **Then** the three recommended licences exist once each and a licence the portal edited is left as it is.
8. **Given** a new portal running in development with no `REDIS_URL`, **When** a background task is started, such as checking a file uploaded to import, **Then** it runs at once in the same process, as the development settings say.

### US-2 — A developer runs their portal on the development image — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

The developer's compose file names the development image and no Dockerfile of the portal's own. The source is mounted into the container, the dependencies are kept in a volume, and an edit reloads the server.

**Acceptance scenarios**

1. **Given** a portal whose compose file uses `ghcr.io/fair-dm/fairdm:<image version>-dev` and has no development Dockerfile of its own, **When** the developer starts it, **Then** the portal's development server runs, with FairDM's development settings.
2. **Given** the portal's source mounted at `/app` and its dependencies installed in a volume on `/opt/venv`, **When** the server starts, **Then** the installed dependencies are still available. The mount does not hide them.
3. **Given** the server running, **When** the developer edits a Python file, **Then** the server reloads with the change.
4. **Given** a portal whose locked dependencies include packages installed from git and packages that compile, **When** they are installed on the development image, **Then** they install, with no system package added by the portal.
5. **Given** a worker on the same image that waits for the web service to be healthy, **When** the stack starts, **Then** the two never install into the dependency volume at once, and the worker runs the portal's background tasks.

### US-3 — A FairDM contributor runs FairDM's demo portal and its tests on the development image — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

A contributor to FairDM clones the repository and runs `docker compose up`. They get the demo portal on the development image built from their checkout, with the source mounted, and run the test suite in the same image as the pull-request checks.

**Acceptance scenarios**

1. **Given** a checkout of FairDM, **When** the contributor runs its compose stack, **Then** PostGIS, Redis, the development server, a Celery worker and Celery beat start, the server on the development image built from the checkout's own image definition, and the demo portal answers.
2. **Given** the checkout mounted into the container, **When** the contributor edits a source file, **Then** the development server reloads with the change.
3. **Given** the compose stack, **When** the contributor runs the test suite in its `django` service, **Then** the suite runs in the same image as the test workflow on GitHub.
4. **Given** a pull request to FairDM, **When** its checks run, **Then** the development image is built from the branch and FairDM's test suite runs in it, so a change that leaves the image unable to run FairDM fails a check (FS-023).

### US-4 — A developer signs in as each portal role

Issue: https://github.com/FAIR-DM/fairdm/issues/891

The developer needs to see what a curator sees, then what a community manager sees, then what an ordinary contributor sees. They run one command and get five accounts, one for each role and one holding none, ready to sign in with one published password. The command refuses on a portal that is not in development.

**Acceptance scenarios**

1. **Given** a development environment with the portal roles installed, **When** `create_dev_accounts` runs, **Then** five accounts exist: Portal Administrator, Data Curator, Community Manager, Portal Developer and Regular User, at `example.com`, the first four in the matching role and the last in none.
2. **Given** those accounts, **When** somebody signs in as any of them with the password `password`, **Then** they are signed in, with no email confirmation step and no account warning.
3. **Given** the accounts already created, **When** the command runs again, **Then** no duplicate account is created, and each account keeps its name, holds its role and has its address confirmed.
4. **Given** one of the five addresses already used by a person with a different name, **When** the command runs, **Then** it fails rather than take over that account, and creates none of the five.
5. **Given** a portal whose environment is not `development`, a misspelled one or an empty one included, **When** somebody runs the command, **Then** it fails, says why, and creates no account.
6. **Given** a portal built on FairDM and not part of it, **When** its developer runs the command in their own development environment, **Then** it works there exactly as it does for FairDM itself.
7. **Given** a portal outside development whose database holds one of the development accounts, or another account a development command creates with the published password, **When** it starts or `manage.py check --deploy` runs, **Then** the check `fairdm.E501` names each such address and the portal refuses to start. **Given** a portal in development holding them, **When** `manage.py check --deploy` runs, **Then** `fairdm.E501` reports nothing.

### US-5 — A developer fills a development database with fake records — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

The developer runs `generate_fake_data` and gets people, organisations, projects, datasets, samples and measurements to look at, using the factories they wrote for their own sample and measurement types.

**Acceptance scenarios**

1. **Given** a portal that lists factories for its sample and measurement types in `FAIRDM_FACTORIES`, **When** `generate_fake_data` runs, **Then** it creates people, organisations and projects, each project with datasets, each dataset with samples and measurements of those types, every record with descriptions and dates, and credits on the projects and datasets.
2. **Given** the command's options, **When** it runs with `--projects`, `--min-datasets`, `--max-datasets`, `--min-samples`, `--max-samples`, `--min-measurements`, `--max-measurements`, `--people` or `--organizations`, **Then** it creates that many, within those bounds.
3. **Given** no sample factory listed, **When** the command runs, **Then** it says so and creates no samples, and with no measurement factory listed it creates no measurements. It never creates a base `Sample` or `Measurement`.
4. **Given** a listed factory that cannot be imported, or whose model is not a sample or measurement type, **When** the command runs, **Then** it warns and goes on without it.
5. **Given** `--clear`, **When** the command runs, **Then** every measurement, sample, dataset, project, credit, person and organisation in the database is deleted before new records are created.
6. **Given** the records the command created, **When** the developer opens them, **Then** each project and dataset is private, and a project is owned by one of the organisations credited on it when it has one.
7. **Given** a portal whose environment is not `development`, **When** somebody runs the command, with `--clear` or without, **Then** it fails, says why, and creates and deletes nothing.

### US-6 — A developer builds the records a test needs with FairDM's factories — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

The developer imports factories from `fairdm.factories` and creates exactly the projects, datasets, people and credits a test needs, with every required field filled in and no metadata they did not ask for.

**Acceptance scenarios**

1. **Given** `ProjectFactory()`, **When** it is called, **Then** a private project is created with every required field filled in and an owner organisation, and with no description, date, identifier, keyword or credit.
2. **Given** `ProjectFactory(descriptions=2, dates=1)`, **When** it is called, **Then** the project has two descriptions of two different types, taken in order from its kind's collection, and one date. **Given** `descriptions__types` naming the types' addresses, **Then** those types are used.
3. **Given** a type that is not in the record kind's collection, more descriptions or dates than there are types, or a count that is not a whole number, **When** the factory is called, **Then** it raises an error that says why, listing the valid types where a type was wrong.
4. **Given** a portal's sample or measurement type, **When** the developer subclasses `SampleFactory` or `MeasurementFactory` and names the model, **Then** the subclass creates records of that type. **Given** `SampleFactory` or `MeasurementFactory` called directly, **Then** it raises an error and creates nothing, as the base models cannot be created.
5. **Given** `with_image=True` on a project, dataset or contributor factory, **When** it is called, **Then** the record has a generated placeholder image. **Given** neither `with_image` nor `image`, **Then** no file is written.
6. **Given** `PersonFactory()`, **When** it is called, **Then** a new active person is created with an unusable password. **Given** an `email` that already belongs to a person, **Then** that person is returned and no second one is created.
7. **Given** `ContributionFactory(contributor=person, content_object=record, level=ContributionLevel.MANAGE)`, **When** it is called, **Then** the person is credited on the record at that level, and a test can check what they may do with it.
8. **Given** a factory of the developer's own, **When** it declares `factory.Faker("partial_date")` or another of FairDM's generators, **Then** the generator is found by name, with nothing to register.

### US-7 — A FairDM contributor loads development data that reaches every state of the demo's pages — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/892

A contributor working on a page of the demo portal runs one seed command and can open each state the page answers for, as a visitor and as a member of a team, without building records by hand.

**Acceptance scenarios**

1. **Given** a development environment, **When** `seed_overviews` runs, **Then** it loads the vocabularies, creates the accounts `regular.user`, `regular.user2`, `staff.user` and `super.user` at `example.com` with the password `password` where they are missing, leaves any that exist as they are, and loads records that reach every state the project, dataset, sample and measurement pages answer for, with contributors credited in each role the pages read.
2. **Given** the records `seed_overviews` loads, **When** the contributor signs in, **Then** `staff.user` is on the team of every seeded record that has a team, `regular.user` on the team of the fully described project only, and `regular.user2` on that of an empty project with one empty dataset. Most of the fully described project's samples have a location and some have none, and its measurements carry names a laboratory would give them.
3. **Given** `seed_overviews` run before, **When** it runs again, **Then** it replaces only the projects it created, those with a seeded name that `super.user` created, and leaves a project someone else made under the same name.
4. **Given** a development environment, **When** `seed_profiles` runs, **Then** the person and organisation pages can be opened in every state they answer for: a complete profile, the signed-in person's own incomplete profile, an unclaimed profile, an inactive account, a person credited on nothing, a very long name and a name in a non-Latin script; an organisation with everything recorded, one the signed-in person owns, and one with nothing recorded; and an organisation with more members than its Members card has places, among them an owner and an administrator, together with a pending and a former member.
5. **Given** the development data loaded, **When** the contributor wants to see a state the pages describe, **Then** they reach it by signing in as one of the development data's accounts or as a visitor.
6. **Given** an environment that is not `development`, **When** any of the demo's seed commands runs, **Then** it refuses, says why, and creates nothing.

## Behaviour

### Setting up a portal

- A new portal starts from the portal template (`copier.yml`, `template/`, FS-023): `docs/portal-developers/how-to/settings-and-deployment/create-a-portal-from-the-portal-template.md` generates it, starts `compose.yaml` and runs the setup. Its `config/__init__.py` exposes FairDM's Celery application for `--app config`.
- Every portal has a required setup flow. The developer tutorial (`docs/portal-developers/tutorial/1-set-up-the-portal.md`) builds a portal by hand, to show what each part does, and runs the flow on the development image: `uv sync` installs the locked dependencies, `migrate` creates the tables and installs the four portal roles, `sync_vocabularies` loads every vocabulary a concept field names (FS-007), and `seed_licenses` creates `CC0 1.0`, `CC BY 4.0` and `CC BY-SA 4.0` where they are missing (FS-012). `createsuperuser` makes the first administrator later in the tutorial.
- Each step is a command of its own. Neither `migrate`, the runtime image's start sequence (`docker/entrypoint.sh`, FS-023) nor FairDM's compose stack runs `sync_vocabularies` or `seed_licenses`, so for now getting a portal running takes several commands. A portal runs both again on a deployment to take a new vocabulary release or new licences.
- `FairDMConfig.ready()` imports `fairdm.conf.celery`, whose `Celery("fairdm")` becomes Celery's current application, configured from the `CELERY_` settings, so every `shared_task` in FairDM and the portal runs on it and a portal needs no `config/__init__.py` to load it. With no `REDIS_URL` the development settings set `CELERY_TASK_ALWAYS_EAGER`, so tasks run in the calling process. A worker started outside Django still names the application (`CELERY_APP`, FS-023).
- `[tool.fairdm.platform]` in FairDM's `pyproject.toml` names the image version (`image`) and the PostGIS tag (`postgis`) that FairDM is tested on. A portal reads it at the FairDM release or commit it pins.

### The development image

- `ghcr.io/fair-dm/fairdm:<image version>-dev` is the `development` target of `docker/Dockerfile`, built from the runtime image (FS-023). It adds `build-essential`, `libpq-dev` and `git`, and sets `DJANGO_ENV=development`, so a portal run on it takes FairDM's development settings. It has the runtime image's Python 3.13, uv, GDAL, GEOS and PROJ, its `fairdm` user (user and group id 1000), its working directory `/app` and its environment at `/opt/venv`, first on `PATH`, so an environment built in one runs in the other.
- The image holds neither FairDM nor any portal code. A portal's compose file mounts its source at `/app` and keeps its dependencies in a named volume on `/opt/venv`, which the mount does not hide; the first start installs them with `uv sync --locked`, and later starts find nothing to do. The runtime image's entrypoint runs any other command as given, so a compose `command:` line runs the development server.
- `docs/portal-developers/how-to/development-and-testing/develop-a-portal-on-the-development-image.md` includes the portal template's `compose.yaml`: PostGIS, Valkey, the web service on the development image, and a worker and a beat that wait for the web service's health check before they install. It reads `.env` when there is one. On Linux, a developer whose user id is not 1000 runs the containers as their own user so they can write to the checkout.
- FairDM's own `docker-compose.yml` builds the `development` target from the checkout (`build:` with `target: development`) rather than pulling a published image, so it runs the definition on the branch. It starts PostGIS, Redis, the development server, a Celery worker and Celery beat, with a `venv` volume and a `backups` volume. The worker and beat wait for the server to be healthy.
- The test workflow (`.github/workflows/test-suite.yml`) builds the `development` target from the branch and runs `uv sync --locked` and `pytest` inside it, with the checkout mounted at `/app`. Images are versioned, released and checked as FS-023 describes, the development image under the runtime image's version with `-dev` added.

### Development accounts

- `create_dev_accounts` (`fairdm/management/commands/create_dev_accounts.py`) ships with the `fairdm` package. It creates the five accounts of `DEV_ACCOUNTS` through the ORM, each active and claimed, with the password `DEV_ACCOUNT_PASSWORD` (`password`) and a confirmed, primary email address:

| First name | Last name | Email | Role |
|---|---|---|---|
| Portal | Administrator | `portal.administrator@example.com` | Portal Administrator |
| Data | Curator | `data.curator@example.com` | Data Curator |
| Community | Manager | `community.manager@example.com` | Community Manager |
| Portal | Developer | `portal.developer@example.com` | Developer |
| Regular | User | `regular.user@example.com` | none |

- It refuses with a `CommandError`, and creates nothing, when the environment `FairDMConfig.resolved_environment()` gives is not in `NON_PRODUCTION_ENVIRONMENTS` (`fairdm/conf/environment.py`), which holds `development`. The environment is `DJANGO_ENV`, which defaults to `production` (FS-001).
- It runs in one transaction. An address already used by a person with the same first and last name is that account from an earlier run: it is left unchanged, given its role and its address confirmed again. An address used by a person with a different name stops the command with a `CommandError`, and nothing is created. `regular.user@example.com` is also the account the demo's seed commands sign in through, so whichever runs first creates it.
- `fairdm.E501` (`check_dev_accounts_absent` in `fairdm/conf/checks.py`) is a deploy check tagged production-critical, so a portal outside development that fails it refuses to start (FS-001). It reports every address it finds among the accounts the development commands create with the published password: `DEV_ACCOUNT_EMAILS` and `EXAMPLE_ACCOUNT_EMAILS`, the demo's example and profile accounts. It resolves the environment itself and returns nothing in development, before any query, so `manage.py check --deploy` on a development portal is clean. On a database it cannot read, it reports nothing.
- What each role may do is FS-003's. The accounts are for testing a portal's roles; a superuser bypasses the workflows a role goes through.

### Fake data

- `generate_fake_data` (`fairdm/management/commands/generate_fake_data.py`) creates, in one transaction, people (`PersonFactory`), organisations (`OrganizationFactory`) and projects (`ProjectFactory`). Each project gets two to four descriptions, one to three dates and three to six credited contributors, with roles from its kind's collection, and is owned by the first organisation among them. Each project gets between `--min-datasets` and `--max-datasets` datasets (`DatasetFactory`), each with two to five descriptions, one or two dates and two to five credits, and each dataset its samples and measurements, every sample with one to three descriptions and one or two dates. A measurement is made on one of its dataset's samples.
- Samples and measurements are built with the factories `FAIRDM_FACTORIES` names, a setting that maps a model label to a factory's dotted path, chosen at random for each record. A factory that cannot be imported, or whose model is neither a sample nor a measurement type, is skipped with a warning. With no sample factory there are no samples, and with no measurement factory no measurements.
- Its options and their defaults:

| Option | Default |
|---|---|
| `--projects` | 3 |
| `--min-datasets`, `--max-datasets` | 2, 4 a project |
| `--min-samples`, `--max-samples` | 5, 15 a dataset |
| `--min-measurements`, `--max-measurements` | 10, 30 a dataset |
| `--people` | 12 |
| `--organizations` | 5 |
| `--clear` | off |

- `--clear` deletes every measurement, sample, dataset (private ones included), project, credit, person and organisation in the database first.
- The command runs only when the resolved environment is in `NON_PRODUCTION_ENVIRONMENTS`. Anywhere else it raises a `CommandError` before it creates or deletes anything, as `create_dev_accounts` and the demo's seed commands do.

### Factories

- `fairdm.factories` holds factory_boy factories for FairDM's models: `ProjectFactory`, `DatasetFactory`, `SampleFactory` and `MeasurementFactory`; `UserFactory`, `PersonFactory`, `OrganizationFactory`, `ContributorFactory`, `ContributorIdentifierFactory`, `AffiliationFactory`, `OrganizationRequestFactory` and `ContributionFactory`; `OnboardingFactory`, `ProfileClaimFactory` and `InvitationFactory`; a description, date and identifier factory for each kind of record; `SampleRelationFactory`, `LiteratureItemFactory` and `DatasetLiteratureRelationFactory`. `docs/framework/reference/development-and-testing/factories.md` lists what each fills in.
- The four record factories create descriptions and dates only when asked, through `descriptions=<int>` and `dates=<int>`, with types taken in order from the record kind's collection unless `descriptions__types` or `dates__types` names them by address. The vocabularies must be loaded, as the test suite does once a session. A wrong type or too many rows raises `ValueError`, a count that is not an `int` raises `TypeError`. They create no identifiers, keywords or credits.
- `ProjectFactory` and `DatasetFactory` leave a record private, as the model does; `ProjectFactory` creates an owner organisation and `DatasetFactory` a project and the licence `FAIRDM_DEFAULT_LICENSE` names. `SampleFactory` and `MeasurementFactory` are abstract; a portal subclasses them for each of its types (`docs/portal-developers/how-to/development-and-testing/add-a-factory-for-a-portal-model.md`), and `MeasurementFactory` gives `sample` no default.
- `ProjectFactory`, `DatasetFactory`, `ContributorFactory`, `PersonFactory` and `OrganizationFactory` write no image unless given `with_image=True` (a placeholder, 800 by 600 for a record, 400 by 400 for a contributor) or `image=<file>`.
- `UserFactory` creates an account that signs in with `password123`; `PersonFactory` creates a person with an unusable password, or returns the person already holding a given email. `ContributionFactory` sets no level unless given one.
- Importing `fairdm.factories` registers `FairDMProvider` with factory_boy's `Faker`, which adds `geo_point`, `html_paragraphs`, `multiline_text`, `partial_date` and `random_instance`.

### The demo's development data

- The demo portal in FairDM's repository (`demo/management/commands/`) ships seven seed commands. A portal built on the package does not have them, and writes its own on the pattern of `demo/seed/`, whose helpers (`create_accounts`, `example_accounts`, `remove_own_projects`, `grant_team_rights`, `lab_name`, `cover_image`, `data_curator`) are in `demo/seed/common.py`.

| Command | Loads data for | Accounts it signs in through |
|---|---|---|
| `seed_overviews` | The project, dataset, sample and measurement pages (`ProjectSeed`, `SampleSeed`, `MeasurementSeed`) | The three example accounts, `regular.user`, `staff.user` and `super.user`, and `regular.user2` |
| `seed_profiles` | The person and organisation pages and an organisation's Members tab | The three example accounts, and five more around the organisation `regular.user` owns |
| `seed_contributors` | A record's Contributors tab | The three example accounts, and `data.curator` with the Data Curator role |
| `seed_organization_management` | Managing an organisation | The three example accounts; the organisation is `regular.user`'s |
| `seed_review_requests` | The page where a community manager reviews requests | `community-manager.user`, with the Community Manager role |
| `seed_record_lists` | A record's Samples and Measurements tabs | The three example accounts |
| `seed_record_search` | The record search fields (`--large` adds a public dataset of 100,000 samples) | The three example accounts |

- Every one refuses, and creates nothing, outside an environment in `NON_PRODUCTION_ENVIRONMENTS`. Every account is at `example.com`, with the password `password` and a confirmed address, and an account that already exists keeps its password, names and rights. `seed_overviews`, `seed_contributors`, `seed_record_lists` and `seed_record_search` run `sync_vocabularies` before seeding, so they work on a fresh database.
- Running a command again replaces only the records it created; `seed_record_search` adds only what is missing. `seed_overviews` recognises its projects by a seeded name together with `super.user` as their creator. `seed_profiles` runs `seed_overviews` first when its showcase project is missing, and draws placeholder logos with Pillow, a declared dependency of FairDM.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **A new portal starts from the portal template** (ruled 2026-12-22; FS-023 records the template). Its development stack is FairDM's own on the published development image, and the tutorial still builds a portal by hand to show what each part does.
- **The development accounts are a command that refuses, not a fixture that loads** (`docs/adr/0022-development-accounts-are-a-command-that-refuses.md`). The accounts share a published password and one administers the portal, so loading them has to be refusable. A command also hashes the password at run time and resolves content types by lookup, which a fixture cannot.
- **They ship with the package, not the demo.** A research group building a portal needs to sign in as a curator in its own portal, where the demo is not installed.
- **A second check guards the state, not the act.** A database copied down from production, or an environment changed under a live database, holds accounts the command would have refused; `fairdm.E501` reports them.
- **The command tells its own account by name**, with no stored marker, and the check resolves the environment itself so that a development portal running `check --deploy` reports nothing.
- **The accounts are at `example.com`**, the domain the demo's development data also uses, and share `regular.user@example.com` with it.
- **The demo's development data stays in the demo**, and recognises its own projects by name and creator, so a rerun never removes someone else's records.
- **The development image is the runtime image plus git and build tools**, with the same Python, paths and user, and holds neither FairDM nor any portal code (`docs/adr/0034-portals-build-on-the-published-base-images.md`). It is the stage where a portal's production image installs its dependencies as well as the image developers run on.
- **The images have a version of their own**, with no moving tag, and FairDM declares the version it is tested on in `[tool.fairdm.platform]` (`docs/adr/0036-fairdm-declares-the-image-and-database-a-portal-runs-on.md`).
- **Every pull request runs FairDM's test suite inside the development image**, so a change that breaks the image is caught where it is made.
- **`migrate` does not load the vocabularies** (ruled 2026-12-16). `sync_vocabularies` is a required step of every portal's setup, and for now setting up a portal takes several commands. Command-line tooling to automate setting up and redeploying a portal is planned future work for FS-023 and FS-024.
- **Factories create metadata only when asked** (`docs/framework/explanation/why-factories-create-metadata-only-when-asked.md`), so a test holds exactly the records it states.

## Out of scope

- The runtime image, a portal's production image, the start sequence and its start steps, the background worker in production, image releases and their checks, backups and file storage: FS-023.
- Deploying a portal with its production stack, its storage, and updating it from the portal template: FS-023.
- Tooling that runs a portal's setup or redeployment in one step: planned future work, recorded in [decisions.md](decisions.md).
- What each portal role may do, and its own production check (`fairdm.E500`): FS-003. Environments, the production baseline and the production-critical checks: FS-001.
- The vocabularies and what `sync_vocabularies` loads: FS-007. Licences on a dataset: FS-012.
- What the record, person and organisation pages show in each state the development data reaches: FS-009, FS-011 to FS-014, FS-004 and FS-005. Registering a sample or measurement type: FS-015.

## Code

- `fairdm/management/commands/create_dev_accounts.py` (`DEV_ACCOUNTS`, `DEV_ACCOUNT_PASSWORD`, `DEV_ACCOUNT_EMAILS`, `EXAMPLE_ACCOUNTS`, `PROFILE_ACCOUNTS`, `EXAMPLE_ACCOUNT_EMAILS`); `fairdm/conf/checks.py` (`check_dev_accounts_absent`, `fairdm.E501`); `fairdm/conf/environment.py` (`NON_PRODUCTION_ENVIRONMENTS`)
- `fairdm/management/commands/generate_fake_data.py`; `fairdm/management/commands/seed_licenses.py`; `fairdm/apps.py` (`FairDMConfig.load_celery_app`), `fairdm/conf/celery.py`
- `fairdm/factories/` (`__init__.py`, `core.py`, `contributors.py`, `onboarding.py`, `utils.py` with `FairDMProvider`)
- `copier.yml`, `template/` (the portal template); `docker/Dockerfile` (the `development` target); `docker-compose.yml`; `.github/workflows/test-suite.yml`; `pyproject.toml` (`[tool.fairdm.platform]`)
- `demo/management/commands/seed_*.py`; `demo/seed/` (`common.py`, `projects.py`, `samples.py`, `measurements.py` and the other seeds)
- Tests: `tests/test_portal_template/test_generate.py`; `tests/test_management/test_commands/test_create_dev_accounts.py`, `test_generate_fake_data.py`; `tests/test_conf/test_checks.py`; `tests/test_factories/`, `tests/test_core/test_*/test_factories.py`; `tests/test_demo/test_management/test_commands/`
- Docs: `docs/portal-developers/tutorial/1-set-up-the-portal.md`; `docs/portal-developers/how-to/development-and-testing/` (`develop-a-portal-on-the-development-image.md`, `sign-in-as-each-portal-role-while-developing.md`, `test-a-portal-with-fairdm-factories.md`, `add-a-factory-for-a-portal-model.md`, `load-development-data-for-the-overview-pages.md`); `docs/framework/reference/development-and-testing/` (`development-accounts.md`, `factories.md`); `docs/framework/reference/settings-and-deployment/container-images.md`, `management-commands.md`; `docs/contributing/set-up-a-development-checkout.md`; ADRs 0022, 0034 and 0036 in `docs/adr/`
