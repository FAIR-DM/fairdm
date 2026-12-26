# How to fix a portal that refuses to start in production

A portal on the production configuration stops at start-up when a production-critical check fails, and it lists every failing check in one message. Each section below is headed by what you see, gives the cause in one sentence and then the fix.

Wherever a fix sets an environment variable, set it in the portal's process environment, or in a `stack.env` or `stack.production.env` file in the portal's base directory, and restart the portal. The order in which FairDM reads these files is in [Configuration](../../portal-developers/reference/configuration.md).

## The portal stops with "FairDM production configuration is invalid"

A production-critical check failed, so the guard stopped the portal before it served a request. The message lists each failing check by id.

Look up each id in [Configuration checks](../reference/configuration-checks.md), apply its fix and restart. The sections below cover the common ones. Every management command stops with the same message while the fault remains, `check --deploy` included.

Three checks do not stop the portal this way: `fairdm.E500`, `fairdm.E501` and `fairdm.E701`. They read the database or run `gpg`, so they run once, when the web service starts, and in `check --deploy`. You meet them in the web container's start log, not in a worker or a management command, and `SILENCED_SYSTEM_CHECKS` does not silence them.

## The portal stops on a machine you treat as a development machine

Only a `DJANGO_ENV` of exactly `development` stands the guard down, so `Development`, an empty value or a typo is treated as production.

Set `DJANGO_ENV=development` exactly. When the variable is unset, the environment is `production`. Do not set it to `development` on a portal that serves real users.

## The message names fairdm.E001, or says the secret key is not set, insecure or short

The secret key is empty, carries the `django-insecure-` prefix or has fewer than 50 characters.

Set `DJANGO_SECRET_KEY` to a random value of 50 or more characters.

```bash
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

## The message names fairdm.E100, E101 or E102, or says the database has no name

The database settings are empty, point at an engine other than PostGIS, or carry no database name.

Set `DATABASE_URL` to a complete PostgreSQL connection string. FairDM opens it with the PostGIS backend whatever the scheme says. Alternatively set `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` and `POSTGRES_PORT`.

```bash
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
```

The database needs the PostGIS extension, and the server needs the GDAL, GEOS and PROJ libraries.

## The message names fairdm.E003 or fairdm.E004, or says the allowed hosts list is empty or has a wildcard

`ALLOWED_HOSTS` holds no host, or it holds `*`.

Set `DJANGO_SITE_DOMAIN`, or set `DJANGO_ALLOWED_HOSTS` to a comma-separated list of host names. Remove `*` from both.

```bash
DJANGO_ALLOWED_HOSTS=example.com,www.example.com
```

## The message names fairdm.E005, or says debug is on

`DEBUG` is `True`.

Set `DJANGO_DEBUG=False`, or remove the variable, and remove any `DEBUG = True` in your settings.

## The message names fairdm.E800, or says email verification must be mandatory

`ACCOUNT_EMAIL_VERIFICATION` is set to `"none"` or `"optional"` in your settings.

Remove the assignment. FairDM's production default is `"mandatory"`, and a production portal accepts no other value. To let people in while the mail server is not ready, fix the mail server instead (fairdm.E801).

## The message names fairdm.E802, or says a control-room panel is open to every staff account

A settings dictionary for a control-room panel, such as `DJ_CACHE_PANEL_SETTINGS`, is assigned in your settings without `REQUIRE_SUPERUSER`.

Add `"REQUIRE_SUPERUSER": True` to the dictionary the message names. To let one group open a panel instead, name the group in `ALLOWED_GROUPS`, as [How to change who can open the control room](../../framework/how-to/change-who-can-open-the-control-room.md) describes.

## The message names fairdm.E801, or says the portal cannot send email

`EMAIL_HOST` is empty, or `EMAIL_BACKEND` is a backend that delivers no email, such as the console backend.

Set `EMAIL_HOST` to your mail server, with `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` and `EMAIL_USE_TLS` as the server needs, and remove any `EMAIL_BACKEND` that points at a development backend.

```bash
EMAIL_HOST=smtp.example.org
EMAIL_PORT=587
EMAIL_HOST_USER=portal@example.org
EMAIL_HOST_PASSWORD=<password>
```

## The message names fairdm.E200, or says the cache is not shared

The `default` cache is a per-process backend, or `REDIS_URL` is unset.

Set `REDIS_URL` to a running Redis instance. The cache settings read no other variable.

```bash
REDIS_URL=redis://localhost:6379/1
```

## The message names fairdm.E500, or says a role is missing from the database

One of the four portal roles is not in the database, so everyone in it has lost their rights.

Run `python manage.py migrate`. The command is allowed to run while a role is missing, and it installs the roles. Do not delete or rename a role in the administration interface. The portal refuses both.

## The message names fairdm.E501, or says development accounts are present

A person holds the email address of a development account, and those accounts share a published password.

Delete the accounts the message names. Only a superuser can delete a person. If the portal really is a development portal, set `DJANGO_ENV=development` instead.

## The message names fairdm.E601, or says the number of proxies is not set

The portal has not been told how many proxies stand in front of it, so its request limits would count callers by a header the caller writes.

Set `NUM_PROXIES` to the number of proxies between a visitor and the portal: a reverse proxy, a load balancer and a content delivery network each count as one. Use `0` when nothing stands in front of the portal. [Count API callers behind a proxy](../../portal-developers/how-to/count-api-callers-behind-a-proxy.md) explains how to count them.

```bash
NUM_PROXIES=1
```

## The message names fairdm.E702, or says no bucket is named

A production portal keeps its uploaded files and its backups in S3, and no bucket is set for them.

Set the bucket and its keys. For a provider other than AWS, set its address in `S3_ENDPOINT_URL` too.

```bash
S3_BUCKET_NAME=my-portal-files
S3_ACCESS_KEY_ID=<access key>
S3_SECRET_ACCESS_KEY=<secret key>
```

A portal that kept its files on the server's disk until now copies them into the bucket first, as [Move a portal's files and backups to S3](../../portal-developers/how-to/move-a-portals-files-and-backups-to-s3.md) describes.

## The message says "FairDM configuration is invalid" and names fairdm.E400

`PARLER_LANGUAGES` names a language code that `LANGUAGES` does not include. This stops the portal in every environment, not only in production.

Add the missing codes to `LANGUAGES`, or remove them from `PARLER_LANGUAGES` and `PARLER_DEFAULT_LANGUAGE_CODE`.

## The message names an addon and says its setup module could not be found or raised an error

A package listed in `fairdm.setup(addons=[...])` is not installed, names a setup module that does not exist, or fails while its settings apply. Where `DJANGO_ENV` is anything but `development`, this stops the portal.

Install the addon package in the portal's environment, or correct the module its `__fdm_setup_module__` names, or fix the error the message quotes. In `development` the addon is skipped with a warning.

## What to do next

Run the checks again once the portal starts, because the start-up guard covers only the production-critical subset, and the web service's start checks run the three that read the database or run `gpg`. See [How to run the configuration checks](run-the-configuration-checks.md). The reason for the guard is in [Settings](../../portal-developers/guides/settings.md).
