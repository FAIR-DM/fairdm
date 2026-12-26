# Back up a portal

A portal backs up its database and its uploaded files every week with no configuration, and a backup only helps if you can choose when it runs and who can read it.

This guide changes the schedule, runs a backup at once and encrypts the backups to a key you hold. It builds on the [deployment guide](../guides/deployment.md#the-worker-and-the-scheduler), whose worker and single `beat` service run the backups as Celery tasks beside the portal. The commands run on the server, in the folder of the sediment portal's production stack and its `.env`.

## What runs by default

Migrating the portal creates two periodic tasks, listed in the administration pages under **Periodic tasks**:

| Task | Writes |
| --- | --- |
| `fairdm.backups.tasks.backup_database` | A dump of the database, in PostgreSQL's custom format |
| `fairdm.backups.tasks.backup_media` | A compressed archive of the uploaded files |

Each runs on Sunday at 03:00 in the portal's [`TIME_ZONE`](../reference/settings.md#time_zone). In production the backups go to the bucket in [`S3_BUCKET_NAME`](../reference/settings.md#s3_bucket_name), under `backups/`, or to [`BACKUP_S3_BUCKET_NAME`](../reference/settings.md#backup_s3_bucket_name) when that is set. In development they go to the folder in [`BACKUP_DIR`](../reference/settings.md#backup_dir). After each backup, the oldest beyond [`BACKUP_KEEP`](../reference/settings.md#backup_keep), four of each kind unless you set it, are removed.

When the uploaded files and the backups share a bucket, the archive leaves out `backups/`, so a backup never holds the ones before it. FairDM creates a task only when it is missing, so a schedule you change stays as you left it after the next migration.

## Change the schedule

1. Open the task under **Periodic tasks**, choose another crontab schedule or add one, and save. Beat picks the change up without a restart.
2. To switch a backup off, untick **Enabled** and save. A deleted task comes back with the default schedule at the next migration, so untick it rather than deleting it.
3. To keep more backups, set `BACKUP_KEEP` in the environment file to the number of each kind to keep.

## Run a backup now

To run one from the administration pages, tick the task under **Periodic tasks** and apply **Run selected tasks**. A worker runs it. To write one from the command line, in the running `django` container:

```bash
docker compose exec django python manage.py backup
```

`--database-only` or `--media-only` writes one of the two, and the [`backup` command](../reference/management-commands.md#backup) then removes the oldest backups the way the scheduled tasks do. Code of your own writes the same backup with {py:func}`~fairdm.backups.run.run_backup`, which takes `"database"` or `"media"` and lets any failure propagate:

```python
from fairdm.backups.run import run_backup

run_backup("database")
```

## Encrypt the backups

A production portal encrypts every backup to a public key, and the web service refuses to start without one, with [`fairdm.E700`](../../administrators/reference/configuration-checks.md#fairdme700-no-backup-public-key-is-set) or [`fairdm.E701`](../../administrators/reference/configuration-checks.md#fairdme701-the-backup-public-key-cannot-be-used). The portal holds only the public key, so a stolen backup can't be read, and the server can't decrypt its own backups.

1. Create a key pair on your own computer, never on the portal's server, and give it a passphrase when gpg asks:

   ```bash
   gpg --quick-generate-key "Sediment portal backups <backups@cores.example.org>" rsa4096 encr never
   ```

2. Add the public key to the environment file. An environment file holds one variable on each line, so the key is written on one line, with `\n` for each line break:

   ```bash
   echo "BACKUP_PUBLIC_KEY=$(gpg --armor --export backups@cores.example.org | awk '{printf "%s\\n", $0}')" >> .env
   ```

   A key on several lines works only as a real environment variable, or under `environment:` in a Compose file.

3. Export the private key with `gpg --armor --export-secret-keys backups@cores.example.org`, and keep it in a password manager or on an offline medium, apart from the backups. The portal refuses a private key in `BACKUP_PUBLIC_KEY`.

4. Restart the containers and run `docker compose exec django python manage.py check --deploy`. It reports neither `fairdm.E700` nor `fairdm.E701`, and the next backup's file name ends in `.gpg`.

:::{admonition} Lose the private key and you lose every backup
:class: warning

Nothing can decrypt a backup without the private key, the portal included. Keep at least two copies, in different places, and check one of them with a [trial restore](restore-a-portal-from-a-backup.md#a-trial-restore).
:::

FairDM's images carry `gpg`. An image built some other way needs the `gnupg` package. A development portal with no key writes unencrypted backups.

## Backups on your own disk

A portal can send backups somewhere other than the bucket by assigning `STORAGES["dbbackup"]` after `fairdm.setup()`:

```python
STORAGES["dbbackup"] = {
    "BACKEND": "django.core.files.storage.FileSystemStorage",
    "OPTIONS": {"location": "/mnt/backups"},
}
```

A production portal that keeps them on its own disk reports [`fairdm.W700`](../../administrators/reference/configuration-checks.md#fairdmw700-backups-are-kept-on-the-local-disk), because backups kept there are lost with the server. django-dbbackup 5 refuses the two storage settings of its 4.x series, so `STORAGES["dbbackup"]` is the only way to choose.

## The result

The portal writes a database backup and a file backup on the schedule you chose, keeps the number you set of each kind, and encrypts each to your public key, so the file names end in `.gpg`. `docker compose exec django python manage.py listbackups` shows the newest ones, and `check --deploy` reports neither `fairdm.E700` nor `fairdm.E701`. A copy of the private key sits somewhere the server can't reach.
