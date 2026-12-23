# Update a portal to a newer FairDM

A portal generated from the [portal template](create-a-portal-from-the-portal-template.md) moves to a newer FairDM together with the template of the same release. The template brings the FairDM pin, the base image the Dockerfile builds on and the PostGIS tag both stacks run, so the three move in one change. You follow this guide to update the portal, resolve what conflicts with your own changes, and deploy the result.

## Before you start

You need:

- The portal's repository, with every change committed. Copier refuses to update a repository with uncommitted changes.
- uv and Git.
- The FairDM release to move to, such as `v0.12.0`. Its changelog says what changed, and whether an existing portal needs to do anything.

## Steps

1. Take a backup of the production portal, so you can go back.

   ```bash
   docker compose exec django python manage.py backup
   ```

2. On a branch of its own, update the portal from the template of the new release.

   ```bash
   git switch --create update-fairdm
   uvx copier update --trust --vcs-ref v0.12.0
   ```

   Copier reads `.copier-answers.yml`, generates the portal again from the release it came from and from the new one, and applies the difference to your files. It asks no questions unless the new template asks a new one. A file you changed that the template did not keeps your change.

3. Resolve the conflicts. Where the template and you changed the same lines, Copier leaves conflict markers in the file. List the files that have them:

   ```bash
   git diff --name-only --diff-filter=U
   git grep --line-number '^<<<<<<< '
   ```

   Each conflict shows your lines between `<<<<<<< before updating` and `=======`, and the template's between `=======` and `>>>>>>> after updating`. Keep what both need, and delete the three marker lines. A file the new template no longer has is removed unless you changed it. A file you deleted from the portal stays deleted.

   Your sample and measurement types, your migrations and your settings after `fairdm.setup()` are yours, and the template changes them only where its example did.

4. Lock the dependencies again, so `uv.lock` holds the new FairDM.

   ```bash
   uv lock
   ```

5. Start the development stack on the new version, and run the tests.

   ```bash
   docker compose up --detach
   docker compose exec django pytest
   ```

6. Commit the update, open a pull request and merge it once its checks pass. Merging to `main` publishes the new image.

7. Deploy it on the server, and run the setup steps an update needs. The `django` container migrates the database as it starts.

   ```bash
   docker compose pull
   docker compose up --detach
   docker compose exec django python manage.py sync_vocabularies
   docker compose exec django python manage.py seed_licenses
   ```

## The result

The portal runs on the new FairDM, built on the base image it declares, and `.copier-answers.yml` records the new release, so the next update starts from it. Copy the new `compose.production.yaml` to the server too when the update changed it, and compare the new `.env.example` with the server's `.env` for variables the release added.

When the update moves the PostGIS tag to a new major version of PostgreSQL, the database files on the volume need upgrading before the new image can read them: take a backup, start the new database empty and restore the backup into it, as [How to restore a portal from a backup](restore-a-portal-from-a-backup.md) shows.

Dependabot opens a pull request when FairDM publishes a release. Update the portal with `copier update` on that branch, as above, rather than merging the bump alone, which would move FairDM without its image and database.
