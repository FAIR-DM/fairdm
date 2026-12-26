# Configuration checks

This page lists every configuration check FairDM adds to Django's check framework. Each entry gives the check's id, its severity, its tags, what it reports and how to fix it. It does not explain why the portal refuses to start in production, which is in [Settings](../../portal-developers/guides/settings.md), and it does not list the checks Django itself provides.

## Tags

Every check carries the tags shown in its entry. You pass a tag to `manage.py check --tag` to run only the checks that carry it.

| Tag | Meaning |
|---|---|
| `database` | The database settings. |
| `caches` | The cache settings. |
| `files` | Where uploaded files and backups are stored. |
| `security` | Secrets, hosts, debug mode and cookies. |
| `translation` | The language settings. |
| `models` | The portal's registered sample and measurement types. |
| `email` | The email settings. |
| `deploy` | A FairDM check that runs only with `--deploy`. |
| `production_critical` | A check that reads only the configuration and also runs at start-up, in every process, when the settings in force are the production baseline. A failing one stops the portal from starting. |
| `web_start` | A check that reads the database or runs `gpg`. It runs once, when the container image starts the `web` service, with `manage.py fairdm_start_checks`, which ignores `SILENCED_SYSTEM_CHECKS`, and a failing one stops that start. `manage.py check --deploy --tag web_start` runs the same checks on demand. A portal that does not use the image runs `manage.py fairdm_start_checks` before it starts serving. |

A check registered as a deployment check runs only when you pass `--deploy`. A check without that registration runs on plain `manage.py check`, at `runserver` and at `migrate`.

## Summary

| Id | Severity | Stops a production start | Runs without `--deploy` |
|---|---|---|---|
| `fairdm.E001` | Error | Yes | No |
| `fairdm.E003` | Error | Yes | No |
| `fairdm.E004` | Error | Yes | No |
| `fairdm.E005` | Error | Yes | No |
| `fairdm.E006` | Error | No | Yes |
| `fairdm.E100` | Error | Yes | No |
| `fairdm.E101` | Error | Yes | No |
| `fairdm.E102` | Error | Yes | No |
| `fairdm.E200` | Error | Yes | No |
| `fairdm.E300` | Error | No | No |
| `fairdm.E301` | Error | No | No |
| `fairdm.E400` | Error | Yes, in every environment | Yes |
| `fairdm.E500` | Error | Yes | No |
| `fairdm.E501` | Error | Yes | No |
| `fairdm.E700` | Error | Yes | No |
| `fairdm.E701` | Error | Yes | No |
| `fairdm.E702` | Error | Yes | No |
| `fairdm.W700` | Warning | No | Yes |
| `fairdm.E800` | Error | Yes | No |
| `fairdm.E801` | Error | Yes | No |
| `fairdm.E802` | Error | Yes | No |
| `fairdm.E600` | Error | No | Yes |
| `fairdm.E601` | Error | Yes | No |

## fairdm.E001: the secret key is empty, insecure or too short

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: One of three conditions.
  - `SECRET_KEY` is empty.
  - `SECRET_KEY` starts with `django-insecure-`, the prefix of a published development key. FairDM's own development fallback carries it.
  - `SECRET_KEY` is shorter than 50 characters.
- **Fix**: Set `DJANGO_SECRET_KEY` to a private, randomly generated value of 50 characters or more.

