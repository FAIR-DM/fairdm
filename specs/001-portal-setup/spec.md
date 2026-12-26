# FS-001: Portal setup and configuration

**Serves**: G7 (Development and production settings stay out of a portal's way while remaining configurable where it matters), G16 (A research group with no operations staff can deploy and run its own portal), G3 (Addons and community-specific views attach to the core models without changes to the framework)

A portal gets its whole Django configuration from one call, `fairdm.setup()`, made from its settings module. FairDM owns one production-grade baseline. Every environment is an override layered on top of it in a declared order, chosen by the `DJANGO_ENV` environment variable, and a portal overrides anything FairDM sets by assigning it after the call. A portal whose configuration is unsafe for production refuses to start and names everything that is wrong, while a development portal starts without a word about it. A developer can ask the running portal which layer produced any setting.

## User stories

### US-1 — A developer gets a complete settings baseline from one call — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The developer writes a settings module that imports FairDM and calls `fairdm.setup()`. The portal then has a complete, working configuration — database, cache, background tasks, static and media files, authentication, email, logging, security headers and the REST API — without writing or copying any of it.

**Acceptance scenarios**

1. **Given** a settings module whose only content is the import and the `setup()` call, **When** Django loads settings, **Then** every setting FairDM owns is present, no `ImproperlyConfigured` is raised for a value FairDM is responsible for, and `manage.py check` passes.
2. **Given** the baseline, **When** a developer reads `fairdm/conf/settings/`, **Then** each module covers one named concern and its docstring says what it owns and what it leaves to the portal.
3. **Given** a portal that passes `apps=[...]`, **When** Django resolves a template or static file that both the portal and FairDM ship at the same path, **Then** the portal's file is used.
4. **Given** `stack.env`, `stack.<environment>.env` and an `env_file=` argument, **When** settings resolve, **Then** the files are read in that order, only the explicit `env_file` overwrites a variable already set, and every deployment-varying value can come from the environment.

### US-2 — A developer varies configuration by environment — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The portal runs the same code in development and in production. The difference is a set of override modules layered over the production baseline and chosen by `DJANGO_ENV`.

**Acceptance scenarios**

1. **Given** `DJANGO_ENV` is unset, **When** settings resolve, **Then** the production baseline applies.
2. **Given** `DJANGO_ENV=development`, **When** settings resolve, **Then** FairDM's development override applies over the baseline and every setting neither of them names is unchanged.
3. **Given** `DJANGO_ENV` names an environment nothing ships a module for, including a typo, a case variant of `development` or the empty string, **When** settings resolve, **Then** the production baseline applies unchanged and no error is raised.
4. **Given** a portal that ships its own module for the resolved environment, **When** settings resolve, **Then** its values win over FairDM's module for the same environment and lose to assignments made after the `setup()` call.
5. **Given** a portal whose settings module is not in `config/`, **When** it places an override module beside its settings module, **Then** the override is found.
6. **Given** a portal that wants a staging environment, **When** it ships `staging.py` beside its settings module and sets `DJANGO_ENV=staging`, **Then** its module applies over the production baseline, because FairDM ships no staging module of its own.

### US-3 — A developer's misconfigured production portal refuses to start — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The developer deploying to production learns about missing or unsafe configuration when the portal fails to start, in one message naming everything that is wrong, rather than from a quiet fallback or a failure weeks later.

**Acceptance scenarios**

1. **Given** the production baseline in force and no database configured, **When** the portal starts, **Then** it stops with an error naming the missing configuration.
2. **Given** the production baseline in force and several production-critical values missing at once, **When** the portal starts, **Then** the error names all of them, not the first.
3. **Given** `DJANGO_ENV=prod`, `Production` or the empty string with the same values missing, **When** the portal starts, **Then** it refuses exactly as it does under `production`.
4. **Given** `DJANGO_ENV=development` with the same values missing, **When** the portal starts, **Then** it starts, no configuration check is reported, and development values apply.
5. **Given** any environment, **When** a developer runs `manage.py check --deploy`, **Then** the full set of checks reports against production standards, whatever the current environment.
6. **Given** a portal that sets no `DJANGO_SECRET_KEY`, **When** it starts on the production baseline, **Then** it refuses, because FairDM's source carries no working secret key, allowed host, site domain or administrative password to fall back on.
7. **Given** the production baseline in force and `ACCOUNT_EMAIL_VERIFICATION` set to `"none"` or `"optional"`, **When** the portal starts, **Then** it refuses, naming the setting. **Given** `DJANGO_ENV=development`, **Then** those values are accepted.
8. **Given** the production baseline in force and the SMTP email backend with no `EMAIL_HOST`, or a backend that delivers no email (console, dummy, file or in-memory), **When** the portal starts, **Then** it refuses, naming the mail server as missing. A backend that sends through a delivery service without a host is accepted.
9. **Given** a portal that narrows `LANGUAGES` so that `PARLER_LANGUAGES` names a language it no longer has, **When** the portal starts in any environment, **Then** it stops with FairDM's `fairdm.E400` naming both settings and the remedy, rather than with django-parler's own error.

### US-4 — A developer sees which layer produced a setting — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The developer debugging unexpected behaviour asks the portal what its configuration resolved to and which layer set each value, rather than reading four files and reasoning about precedence.

**Acceptance scenarios**

1. **Given** any portal, **When** the developer runs `manage.py show_config`, **Then** every layer is listed in the order it was applied and marked found or absent.
2. **Given** a setting written by more than one layer, **When** the developer runs `manage.py show_config <SETTING>`, **Then** the command prints the resolved value and names the layer that produced it, naming `portal settings module` when the portal's settings module assigned or changed it after the `setup()` call.
3. **Given** an environment with no override module, **When** the developer runs `show_config`, **Then** that layer is reported as absent rather than left out.
4. **Given** a layer that changes a list in place, such as `INSTALLED_APPS += [...]`, **When** the developer asks about that setting, **Then** that layer is named as its producer.
5. **Given** a secret setting, **When** the developer asks about it, **Then** the printed value is cleansed.

### US-5 — A developer overrides any FairDM default without editing FairDM — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

The portal changes any setting FairDM owns — branding, feature flags, a third-party package's configuration — by assigning it after the `setup()` call, and upgrading FairDM does not disturb it.

**Acceptance scenarios**

1. **Given** a portal that assigns a setting after the `setup()` call, **When** settings resolve, **Then** the portal's value stands, whichever FairDM module set it.
2. **Given** a setting FairDM composes from several inputs, such as `SPECTACULAR_SETTINGS`, **When** a portal overrides it by name, **Then** it takes effect with no special handling in `setup()`.
3. **Given** a portal that passes a setting to `setup()` as a keyword argument, **When** the settings module runs, **Then** the call fails, because assignment after the call is the only way to override.

### US-6 — A developer adds an addon whose settings sit at a defined point — **delivered**

Delivered before this spec was written; described from the code in https://github.com/FAIR-DM/fairdm/pull/877

An addon named in `setup(addons=[...])` contributes its own settings, and the portal can always override what the addon set.

**Acceptance scenarios**

1. **Given** a portal naming an addon, **When** settings resolve, **Then** the addon's settings apply after FairDM's environment override and before the portal's own override module.
2. **Given** an addon that cannot be loaded, **When** the production baseline is in force, **Then** the portal refuses to start and the error names the addon.
3. **Given** the same addon under `DJANGO_ENV=development`, **When** settings resolve, **Then** a warning names the addon, the addon is skipped and the portal starts.
4. **Given** an addon whose settings module raises partway through, **When** it is skipped, **Then** none of the settings it wrote before raising are left behind.

## Behaviour

### The call

`fairdm.setup(apps=None, addons=None, base_dir=None, env_file=None)` composes the settings into the calling module's globals. `apps` are the portal's own Django apps, `addons` the addon packages it enables, `base_dir` defaults to the parent of the settings module's directory, and `env_file` names one extra environment file. It accepts no settings as keyword arguments.

The resolved environment is `DJANGO_ENV`, taken as written and `production` when unset. It is not checked against a list.

### The five layers

| Order | Layer | Selected by |
|---|---|---|
| 1 | The production baseline: every module in `fairdm/conf/settings/`, in a declared order | always |
| 2 | FairDM's override module, `fairdm/conf/<environment>.py` | existence. FairDM ships `development.py` and nothing else |
| 3 | Settings from each addon in `addons=` | the addon naming a setup module |
| 4 | The portal's override module, `<environment>.py` beside its settings module | existence |
| 5 | Assignments in the portal's settings module after `setup()` returns | always |

A layer with no module is skipped without error. A settings module with no usable `__file__` cannot anchor layer 4, so that lookup is skipped with a warning.

### The baseline

- Every value is the recommended production value, and no baseline module branches on the environment.
- The database is always PostGIS, read from `DATABASE_URL` or the `POSTGRES_*` variables. The cache is Redis, read from `REDIS_URL`. Neither falls back to a development-grade service.
- No security-critical variable has a working default. `DJANGO_SECRET_KEY` and `DJANGO_SITE_DOMAIN` read as empty when unset, and `ALLOWED_HOSTS` is composed from non-empty values only, so an unset domain gives `[]`. The production checks refuse these values; reading them never raises.
- A portal's `apps` are listed in `INSTALLED_APPS` ahead of FairDM's own apps and the third-party set, so the portal's templates and static files win. They stay behind the Django contrib apps, which must load first.

### FairDM's development override

`fairdm/conf/development.py` turns `DEBUG` and `THUMBNAIL_DEBUG` on, supplies a clearly marked development secret key, accepts any host, adds django-browser-reload and the development control-room panels when they are installed, and, when `REDIS_URL` is unset, runs Celery tasks eagerly and holds every cache in process memory with a warning.

### Refusing to start

Production-critical checks are Django system checks registered with `deploy=True` and the `production_critical` tag in `fairdm/conf/checks.py`. `FairDMConfig._check_production_configuration()` runs them from `ready()`, the first point at which the check framework exists, unless the resolved environment is in `NON_PRODUCTION_ENVIRONMENTS` (only `development`). It raises one `SystemCheckError` naming every failure. Because it runs at boot, it covers `runserver`, a WSGI or ASGI server and every management command. It runs only checks that read the configuration. The checks that read the database or run `gpg` carry the `web_start` tag instead (ADR 0056): the image's `web` start runs them once with `manage.py fairdm_start_checks`, which shares the guard's function and ignores `SILENCED_SYSTEM_CHECKS`, and a portal that does not use the image runs that command before it serves. `check --deploy --tag web_start` runs them on demand.

| Id | Refuses |
|---|---|
| `fairdm.E100` | No database configured |
| `fairdm.E101` | A database that is not PostgreSQL with PostGIS |
| `fairdm.E102` | A database configuration with no name, as a malformed `DATABASE_URL` leaves it |
| `fairdm.E200` | No shared cache |
| `fairdm.E001` | A secret key that is empty, insecure or too short |
| `fairdm.E003`, `fairdm.E004` | Allowed hosts that are empty, or wildcarded |
| `fairdm.E005` | `DEBUG` on |
| `fairdm.E800` | `ACCOUNT_EMAIL_VERIFICATION` other than `"mandatory"` |
| `fairdm.E801` | An email backend that cannot deliver: SMTP with no `EMAIL_HOST`, or Django's console, dummy, file or in-memory backend |
| `fairdm.E802` | An installed control-room package whose settings dictionary neither requires a superuser nor names `ALLOWED_GROUPS` (FS-023) |
| `fairdm.E601` | No whole-number count of the proxies in front of the portal in `REST_FRAMEWORK["NUM_PROXIES"]` (FS-020) |

Other features add their own production-critical checks to the same tag: backups and file storage (FS-023). The portal roles (FS-003), the development accounts (FS-024) and the backup key's usability (FS-023) carry `web_start`. Celery checks are on demand only, since a portal may run without a worker. `manage.py check --deploy` runs the whole set in any environment. There is no second validation path beside the check framework.

`fairdm.E400` (`PARLER_LANGUAGES` naming a language not in `LANGUAGES`) is enforced twice, because django-parler fails before any check can run: once in `setup()` on the composed settings, ahead of every app's models, and once in `FairDMConfig.import_models()`, after the portal's own assignments. It runs in every environment, and it runs alone, not with the rest of Django's translation checks.

### Reporting the layers

`setup()` records, for each layer, its name (`baseline`, `fairdm override`, `addons`, `portal override`), its path, whether it was found, and the settings it changed. Lists, dicts and sets are compared by value, so a layer that changes one in place is named. The record lives in `fairdm.conf.record`, never in settings. `manage.py show_config` prints each layer as `<layer>: found` or `<layer>: absent`, and `show_config <SETTING>` prints `<SETTING> = <value> (<layer>)` with the value passed through Django's `SafeExceptionReporterFilter`. The layer is `portal settings module` when the portal's settings module changed the setting after `setup()` returned, found by comparing the resolved value with a snapshot of the composed settings that the record keeps in memory and never prints, and `unattributed` when nothing changed it.

### Addons

Each addon's settings module is applied to a private copy of the settings, and merged in only when it returns, so a module that raises leaves nothing behind. The copy holds the uppercase settings only. A failure stops the portal on the production baseline and is warned about and skipped under `development`. How an addon is found, what it may rely on and how it is packaged are FS-022's.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md).

