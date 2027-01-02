# Configuration checks

Each id FairDM prints when it checks your portal's configuration has one entry here, with what it reports, how it is fixed and the message you see.

You find the entry for an id you see in the report, or in the message that stops your portal at start-up. Whoever deploys your portal changes the settings the fixes name, and each links its entry in the portal developers' settings reference. Checks from Django and the other packages your portal installs are not listed here.

## Tags

With `manage.py check --tag`, only the checks that carry the tag run.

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
| `deploy` | A check that runs only with `--deploy` |
| `production_critical` | A check that reads only the configuration. It stops a production portal at start-up in every process |
| `web_start` | A check that reads the database or runs `gpg`. It runs once, when the container image starts the `web` service, with `manage.py fairdm_start_checks`, which ignores the silenced list. A portal that does not use the image runs that command before it starts serving |

## When each one runs

A check that runs always runs on a plain `manage.py check`, and before `migrate` and `runserver`.

| Id | Severity | Runs | Stops a production start |
|---|---|---|---|
| `fairdm.E001` | Error | With `--deploy` | Yes |
| `fairdm.E003` | Error | With `--deploy` | Yes |
| `fairdm.E004` | Error | With `--deploy` | Yes |
| `fairdm.E005` | Error | With `--deploy` | Yes |
| `fairdm.E006` | Error | Always | No |
| `fairdm.E007` | Error | With `--deploy` | Yes |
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
| `fairdm.I400` | Information | Always | No |
| `fairdm.I401` | Information | Always | No |

## Security

These checks guard the secrets, hosts, cookies and backups that keep a live portal safe.

### `fairdm.E001`