```bash
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

## fairdm.E003: the allowed hosts list is empty

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: `ALLOWED_HOSTS` is empty. FairDM builds it from `DJANGO_SITE_DOMAIN` and `DJANGO_ALLOWED_HOSTS`, so the check fires when both are unset.
- **Fix**: Set `DJANGO_SITE_DOMAIN`, or set `DJANGO_ALLOWED_HOSTS` to a comma-separated list of host names.

```bash
DJANGO_ALLOWED_HOSTS=example.com,www.example.com
```

## fairdm.E004: the allowed hosts list contains a wildcard

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: `ALLOWED_HOSTS` contains `*`.
- **Fix**: Name each host. Remove `*` from `DJANGO_ALLOWED_HOSTS` and from any assignment in your settings.

## fairdm.E005: debug mode is on

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: `DEBUG` is `True`.
- **Fix**: Set `DJANGO_DEBUG=False`, or remove the variable. The default is `False`.

## fairdm.E006: a cookie name has a prefix the browser will not accept

- **Severity**: Error.
- **Tags**: `security`. This is not a deployment check.
- **Reports**: `CSRF_COOKIE_NAME`, `SESSION_COOKIE_NAME` or `LANGUAGE_COOKIE_NAME` starts with `__Secure-` or `__Host-` while its own `*_COOKIE_SECURE` setting is `False`. A browser discards such a cookie, so every sign-in post fails with "CSRF verification failed. Request aborted." The check reports one error for each cookie.
- **Fix**: Set the matching `*_COOKIE_SECURE` setting to `True`, or remove the prefix from the cookie name for an environment served over plain HTTP.

```python
CSRF_COOKIE_NAME = "csrftoken"
SESSION_COOKIE_NAME = "sessionid"
```

## fairdm.E100: no default database is configured

- **Severity**: Error.
- **Tags**: `database`, `deploy`, `production_critical`.
- **Reports**: `DATABASES["default"]` is missing or empty. FairDM's baseline always fills it, so this appears only when your own settings remove or empty it.
- **Fix**: Leave `DATABASES` to FairDM and set `DATABASE_URL`.

```bash
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
```

## fairdm.E101: the database is not PostgreSQL with PostGIS

- **Severity**: Error.
- **Tags**: `database`, `deploy`, `production_critical`.
- **Reports**: The `ENGINE` of `DATABASES["default"]` is not `django.contrib.gis.db.backends.postgis`.
- **Fix**: Leave `DATABASES` to FairDM and set `DATABASE_URL`. FairDM opens it with the PostGIS backend whatever scheme it names. A portal that sets `DATABASES` itself sets `ENGINE` to the PostGIS backend. The database needs the PostGIS extension, and the server needs the GDAL, GEOS and PROJ libraries.

## fairdm.E102: the database has no name

- **Severity**: Error.
- **Tags**: `database`, `deploy`, `production_critical`.
- **Reports**: `DATABASES["default"]` has no `NAME`. This is what an unset or malformed `DATABASE_URL` leaves, for example `postgresql://` with nothing after the scheme.
- **Fix**: Set `DATABASE_URL` to a complete PostgreSQL connection string, or set `POSTGRES_DB` with `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` and `POSTGRES_PORT`.

## fairdm.E200: the cache is not shared

- **Severity**: Error.
- **Tags**: `caches`, `deploy`, `production_critical`.
- **Reports**: The `default` cache is not one of these backends, or it is the placeholder FairDM uses when `REDIS_URL` is unset.
  - `django_redis.cache.RedisCache`
  - `django.core.cache.backends.memcached.PyMemcacheCache`
  - `django.core.cache.backends.memcached.PyLibMCCache`
- **Fix**: Set `REDIS_URL` to a Redis instance. The cache settings read no other variable.

```bash
REDIS_URL=redis://localhost:6379/1
```

## fairdm.E300: no Celery broker is configured

- **Severity**: Error.
- **Tags**: `deploy`. Not part of the start-up guard.
- **Reports**: `CELERY_BROKER_URL` is empty. FairDM fills it from the `CELERY_BROKER_URL` variable, or from `REDIS_URL` on database `1`.
- **Fix**: Set `REDIS_URL`, or set the `CELERY_BROKER_URL` variable.

## fairdm.E301: Celery tasks run in the web process

- **Severity**: Error.
- **Tags**: `deploy`. Not part of the start-up guard.
- **Reports**: `CELERY_TASK_ALWAYS_EAGER` is `True`, so background tasks run synchronously. FairDM sets it to `True` itself when `DJANGO_ENV` is `development` and `REDIS_URL` is unset.
- **Fix**: Remove the assignment in your settings that sets it to `True`. For a development portal, set `REDIS_URL` to run tasks on a worker.

## fairdm.E400: the language settings disagree

- **Severity**: Error.
- **Tags**: `translation`. This is not a deployment check.
- **Reports**: `PARLER_LANGUAGES` names a language code that `LANGUAGES` does not include. A code such as `fr-ca` is accepted when `LANGUAGES` has `fr`. The `code` under the `default` key and `PARLER_DEFAULT_LANGUAGE_CODE` are checked too. The same rule runs when the settings load and again when the portal's models load, in every environment, so the portal stops before any command runs.
- **Fix**: Add the missing codes to `LANGUAGES`, or remove them from `PARLER_LANGUAGES` and `PARLER_DEFAULT_LANGUAGE_CODE`.

