# Update a portal to a newer FairDM

A portal moves to a newer FairDM together with the portal template of the same release, which brings the FairDM pin, the base image and the PostGIS tag in one change.

This guide updates the sediment portal, resolves conflicts with its own changes and deploys the result. It builds on the portal made in [Create your portal](../tutorial/1-create-your-portal.md) and on its production stack from the [deployment guide](../guides/deployment.md). The steps take the portal from its current release to `v0.12.0`. Read the release's changelog first, which says whether an existing portal needs to do anything.

## Update the repository

1. Take a backup of the production portal, on the server, so you can go back:

   ```bash
   docker compose exec django python manage.py backup
   ```

2. Commit every change, since Copier refuses to update a repository with uncommitted changes. Then update from the template of the new release, on a branch of its own:

   ```bash
   git switch --create update-fairdm
   uvx copier update --trust --vcs-ref v0.12.0
   ```

   Copier reads `.copier-answers.yml`, generates the portal again from the release it came from and from the new one, and applies the difference to your files. It asks no questions unless the new template asks a new one.

3. Resolve the conflicts. Where the template and you changed the same lines, Copier leaves conflict markers in the file:

   ```bash
   git grep --line-number '^<<<<<<< '
   ```

   Each conflict shows your lines between `<<<<<<< before updating` and `=======`, and the template's between `=======` and `>>>>>>> after updating`. Keep what both need and delete the three marker lines.

4. Lock the dependencies again, so `uv.lock` holds the new FairDM, then start the development stack and run the tests:

   ```bash
   uv lock
   docker compose up --detach
   docker compose exec django pytest
   ```

5. Commit the update, open a pull request and merge it once its checks pass. Merging to `main` publishes the new image.

The `sediments` app, its migrations and everything assigned after `fairdm.setup()` are yours, and the template changes them only where its own example did. A file you changed that the template didn't keeps your change. A file the new template no longer has is removed unless you changed it, and a file you deleted stays deleted.

## Deploy it

On the server, pull the new image, start it and run the steps an update needs. The `django` container migrates the database as it starts:

```bash
docker compose pull
docker compose up --detach
docker compose exec django python manage.py sync_vocabularies
docker compose exec django python manage.py seed_licenses
```

If the update changed `compose.production.yaml`, copy the new one to the server too, and compare the new `.env.example` with the server's `.env` for variables the release added. `.copier-answers.yml` now records the new release, so the next update starts from it.

:::{admonition} A new PostgreSQL version needs a restore
:class: warning

When the update moves the PostGIS tag to a new major version of PostgreSQL, the new image can't read the database files on the volume. Take a backup, start the new database empty and [restore the backup](restore-a-portal-from-a-backup.md) into it.
:::

:::{admonition} Don't merge Dependabot's bump on its own
:class: note

Dependabot opens a pull request when FairDM publishes a release. Run `copier update` on that branch, as above, rather than merging the bump alone, which would move FairDM without its image and database.
:::

## The result

The sediment portal runs FairDM `v0.12.0` on the new image. `.copier-answers.yml` records that release, the tests pass, and the portal serves its records as before, with any new migration applied. Your own changes are still in the files, and the next update starts from this release.
