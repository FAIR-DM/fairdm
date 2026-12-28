# ADR 0053 — A production portal keeps its files and backups on S3

**Status:** accepted

## Decision

A production portal stores its uploaded media and its backups in one S3 bucket, the backups under
`backups/`. That is FairDM's only production storage default: there is no local-disk route in
production. The `S3_*` variables configure it, and `S3_ENDPOINT_URL` points it at a provider other
than AWS, including an S3-compatible store run beside the portal. `BACKUP_S3_BUCKET_NAME` can name
a separate bucket for the backups, and the default is the media bucket. A production portal whose
storage names no bucket refuses to start (`fairdm.E702`). Development keeps media and backups on
the local disk. A portal that needs anything else assigns `STORAGES` in its own settings.

## Why

A portal that keeps its files on a volume needs a web server to serve them and keeps its backups
on the machine they protect, and moving either off the server later is a data migration that a
group with no operations staff struggles to carry out. With one default, every portal starts from
the same stack, the proxy serves nothing but the portal, and a replaced container loses no file.
One bucket for media and backups means one set of credentials. The media archive leaves out the
`backups/` location, so the two do not interfere.

Refusing to start puts the failure where the person deploying the portal sees it. Without a
bucket, every upload and every backup would fail, long after the deployment looked finished.

## Revisit if

A storage service other than S3 becomes common enough among portals that a second default would
serve them better than an override of `STORAGES`.