- **Reports**: The secret key is empty, starts with `django-insecure-`, the prefix of a published development key, or is shorter than 50 characters.
- **Fix**: Whoever deploys your portal sets [`DJANGO_SECRET_KEY`](../../portal-developers/reference/settings.md#django_secret_key) to a private, random value of 50 characters or more.
- **Example**: `SECRET_KEY carries an insecure, published value.` The other two messages are `SECRET_KEY is not set or is empty.` and `SECRET_KEY is only 32 characters long.`

### `fairdm.E003`

- **Reports**: The list of host names your portal answers to is empty, because neither the site domain nor the extra hosts are set.
- **Fix**: Whoever deploys your portal sets [`DJANGO_SITE_DOMAIN`](../../portal-developers/reference/settings.md#django_site_domain) or [`DJANGO_ALLOWED_HOSTS`](../../portal-developers/reference/settings.md#django_allowed_hosts).
- **Example**: `ALLOWED_HOSTS is empty.`

### `fairdm.E004`

- **Reports**: The list of host names contains `*`.
- **Fix**: Whoever deploys your portal names each host and removes `*` from [`DJANGO_ALLOWED_HOSTS`](../../portal-developers/reference/settings.md#django_allowed_hosts) and from the portal's settings module.
- **Example**: `ALLOWED_HOSTS contains wildcard '*' - this is insecure for production.`

### `fairdm.E005`

- **Reports**: Debug mode is on.
- **Fix**: Whoever deploys your portal removes [`DJANGO_DEBUG`](../../portal-developers/reference/settings.md#django_debug) or sets it to `False`, and removes any `DEBUG = True` from the portal's settings module.
- **Example**: `DEBUG is True - this must be False in production.`

### `fairdm.E006`

- **Reports**: The name of the CSRF, session or language cookie starts with `__Secure-` or `__Host-` while its matching `*_COOKIE_SECURE` setting is `False`. A browser throws such a cookie away, so every form post, signing in included, fails with "CSRF verification failed. Request aborted." You get one error for each cookie.
- **Fix**: Whoever deploys your portal sets the matching `*_COOKIE_SECURE` to `True`, as [`CSRF_COOKIE_SECURE`](../../portal-developers/reference/settings.md#csrf_cookie_secure) does for the CSRF cookie, or drops the prefix from the cookie's name where the portal is served over plain HTTP.
- **Example**: `CSRF_COOKIE_NAME is '__Host-csrftoken' while CSRF_COOKIE_SECURE is False.`

### `fairdm.E601`

- **Reports**: The number of proxies in front of your portal is not set. The API and the search boxes would then take a caller's address from the `X-Forwarded-For` header, which the caller writes, so a caller could avoid every limit.
- **Fix**: Whoever deploys your portal sets [`NUM_PROXIES`](../../portal-developers/reference/settings.md#num_proxies) to the number of proxies between a visitor and the portal, or to `0`, as [Count API callers behind a proxy](../../portal-developers/how-to/count-api-callers-behind-a-proxy.md) describes.
- **Example**: `REST_FRAMEWORK['NUM_PROXIES'] is None - the request limits would count callers by a header the caller controls.`

### `fairdm.E700`

- **Reports**: No backup key is set. A production portal writes only encrypted backups.
- **Fix**: Whoever deploys your portal sets [`BACKUP_PUBLIC_KEY`](../../portal-developers/reference/settings.md#backup_public_key) to an armoured OpenPGP public key, as [Back up a portal](../../portal-developers/how-to/back-up-a-portal.md#encrypt-the-backups) describes.
- **Example**: `BACKUP_PUBLIC_KEY is not set - production backups must be encrypted.`

### `fairdm.E701`

- **Reports**: The backup key is not an armoured public key that can encrypt, it holds a private key, or `gpg` is missing from the image your portal runs from.
- **Fix**: Whoever deploys your portal sets [`BACKUP_PUBLIC_KEY`](../../portal-developers/reference/settings.md#backup_public_key) to the text `gpg --armor --export` prints for the public key, removes any private key, and installs `gnupg` in a custom image.
- **Example**: `BACKUP_PUBLIC_KEY is not an armoured public key that can encrypt.`

### `fairdm.W700`

- **Reports**: A production portal writes its backups to the server's own disk, where they are lost with the server. FairDM's production settings put backups in the S3 bucket, so the portal's own settings changed that. The warning stands down when `DJANGO_ENV` is `development`.
- **Fix**: Whoever deploys your portal removes the portal's own `STORAGES["dbbackup"]` or points it at storage off the server, as [`STORAGES`](../../portal-developers/reference/settings.md#storages) describes. To keep local backups on purpose, silence the check.
- **Example**: `Backups are written to the local disk, so they are lost with the server.`

### `fairdm.E800`

- **Reports**: Email verification at sign-up is not mandatory. Someone who signs up with the address of an unclaimed profile takes that profile over, and only a confirmed address proves it is theirs. The development settings turn verification off.
- **Fix**: Whoever deploys your portal removes the [`ACCOUNT_EMAIL_VERIFICATION`](../../portal-developers/reference/settings.md#account_email_verification) assignment from the portal's settings module.
- **Example**: `ACCOUNT_EMAIL_VERIFICATION is 'none' - production requires 'mandatory'.`

### `fairdm.E802`

- **Reports**: A control-room panel is open to every staff account. The package behind the panel does that unless its settings dictionary requires a superuser or names the groups that may open it, and a dictionary a portal assigns after `fairdm.setup()` replaces FairDM's. The dictionaries are `DJ_CONTROL_ROOM_SETTINGS`, `DJ_CONTROL_ROOM_BASE_SETTINGS`, `DJ_REDIS_PANEL_SETTINGS`, `DJ_CACHE_PANEL_SETTINGS`, `DJ_CELERY_PANEL_SETTINGS`, `DJ_URLS_PANEL_SETTINGS` and `DJ_SIGNALS_PANEL_SETTINGS`.
- **Fix**: Whoever deploys your portal adds `"REQUIRE_SUPERUSER": True` to the dictionary the message names, or names the groups that may open the panel in `ALLOWED_GROUPS`, as [How to change who can open the control room](../../framework/how-to/change-who-can-open-the-control-room.md) describes.
- **Example**: `DJ_CACHE_PANEL_SETTINGS neither requires a superuser nor names the groups that may open the dj_cache_panel panel, so every staff account can open it.`

## Database, cache and files

These checks confirm your portal has the database, cache and storage a live portal needs.

### `fairdm.E100`

- **Reports**: The database setting is missing or empty, which happens only when the portal's settings remove it.
- **Fix**: Whoever deploys your portal leaves the database setting to FairDM and sets [`DATABASE_URL`](../../portal-developers/reference/settings.md#database_url).
- **Example**: `DATABASES['default'] is not configured.`

### `fairdm.E101`

- **Reports**: The database is not PostgreSQL with PostGIS.
- **Fix**: Whoever deploys your portal leaves the database setting to FairDM and sets [`DATABASE_URL`](../../portal-developers/reference/settings.md#database_url), which FairDM opens with PostGIS whatever its scheme. A portal that sets [`DATABASES`](../../portal-developers/reference/settings.md#databases) itself uses the PostGIS engine.
- **Example**: `FairDM needs PostgreSQL with the PostGIS extension.`

### `fairdm.E102`

- **Reports**: The database has no name, which is what a malformed connection string leaves.
- **Fix**: Whoever deploys your portal gives [`DATABASE_URL`](../../portal-developers/reference/settings.md#database_url) a complete connection string.
- **Example**: `DATABASES['default'] is configured but has no NAME — DATABASE_URL is likely malformed.`

### `fairdm.E200`

- **Reports**: The default cache is not shared by every process of your portal, or it is the placeholder FairDM uses while Redis is not set. Redis and the two memcached backends pass.
- **Fix**: Whoever deploys your portal sets [`REDIS_URL`](../../portal-developers/reference/settings.md#redis_url).
- **Example**: `Cache backend 'django_redis.cache.RedisCache' is not a shared cache suitable for production.`

### `fairdm.E702`

- **Reports**: The storage for uploaded files or for backups is on S3 and names no bucket.
- **Fix**: Whoever deploys your portal sets [`S3_BUCKET_NAME`](../../portal-developers/reference/settings.md#s3_bucket_name) with its keys, or assigns [`STORAGES`](../../portal-developers/reference/settings.md#storages) in the portal's settings module to keep files elsewhere.
- **Example**: `No S3 bucket is named for STORAGES['default'] or STORAGES['dbbackup'].`

## Email and background tasks

These checks confirm your portal can send email and run work in the background.

### `fairdm.E007`

- **Reports**: The portal is called "FairDM Demo", the name FairDM gives when `DJANGO_SITE_NAME` is not set. Every email is sent in that name, and pages use it wherever no name is saved on the portal identity.
- **Fix**: Whoever deploys your portal sets [`DJANGO_SITE_NAME`](../../portal-developers/reference/settings.md#django_site_name) to the portal's name.
- **Example**: `SITE_NAME is 'FairDM Demo', the placeholder FairDM gives an unset DJANGO_SITE_NAME.`

### `fairdm.E801`

- **Reports**: The email backend delivers nothing, such as the console backend, or it is the SMTP backend with no mail server. Sign-up, confirmation, password resets and invitations all send email. A backend that sends through a service's API passes.
- **Fix**: Whoever deploys your portal sets [`EMAIL_HOST`](../../portal-developers/reference/settings.md#email_host) and the account it needs, and removes a development [`EMAIL_BACKEND`](../../portal-developers/reference/settings.md#email_backend).
- **Example**: `EMAIL_HOST is not set, so the portal cannot send email.`

### `fairdm.E300`

- **Reports**: Background tasks have no queue.
- **Fix**: Whoever deploys your portal sets [`REDIS_URL`](../../portal-developers/reference/settings.md#redis_url), from which FairDM fills the queue, or sets [`CELERY_BROKER_URL`](../../portal-developers/reference/settings.md#celery_broker_url).
- **Example**: `CELERY_BROKER_URL is not configured.`

### `fairdm.E301`

- **Reports**: Background tasks run inside the web request, instead of in the background. FairDM does this itself on a development portal with no Redis.
- **Fix**: Whoever deploys your portal removes the `CELERY_TASK_ALWAYS_EAGER` assignment from the portal's settings module, or sets [`REDIS_URL`](../../portal-developers/reference/settings.md#redis_url) on a development portal.
- **Example**: `CELERY_TASK_ALWAYS_EAGER is True - tasks will run synchronously.`

## Roles and accounts

These checks look in the database for the roles your portal needs and the accounts it must not have.

### `fairdm.E500`

- **Reports**: One or more of the four portal roles is missing from the database. The check stands down while `migrate` runs, and while `upgrade_literature`, `upgrade_vocabularies` or `sync_vocabularies` runs before it. It reports nothing while the database cannot be read.
- **Fix**: You run `migrate`, which installs the roles.
- **Example**: `FairDM role(s) missing from the database: Data Curator.`

### `fairdm.E501`

- **Reports**: Someone holds the email address of one of FairDM's development accounts, whose shared password is published. The check stands down when `DJANGO_ENV` is `development`. The addresses are listed under [Development accounts](../../portal-developers/reference/development-accounts.md).
- **Fix**: You delete the accounts the message names, or whoever deploys your portal sets [`DJANGO_ENV`](../../portal-developers/reference/settings.md#django_env) to `development` on a development portal.
- **Example**: `Development account(s) present on a portal outside development: data.curator@example.com.`

## Languages, types and addons

These checks look at what your portal and its addons are built from.

### `fairdm.E400`

- **Reports**: [`PARLER_LANGUAGES`](../../portal-developers/reference/settings.md#parler_languages) or [`PARLER_DEFAULT_LANGUAGE_CODE`](../../portal-developers/reference/settings.md#parler_default_language_code) names a language that [`LANGUAGES`](../../portal-developers/reference/settings.md#languages) does not include. A regional code such as `fr-ca` passes when `LANGUAGES` has `fr`. The same rule runs while the settings load, so your portal stops in every environment before any command runs, with "FairDM configuration is invalid". You can't silence it.
- **Fix**: Whoever maintains your portal's settings adds the codes to `LANGUAGES`, or removes them from `PARLER_LANGUAGES` and `PARLER_DEFAULT_LANGUAGE_CODE`.
- **Example**: `PARLER_LANGUAGES names language code(s) LANGUAGES does not include: es.`

### `fairdm.E600`

- **Reports**: The API cannot create records of a registered sample or measurement type, because its serializer leaves out a field the model requires. The message names the type and the field.
- **Fix**: Whoever builds your portal adds the field to the type's registration, as [Model configuration](../../portal-developers/reference/model-configuration.md) describes.
- **Example**: `The API serializer for cores.SedimentSample does not accept the required field 'core', so no record of this type can be created through the API.`

### `fairdm.W900`

- **Reports**: An addon your portal loads, a schema package included, imports a FairDM name outside what an addon may rely on, so a later FairDM release may break it. The check reads the addon's files and runs none of them, and reports each import with its file and line.
- **Fix**: You ask the addon's maintainers to import a name the addon contract lists, or to ask for the name to be added to it.
- **Example**: `Addon 'cores' imports 'merge_persons' from 'fairdm.contributors.services.merge', which is outside what an addon may rely on (merging.py, line 3).`

### `fairdm.I400` and `fairdm.I401`

- **Reports**: `fairdm.I400` lists where each registered plugin attached, and it prints on every check, `check --deploy` included, even when nothing is wrong. `fairdm.I401` lists the plugins registered against a model with no attachment point, which are never served.
- **Fix**: Nothing is wrong when you see `fairdm.I400`. For `fairdm.I401`, whoever builds your portal registers the plugin against a model that has pages.
- **Example**: `Plugins attached to each model:`