- **Production and development only.** FairDM ships no staging module. A portal that wants staging supplies its own module, the same way as any other environment (docs/adr/0001-environment-overrides-are-found-by-existence.md).
- **Override modules are found by existence**, not from a list of allowed names. An unknown name falls through to the production baseline, the strictest configuration (ADR 0001).
- **The portal's override module sits beside its settings module.** The documentation always shows `config/settings.py` and `config/<environment>.py`, but a portal laid out by `startproject` works too.
- **Checks run in production only, and stop the boot.** They were noise in development, so they stay silent there, but a production portal must not start on SQLite or a published secret key (docs/adr/0002-configuration-checks-run-in-production-only.md).
- **The refusal keys on the composed settings, not the word `production`.** Every environment without a FairDM non-production module is a production deployment and is checked as one.
- **No working default for a security-critical value.** A safe default that depends on a check running elsewhere is safe only while that check runs (docs/adr/0003-no-working-default-for-a-security-critical-value.md).
- **One way to override:** assignment after the call. `**overrides` keyword arguments were removed, so the precedence order has one tail.
- **No setting gets special handling in `setup()`.** A setting composed from several inputs lives in the module that owns it.
- **Portal apps come before FairDM's**, so overriding a framework template is ordinary (docs/adr/0004-portal-apps-precede-framework-apps.md).
- **Addons keep a thin slice here:** their place in the order and what a broken one does. The rest is FS-022's.

## Out of scope

- Container images, the compose stack, backups and file storage: FS-023.
- How an addon is found, packaged and configured, and its URLs: FS-022.
- The portal's identity and branding: FS-002.
- The portal roles and their production check: FS-003.
- Development accounts and development data: FS-024.
- Loading vocabularies and licences into a new portal: FS-007 and FS-012.

## Code

- `fairdm/__init__.py` (`setup`), `fairdm/conf/setup.py`
- `fairdm/conf/__init__.py` (`record`), `fairdm/conf/environment.py` (`env`, `NON_PRODUCTION_ENVIRONMENTS`)
- `fairdm/conf/settings/` (the baseline), `fairdm/conf/development.py`
- `fairdm/conf/addons.py` (`load_addons`)
- `fairdm/conf/checks.py` (`DeployTags`, the `fairdm.E0xx`–`E2xx` and `E400` checks)
- `fairdm/apps.py` (`FairDMConfig._check_production_configuration`, `import_models`)
- `fairdm/management/commands/show_config.py`
- Docs: `docs/portal-developers/reference/configuration.md`, `settings.md`, `management-commands.md`; `docs/portal-developers/guides/settings.md`; `docs/administrators/reference/configuration-checks.md`
- ADRs 0001–0004