## fairdm.E500: a portal role is missing

- **Severity**: Error.
- **Tags**: `deploy`, `web_start`.
- **Reports**: One or more of the four shipped roles is not in the database: Portal Administrator, Data Curator, Community Manager, Developer. The message names each missing role. The check stands down while `migrate` runs, and while `upgrade_literature`, `upgrade_vocabularies` or `sync_vocabularies` runs, because the upgrade guides run those before `migrate`. It reports nothing when the group table cannot be read.
- **Fix**: Run `python manage.py migrate`, which installs the roles.

## fairdm.E501: development accounts exist outside development

- **Severity**: Error.
- **Tags**: `deploy`, `web_start`.
- **Reports**: A person holds one of the email addresses of FairDM's development accounts, which share a published password. The check stands down when `DJANGO_ENV` is `development`. The addresses are:
  - `portal.administrator@example.com`
  - `data.curator@example.com`
  - `community.manager@example.com`
  - `portal.developer@example.com`
  - `regular.user@example.com`
  - `staff.user@example.com`
  - `super.user@example.com`
  - `admin.user@example.com`
  - `member.user@example.com`
  - `former-admin.user@example.com`
  - `community-manager.user@example.com`
  - `data-curator.user@example.com`
- **Fix**: Remove the accounts the message names. If the portal is a development portal, set `DJANGO_ENV=development`.

## fairdm.E600: a registered type cannot be created through the API

- **Severity**: Error.
- **Tags**: `models`. This is not a deployment check.
- **Reports**: The API serializer of a registered sample or measurement type has no writable field for a field the model requires. A field is required when it is editable, has no default and may be neither blank nor null. A field the serializer marks read-only counts as left out. The message names the type and the field, and no record of the type can be created through the API.
- **Fix**: Add the field to `serializer_fields` or `fields` in the type's registration, or to the serializer the registration names. See [Model configuration](../../portal-developers/reference/model-configuration.md).

## fairdm.E601: the number of proxies in front of the API is not set

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: `REST_FRAMEWORK["NUM_PROXIES"]` is not a whole number of zero or more: the key is absent, or it is `None`, a negative number or not a number. The API and the search boxes then take a caller's address from the `X-Forwarded-For` header, which the caller writes, so a caller who changes the header on every request is never limited. `None` is Django REST framework's own default and reads the whole header, so it is refused as well.
- **Fix**: Set the `NUM_PROXIES` environment variable to the number of proxies between the visitor and the portal, or `0` when there is none. See [Count API callers behind a proxy](../../portal-developers/how-to/count-api-callers-behind-a-proxy.md).

```bash
NUM_PROXIES=1
```

