# Settings

A portal's settings come from one call to `fairdm.setup()`, which fills the settings module with a complete Django configuration. Everything the portal changes comes after the call, as an ordinary assignment.

A Django project usually starts from a long settings file that someone then has to keep current. A FairDM portal has a short one instead, which the [portal template](../tutorial/1-create-your-portal.md) writes as `config/settings.py` when it generates the portal. This guide builds on that first tutorial part, and explains what `setup()` builds, how the sediment portal changes it in `config/settings.py`, and how a setting can differ between production and a developer's machine.

## One call

The sediment portal's settings start with the call that names its app:

```{literalinclude} ../example/config/settings.py
:language: python
:caption: config/settings.py
:start-at: import fairdm
:end-at: fairdm.setup(
```

`apps` lists the portal's own apps and `addons` the FairDM addons it uses. [The call](../reference/configuration.md) also takes `base_dir`, which defaults to the folder that holds the settings module's folder, and `env_file`, a further environment file to read. It accepts no settings as arguments, and passing one raises `TypeError`, so there is only one way to change a setting.

The portal's apps are [installed ahead of FairDM's own](../../adr/0004-portal-apps-precede-framework-apps.md). Django finds a template or a static file in the first app that has it, so a portal's `fairdm/landing.html` is used in place of FairDM's, which is how the sediment portal adds [a section to its home page](home-page-and-look.md#a-section-of-your-own).

## Changing a setting

Assign a setting after the call. The sediment portal declares its vocabulary, describes itself, sets its theme, logs its own app and raises one of the API's limits:

```{literalinclude} ../example/config/settings.py
:language: python
:caption: config/settings.py
:start-at: CONTROLLED_VOCABULARIES
:end-before: FAIRDM_FACTORIES
```

For a list or a dictionary, change it in place so that the entries FairDM put there stay. `MVP_CONFIG["theme"] = ...` replaces one key and keeps the rest of `MVP_CONFIG`, which holds the site's name and the header's layout, and `LOGGING["loggers"]["sediments"]` adds a logger beside FairDM's. A whole new `MVP_CONFIG` or `LOGGING` would lose FairDM's entries. A list grows the same way, as in `AUTH_PASSWORD_VALIDATORS = AUTH_PASSWORD_VALIDATORS + [...]`.

`REST_FRAMEWORK`, `SPECTACULAR_SETTINGS` and `THUMBNAIL_ALIASES` hold entries that FairDM's pages need, so change their keys rather than replacing them. Which settings are [safe to replace](../reference/settings.md) is marked on each one, next to its type and default.

To see the value Django uses:

```bash
docker compose exec django python manage.py shell -c "from django.conf import settings; print(settings.PORTAL_DESCRIPTION)"
```

### Values from the environment

Values that differ between deployments, or that must stay secret, come from environment variables: the secret key, the database, the allowed hosts, the mail server, the Redis address and others. Set the variable rather than assigning the setting, so the settings module holds no secrets and the same code runs everywhere:

```text
DJANGO_SECRET_KEY=...
DATABASE_URL=postgis://portal:...@db:5432/sediments
DJANGO_ALLOWED_HOSTS=cores.example.org
REDIS_URL=redis://redis:6379/0
```

`setup()` reads `stack.env` and then `stack.<environment>.env` from the base folder, if they exist, before it builds anything. A variable already set in the process wins over a file, unless the file is the one named in `env_file`. The [variable that feeds each setting](../reference/settings.md) is named beside it.

:::{admonition} Some settings are built from others
:class: warning

A few settings are worked out from others while `setup()` runs, so changing the source afterwards changes nothing. `CSRF_TRUSTED_ORIGINS` comes from the allowed hosts, `CELERY_RESULT_BACKEND` from `CELERY_BROKER_URL` and `CELERY_TIMEZONE` from `DJANGO_TIME_ZONE`. Set the environment variable for each instead.
:::

## Production by default

`DJANGO_ENV` names the environment, and when it is unset the environment is `production`. The configuration `setup()` builds first is the strict one for production, and only `development` relaxes it. A forgotten or mistyped variable therefore gives the strictest settings, never the loosest.

FairDM ships no working default for anything whose absence would weaken a deployment, such as the secret key, the site's domain or the allowed hosts. Instead, a portal that runs on the production settings checks itself when it starts and refuses to start if anything is unsafe, and it reports all the failures at once, each under the code of one of the [configuration checks](../../administrators/reference/configuration-checks.md). It needs a PostgreSQL database with PostGIS, a shared cache, a strong secret key, allowed hosts with no wildcard, debug off, the number of proxies in front of it, a key to encrypt backups to and a mail server.

:::{admonition} Only "development" is exempt
:class: note

`DJANGO_ENV=staging`, `Production` with a capital letter and an empty string all run on the production settings, so they are checked as production too. Set `DJANGO_ENV=development` on a developer's machine, which is what FairDM's development image does.
:::

## A setting for one environment

Some settings should differ between environments, such as a language list that only the live portal narrows. Rather than an `if` on `DJANGO_ENV` in the settings module, put them in a module named after the environment, beside the settings module:

```{literalinclude} ../example/config/production.py
:language: python
:caption: config/production.py
:start-at: from django
```

`setup()` looks for `config/<environment>.py` and runs it inside the call when [the file exists](../../adr/0001-environment-overrides-are-found-by-existence.md), with every setting built so far in scope. It never calls `setup()` itself. The name is matched exactly, so `DJANGO_ENV=production` finds `production.py`, and `staging` finds `staging.py`. A name with no module is still valid, and gets the production settings unchanged.

The sediment portal narrows the languages in production only, so `PARLER_LANGUAGES` is narrowed beside it. django-parler, which translates FairDM's content, refuses a language that `LANGUAGES` doesn't list, so `setup()` stops with `fairdm.E400`, naming both settings, if the two disagree.

### The order of the layers

`setup()` builds the settings in five layers, and a later one wins over an earlier one:

1. FairDM's production settings, one module for each concern, such as the database, the cache and security.
2. FairDM's own module for the environment. It has one, for `development`.
3. The settings of the addons the portal names. An addon that fails partway leaves nothing behind, and stops a production portal.
4. The portal's module for the environment, such as `config/production.py`.
5. Assignments after `setup()` in the settings module.

To see which layers applied, run [`show_config`](../reference/configuration.md):

```bash
docker compose exec -e DJANGO_ENV=production django python manage.py show_config
```

It prints a line for each layer, and the portal's module reads `portal override: found`. `absent` means the file's name or place is wrong. Given a setting's name, `show_config LANGUAGES` says which layer set it. A setting your settings module assigns or changes after `setup()` is reported as `portal settings module`.
