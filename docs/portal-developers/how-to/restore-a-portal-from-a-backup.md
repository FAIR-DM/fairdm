# Restore a portal from a backup

A backup is worth keeping only if it restores, so restore one before the day you need it.

This guide restores the backups that [backing up a portal](back-up-a-portal.md) writes. It builds on that guide, so it needs the private key you kept and its passphrase. django-dbbackup's `listbackups`, `dbrestore` and `mediarestore` commands do the work, in a one-off container of the portal's production stack, and a trial restore into a second deployment checks that a backup works. The commands run on the server, in the folder of the sediment portal's [production stack](../guides/deployment.md#putting-it-on-a-server), whose `.env` names the bucket the backups are in.

## List the backups

Listing needs neither the private key nor a running scheduler, so it is also the way to check that backups are being written at all:

```bash
docker compose exec django python manage.py listbackups
```

Each line is a file name and its date. Database backups end in `.psql.bin.gpg` and file backups in `.tar.gz.gpg`, and `--content-type db` or `--content-type media` lists one kind. If the newest is older than the schedule allows, check that the worker and `beat` are running.

## Restore

1. Stop the portal, the worker and the scheduler, so nothing writes to the database during the restore:

   ```bash
   docker compose stop django worker beat
   ```

2. Start a one-off container with the private key mounted, and import the key into the container's own keyring. The key lives only as long as the container, so run the restore in the same one:

   ```bash
   docker compose run --rm \
     --volume "$PWD/backups-private.asc:/tmp/backups-private.asc:ro" \
     django sh
   gpg --import /tmp/backups-private.asc
   ```

3. Restore the database. With no file name, `dbrestore` takes the latest database backup, and `--input-filename` takes one from the list:

   ```bash
   python manage.py dbrestore --decrypt
   ```

   It asks you to confirm, then asks for the passphrase. It decrypts first, so a key that doesn't match stops it before the database changes. The restore runs in one transaction and replaces the database, so records added since the backup are gone.

4. Restore the uploaded files. The archives are compressed, so add `--uncompress`:

   ```bash
   python manage.py mediarestore --decrypt --uncompress --replace
   ```

   `--replace` overwrites a file that already exists with the one from the backup, and a file that isn't in the backup stays.

5. Leave the container with `exit`, start the containers again with `docker compose start django worker beat`, and check that you can sign in and open a record.

`--noinput` skips the confirmation of either command, for a script.

## A trial restore

A trial restore proves that a backup restores, with the key and the commands you would use in an emergency, and leaves the portal alone.

1. Create a second deployment from the same image, with its own empty PostGIS database and its own environment file.
2. Give it a bucket of its own in `S3_BUCKET_NAME`, and copy the backup to try into that bucket under `backups/`.
3. Run steps 2 to 4 of the restore against the trial deployment. The live portal keeps running.
4. Start the trial deployment's `django` service, check that the records and files are there, and remove the deployment when you are done.

:::{admonition} Never share the live portal's bucket
:class: warning

Old backups are removed by counting every file in the backup location, so a trial deployment that shares it deletes the live portal's oldest backups when it writes one. `mediarestore --replace` writes into the file storage, so a shared one would overwrite the live portal's files.
:::

## If a restore fails

- `Decryption failed` means the key in the container's keyring isn't the one the backup was encrypted to, or the passphrase was wrong. Nothing has changed. Compare `gpg --list-secret-keys` with the fingerprint of the portal's `BACKUP_PUBLIC_KEY`.
- `There's no backup file available` means the location holds no backup of that kind. Check the list against the same bucket.

## The result

The portal is back at the state of the backup. You can sign in, open the records the backup held with their files, and `listbackups` still lists every backup. A trial restore leaves the live portal as it was, and its deployment is removed.