## fairdm.E700: no backup public key is set

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: `BACKUP_PUBLIC_KEY` is empty. A production portal does not write unencrypted backups, so it does not start.
- **Fix**: Set `BACKUP_PUBLIC_KEY` to an armoured OpenPGP public key. See [Back up a portal](../../portal-developers/how-to/back-up-a-portal.md#encrypt-the-backups).

## fairdm.E701: the backup public key cannot be used

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `web_start`.
- **Reports**: One of these. `BACKUP_PUBLIC_KEY` is not an armoured public key. The key cannot encrypt, as with a key that only signs. The value holds a private key, which the portal refuses so that it never holds the key that decrypts its backups. Or `gpg` is not installed, as in a custom image without `gnupg`.
- **Fix**: Export the public key with `gpg --armor --export`, and set `BACKUP_PUBLIC_KEY` to its text. Remove a private key from the environment. In a custom image, install `gnupg`.

## fairdm.E702: a file storage on S3 names no bucket

- **Severity**: Error.
- **Tags**: `files`, `deploy`, `production_critical`.
- **Reports**: The media storage (`STORAGES["default"]`) or the backup storage (`STORAGES["dbbackup"]`) is an S3 storage with no bucket. A production portal keeps its media and its backups in S3, so without a bucket every upload and every backup would fail. The message names each storage that has none.
- **Fix**: Set [`S3_BUCKET_NAME`](../../portal-developers/reference/settings.md#s3_bucket_name), [`S3_ACCESS_KEY_ID`](../../portal-developers/reference/settings.md#s3_access_key_id) and [`S3_SECRET_ACCESS_KEY`](../../portal-developers/reference/settings.md#s3_secret_access_key), and [`S3_ENDPOINT_URL`](../../portal-developers/reference/settings.md#s3_endpoint_url) for a provider other than AWS. To keep the files somewhere else, assign [`STORAGES`](../../portal-developers/reference/settings.md#storages) in the portal's settings. A portal that kept its media on the server's disk moves it with [Move a portal's files and backups to S3](../../portal-developers/how-to/move-a-portals-files-and-backups-to-s3.md).

## fairdm.W700: backups are kept on the local disk

- **Severity**: Warning.
- **Tags**: `security`.
- **Reports**: The `dbbackup` storage in `STORAGES` is a `FileSystemStorage` and the portal runs in production. FairDM's production settings put backups in the S3 bucket, so the warning comes from a portal whose own settings assign `STORAGES["dbbackup"]`. Backups on the server's own disk are lost with the server. The check does not stop the portal starting, and `migrate` prints it.
- **Fix**: Remove the portal's own `STORAGES["dbbackup"]`, so backups go to the S3 bucket under `backups/`, or assign it a storage that is off the server. To keep local backups on purpose, for example on a volume that is itself backed up, add `fairdm.W700` to `SILENCED_SYSTEM_CHECKS`.

## fairdm.E800: email verification is not mandatory

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: `ACCOUNT_EMAIL_VERIFICATION` is anything other than `"mandatory"`. A person who signs up with the address of a profile nobody has claimed becomes that profile, and only a confirmed address proves the address is theirs. The development settings set `"none"`, so a development portal never sees this check unless you run `check --deploy`.
- **Fix**: Remove the assignment from your settings. FairDM's production default is `"mandatory"`.

## fairdm.E801: the portal cannot send email

- **Severity**: Error.
- **Tags**: `email`, `deploy`, `production_critical`.
- **Reports**: One of two conditions. Sign-up, address confirmation, password reset and invitations all send email, so a portal that cannot send it lets nobody in.
  - `EMAIL_BACKEND` is the SMTP backend, the default, and `EMAIL_HOST` is empty.
  - `EMAIL_BACKEND` is one of Django's backends that deliver nothing: the console, dummy, file or in-memory backend.
- **Fix**: Set `EMAIL_HOST` to your mail server, with `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` and `EMAIL_USE_TLS` as the server needs. A backend that sends through a delivery service's API, such as one from django-anymail, needs no host and passes.

```bash
EMAIL_HOST=smtp.example.org
EMAIL_HOST_USER=portal@example.org
EMAIL_HOST_PASSWORD=<password>
```

## fairdm.E802: a control-room panel is open to every staff account

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: An installed control-room package (`DJ_CONTROL_ROOM_SETTINGS`, `DJ_CONTROL_ROOM_BASE_SETTINGS`, `DJ_REDIS_PANEL_SETTINGS`, `DJ_CACHE_PANEL_SETTINGS`, `DJ_CELERY_PANEL_SETTINGS`, `DJ_URLS_PANEL_SETTINGS` or `DJ_SIGNALS_PANEL_SETTINGS`) whose dictionary neither sets `REQUIRE_SUPERUSER` to `True` nor names groups in `ALLOWED_GROUPS`. The control-room package's own default is `REQUIRE_SUPERUSER: False` and `ALLOWED_GROUPS: []`, which lets every staff account in. A dictionary a portal assigns after `fairdm.setup()` replaces FairDM's, so leaving out `REQUIRE_SUPERUSER` drops FairDM's rule.
- **Fix**: Add `"REQUIRE_SUPERUSER": True` to the dictionary the message names, or name the groups that may open the panel in `ALLOWED_GROUPS`. See [How to change who can open the control room](../../framework/how-to/change-who-can-open-the-control-room.md).

## What you can do with the checks

- Run them. See [How to run the configuration checks](../how-to/run-the-configuration-checks.md).
- Hide one from the report. See [How to silence a configuration check](../how-to/silence-a-configuration-check.md).
- Fix a portal that stops at start-up. See [How to fix a portal that refuses to start in production](../how-to/fix-a-portal-that-refuses-to-start-in-production.md).
