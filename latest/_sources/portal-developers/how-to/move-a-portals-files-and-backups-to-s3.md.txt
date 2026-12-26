# Move a portal's files and backups to S3

A production portal keeps its uploaded files and its backups in an S3 bucket, and refuses to start without one.

This guide moves a portal that kept them on volumes, as portals did until production storage moved to S3. It builds on the [deployment guide](../guides/deployment.md#files-and-backups), where the portal keeps its files and backups in the bucket. Here the sediment portal's files are on a volume named `sediment-portal-media`, mounted at `/app/media`, and its backups on `sediment-portal-backups`, mounted at `/var/lib/fairdm/backups`. You need a private bucket, `sediment-portal`, and an access key that can list, read and write it.

The database stores each upload as its path within the file storage, such as `projects/images/survey.jpg`, so only the files move and the database doesn't change.

## Copy the files

1. Stop the web, worker and beat containers, so nothing is uploaded and no backup is written during the copy:

   ```bash
   docker compose stop django worker beat
   ```

2. Copy the uploaded files into the bucket, keeping their paths. The AWS command-line image works with any S3-compatible provider, given `--endpoint-url` with the provider's address and, if it asks for one, `--env AWS_DEFAULT_REGION=<region>`:

   ```bash
   docker run --rm --volume sediment-portal-media:/media:ro \
     --env AWS_ACCESS_KEY_ID=<access key> --env AWS_SECRET_ACCESS_KEY=<secret key> \
     amazon/aws-cli s3 sync /media s3://sediment-portal/
   ```

3. Copy the backups under `backups/`, where the portal writes and looks for them:

   ```bash
   docker run --rm --volume sediment-portal-backups:/backups:ro \
     --env AWS_ACCESS_KEY_ID=<access key> --env AWS_SECRET_ACCESS_KEY=<secret key> \
     amazon/aws-cli s3 sync /backups s3://sediment-portal/backups/
   ```

   To keep backups in a bucket of their own, copy them to that bucket's `backups/` and set [`BACKUP_S3_BUCKET_NAME`](../reference/settings.md#backup_s3_bucket_name) as well.

## Switch to the bucket

1. Add the bucket to the stack's `.env`, with `S3_ENDPOINT_URL` for a provider other than AWS and `S3_REGION_NAME` if the provider asks for a region:

   ```text
   S3_BUCKET_NAME=sediment-portal
   S3_ACCESS_KEY_ID=<access key>
   S3_SECRET_ACCESS_KEY=<secret key>
   S3_ENDPOINT_URL=<the provider's S3 address>
   ```

2. Remove the two volumes from the `django`, `worker` and `beat` services, and any rule in the proxy that served `/media/`. Start the containers again with `docker compose up -d`.

3. Run the deployment checks:

   ```bash
   docker compose exec django python manage.py check --deploy
   ```

   They report neither [`fairdm.E702`](../../administrators/reference/configuration-checks.md#fairdme702-a-file-storage-on-s3-names-no-bucket) nor [`fairdm.W700`](../../administrators/reference/configuration-checks.md#fairdmw700-backups-are-kept-on-the-local-disk).

A record's image now opens from the bucket, and thumbnails are made again there the first time a page asks for each. `docker compose exec django python manage.py listbackups` lists the copied backups beside the new ones, and [restoring a portal](restore-a-portal-from-a-backup.md) restores any of them.

:::{admonition} Keep the volumes for a while
:class: note

Remove the old volumes with `docker volume rm` only once you have opened a few records and a new backup has been written to the bucket.
:::

## The result

The portal reads and writes its files in the bucket `sediment-portal`, and `check --deploy` reports neither `fairdm.E702` nor `fairdm.W700`. A record's image opens from the bucket, `listbackups` shows the copied backups beside new ones, and new backups land under `backups/`. The old volumes stay until you remove them.
