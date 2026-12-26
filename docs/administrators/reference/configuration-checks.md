# Configuration checks

These are the checks FairDM runs on your portal's configuration. For each one you find its id, severity, tags and when it runs, what it reports, how you fix it and the message it prints.

You run the checks with `manage.py check`, and your portal runs the production-critical ones each time it starts in production. How you run them, what the start-up guard does and how you silence one are in [Configuration checks](../guides/configuration-checks.md). Checks from Django and the other packages your portal installs are not listed here.

## Tags

When you pass a tag to `manage.py check --tag`, only the checks that carry it run.

| Tag | Covers |
|---|---|
| `database` | The database settings |
| `caches` | The cache settings |
| `files` | Where uploaded files and backups are stored |
| `security` | Secrets, hosts, debug mode, cookies and backups |
| `email` | The email settings |
| `translation` | The language settings |
| `models` | The portal's registered sample and measurement types |
| `compatibility` | What the portal's addons import from FairDM |
| `plugin_report` | Where each registered plugin attached |
| `deploy` | A FairDM check that runs only with `--deploy` |
| `production_critical` | A check that reads only the configuration. The start-up guard also runs it, in every process, and a failing one stops a production portal |
| `web_start` | A check that reads the database or runs `gpg`. It runs once, when the container image starts the `web` service, with `manage.py fairdm_start_checks`, which ignores `SILENCED_SYSTEM_CHECKS`. A failing one stops that start. A portal that does not use the image runs `manage.py fairdm_start_checks` before it starts serving |

## Summary

| Id | Severity | Runs | Stops a production start |
|---|---|---|---|
| `fairdm.E001` | Error | With `--deploy` | Yes |
| `fairdm.E003` | Error | With `--deploy` | Yes |
| `fairdm.E004` | Error | With `--deploy` | Yes |
| `fairdm.E005` | Error | With `--deploy` | Yes |
| `fairdm.E006` | Error | Always | No |
| `fairdm.E100` | Error | With `--deploy` | Yes |
| `fairdm.E101` | Error | With `--deploy` | Yes |
| `fairdm.E102` | Error | With `--deploy` | Yes |
| `fairdm.E200` | Error | With `--deploy` | Yes |
| `fairdm.E300` | Error | With `--deploy` | No |
| `fairdm.E301` | Error | With `--deploy` | No |
| `fairdm.E400` | Error | Always, and while the settings load | Yes, in every environment |
| `fairdm.E500` | Error | With `--deploy` | The `web` start only |
| `fairdm.E501` | Error | With `--deploy` | The `web` start only |
| `fairdm.E600` | Error | Always | No |
| `fairdm.E601` | Error | With `--deploy` | Yes |
| `fairdm.E700` | Error | With `--deploy` | Yes |
| `fairdm.E701` | Error | With `--deploy` | The `web` start only |
| `fairdm.E702` | Error | With `--deploy` | Yes |
| `fairdm.W700` | Warning | Always | No |
| `fairdm.E800` | Error | With `--deploy` | Yes |
| `fairdm.E801` | Error | With `--deploy` | Yes |
| `fairdm.E802` | Error | With `--deploy` | Yes |
| `fairdm.W900` | Warning | Always | No |
| `fairdm.I400` | Information | With `--tag plugin_report` | No |
| `fairdm.I401` | Information | With `--tag plugin_report` | No |

A check that runs always runs on plain `manage.py check`, and before `migrate` and `runserver`.

## Security

These checks guard the secrets, hosts, cookies and backups that keep a live portal safe.

### `fairdm.E001`

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: The secret key is empty, starts with `django-insecure-`, the prefix of a published development key, or is shorter than 50 characters.
- **Fix**: Set `DJANGO_SECRET_KEY` to a private, random value of 50 characters or more. `django.core.management.utils.get_random_secret_key()` makes one.
- **Example**: `SECRET_KEY carries an insecure, published value.`

### `fairdm.E003`

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: `ALLOWED_HOSTS` is empty. FairDM builds it from `DJANGO_SITE_DOMAIN` and `DJANGO_ALLOWED_HOSTS`, so both are unset.
- **Fix**: Set `DJANGO_SITE_DOMAIN`, or set `DJANGO_ALLOWED_HOSTS` to a comma-separated list of host names.
- **Example**: `ALLOWED_HOSTS is empty.`

