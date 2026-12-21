# Back up a portal

A portal backs up its database and its media every week without any configuration. You change when a backup runs, switch one off, run one at once, or write one from the command line.

## Before you start

- The portal runs a Celery worker and Celery beat, the process that sends scheduled tasks. The compose file in the FairDM repository runs both. In a container, start beat with the `beat` command of the image, from the same image and environment as the worker; see [How to deploy a portal in a container](deploy-a-portal-in-a-container.md#run-the-worker-and-the-scheduler). Run one beat for each portal. Without beat, the tasks below exist but nothing sends them.
- You can sign in to the admin as a superuser.

## What runs by default

Migrating the portal creates two periodic tasks. You see them in the admin under **Periodic tasks**.

| Task | Does |
| --- | --- |
| Back up the database (`fairdm.backups.tasks.backup_database`) | Writes a dump of the database in PostgreSQL's custom format |
| Back up the media (`fairdm.backups.tasks.backup_media`) | Writes a compressed archive of the media files |

Each runs on Sunday at 03:00 in the portal's [`TIME_ZONE`](../../../framework/reference/settings-and-deployment/settings.md#time_zone). In production the backups go to the media bucket, [`S3_BUCKET_NAME`](../../../framework/reference/settings-and-deployment/settings.md#s3_bucket_name), under `backups/`, or to the bucket in [`BACKUP_S3_BUCKET_NAME`](../../../framework/reference/settings-and-deployment/settings.md#backup_s3_bucket_name) when you set it. In development they go to the directory in [`BACKUP_DIR`](../../../framework/reference/settings-and-deployment/settings.md#backup_dir). After each backup the oldest beyond [`BACKUP_KEEP`](../../../framework/reference/settings-and-deployment/settings.md#backup_keep) are removed, four of each kind by default.

A production portal whose own settings point `STORAGES["dbbackup"]` at its local disk reports [`fairdm.W700`](../../../administrators/reference/configuration-checks.md#fairdm-w700-backups-are-kept-on-the-local-disk), because backups kept there are lost with the server.

When the media and the backups share a bucket, the media archive leaves out everything under `backups/`, so a backup never contains the earlier ones. A worker builds the media archive on its local disk before it uploads it, so it needs free disk of about twice the size of the media.

FairDM creates a task only when it is missing. A schedule you change, or a task you switch off, stays as you left it after the next migration.

## Steps

1. Change when a backup runs. Open the task in the admin under **Periodic tasks**, choose another crontab schedule or add one, and save. Celery beat picks the change up without a restart.

2. Switch a backup off. Untick **Enabled** on the task and save. Delete the task and the next migration creates it again with the default schedule, so untick it instead.

3. Run a backup at once. In the **Periodic tasks** list, tick the task, choose **Run selected tasks** and apply it. A worker runs the backup.

4. Write a backup from the command line, in a running container.

   ```bash
   docker exec my-portal-web python manage.py backup
   ```

   Add `--database-only` or `--media-only` to write one of the two. See [`backup`](../../../framework/reference/settings-and-deployment/management-commands.md#backup).

5. Keep more or fewer backups. Set `BACKUP_KEEP` in the environment to the number of backups of each kind to keep.

## Encrypt the backups

A production portal encrypts every backup to a public key, and refuses to start without one (see [`fairdm.E700`](../../../administrators/reference/configuration-checks.md#fairdm-e700-no-backup-public-key-is-set) and [`fairdm.E701`](../../../administrators/reference/configuration-checks.md#fairdm-e701-the-backup-public-key-cannot-be-used)). The portal holds only the public key, so a stolen backup is unreadable and the server cannot decrypt its own backups. A development portal with no key writes unencrypted backups.

1. Create a key pair on your own computer, not on the portal's server.

   ```bash
   gpg --quick-generate-key "My Portal Backups <backups@example.org>" rsa4096 encr never
   ```

   Give the key a passphrase when gpg asks.

2. Export the public key.

   ```bash
   gpg --armor --export backups@example.org
   ```

3. Set `BACKUP_PUBLIC_KEY` in the portal's environment to the whole output, from `-----BEGIN PGP PUBLIC KEY BLOCK-----` to `-----END PGP PUBLIC KEY BLOCK-----`. An env file holds one variable on each line, so write the key on one line with `\n` in place of each line break. This command appends it to the file:

   ```bash
   echo "BACKUP_PUBLIC_KEY=$(gpg --armor --export backups@example.org | awk '{printf "%s\\n", $0}')" >> /etc/my-portal/portal.env
   ```

   A value on several lines works only as a real environment variable, or in the `environment:` section of a Compose file.

4. Keep the private key off the portal. Export it with `gpg --armor --export-secret-keys backups@example.org`, store it in a password manager or on an offline medium, and keep a copy apart from the backups. Whoever loses the private key cannot read any backup made with the public key. The portal refuses a private key in `BACKUP_PUBLIC_KEY`.

5. Check it. `python manage.py check --deploy` reports no `fairdm.E700` or `fairdm.E701`, and the next backup file ends in `.gpg`.

The images FairDM publishes carry `gpg`. A custom image needs the `gnupg` package.

To bring a portal back from these backups, see [How to restore a portal from a backup](restore-a-portal-from-a-backup.md).

## Run a backup from your own code

`run_backup` writes one backup, the same one the task and the command write.

```python
from fairdm.backups.run import run_backup

run_backup("database")
```

The arguments, the errors and the classes `BackupKey` and `SkippingMediaBackup` that it uses are on the generated [Python API](../../../framework/reference/python-api.md) pages for `fairdm.backups`.

## If your portal sets its own backup storage

django-dbbackup 5 no longer reads the two storage settings of the 4.x series, and refuses to start when either is set. Move the choice to `STORAGES["dbbackup"]` in your settings.

```python
STORAGES["dbbackup"] = {
    "BACKEND": "django.core.files.storage.FileSystemStorage",
    "OPTIONS": {"location": "/mnt/backups"},
}
```
