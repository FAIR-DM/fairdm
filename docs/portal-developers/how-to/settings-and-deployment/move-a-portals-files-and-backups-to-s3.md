# Move a portal's files and backups to S3

A production portal keeps its uploaded files and its backups in an S3 bucket, and refuses to start without one ([`fairdm.E702`](../../../administrators/reference/configuration-checks.md#fairdm-e702-a-file-storage-on-s3-names-no-bucket)). You follow this guide once, when a portal that kept its files on a volume moves to the FairDM release that made S3 the production storage.

## Before you start

- A bucket at an S3-compatible provider, private, and an access key that can list, read and write it. A provider other than AWS gives you the address of its S3 service as well.
- The names of the portal's volumes: the media volume mounted at `/app/media` and the backup volume mounted at `/var/lib/fairdm/backups`. This guide calls them `my-portal-media` and `my-portal-backups`.
- An upload stored in the database is the file's name relative to the media storage, such as `projects/images/survey.jpg`, so the database does not change. Only the files move.

## Steps

1. Stop the portal's web, worker and beat containers, so no file is uploaded and no backup is written while you copy.

2. Copy the media volume into the bucket. The AWS command-line image works with any S3-compatible provider. For a provider other than AWS, add `--endpoint-url` with its address to the command, and `--env AWS_DEFAULT_REGION=<region>` when the provider asks for a region.

   ```bash
   docker run --rm --volume my-portal-media:/media:ro \
     --env AWS_ACCESS_KEY_ID=<access key> --env AWS_SECRET_ACCESS_KEY=<secret key> \
     amazon/aws-cli s3 sync /media s3://my-portal-files/
   ```

   Each file keeps its path, so `projects/images/survey.jpg` on the volume becomes `projects/images/survey.jpg` in the bucket.

3. Copy the backups into the bucket under `backups/`, where the portal writes and looks for them.

   ```bash
   docker run --rm --volume my-portal-backups:/backups:ro \
     --env AWS_ACCESS_KEY_ID=<access key> --env AWS_SECRET_ACCESS_KEY=<secret key> \
     amazon/aws-cli s3 sync /backups s3://my-portal-files/backups/
   ```

   To keep the backups in a bucket of their own, copy them to that bucket's `backups/` instead and set [`BACKUP_S3_BUCKET_NAME`](../../../framework/reference/settings-and-deployment/settings.md#backup_s3_bucket_name) in the next step.

4. Add the bucket to the portal's environment file. Add `S3_ENDPOINT_URL` for a provider other than AWS, and `S3_REGION_NAME` when the provider asks for a region.

   ```text
   S3_BUCKET_NAME=my-portal-files
   S3_ACCESS_KEY_ID=<access key>
   S3_SECRET_ACCESS_KEY=<secret key>
   S3_ENDPOINT_URL=<the provider's S3 address>
   ```

   [Settings](../../../framework/reference/settings-and-deployment/settings.md#s3_bucket_name) describes each variable.

5. Remove the media and backup volumes from the web, worker and beat containers, and remove any rule in your proxy that served `/media/`. Start the containers again.

6. Run the deployment checks.

   ```bash
   docker run --rm --env-file /etc/my-portal/portal.env my-portal python manage.py check --deploy
   ```

## The result

The portal starts, `check --deploy` reports neither `fairdm.E702` nor `fairdm.W700`, and a record's image opens from the bucket. `python manage.py listbackups` lists the backups you copied beside the ones written from now on, and [How to restore a portal from a backup](restore-a-portal-from-a-backup.md) restores any of them. Thumbnails are made again in the bucket the first time each page asks for them.

Keep the two volumes until you have opened a few records and run a backup. Then remove them with `docker volume rm`.