### `fairdm.E004`

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: `ALLOWED_HOSTS` contains `*`.
- **Fix**: Name each host, and remove `*` from `DJANGO_ALLOWED_HOSTS` and from the settings module.
- **Example**: `ALLOWED_HOSTS contains wildcard '*' - this is insecure for production.`

### `fairdm.E005`

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: `DEBUG` is `True`.
- **Fix**: Remove `DJANGO_DEBUG`, or set it to `False`, and remove any `DEBUG = True` from the settings module.
- **Example**: `DEBUG is True - this must be False in production.`

### `fairdm.E006`

- **Severity**: Error.
- **Tags**: `security`.
- **Reports**: `CSRF_COOKIE_NAME`, `SESSION_COOKIE_NAME` or `LANGUAGE_COOKIE_NAME` starts with `__Secure-` or `__Host-` while its matching `*_COOKIE_SECURE` setting is `False`. A browser throws such a cookie away, so every form post, signing in included, fails with "CSRF verification failed. Request aborted." It reports one error for each cookie.
- **Fix**: Set the matching `*_COOKIE_SECURE` to `True`, or drop the prefix from the cookie's name where the portal is served over plain HTTP.
- **Example**: `CSRF_COOKIE_NAME is '__Host-csrftoken' while CSRF_COOKIE_SECURE is False.`

### `fairdm.E601`

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: `REST_FRAMEWORK["NUM_PROXIES"]` is not a whole number of zero or more. The API and the search boxes would then take a caller's address from the `X-Forwarded-For` header, which the caller writes, so a caller could avoid every limit. `None`, Django REST framework's own default, is refused too.
- **Fix**: Set the `NUM_PROXIES` environment variable to the number of proxies between a visitor and the portal, or `0`, as [Count API callers behind a proxy](../../portal-developers/how-to/count-api-callers-behind-a-proxy.md) describes.
- **Example**: `REST_FRAMEWORK['NUM_PROXIES'] is None - the request limits would count callers by a header the caller controls.`

