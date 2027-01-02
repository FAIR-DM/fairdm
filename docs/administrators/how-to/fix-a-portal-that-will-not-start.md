# Fix a portal that will not start

When your portal refuses to start in production, it names every failing check in one message. Find what you see below, read the cause in one sentence, and apply the fix.

Most fixes set an environment variable, which whoever deploys your portal does. They set it in the portal's environment, or in the `stack.env` or `stack.production.env` file beside its settings, and restart the portal:

```bash
docker compose up -d
```

The files are read in [a set order](../../portal-developers/reference/configuration.md#environment-files), and an id not listed below is in the [list of checks](../reference/configuration-checks.md).

## "FairDM production configuration is invalid"

One or more production-critical checks failed, and every management command stops with the same message while the faults remain.

Read the ids the message lists, find each below, fix them all and restart. Then run the checks again, because the guard covers only part of them:

```bash
docker compose exec django python manage.py check --deploy
```

## The web service won't start

`fairdm.E500`, `fairdm.E501` or `fairdm.E701` doesn't stop every process. These checks read the database or run `gpg`, so they run once, when the `web` service starts, and in `check --deploy`. You see them in the `django` container's start log, not in a worker or a management command, and silencing them does not stop them. To see what the start would decide, run:

```bash
docker compose exec django python manage.py fairdm_start_checks
```

## A development machine refuses

A machine you treat as a development machine stops with the same message, because only a `DJANGO_ENV` of exactly `development` stands the guard down. `Development`, an empty value and an unset variable all count as production.

Whoever deploys the machine sets [`DJANGO_ENV`](../../portal-developers/reference/settings.md#django_env) to `development`. Never on a portal that real people use, because it relaxes every production setting.

## The secret key, fairdm.E001

The secret key is empty, starts with `django-insecure-`, the prefix of a published key, or is shorter than 50 characters.

Whoever deploys your portal generates a new key and sets it as [`DJANGO_SECRET_KEY`](../../portal-developers/reference/settings.md#django_secret_key):

```bash
docker compose run --rm django python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Changing the key signs everyone out, and password reset links already sent stop working.

## The database, fairdm.E100 to E102

The database setting is missing, uses an engine other than PostgreSQL with PostGIS, or has no database name, which is what a malformed connection string leaves behind.

Whoever deploys your portal gives [`DATABASE_URL`](../../portal-developers/reference/settings.md#database_url) a complete connection string. The database needs the PostGIS extension.

## Allowed hosts, fairdm.E003 or E004

The list of host names your portal answers to is empty, or contains `*`, which would let it answer to any name.

Whoever deploys your portal sets [`DJANGO_SITE_DOMAIN`](../../portal-developers/reference/settings.md#django_site_domain) to your portal's address, or [`DJANGO_ALLOWED_HOSTS`](../../portal-developers/reference/settings.md#django_allowed_hosts) to the names without `*`.

## Debug mode, fairdm.E005

Debug mode is on, which shows your portal's code and settings to anyone who causes an error.

Whoever deploys your portal removes [`DJANGO_DEBUG`](../../portal-developers/reference/settings.md#django_debug) or sets it to `False`, and removes any `DEBUG = True` from the settings module.

## The portal's name, fairdm.E007

The portal is still called "FairDM Demo", the name FairDM gives when none is set. Every email would be sent in that name.

Whoever deploys your portal sets [`DJANGO_SITE_NAME`](../../portal-developers/reference/settings.md#django_site_name) to the portal's name.

## Email verification, fairdm.E800

Confirming an email address at sign-up is optional or switched off. A production portal needs it, because a sign-up with the address of an unclaimed profile takes that profile over.

Whoever deploys your portal removes the [`ACCOUNT_EMAIL_VERIFICATION`](../../portal-developers/reference/settings.md#account_email_verification) assignment from the settings module. To let people in while the mail server is not ready, fix the mail server instead.

## Sending email, fairdm.E801

Your portal can't send email, because no mail server is set or the email backend delivers nothing, such as the console. Sign-up, address confirmation, password resets and invitations all need it.

Whoever deploys your portal sets [`EMAIL_HOST`](../../portal-developers/reference/settings.md#email_host) with the account the mail server needs, and removes any [`EMAIL_BACKEND`](../../portal-developers/reference/settings.md#email_backend) that points at a development backend.

## Panel open to staff, fairdm.E802

A settings dictionary for a control-room panel, such as `DJ_CACHE_PANEL_SETTINGS`, is set in your portal's settings without `REQUIRE_SUPERUSER`, so every staff account could open the panel.

Whoever deploys your portal adds `"REQUIRE_SUPERUSER": True` to the dictionary the message names. To let one group open a panel instead, they name the group in `ALLOWED_GROUPS`, as [How to change who can open the control room](../../framework/how-to/change-who-can-open-the-control-room.md) describes.

## The cache, fairdm.E200

The cache is not one every process of your portal shares, usually because Redis is not set.

Whoever deploys your portal sets [`REDIS_URL`](../../portal-developers/reference/settings.md#redis_url) to the portal's Redis.

## A portal role is missing

The message names `fairdm.E500` and a role, such as "FairDM role(s) missing from the database: Data Curator.". One of the four roles is no longer in the database, and everyone who held it has lost its rights.

You bring the database up to date, which installs the missing role. The command is allowed to run while a role is missing:

```bash
docker compose exec django python manage.py migrate
```

You give the role again to the people who held it, because the role that went missing took its members with it.

## Development accounts, fairdm.E501

Someone holds the email address of one of FairDM's development accounts, such as `data.curator@example.com`, whose password is published in the documentation.

As a superuser, you delete the accounts the message names. Open **Community**, then **Users**. If your portal really is a development portal, whoever deploys it sets [`DJANGO_ENV`](../../portal-developers/reference/settings.md#django_env) to `development` instead.

## The proxy count, fairdm.E601

Your portal has not been told how many proxies stand in front of it, so its limits on the API and the search boxes would count callers by a header the callers write themselves.

Whoever deploys your portal sets [`NUM_PROXIES`](../../portal-developers/reference/settings.md#num_proxies) to the number of proxies between a visitor and the portal, as [Count API callers behind a proxy](../../portal-developers/how-to/count-api-callers-behind-a-proxy.md) explains.

## Backup key, fairdm.E700 or E701

A production portal encrypts its backups, and no public key is set to encrypt them to, the key set cannot be used, or the image your portal runs from has no `gpg`. A private key is refused, so your portal never holds what decrypts its own backups.

Whoever deploys your portal sets [`BACKUP_PUBLIC_KEY`](../../portal-developers/reference/settings.md#backup_public_key) to an armoured OpenPGP public key, the text that `gpg --armor --export` prints. [Back up a portal](../../portal-developers/how-to/back-up-a-portal.md#encrypt-the-backups) describes making one.

## The storage bucket, fairdm.E702

A production portal keeps its uploaded files and its backups in an S3 bucket, and none is named.

Whoever deploys your portal sets [`S3_BUCKET_NAME`](../../portal-developers/reference/settings.md#s3_bucket_name) and its keys, and the provider's address when it is not AWS. A portal that kept its files on the server's disk copies them into the bucket first, as [Move a portal's files and backups to S3](../../portal-developers/how-to/move-a-portals-files-and-backups-to-s3.md) describes.

## "FairDM configuration is invalid"

Your portal stopped in every environment, development included, because the languages its translated content may use include one it does not offer. The check is `fairdm.E400`.

Whoever maintains the settings adds the missing language codes to [`LANGUAGES`](../../portal-developers/reference/settings.md#languages), or removes them from [`PARLER_LANGUAGES`](../../portal-developers/reference/settings.md#parler_languages) and [`PARLER_DEFAULT_LANGUAGE_CODE`](../../portal-developers/reference/settings.md#parler_default_language_code).

## An addon cannot be loaded

Your portal stopped with a message that names an addon and says its setup module could not be found, or failed while it ran. A package listed among the portal's addons is not installed, names a setup module that does not exist, or raised an error while its settings applied.

Whoever deploys your portal installs the addon in the portal's image, removes it from the portal's addons, or fixes the error the message quotes. In `development` the portal skips such an addon with a warning instead of stopping.
