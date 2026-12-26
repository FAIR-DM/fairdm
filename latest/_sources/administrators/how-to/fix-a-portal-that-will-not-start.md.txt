# Fix a portal that will not start

When your portal refuses to start in production, it names every failing check in one message. Find what you see below, read the cause in one sentence, and apply the fix.

You'll find the checks and the guard that runs them explained in [Configuration checks](../guides/configuration-checks.md), and every id listed on the [Configuration checks](../reference/configuration-checks.md) reference page. Most fixes set an environment variable. Set it in your portal's environment, or in the `stack.env` or `stack.production.env` file beside its settings, and restart the portal:

```bash
docker compose up -d
```

[Configuration](../../portal-developers/reference/configuration.md#environment-files) gives the order in which the files are read, for whoever deploys the portal.

## "Production configuration is invalid"

The portal stopped with "FairDM production configuration is invalid" because one or more production-critical checks failed. Every management command stops with the same message while the faults remain.

Read the ids the message lists, find each below or on the reference page, fix them all and restart. Then run the checks again, because the guard covers only part of them:

```bash
docker compose exec django python manage.py check --deploy
```

## The web service stops at start

Three checks do not stop every process this way: `fairdm.E500`, `fairdm.E501` and `fairdm.E701`. They read the database or run `gpg`, so they run once, when the `web` service starts, and in `check --deploy`. You see them in the `django` container's start log, not in a worker or a management command, and silencing them does not stop them. Find the id below and fix it. To see what the start would decide, run:

```bash
docker compose exec django python manage.py fairdm_start_checks
```

## A development machine refuses

A machine you treat as a development machine stops with the same message, because only a `DJANGO_ENV` of exactly `development` stands the guard down. `Development`, an empty value and an unset variable are all treated as production.

Set `DJANGO_ENV=development`. Never set it on a portal that real people use, because it relaxes every production setting.

## The secret key, fairdm.E001

The secret key is empty, starts with `django-insecure-`, the prefix of a published key, or is shorter than 50 characters.

Generate a new key and set it as `DJANGO_SECRET_KEY`:

```bash
docker compose run --rm django python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Changing the key signs everyone out, and password reset links already sent stop working.

## The database, fairdm.E100 to E102

The database setting is missing, uses an engine other than PostgreSQL with PostGIS, or has no database name, which is what a malformed `DATABASE_URL` leaves behind.

Set `DATABASE_URL` to a complete connection string. FairDM opens it with the PostGIS backend whatever its scheme says:

```text
DATABASE_URL=postgres://portal:secret@db:5432/cores
```

The database needs the PostGIS extension. FairDM's container images carry the GDAL, GEOS and PROJ libraries the portal needs beside it.

## Allowed hosts, fairdm.E003 or E004

The list of host names the portal answers to is empty, or contains `*`, which would let it answer to any name.

Set `DJANGO_SITE_DOMAIN` to the portal's address, or set `DJANGO_ALLOWED_HOSTS` to a comma-separated list of names, without `*`:

```text
DJANGO_ALLOWED_HOSTS=cores.example.org,www.cores.example.org
```

## Debug mode, fairdm.E005

Debug mode is on, which shows the portal's code and settings to anyone who causes an error.

Remove `DJANGO_DEBUG` from the environment, or set it to `False`, and remove any `DEBUG = True` from the settings module.

## Email verification, fairdm.E800

The settings make confirming an email address optional or switch it off. A production portal needs it, because a sign-up with the address of an unclaimed profile takes that profile over.

Remove the `ACCOUNT_EMAIL_VERIFICATION` assignment from the settings module. To let people in while the mail server is not ready, fix the mail server instead.

## Sending email, fairdm.E801

The portal cannot send email, because no mail server is set or the email backend is one that delivers nothing, such as the console. Sign-up, address confirmation, password resets and invitations all need it.

Set the mail server and its account, and remove any `EMAIL_BACKEND` that points at a development backend:

```text
EMAIL_HOST=smtp.example.org
EMAIL_PORT=587
EMAIL_HOST_USER=cores@example.org
EMAIL_HOST_PASSWORD=...
EMAIL_USE_TLS=True
```

## A control-room panel is open to all staff, fairdm.E802

A settings dictionary for a control-room panel, such as `DJ_CACHE_PANEL_SETTINGS`, is set in your portal's settings without `REQUIRE_SUPERUSER`, so every staff account could open the panel.

Add `"REQUIRE_SUPERUSER": True` to the dictionary the message names. To let one group open a panel instead, name the group in `ALLOWED_GROUPS`, as [How to change who can open the control room](../../framework/how-to/change-who-can-open-the-control-room.md) describes.

## The cache, fairdm.E200

The cache is not one every process of the portal shares, usually because `REDIS_URL` is not set.

Set `REDIS_URL` to the portal's Redis:

```text
REDIS_URL=redis://redis:6379/0
```

## A portal role is missing

The message names `fairdm.E500` and a role, such as "FairDM role(s) missing from the database: Data Curator.", because one of the four roles is no longer in the database and everyone who held it has lost its rights.

Bring the database up to date, which installs the missing role. The command is allowed to run while a role is missing:

```bash
docker compose exec django python manage.py migrate
```

People who held the role have to be given it again, because the role that went missing took its members with it.

## Development accounts, fairdm.E501

A person holds the email address of one of FairDM's development accounts, such as `data.curator@example.com`, whose password is published in the documentation.

A superuser deletes the accounts the message names, under **Community**, then **Users**. If the portal really is a development portal, set `DJANGO_ENV=development` instead.

## The proxy count, fairdm.E601

The portal has not been told how many proxies stand in front of it, so its limits on the API and the search boxes would count callers by a header the callers write themselves.

Set `NUM_PROXIES` to the number of proxies between a visitor and the portal, counting a reverse proxy, a load balancer and a content delivery network as one each, or `0` when there is none:

```text
NUM_PROXIES=1
```

[Count API callers behind a proxy](../../portal-developers/how-to/count-api-callers-behind-a-proxy.md) explains how to count them.

## Backup key, fairdm.E700 or E701

A production portal encrypts its backups, and no public key is set to encrypt them to, the key set cannot be used, or the image the portal runs from has no `gpg`. A private key is refused, so the portal never holds what decrypts its own backups.

Set `BACKUP_PUBLIC_KEY` to an armoured OpenPGP public key, the text that `gpg --armor --export` prints. [Back up a portal](../../portal-developers/how-to/back-up-a-portal.md#encrypt-the-backups) describes making one.

## The storage bucket, fairdm.E702

A production portal keeps its uploaded files and its backups in an S3 bucket, and none is named.

Set the bucket and its keys, and the provider's address when it is not AWS:

```text
S3_BUCKET_NAME=cores-files
S3_ACCESS_KEY_ID=...
S3_SECRET_ACCESS_KEY=...
S3_ENDPOINT_URL=https://s3.example.org
```

A portal that kept its files on the server's disk copies them into the bucket first, as [Move a portal's files and backups to S3](../../portal-developers/how-to/move-a-portals-files-and-backups-to-s3.md) describes.

## "Configuration is invalid", fairdm.E400

The portal stopped with "FairDM configuration is invalid" in every environment, development included, because the languages its translated content may use include one the portal does not offer.

Whoever maintains the settings adds the missing language codes to `LANGUAGES`, or removes them from `PARLER_LANGUAGES` and `PARLER_DEFAULT_LANGUAGE_CODE`.

## An addon cannot be loaded

The portal stopped with a message that names an addon and says its setup module could not be found, or failed while it ran. A package listed among the portal's addons is not installed, names a setup module that does not exist, or raised an error while its settings applied.

Install the addon in the portal's image, or remove it from the portal's addons, or fix the error the message quotes. In `development` the portal skips such an addon with a warning instead of stopping.