### `fairdm.E700`

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: `BACKUP_PUBLIC_KEY` is empty. A production portal writes only encrypted backups.
- **Fix**: Set `BACKUP_PUBLIC_KEY` to an armoured OpenPGP public key, as [Back up a portal](../../portal-developers/how-to/back-up-a-portal.md#encrypt-the-backups) describes.
- **Example**: `BACKUP_PUBLIC_KEY is not set - production backups must be encrypted.`

### `fairdm.E701`

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `web_start`.
- **Reports**: `BACKUP_PUBLIC_KEY` is not an armoured public key that can encrypt, it holds a private key, or `gpg` is missing from the image.
- **Fix**: Set the text `gpg --armor --export` prints for the public key, remove any private key, and install `gnupg` in a custom image.
- **Example**: `BACKUP_PUBLIC_KEY is not an armoured public key that can encrypt.`

### `fairdm.W700`

- **Severity**: Warning.
- **Tags**: `security`.
- **Reports**: A production portal writes its backups to `STORAGES["dbbackup"]` on the server's own disk, where they are lost with the server. FairDM's production settings put backups in the S3 bucket, so the portal's own settings changed it.
- **Fix**: Remove the portal's own `STORAGES["dbbackup"]`, or point it at storage off the server. To keep local backups on purpose, silence the check.
- **Example**: `Backups are written to the local disk, so they are lost with the server.`

### `fairdm.E800`

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: `ACCOUNT_EMAIL_VERIFICATION` is not `"mandatory"`. A sign-up with the address of an unclaimed profile takes that profile over, and only a confirmed address proves it is theirs. The development settings set `"none"`.
- **Fix**: Remove the assignment from the settings module.
- **Example**: `ACCOUNT_EMAIL_VERIFICATION is 'none' - production requires 'mandatory'.`

### `fairdm.E802`

- **Severity**: Error.
- **Tags**: `security`, `deploy`, `production_critical`.
- **Reports**: An installed control-room package whose settings dictionary (`DJ_CONTROL_ROOM_SETTINGS`, `DJ_CONTROL_ROOM_BASE_SETTINGS`, `DJ_REDIS_PANEL_SETTINGS`, `DJ_CACHE_PANEL_SETTINGS`, `DJ_CELERY_PANEL_SETTINGS`, `DJ_URLS_PANEL_SETTINGS` or `DJ_SIGNALS_PANEL_SETTINGS`) neither sets `REQUIRE_SUPERUSER` to `True` nor names groups in `ALLOWED_GROUPS`. The package's own default lets every staff account in, and a dictionary a portal assigns after `fairdm.setup()` replaces FairDM's.
- **Fix**: Add `"REQUIRE_SUPERUSER": True` to the dictionary it names, or name the groups that may open the panel in `ALLOWED_GROUPS`, as [How to change who can open the control room](../../framework/how-to/change-who-can-open-the-control-room.md) describes.
- **Example**: `DJ_CACHE_PANEL_SETTINGS neither requires a superuser nor names the groups that may open the dj_cache_panel panel, so every staff account can open it.`

## Database, cache and files

These checks confirm the portal has the database, cache and storage a live portal needs.

### `fairdm.E100`

- **Severity**: Error.
- **Tags**: `database`, `deploy`, `production_critical`.
- **Reports**: `DATABASES["default"]` is missing or empty, which happens only when the portal's settings remove it.
- **Fix**: Leave `DATABASES` to FairDM and set `DATABASE_URL`.
- **Example**: `DATABASES['default'] is not configured.`

### `fairdm.E101`

- **Severity**: Error.
- **Tags**: `database`, `deploy`, `production_critical`.
- **Reports**: The database engine is not PostgreSQL with PostGIS.
- **Fix**: Leave `DATABASES` to FairDM and set `DATABASE_URL`, which FairDM opens with PostGIS whatever its scheme. A portal that sets `DATABASES` itself uses `django.contrib.gis.db.backends.postgis`.
- **Example**: `FairDM needs PostgreSQL with the PostGIS extension.`

### `fairdm.E102`

- **Severity**: Error.
- **Tags**: `database`, `deploy`, `production_critical`.
- **Reports**: The database has no name, which is what a malformed `DATABASE_URL` leaves.
- **Fix**: Set `DATABASE_URL` to a complete connection string, or set `POSTGRES_DB` with `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST` and `POSTGRES_PORT`.
- **Example**: `DATABASES['default'] is configured but has no NAME — DATABASE_URL is likely malformed.`

### `fairdm.E200`

- **Severity**: Error.
- **Tags**: `caches`, `deploy`, `production_critical`.
- **Reports**: The default cache is not shared by every process, or it is the placeholder FairDM uses while `REDIS_URL` is unset. Redis and the two memcached backends pass.
- **Fix**: Set `REDIS_URL`.
- **Example**: `Cache backend 'django_redis.cache.RedisCache' is not a shared cache suitable for production.`

### `fairdm.E702`

- **Severity**: Error.
- **Tags**: `files`, `deploy`, `production_critical`.
- **Reports**: The storage for uploaded files or for backups is on S3 and names no bucket.
- **Fix**: Set `S3_BUCKET_NAME`, `S3_ACCESS_KEY_ID` and `S3_SECRET_ACCESS_KEY`, and `S3_ENDPOINT_URL` for a provider other than AWS, or assign `STORAGES` in the settings module to keep files elsewhere.
- **Example**: `No S3 bucket is named for STORAGES['default'] or STORAGES['dbbackup'].`

## Email and background tasks

These checks confirm the portal can send email and run work in the background.

### `fairdm.E801`

- **Severity**: Error.
- **Tags**: `email`, `deploy`, `production_critical`.
- **Reports**: The email backend delivers nothing, such as the console backend, or it is the SMTP backend with no `EMAIL_HOST`. Sign-up, confirmation, password resets and invitations all send email. A backend that sends through a service's API passes.
- **Fix**: Set `EMAIL_HOST`, with `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` and `EMAIL_USE_TLS` as the server needs, and remove a development `EMAIL_BACKEND`.
- **Example**: `EMAIL_HOST is not set, so the portal cannot send email.`

### `fairdm.E300`

- **Severity**: Error.
- **Tags**: `deploy`.
- **Reports**: `CELERY_BROKER_URL` is empty, so background tasks have no queue. FairDM fills it from the `CELERY_BROKER_URL` variable, or from `REDIS_URL` on database `1`.
- **Fix**: Set `REDIS_URL`, or set the `CELERY_BROKER_URL` variable.
- **Example**: `CELERY_BROKER_URL is not configured.`

### `fairdm.E301`

- **Severity**: Error.
- **Tags**: `deploy`.
- **Reports**: `CELERY_TASK_ALWAYS_EAGER` is `True`, so background tasks run inside the web request. FairDM sets it itself on a development portal with no `REDIS_URL`.
- **Fix**: Remove the assignment from the settings module, or set `REDIS_URL` on a development portal.
- **Example**: `CELERY_TASK_ALWAYS_EAGER is True - tasks will run synchronously.`

## Roles and accounts

These checks look in the database for the roles a portal needs and the accounts it must not have.

### `fairdm.E500`

- **Severity**: Error.
- **Tags**: `deploy`, `web_start`.
- **Reports**: One or more of the four portal roles is missing from the database. It stands down while `migrate` runs, and while `upgrade_literature`, `upgrade_vocabularies` or `sync_vocabularies` runs before it, and reports nothing while the database cannot be read.
- **Fix**: Run `migrate`, which installs the roles.
- **Example**: `FairDM role(s) missing from the database: Data Curator.`

### `fairdm.E501`

- **Severity**: Error.
- **Tags**: `deploy`, `web_start`.
- **Reports**: A person holds the email address of one of FairDM's development accounts, whose shared password is published. It stands down when `DJANGO_ENV` is `development`. The addresses are listed under [Development accounts](../../portal-developers/reference/development-accounts.md).
- **Fix**: Delete the accounts it names, or set `DJANGO_ENV=development` on a development portal.
- **Example**: `Development account(s) present on a portal outside development: data.curator@example.com.`

## Languages, types and addons

These checks look at what the portal and its addons are built from.

### `fairdm.E400`

- **Severity**: Error.
- **Tags**: `translation`.
- **Reports**: `PARLER_LANGUAGES`, or `PARLER_DEFAULT_LANGUAGE_CODE`, names a language `LANGUAGES` does not include. A regional code such as `fr-ca` passes when `LANGUAGES` has `fr`. The same rule runs while the settings load, so the portal stops in every environment before any command runs, with "FairDM configuration is invalid". It cannot be silenced.
- **Fix**: Add the codes to `LANGUAGES`, or remove them from `PARLER_LANGUAGES` and `PARLER_DEFAULT_LANGUAGE_CODE`.
- **Example**: `PARLER_LANGUAGES names language code(s) LANGUAGES does not include: es.`

### `fairdm.E600`

- **Severity**: Error.
- **Tags**: `models`.
- **Reports**: The API cannot create records of a registered sample or measurement type, because its serializer leaves out a field the model requires. It names the type and the field.
- **Fix**: Add the field to the type's registration, as [Model configuration](../../portal-developers/reference/model-configuration.md) describes.
- **Example**: The message names the type and its missing field.

### `fairdm.W900`

- **Severity**: Warning.
- **Tags**: `compatibility`.
- **Reports**: An addon the portal loads, a schema package included, imports a FairDM name outside what an addon may rely on, so a later FairDM release may break it. It reads the addon's files and runs none of them, and reports each import with its file and line.
- **Fix**: Ask the addon's maintainers to import a name the addon contract lists, or to ask for the name to be added to it.
- **Example**: `Addon 'cores' imports 'merge_persons' from 'fairdm.contrib.contributors.services.merge', which is outside what an addon may rely on (merging.py, line 3).`

### `fairdm.I400` and `fairdm.I401`

- **Severity**: Information.
- **Tags**: `plugin_report`.
- **Reports**: Where each registered plugin attached, and, as `fairdm.I401`, the plugins registered against a model with no attachment point, which are never served.
- **Fix**: `fairdm.I401` is for the portal's developer, who registers the plugin against a model that has pages.
- **Example**: `Plugins attached to each model:`
